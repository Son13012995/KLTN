"""Run the temporal-annotation reference objective on the public GeoLife data.

This is a computational reference with declared assumptions, not an exact
reproduction of the paper's unpublished cohort and coreset configuration.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from importlib.metadata import version
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from lpmine.mining import closed_patterns, mine_frequent_sequences, predictability  # noqa: E402
from lpmine.preprocessing import prepare_temporal_user, split_visit_days  # noqa: E402
from lpmine.temporal import fit_minimum_box, temporal_vectors  # noqa: E402


def save_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=ROOT / "raw" / "Geolife Trajectories 1.3" / "Data")
    parser.add_argument("--start", default="2007-04-01")
    parser.add_argument("--cutoff", default="2008-09-01")
    parser.add_argument("--utc-offset-hours", type=float, default=8)
    parser.add_argument("--split", choices=("calendar_index", "observed_index"), default="calendar_index")
    parser.add_argument("--min-active-days", type=int, default=14)
    parser.add_argument("--users", help="Comma-separated user IDs; default is every public user")
    parser.add_argument("--thresholds", default="0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8")
    parser.add_argument("--box-time-limit", type=float, default=5.0)
    parser.add_argument("--cache-dir", type=Path, default=ROOT / "cache_temporal")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs_temporal_reference")
    args = parser.parse_args()
    start, cutoff = date.fromisoformat(args.start), date.fromisoformat(args.cutoff)
    thresholds = sorted({float(v) for v in args.thresholds.split(",")})
    if cutoff <= start or any(not 0 < t <= 1 for t in thresholds):
        raise SystemExit("Invalid time window or support thresholds")
    paths = sorted(p for p in args.data_root.iterdir() if p.is_dir())
    if args.users:
        requested = set(args.users.split(","))
        available = {p.name for p in paths}
        if requested - available:
            raise SystemExit(f"Unknown user IDs: {sorted(requested - available)}")
        paths = [p for p in paths if p.name in requested]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results, user_audit, models = [], [], []
    for index, path in enumerate(paths, 1):
        print(f"[{index}/{len(paths)}] temporal reference: user {path.name}", flush=True)
        payload = prepare_temporal_user(path, start, cutoff, args.utc_offset_hours, args.cache_dir)
        train, test, train_dates, test_dates = split_visit_days(payload["daily_visits"], args.split)
        eligible = payload["observed_days"] >= args.min_active_days and len(train) >= 3 and len(test) >= 2
        audit = {key: payload[key] for key in ("user", "source_key", "observed_days", "empty_observed_days",
                 "selected_points", "invalid_rows", "stay_points", "clusters", "unclustered_stays",
                 "stays_longer_than_24h", "max_stay_hours", "gaps_longer_than_24h", "max_observation_gap_hours")}
        audit.update(eligible=eligible, train_dates=train_dates, test_dates=test_dates)
        user_audit.append(audit)
        if not eligible:
            continue
        symbols = [[v.place for v in visits] for visits in train]
        counts = closed_patterns(mine_frequent_sequences(symbols, min(thresholds)))
        for threshold in thresholds:
            base = [p for p, count in counts.items() if count / len(train) + 1e-12 >= threshold]
            if not base:
                continue
            values, symbolic_values, certified, failures = [], [], 0, 0
            for pattern in sorted(base):
                train_vectors = temporal_vectors(pattern, train)
                test_vectors = temporal_vectors(pattern, test)
                symbolic_values.append(predictability(len(train_vectors) / len(train), len(test_vectors) / len(test)))
                try:
                    box = fit_minimum_box(train_vectors, len(train), threshold, args.box_time_limit)
                except RuntimeError as error:
                    failures += 1
                    models.append({"user": path.name, "threshold": threshold, "pattern": pattern, "error": str(error)})
                    continue
                train_s, test_s = box.fitted_days / len(train), box.count_days(test_vectors) / len(test)
                values.append(predictability(train_s, test_s))
                certified += box.certified_optimal
                models.append({"user": path.name, "threshold": threshold, "pattern": pattern,
                               "lower_minutes": box.lower.tolist(), "upper_minutes": box.upper.tolist(),
                               "required_days": box.required_days, "fitted_days": box.fitted_days,
                               "test_matched_days": box.count_days(test_vectors),
                               "objective_minutes": box.objective_minutes, "certified_optimal": box.certified_optimal,
                               "mip_gap": box.mip_gap, "solver": box.solver})
            results.append({"user": path.name, "threshold": threshold, "weight_days": len(train) + len(test),
                            "patterns": len(base), "certified_patterns": certified, "failed_patterns": failures,
                            "symbolic_predictability": sum(symbolic_values) / len(symbolic_values),
                            "temporal_predictability": sum(values) / len(values) if values else None})
        # Checkpoint long runs; each file is scoped to this reference run.
        save_csv(args.output_dir / "per_user.csv", results)
        (args.output_dir / "models.json").write_text(json.dumps(models, indent=2, allow_nan=False), encoding="utf-8")
        (args.output_dir / "users.json").write_text(json.dumps(user_audit, indent=2), encoding="utf-8")
    summary = []
    for threshold in thresholds:
        group = [r for r in results if r["threshold"] == threshold]
        if not group:
            continue
        certified_group = [r for r in group if r["failed_patterns"] == 0 and r["certified_patterns"] == r["patterns"]]
        row = {"threshold": threshold, "users": len(group), "patterns": sum(r["patterns"] for r in group),
               "certified_users": len(certified_group), "certified_patterns": sum(r["certified_patterns"] for r in group),
               "failed_patterns": sum(r["failed_patterns"] for r in group)}
        if certified_group:
            denominator = sum(r["weight_days"] for r in certified_group)
            for metric in ("symbolic_predictability", "temporal_predictability"):
                row[f"certified_{metric}"] = sum(r[metric] * r["weight_days"] for r in certified_group) / denominator
        summary.append(row)
    save_csv(args.output_dir / "summary.csv", summary)
    config = {key: str(value) if isinstance(value, Path) else value for key, value in vars(args).items()}
    manifest = {"created_at_utc": datetime.now(timezone.utc).isoformat(), "config": config,
                "status": "Reference objective on public data; exact Figure 8 reproduction unverified",
                "paper": "Ye, Zheng, Chen, Feng, Xie (MDM 2009)",
                "rectangle_objective": "Minimum sum of widths in 2L arrival/duration dimensions, minutes",
                "algorithm": "Exact 2D boundary scan for singleton patterns; MILP via scipy/HiGHS otherwise; not paper's coreset approximation",
                "occurrences": "All embeddings; support counts distinct days once",
                "clustering": "OPTICS with fixed-eps DBSCAN extraction on whole slice (transductive)",
                "unknown_original_settings": ["cohort", "snapshot", "epsilon/coreset parameters", "clock and day indexing",
                                              "noise and repeated-location treatment", "multiple-embedding convention"],
                "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "module_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in sorted((ROOT / "src" / "lpmine").glob("*.py"))},
                "packages": {p: version(p) for p in ("numpy", "scipy", "scikit-learn")},
                "python": sys.version,
                "user_source_keys": {r["user"]: r["source_key"] for r in user_audit}}
    (args.output_dir / "audit.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
