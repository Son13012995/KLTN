"""Reassess the previous filtering claim with equal-budget controls.

This intentionally reuses the previous cached symbolic sequences. It audits that
experiment; it does not reproduce temporal-annotated matching from Figure 8.
"""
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
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from lpmine.mining import (  # noqa: E402
    closed_patterns,
    is_subsequence,
    mine_frequent_sequences,
    predictability,
    select_cv_representatives,
    support,
)


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def save_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No rows to write: {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paired_bootstrap(group: list[dict], left: str, right: str, seed: int = 20261006) -> tuple[float, float]:
    weights = np.array([r["weight_days"] for r in group], dtype=float)
    delta = np.array([r[left] - r[right] for r in group], dtype=float)
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, len(group), size=(5000, len(group)))
    draws = (delta[indices] * weights[indices]).sum(axis=1) / weights[indices].sum(axis=1)
    lower, upper = np.quantile(draws, [0.025, 0.975])
    return float(lower), float(upper)


def metrics(patterns: list[tuple[int, ...]], train: list[list[int]], test: list[list[int]]) -> dict[str, float]:
    train_s = [support(p, train) for p in patterns]
    test_s = [support(p, test) for p in patterns]
    pred = [predictability(s, m) for s, m in zip(train_s, test_s, strict=True)]
    return {
        "predictability": sum(pred) / len(pred),
        "train_support": sum(train_s) / len(train_s),
        "pattern_length": sum(map(len, patterns)) / len(patterns),
        "test_day_coverage": sum(any(is_subsequence(p, seq) for p in patterns) for seq in test) / len(test),
    }


def run_slice(output_name: str, max_length: int) -> tuple[list[dict], list[dict]]:
    previous = ROOT / output_name
    audit = _layout_json.loads((previous / "audit.json").read_text(encoding="utf-8"))
    users = load_csv(previous / "users.csv")
    historical = {(r["user"], float(r["threshold"])): r for r in load_csv(previous / "per_user_results.csv")}
    rows: list[dict] = []
    lineage: list[dict] = []
    for user in users:
        uid = user["user"]
        filename = f"{uid}_{audit['start']}_{audit['cutoff_exclusive']}_v2_continuous_d200_t1800_c150_n4.json"
        cache_path = ROOT / "cache" / filename
        payload = _layout_json.loads(cache_path.read_text(encoding="utf-8"))
        daily = payload["daily_sequences"]
        seq = [daily[k] for k in sorted(daily)]
        train, test = seq[::2], seq[1::2]
        lineage.append({"slice": output_name, "user": uid, "path": str(cache_path), "sha256": hash_file(cache_path)})
        if len(train) < 3 or len(test) < 2:
            continue
        counts = closed_patterns(mine_frequent_sequences(train, audit["candidate_min_support"], max_length))
        for threshold in audit["thresholds"]:
            base = sorted(p for p, c in counts.items() if c / len(train) + 1e-12 >= threshold)
            if not base:
                continue
            cv = select_cv_representatives(base, train, retention=audit["retention"], block_count=audit["cv_blocks"])
            k = len(cv)
            high_support = sorted(base, key=lambda p: (support(p, train), p), reverse=True)[:k]
            selectors = {"all": base, "cv": cv, "support": high_support}
            row = {
                "slice": output_name,
                "max_length": max_length,
                "user": uid,
                "threshold": threshold,
                "weight_days": len(seq),
                "all_count": len(base),
                "retained_count": k,
            }
            for method, pats in selectors.items():
                for metric, value in metrics(pats, train, test).items():
                    row[f"{method}_{metric}"] = value
            old = historical.get((uid, threshold))
            if max_length == 4 and old:
                for key, old_key in (("all_predictability", "baseline_predictability"), ("cv_predictability", "improved_predictability")):
                    if not math.isclose(row[key], float(old[old_key]), abs_tol=1e-12):
                        raise AssertionError(f"Historical result changed for {uid}/{threshold}/{key}")
            rows.append(row)
    return rows, lineage


def summarize(rows: list[dict]) -> list[dict]:
    result = []
    keys = sorted({(r["slice"], r["max_length"], r["threshold"]) for r in rows})
    for slice_name, max_length, threshold in keys:
        group = [r for r in rows if (r["slice"], r["max_length"], r["threshold"]) == (slice_name, max_length, threshold)]
        total_weight = sum(r["weight_days"] for r in group)
        row = {"slice": slice_name, "max_length": max_length, "threshold": threshold, "users": len(group),
               "all_count": sum(r["all_count"] for r in group), "retained_count": sum(r["retained_count"] for r in group)}
        for method in ("all", "cv", "support"):
            for metric in ("predictability", "train_support", "pattern_length", "test_day_coverage"):
                key = f"{method}_{metric}"
                row[key] = sum(r[key] * r["weight_days"] for r in group) / total_weight
        for control in ("all", "support"):
            a, b = "cv_predictability", f"{control}_predictability"
            lo, hi = paired_bootstrap(group, a, b)
            row[f"cv_minus_{control}"] = row[a] - row[b]
            row[f"cv_minus_{control}_ci_low"] = lo
            row[f"cv_minus_{control}_ci_high"] = hi
        result.append(row)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs_selection_audit")
    args = parser.parse_args()
    rows, lineage = [], []
    for source in ("outputs_development", "outputs_confirmation"):
        for max_length in (4, 0):
            new_rows, new_lineage = run_slice(source, max_length)
            rows.extend(new_rows)
            if max_length == 4:
                lineage.extend(new_lineage)
    summary = summarize(rows)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    save_csv(args.output_dir / "per_user.csv", rows)
    save_csv(args.output_dir / "summary.csv", summary)
    (args.output_dir / "lineage.json").write_text(json.dumps(lineage, indent=2), encoding="utf-8")
    manifest = {
        "experiment": "Audit of symbolic-only historical experiment; not Figure 8 reproduction",
        "comparisons": "All, blocked-CV top 25%, and highest-support top 25%; same budget for CV and support",
        "bootstrap": "5000 paired resamples of users, day-weighted aggregate, percentile 95% interval",
        "seed": 20261006,
        "lengths": "4 (historical bounded closure) and 0 (all lengths, full closure)",
        "limitations": [
            "Historical caches omit arrival time, stay duration, and empty observed days.",
            "Later slice was already inspected; this audit is not a new independent confirmation experiment.",
            "Internal CV ranks a candidate list discovered using all mining days; its scores are selection heuristics.",
            "Mean predictability of different pattern sets is affected by selection and does not measure retained expressive power.",
        ],
        "code_sha256": hash_file(Path(__file__)),
        "miner_sha256": hash_file(ROOT / "src" / "lpmine" / "mining.py"),
    }
    (args.output_dir / "audit.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    for row in summary:
        if row["threshold"] == 0.1:
            print(json.dumps(row))


if __name__ == "__main__":
    main()
