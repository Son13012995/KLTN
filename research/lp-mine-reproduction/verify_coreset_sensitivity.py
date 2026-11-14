"""Recompute saved candidate-box results without calling the search module."""
from __future__ import annotations

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
import json
import math
from pathlib import Path

import numpy as np

from verify_reference import check_close, consistency, digest, matches, read_csv

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs_coreset_sensitivity")
    args = parser.parse_args()
    output = args.output_dir
    manifest = _layout_json.loads((output / "audit.json").read_text(encoding="utf-8"))
    if manifest["status"] != "completed":
        raise AssertionError("Incomplete experiment")
    for path, expected in ((ROOT / "run_coreset_sensitivity.py", manifest["code_sha256"]),
                           (ROOT / "src" / "lpmine" / "coreset.py", manifest["coreset_sha256"]),
                           (ROOT / "verify_reference.py", manifest["verifier_sha256"]),
                           (ROOT / "CORESET_PROTOCOL.md", manifest["protocol_sha256"])):
        if digest(path) != expected:
            raise AssertionError(f"Changed source: {path}")
    for filename, expected in manifest["artifact_sha256"].items():
        if digest(output / filename) != expected:
            raise AssertionError(f"Changed result: {filename}")
    reference = Path(manifest["reference_dir"])
    for filename, expected in manifest["reference_artifacts"].items():
        if digest(reference / filename) != expected:
            raise AssertionError(f"Changed reference: {filename}")
    ref_models = {(m["user"], tuple(m["pattern"])): m
                  for m in _layout_json.loads((reference / "models.json").read_text(encoding="utf-8")) if m["threshold"] == 0.1}
    ref_users = {u["user"]: u for u in _layout_json.loads((reference / "users.json").read_text(encoding="utf-8"))}
    daily = {}
    for uid, entry in manifest["cache_sha256"].items():
        path = Path(entry["path"])
        if digest(path) != entry["sha256"]:
            raise AssertionError(f"Changed input cache: {uid}")
        daily[uid] = _layout_json.loads(path.read_text(encoding="utf-8"))["daily_visits"]
    settings = {s["name"]: s for s in manifest["variants"]}
    models = _layout_json.loads((output / "models.json").read_text(encoding="utf-8"))
    expected_keys = {(uid, pattern, variant) for uid, pattern in ref_models
                     if uid in manifest["user_ids"] for variant in settings}
    keys = [(m["user"], tuple(m["pattern"]), m["variant"]) for m in models]
    if len(set(keys)) != len(keys) or set(keys) != expected_keys:
        raise AssertionError("Frozen pattern/variant family changed")
    grouped, failures, verified = {}, {}, 0
    for m in models:
        uid, pattern, variant = m["user"], tuple(m["pattern"]), m["variant"]
        if "error" in m:
            failures[uid] = failures.get(uid, 0) + 1
            continue
        factor = settings[variant]["factor"]
        check_close(m["factor"], factor, "Expansion setting")
        subset = np.asarray(m["subset"], dtype=float)
        lo, hi = subset.min(axis=0), subset.max(axis=0)
        lower = lo - (factor - 1) * (hi - lo) / 2
        upper = hi + (factor - 1) * (hi - lo) / 2
        for actual, expected in zip(m["lower_minutes"] + m["upper_minutes"], [*lower, *upper], strict=True):
            check_close(actual, float(expected), "Box construction")
        check_close(float(sum(upper - lower)), m["objective_minutes"], "Objective")
        days = [[daily[uid][d] for d in ref_users[uid][part]] for part in ("train_dates", "test_dates")]
        counts = [sum(matches(list(pattern), v, lower.tolist(), upper.tolist()) for v in visits) for visits in days]
        if counts != [m["fitted_days"], m["test_matched_days"]]:
            raise AssertionError("Support differs")
        if counts[0] < math.ceil(0.1 * len(days[0]) - 1e-12):
            raise AssertionError("Insufficient distinct-day support")
        value = {"predictability": consistency(counts[0] / len(days[0]), counts[1] / len(days[1])),
                 "train_support": counts[0] / len(days[0]), "test_support": counts[1] / len(days[1]),
                 "objective_minutes": float(sum(upper - lower)),
                 "test_indices": {i for i, visits in enumerate(days[1]) if matches(list(pattern), visits, lower.tolist(), upper.tolist())}}
        exact = ref_models[(uid, pattern)]
        ecounts = [sum(matches(list(pattern), v, exact["lower_minutes"], exact["upper_minutes"]) for v in visits) for visits in days]
        value.update(exact_predictability=consistency(ecounts[0] / len(days[0]), ecounts[1] / len(days[1])),
                     exact_train_support=ecounts[0] / len(days[0]), exact_test_support=ecounts[1] / len(days[1]),
                     exact_objective_minutes=sum(b - a for a, b in zip(exact["lower_minutes"], exact["upper_minutes"], strict=True)),
                     exact_test_indices={i for i, v in enumerate(days[1]) if matches(list(pattern), v, exact["lower_minutes"], exact["upper_minutes"])})
        grouped.setdefault((uid, variant), []).append(value)
        for metric in ("predictability", "train_support", "test_support"):
            check_close(value[metric], m[metric], metric)
        verified += 1
    common = set(manifest["user_ids"]) - set(failures)
    exclusions = read_csv(output / "exclusions.csv")
    if {r["user"] for r in exclusions if r["common_complete"] == "True"} != common:
        raise AssertionError("Common cohort mismatch")
    per_user = read_csv(output / "per_user.csv")
    if len(per_user) != len(common) * len(settings) or {(r["user"], r["variant"]) for r in per_user} != {(u, v) for u in common for v in settings}:
        raise AssertionError("Incomplete common-cohort rows")
    for row in per_user:
        uid = row["user"]
        values = grouped[(uid, row["variant"])]
        weight = len(ref_users[uid]["train_dates"]) + len(ref_users[uid]["test_dates"])
        if len(values) != int(row["patterns"]) or weight != int(row["weight_days"]):
            raise AssertionError("Per-user denominator differs")
        for prefix in ("", "exact_"):
            for metric in ("predictability", "train_support", "test_support", "objective_minutes"):
                key = prefix + metric
                check_close(sum(v[key] for v in values) / len(values), float(row[key]), key)
            union = set().union(*(v[prefix + "test_indices"] for v in values))
            check_close(len(union) / len(ref_users[uid]["test_dates"]), float(row[prefix + "test_day_coverage"]), "Union coverage")
    for row in read_csv(output / "summary.csv"):
        group = [r for r in per_user if r["variant"] == row["variant"]]
        if len(group) != int(row["users"]) or sum(int(r["patterns"]) for r in group) != int(row["patterns"]):
            raise AssertionError("Aggregate population differs")
        if not group:
            continue
        weights = np.asarray([int(r["weight_days"]) for r in group])
        for prefix in ("", "exact_"):
            for metric in ("predictability", "train_support", "test_support", "objective_minutes", "test_day_coverage"):
                key = prefix + metric
                check_close(sum(float(r[key]) * w for r, w in zip(group, weights, strict=True)) / sum(weights), float(row[key]), key)
        delta = np.asarray([float(r["predictability"]) - float(r["exact_predictability"]) for r in group])
        indices = np.random.default_rng(20261006).integers(0, len(group), (5000, len(group)))
        draws = (weights[indices] * delta[indices]).sum(axis=1) / weights[indices].sum(axis=1)
        for value, key in zip(np.quantile(draws, [0.025, 0.975]), ("delta_ci_low", "delta_ci_high"), strict=True):
            check_close(float(value), float(row[key]), "Bootstrap " + key)
    result = {"status": "Verified candidate construction, day counts, shared cohort, metrics and paired CI",
              "scope": "Does not verify original cohort or approximation theorem", "boxes": verified,
              "failed_models": len(models) - verified, "common_users": len(common),
              "verifier_sha256": digest(Path(__file__)), "audit_sha256": digest(output / "audit.json")}
    (output / "verification.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
