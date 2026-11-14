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
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from lpmine.geolife import (  # noqa: E402
    active_trajectory_days,
    build_daily_sequences,
    cluster_stay_points,
    collect_user_stay_points,
)
from lpmine.mining import (  # noqa: E402
    closed_patterns,
    mean_predictability,
    mine_frequent_sequences,
    select_cv_representatives,
    support,
)


DEFAULT_DATA = ROOT / "raw" / "Geolife Trajectories 1.3" / "Data"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Symbolic-only LP-Mine-inspired experiment; excludes temporal annotation.")
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--start", default="2007-04-01")
    parser.add_argument("--cutoff", default="2008-09-01")
    parser.add_argument("--min-active-days", type=int, default=14)
    parser.add_argument("--max-users", type=int, default=0, help="0 means all eligible users")
    parser.add_argument("--max-pattern-length", type=int, default=0, help="0 means all frequent lengths")
    parser.add_argument("--candidate-min-support", type=float, default=0.05)
    parser.add_argument("--thresholds", default="0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8")
    parser.add_argument("--cv-blocks", type=int, default=4)
    parser.add_argument("--retention", type=float, default=0.25)
    parser.add_argument("--cache-dir", type=Path, default=ROOT / "cache")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs")
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def eligible_users(data_root: Path, start: date, cutoff: date, min_active_days: int) -> list[tuple[Path, int]]:
    users: list[tuple[Path, int]] = []
    for user_dir in sorted(path for path in data_root.iterdir() if path.is_dir()):
        days = active_trajectory_days(user_dir, start, cutoff)
        if len(days) >= min_active_days:
            users.append((user_dir, len(days)))
    return users


def cache_key(user_id: str, start: date, cutoff: date) -> str:
    return f"{user_id}_{start.isoformat()}_{cutoff.isoformat()}_v2_continuous_d200_t1800_c150_n4"


def process_user(user_dir: Path, start: date, cutoff: date, cache_dir: Path) -> dict[str, object]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / f"{cache_key(user_dir.name, start, cutoff)}.json"
    if path.exists():
        return _layout_json.loads(path.read_text(encoding="utf-8"))

    stays = collect_user_stay_points(user_dir, start, cutoff)
    labels = cluster_stay_points(stays, min_samples=4, distance_threshold_m=150.0)
    daily = build_daily_sequences(stays, labels)
    payload: dict[str, object] = {
        "user": user_dir.name,
        "stay_points": len(stays),
        "clustered_stay_points": sum(label >= 0 for label in labels),
        "cluster_count": len({label for label in labels if label >= 0}),
        "daily_sequences": daily,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def split_odd_even(daily: dict[str, list[int]]) -> tuple[list[list[int]], list[list[int]]]:
    ordered = [daily[key] for key in sorted(daily)]
    return ordered[0::2], ordered[1::2]


def evaluate_user(
    payload: dict[str, object],
    thresholds: list[float],
    candidate_min_support: float,
    max_pattern_length: int,
    cv_blocks: int,
    retention: float,
) -> list[dict[str, object]]:
    daily = {str(k): [int(v) for v in values] for k, values in dict(payload["daily_sequences"]).items()}
    train, test = split_odd_even(daily)
    if len(train) < 3 or len(test) < 2:
        return []

    mined = mine_frequent_sequences(train, candidate_min_support, max_pattern_length)
    closed = closed_patterns(mined)
    candidates = sorted(closed)
    rows: list[dict[str, object]] = []
    for threshold in thresholds:
        baseline = [p for p in candidates if closed[p] / len(train) + 1e-12 >= threshold]
        improved = select_cv_representatives(
            baseline,
            train,
            retention=retention,
            block_count=cv_blocks,
        )
        if not baseline:
            continue
        baseline_pred = mean_predictability(baseline, train, test)
        improved_pred = mean_predictability(improved, train, test)
        rows.append(
            {
                "user": payload["user"],
                "threshold": threshold,
                "train_days": len(train),
                "test_days": len(test),
                "weight_days": len(train) + len(test),
                "stay_points": payload["stay_points"],
                "cluster_count": payload["cluster_count"],
                "candidate_closed_patterns": len(candidates),
                "baseline_patterns": len(baseline),
                "improved_patterns": len(improved),
                "baseline_predictability": baseline_pred,
                "improved_predictability": improved_pred,
                "delta": improved_pred - baseline_pred,
                "baseline_mean_train_support": sum(support(p, train) for p in baseline) / len(baseline),
                "improved_mean_train_support": sum(support(p, train) for p in improved) / len(improved),
            }
        )
    return rows


def aggregate(rows: list[dict[str, object]], thresholds: list[float]) -> list[dict[str, object]]:
    result: list[dict[str, object]] = []
    for threshold in thresholds:
        group = [row for row in rows if abs(float(row["threshold"]) - threshold) < 1e-12]
        if not group:
            continue
        weight_sum = sum(float(row["weight_days"]) for row in group)
        baseline = sum(float(row["baseline_predictability"]) * float(row["weight_days"]) for row in group) / weight_sum
        improved = sum(float(row["improved_predictability"]) * float(row["weight_days"]) for row in group) / weight_sum
        result.append(
            {
                "threshold": threshold,
                "users": len(group),
                "weight_days": int(weight_sum),
                "baseline_predictability": baseline,
                "improved_predictability": improved,
                "delta": improved - baseline,
                "baseline_pattern_count": sum(int(row["baseline_patterns"]) for row in group),
                "improved_pattern_count": sum(int(row["improved_patterns"]) for row in group),
            }
        )
    return result


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    args = parse_args()
    start = date.fromisoformat(args.start)
    cutoff = date.fromisoformat(args.cutoff)
    thresholds = [float(v) for v in args.thresholds.split(",") if v.strip()]
    if cutoff <= start or not thresholds or any(not 0 < t <= 1 for t in thresholds):
        raise SystemExit("Invalid dates or support thresholds")
    if not 0 < args.candidate_min_support <= min(thresholds) or not 0 < args.retention <= 1 or args.cv_blocks < 2:
        raise SystemExit("Invalid candidate support, retention, or CV block count")
    if not args.data_root.exists():
        raise SystemExit(f"GeoLife data directory not found: {args.data_root}")

    users = eligible_users(args.data_root, start, cutoff, args.min_active_days)
    if args.max_users > 0:
        users = users[: args.max_users]
    print(f"Eligible users: {len(users)}")

    all_rows: list[dict[str, object]] = []
    audit_users: list[dict[str, object]] = []
    for index, (user_dir, active_days) in enumerate(users, start=1):
        print(f"[{index}/{len(users)}] user {user_dir.name}: {active_days} raw active days", flush=True)
        payload = process_user(user_dir, start, cutoff, args.cache_dir)
        rows = evaluate_user(
            payload,
            thresholds,
            args.candidate_min_support,
            args.max_pattern_length,
            args.cv_blocks,
            args.retention,
        )
        all_rows.extend(rows)
        audit_users.append(
            {
                "user": user_dir.name,
                "raw_active_days": active_days,
                "sequence_days": len(dict(payload["daily_sequences"])),
                "stay_points": payload["stay_points"],
                "cluster_count": payload["cluster_count"],
                "evaluated": bool(rows),
            }
        )

    summary = aggregate(all_rows, thresholds)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.output_dir / "per_user_results.csv", all_rows)
    write_csv(args.output_dir / "summary.csv", summary)
    write_csv(args.output_dir / "users.csv", audit_users)

    archive = ROOT / "Geolife Trajectories 1.3.zip"
    is_paper_proxy = start == date(2007, 4, 1) and cutoff == date(2008, 9, 1)
    audit = {
        "created_at": datetime.now().isoformat(),
        "paper": "Ye, Zheng, Chen, Feng, Xie, Mining Individual Life Pattern Based on Location History, MDM 2009",
        "experiment_status": "Symbolic-only exploratory experiment; does not reproduce Figure 8",
        "original_dataset_identity_verified": False,
        "temporal_annotation_included": False,
        "closure": "Full closure" if args.max_pattern_length == 0 else "Closure within length-bounded candidates only",
        "clock": "GMT date strings from public release; no local-clock conversion in this legacy pipeline",
        "source_dataset": "Microsoft Research GeoLife GPS Trajectories 1.3",
        "source_archive_sha256": sha256(archive) if archive.exists() else None,
        "data_root": str(args.data_root.resolve()),
        "start": start.isoformat(),
        "cutoff_exclusive": cutoff.isoformat(),
        "snapshot_rationale": (
            "Exploratory public GeoLife window; original cohort and snapshot are unverified."
            if is_paper_proxy
            else "Later public GeoLife window; within-window odd/even split, not a forecast from the earlier fitted model."
        ),
        "min_raw_active_days": args.min_active_days,
        "eligible_users": len(users),
        "evaluated_users": sum(bool(row["evaluated"]) for row in audit_users),
        "stay_point_distance_m": 200,
        "stay_point_time_s": 1800,
        "optics_min_samples": 4,
        "optics_distance_m": 150,
        "candidate_min_support": args.candidate_min_support,
        "max_pattern_length": args.max_pattern_length,
        "improvement": "blocked-CV representative filtering within baseline frequent closed patterns",
        "cv_blocks": args.cv_blocks,
        "retention": args.retention,
        "thresholds": thresholds,
        "python": sys.version,
        "platform": sys.platform,
    }
    (args.output_dir / "audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    (args.output_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

