"""Run the predeclared expanded-candidate audit, not a paper reproduction."""
from __future__ import annotations

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from lpmine.coreset import fit_candidate_box  # noqa: E402
from lpmine.preprocessing import split_visit_days  # noqa: E402
from lpmine.temporal import temporal_vectors  # noqa: E402
from run_temporal_reference import save_csv  # noqa: E402
from verify_reference import check_close, consistency, digest, matches  # noqa: E402


def variants() -> list[dict]:
    return [{"name": f"{reading}_eps{epsilon:g}", "epsilon": epsilon,
             "reading": reading, "factor": 1 + (1 / epsilon if reading == "literal" else epsilon)}
            for reading in ("literal", "sensitivity") for epsilon in (0.25, 0.5, 1.0)]


def paired_ci(rows: list[dict], metric: str) -> tuple[float, float]:
    weights = np.asarray([r["weight_days"] for r in rows], dtype=float)
    deltas = np.asarray([r[metric] - r[f"exact_{metric}"] for r in rows])
    indices = np.random.default_rng(20261006).integers(0, len(rows), (5000, len(rows)))
    values = (weights[indices] * deltas[indices]).sum(axis=1) / weights[indices].sum(axis=1)
    return tuple(float(v) for v in np.quantile(values, [0.025, 0.975]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-dir", type=Path, default=ROOT / "outputs_temporal_legacy_cohort")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs_coreset_sensitivity")
    parser.add_argument("--users", help="Optional comma-separated smoke subset")
    args = parser.parse_args()
    reference = args.reference_dir
    receipt = _layout_json.loads((reference / "verification.json").read_text(encoding="utf-8"))
    for name, expected in receipt["artifact_sha256"].items():
        if digest(reference / name) != expected:
            raise AssertionError(f"Verified reference artifact changed: {name}")
    ref_audit = _layout_json.loads((reference / "audit.json").read_text(encoding="utf-8"))
    for name, expected in ref_audit["module_sha256"].items():
        if digest(ROOT / "src" / "lpmine" / name) != expected:
            raise AssertionError(f"Reference module changed: {name}")
    if digest(ROOT / "run_temporal_reference.py") != ref_audit["code_sha256"]:
        raise AssertionError("Reference entry point changed")
    models = [m for m in _layout_json.loads((reference / "models.json").read_text(encoding="utf-8"))
              if m["threshold"] == 0.1]
    if any("error" in m or not m["certified_optimal"] for m in models):
        raise AssertionError("Need all frozen reference models certified")
    user_audit = {u["user"]: u for u in _layout_json.loads((reference / "users.json").read_text(encoding="utf-8"))}
    user_ids = sorted({m["user"] for m in models})
    if args.users:
        requested = set(args.users.split(","))
        if requested - set(user_ids):
            raise ValueError("Smoke IDs must belong to the frozen reference model cohort")
        user_ids = [u for u in user_ids if u in requested]
    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    settings = variants()
    manifest = {"status": "running", "created_at_utc": datetime.now(timezone.utc).isoformat(),
                "scope": "Exploratory public-data sensitivity; exact cohort/settings unknown",
                "reference_artifacts": receipt["artifact_sha256"], "reference_dir": str(reference.resolve()),
                "code_sha256": digest(Path(__file__)), "coreset_sha256": digest(ROOT / "src" / "lpmine" / "coreset.py"),
                "verifier_sha256": digest(ROOT / "verify_reference.py"),
                "protocol_sha256": digest(ROOT / "CORESET_PROTOCOL.md"),
                "variants": settings, "max_subset_size": 2, "max_candidates": 100000,
                "support": 0.1, "user_ids": user_ids, "smoke_subset": bool(args.users),
                "cache_sha256": {}, "verification": "Greedy bounded matching and subset construction",
                "bootstrap": "5000 paired user resamples, seed 20261006, percentile CI; exploratory"}
    audit_path = output / "audit.json"
    audit_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    saved, per_user, exclusions = [], [], []
    verified = 0
    for number, uid in enumerate(user_ids, 1):
        print(f"[{number}/{len(user_ids)}] expanded candidates: {uid}", flush=True)
        user = user_audit[uid]
        path = Path(ref_audit["config"]["cache_dir"]) / f"{uid}_v3_{user['source_key'][:16]}.json"
        payload = _layout_json.loads(path.read_text(encoding="utf-8"))
        key = hashlib.sha256(json.dumps(payload["configuration"], sort_keys=True).encode()).hexdigest()
        if key != user["source_key"]:
            raise AssertionError("Reference cache identity changed")
        manifest["cache_sha256"][uid] = {"path": str(path.resolve()), "sha256": digest(path)}
        train, test, train_dates, test_dates = split_visit_days(payload["daily_visits"], ref_audit["config"]["split"])
        if train_dates != user["train_dates"] or test_dates != user["test_dates"]:
            raise AssertionError("Split no longer matches the reference")
        train_dicts = [payload["daily_visits"][d] for d in train_dates]
        test_dicts = [payload["daily_visits"][d] for d in test_dates]
        frozen = [m for m in models if m["user"] == uid]
        groups = {s["name"]: [] for s in settings}
        exact_values, exact_union = [], set()
        all_succeeded = True
        failed = 0
        for model in frozen:
            pattern = tuple(model["pattern"])
            train_vectors, test_vectors = temporal_vectors(pattern, train), temporal_vectors(pattern, test)
            exact_train, exact_test = model["fitted_days"], model["test_matched_days"]
            exact_values.append({"predictability": consistency(exact_train / len(train), exact_test / len(test)),
                                 "train_support": exact_train / len(train), "test_support": exact_test / len(test),
                                 "objective_minutes": model["objective_minutes"]})
            exact_union.update(i for i, visits in enumerate(test_dicts)
                               if matches(list(pattern), visits, model["lower_minutes"], model["upper_minutes"]))
            for setting in settings:
                row = {"user": uid, "pattern": pattern, "variant": setting["name"], "factor": setting["factor"]}
                t0 = perf_counter()
                try:
                    box = fit_candidate_box(train_vectors, len(train), 0.1, 2, setting["factor"])
                except RuntimeError as error:
                    all_succeeded = False
                    failed += 1
                    row.update(error=str(error), runtime_seconds=perf_counter() - t0)
                    saved.append(row)
                    continue
                runtime = perf_counter() - t0
                lower, upper = box.lower.tolist(), box.upper.tolist()
                counts = [sum(matches(list(pattern), visits, lower, upper) for visits in days)
                          for days in (train_dicts, test_dicts)]
                if counts != [box.fitted_days, box.count_days(test_vectors)] or counts[0] < box.required_days:
                    raise AssertionError("Independent support check failed")
                original_lo, original_hi = box.subset.min(axis=0), box.subset.max(axis=0)
                for actual, expected in zip(box.lower, original_lo - (box.expansion_factor - 1) *
                                            (original_hi - original_lo) / 2, strict=True):
                    check_close(float(actual), float(expected), "Expanded lower bound")
                for actual, expected in zip(box.upper, original_hi + (box.expansion_factor - 1) *
                                            (original_hi - original_lo) / 2, strict=True):
                    check_close(float(actual), float(expected), "Expanded upper bound")
                pool = np.concatenate(list(train_vectors.values()))
                if any(not np.any(np.all(pool == point, axis=1)) for point in box.subset):
                    raise AssertionError("Subset point not in training input")
                if box.objective_minutes + max(1e-5, model["objective_minutes"] * 1e-8) < model["objective_minutes"]:
                    raise AssertionError("Feasible candidate beats certified reference lower bound")
                verified += 1
                row.update(lower_minutes=lower, upper_minutes=upper, subset=box.subset.tolist(),
                           required_days=box.required_days, fitted_days=counts[0], test_matched_days=counts[1],
                           objective_minutes=box.objective_minutes, exact_objective_minutes=model["objective_minutes"],
                           candidate_count=box.candidate_count, unique_points=box.unique_points,
                           runtime_seconds=runtime, predictability=consistency(counts[0] / len(train), counts[1] / len(test)),
                           train_support=counts[0] / len(train), test_support=counts[1] / len(test),
                           test_matched_indices=[i for i, visits in enumerate(test_dicts)
                                                 if matches(list(pattern), visits, lower, upper)])
                saved.append(row)
                groups[setting["name"]].append(row)
        exclusions.append({"user": uid, "patterns": len(frozen), "common_complete": all_succeeded,
                           "failed_variant_models": failed})
        if all_succeeded:
            for setting in settings:
                values = groups[setting["name"]]
                row = {"user": uid, "variant": setting["name"], "factor": setting["factor"],
                       "patterns": len(frozen), "weight_days": len(train) + len(test),
                       "runtime_seconds": sum(v["runtime_seconds"] for v in values),
                       "test_day_coverage": len(set().union(*(set(v["test_matched_indices"]) for v in values))) / len(test),
                       "exact_test_day_coverage": len(exact_union) / len(test)}
                for metric in ("predictability", "train_support", "test_support", "objective_minutes"):
                    row[metric] = sum(v[metric] for v in values) / len(values)
                    row[f"exact_{metric}"] = sum(v[metric] for v in exact_values) / len(exact_values)
                per_user.append(row)
        (output / "models.json").write_text(json.dumps(saved, indent=2, allow_nan=False), encoding="utf-8")
        save_csv(output / "exclusions.csv", exclusions)
    summary = []
    for setting in settings:
        group = [r for r in per_user if r["variant"] == setting["name"]]
        row = {"variant": setting["name"], "factor": setting["factor"], "users": len(group),
               "patterns": sum(r["patterns"] for r in group), "attempted_users": len(user_ids),
               "dropped_users": len(user_ids) - len(group)}
        if group:
            weight = sum(r["weight_days"] for r in group)
            for metric in ("predictability", "train_support", "test_support", "objective_minutes", "test_day_coverage"):
                row[metric] = sum(r[metric] * r["weight_days"] for r in group) / weight
                row[f"exact_{metric}"] = sum(r[f"exact_{metric}"] * r["weight_days"] for r in group) / weight
            low, high = paired_ci(group, "predictability")
            row.update(predictability_minus_exact=row["predictability"] - row["exact_predictability"],
                       delta_ci_low=low, delta_ci_high=high)
        summary.append(row)
    save_csv(output / "per_user.csv", per_user)
    if not per_user:
        with (output / "per_user.csv").open("w", encoding="utf-8", newline="") as handle:
            csv.writer(handle).writerow(["user", "variant", "factor", "patterns", "weight_days"])
    save_csv(output / "summary.csv", summary)
    manifest.update(status="completed", verified_boxes=verified,
                    failures=sum("error" in m for m in saved), frozen_patterns=sum(e["patterns"] for e in exclusions),
                    common_users=sum(e["common_complete"] for e in exclusions),
                    artifact_sha256={p.name: digest(p) for p in output.iterdir() if p.suffix in (".csv", ".json")
                                     and p.name not in ("audit.json", "verification.json")})
    audit_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
