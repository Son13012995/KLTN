from __future__ import annotations

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import csv
import hashlib
import io
import json
import math
from dataclasses import asdict
from datetime import date, datetime, timedelta
from pathlib import Path

from .geolife import GPSPoint, cluster_stay_points, detect_stay_points_vectorized
from .temporal import Visit


def prepare_temporal_user(user_dir: Path, start: date, cutoff: date,
                          utc_offset_hours: float, cache_dir: Path) -> dict:
    """Read exact row timestamps; keep observed empty days and annotated visits.

    GMT is documented in GeoLife 1.3 User Guide Section 4.1. UTC+8 is an explicit
    Beijing clock assumption, not a recovered setting of the 2009 paper.
    """
    paths = sorted((user_dir / "Trajectory").glob("*.plt"))
    sources = [{"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]
    config = {"version": 3, "start": start.isoformat(), "cutoff": cutoff.isoformat(),
              "utc_offset_hours": utc_offset_hours, "sources": sources,
              "distance_m": 200, "time_s": 1800, "cluster_m": 150, "cluster_min_samples": 4,
              "deduplicate": "exact time/coordinate duplicate", "history": "continuous user log"}
    key = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = cache_dir / f"{user_dir.name}_v3_{key[:16]}.json"
    if cache_path.exists():
        return _layout_json.loads(cache_path.read_text(encoding="utf-8"))

    lo, hi = datetime.combine(start, datetime.min.time()), datetime.combine(cutoff, datetime.min.time())
    offset = timedelta(hours=utc_offset_hours)
    points, invalid_rows, parsed_rows = [], 0, 0
    for path in paths:
        with path.open(encoding="utf-8", errors="replace", newline="") as handle:
            for _ in range(6):
                next(handle, None)
            for row in csv.reader(handle):
                parsed_rows += 1
                try:
                    stamp = datetime.fromisoformat(f"{row[5]}T{row[6]}") + offset
                    lat, lon = float(row[0]), float(row[1])
                    if not math.isfinite(lat) or not math.isfinite(lon) or not (-90 <= lat <= 90 and -180 <= lon <= 180):
                        raise ValueError("Invalid coordinates")
                except (ValueError, IndexError):
                    invalid_rows += 1
                    continue
                if lo <= stamp < hi:
                    points.append(GPSPoint(lat, lon, stamp))
    points.sort(key=lambda p: p.timestamp)
    unique = []
    last = None
    for p in points:
        identity = (p.timestamp, p.lat, p.lon)
        if identity != last:
            unique.append(p)
            last = identity
    observed = sorted({p.timestamp.date().isoformat() for p in unique})
    stays = detect_stay_points_vectorized(unique)
    labels = cluster_stay_points(stays)
    daily: dict[str, list[dict]] = {day: [] for day in observed}
    for stay, label in zip(stays, labels, strict=True):
        if label < 0:
            continue
        midnight = datetime.combine(stay.arrival.date(), datetime.min.time())
        visit = Visit(label, (stay.arrival - midnight).total_seconds() / 60,
                      (stay.leaving - stay.arrival).total_seconds() / 60)
        daily[stay.arrival.date().isoformat()].append(asdict(visit))
    durations = [(s.leaving - s.arrival).total_seconds() / 3600 for s in stays]
    gaps = [(b.timestamp - a.timestamp).total_seconds() / 3600 for a, b in zip(unique, unique[1:])]
    payload = {"user": user_dir.name, "source_key": key, "configuration": config,
               "daily_visits": daily, "parsed_rows": parsed_rows, "invalid_rows": invalid_rows,
               "selected_points": len(unique), "duplicate_points": len(points) - len(unique),
               "observed_days": len(observed), "empty_observed_days": sum(not v for v in daily.values()),
               "stay_points": len(stays), "clusters": len({v for v in labels if v >= 0}),
               "unclustered_stays": sum(v < 0 for v in labels),
               "stays_longer_than_24h": sum(v > 24 for v in durations),
               "max_stay_hours": max(durations, default=0), "gaps_longer_than_24h": sum(v > 24 for v in gaps),
               "max_observation_gap_hours": max(gaps, default=0)}
    cache_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def split_visit_days(daily: dict[str, list[dict]], mode: str = "calendar_index") -> tuple[list[list[Visit]], list[list[Visit]], list[str], list[str]]:
    if mode not in ("calendar_index", "observed_index"):
        raise ValueError("Unknown split mode")
    train, test, train_dates, test_dates = [], [], [], []
    ordered = sorted(daily)
    if not ordered:
        return train, test, train_dates, test_dates
    origin = date.fromisoformat(ordered[0])
    for i, day in enumerate(ordered):
        index = (date.fromisoformat(day) - origin).days if mode == "calendar_index" else i
        visits = [Visit(**v) for v in daily[day]]
        if index % 2 == 0:
            train.append(visits)
            train_dates.append(day)
        else:
            test.append(visits)
            test_dates.append(day)
    return train, test, train_dates, test_dates
