from __future__ import annotations

import csv
import math
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Iterable

import numpy as np
from sklearn.cluster import OPTICS


EARTH_RADIUS_M = 6_371_000.0


@dataclass(frozen=True)
class GPSPoint:
    lat: float
    lon: float
    timestamp: datetime


@dataclass(frozen=True)
class StayPoint:
    lat: float
    lon: float
    arrival: datetime
    leaving: datetime


def haversine_m(a: GPSPoint | StayPoint, b: GPSPoint | StayPoint) -> float:
    lat1 = math.radians(a.lat)
    lat2 = math.radians(b.lat)
    dlat = lat2 - lat1
    dlon = math.radians(b.lon - a.lon)
    h = math.sin(dlat / 2.0) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_M * math.asin(min(1.0, math.sqrt(h)))


def trajectory_date(path: Path) -> date | None:
    stem = path.stem
    if len(stem) < 8 or not stem[:8].isdigit():
        return None
    try:
        return datetime.strptime(stem[:8], "%Y%m%d").date()
    except ValueError:
        return None


def read_plt(path: Path) -> list[GPSPoint]:
    points: list[GPSPoint] = []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
        for _ in range(6):
            next(handle, None)
        reader = csv.reader(handle)
        for row in reader:
            if len(row) < 7:
                continue
            try:
                timestamp = datetime.fromisoformat(f"{row[5]}T{row[6]}")
                points.append(GPSPoint(float(row[0]), float(row[1]), timestamp))
            except (ValueError, IndexError):
                continue
    points.sort(key=lambda p: p.timestamp)
    return points


def detect_stay_points(
    points: list[GPSPoint],
    distance_threshold_m: float = 200.0,
    time_threshold_s: float = 30.0 * 60.0,
) -> list[StayPoint]:
    """Implement the paper's Figure 3 stay-point detector.

    The paper computes the mean over points i..j and uses p_j as the leaving
    time once distance(p_i, p_j) exceeds the distance threshold and the elapsed
    time exceeds the time threshold. This function follows that convention.
    """
    stays: list[StayPoint] = []
    i = 0
    n = len(points)
    while i < n - 1:
        j = i + 1
        found = False
        while j < n:
            if haversine_m(points[i], points[j]) > distance_threshold_m:
                elapsed = (points[j].timestamp - points[i].timestamp).total_seconds()
                if elapsed > time_threshold_s:
                    region = points[i : j + 1]
                    stays.append(
                        StayPoint(
                            lat=sum(p.lat for p in region) / len(region),
                            lon=sum(p.lon for p in region) / len(region),
                            arrival=points[i].timestamp,
                            leaving=points[j].timestamp,
                        )
                    )
                    i = j
                    found = True
                break
            j += 1
        if not found:
            i += 1
    return stays


def user_trajectory_files(user_dir: Path, start: date, cutoff: date) -> list[Path]:
    trajectory_dir = user_dir / "Trajectory"
    files: list[Path] = []
    for path in trajectory_dir.glob("*.plt"):
        day = trajectory_date(path)
        if day is not None and start <= day < cutoff:
            files.append(path)
    return sorted(files)


def active_trajectory_days(user_dir: Path, start: date, cutoff: date) -> set[date]:
    return {day for path in user_trajectory_files(user_dir, start, cutoff) if (day := trajectory_date(path)) is not None}


def collect_user_stay_points(
    user_dir: Path,
    start: date,
    cutoff: date,
    distance_threshold_m: float = 200.0,
    time_threshold_s: float = 30.0 * 60.0,
) -> list[StayPoint]:
    points: list[GPSPoint] = []
    for path in user_trajectory_files(user_dir, start, cutoff):
        points.extend(read_plt(path))
    points.sort(key=lambda p: p.timestamp)

    # LP-Mine defines the input as one GPS log. Keeping the user history
    # continuous also preserves the paper's signal-loss stay-point case.
    deduped: list[GPSPoint] = []
    last_key: tuple[datetime, float, float] | None = None
    for point in points:
        key = (point.timestamp, point.lat, point.lon)
        if key != last_key:
            deduped.append(point)
            last_key = key
    return detect_stay_points(deduped, distance_threshold_m, time_threshold_s)


def cluster_stay_points(
    stays: list[StayPoint],
    min_samples: int = 4,
    distance_threshold_m: float = 150.0,
) -> list[int]:
    """Cluster stay points with OPTICS using the paper's NoP and distance threshold."""
    if len(stays) < min_samples:
        return [-1] * len(stays)
    coords = np.radians(np.array([[s.lat, s.lon] for s in stays], dtype=float))
    eps = distance_threshold_m / EARTH_RADIUS_M
    model = OPTICS(
        min_samples=min_samples,
        max_eps=eps,
        metric="haversine",
        cluster_method="dbscan",
        eps=eps,
        n_jobs=-1,
    )
    labels = model.fit_predict(coords)
    return [int(v) for v in labels]


def build_daily_sequences(stays: list[StayPoint], labels: list[int]) -> dict[str, list[int]]:
    daily: dict[str, list[int]] = {}
    for stay, label in zip(stays, labels, strict=True):
        if label < 0:
            continue
        key = stay.arrival.date().isoformat()
        seq = daily.setdefault(key, [])
        if not seq or seq[-1] != label:
            seq.append(label)
    return dict(sorted(daily.items()))


def stay_points_to_json(stays: Iterable[StayPoint]) -> list[dict[str, object]]:
    result: list[dict[str, object]] = []
    for stay in stays:
        item = asdict(stay)
        item["arrival"] = stay.arrival.isoformat()
        item["leaving"] = stay.leaving.isoformat()
        result.append(item)
    return result


def detect_stay_points_vectorized(
    points: list[GPSPoint],
    distance_threshold_m: float = 200.0,
    time_threshold_s: float = 1800.0,
) -> list[StayPoint]:
    """Same Figure 3 semantics as the scalar detector, with vectorized scans."""
    if not points:
        return []
    coords = np.array([(p.lat, p.lon) for p in points], dtype=float)
    radians = np.radians(coords)
    cos_lat = np.cos(radians[:, 0])
    prefix = np.vstack((np.zeros((1, 2)), np.cumsum(coords, axis=0)))
    stays = []
    i, n = 0, len(points)
    while i < n - 1:
        departure = None
        for lo in range(i + 1, n, 256):
            hi = min(lo + 256, n)
            h = (np.sin((radians[lo:hi, 0] - radians[i, 0]) / 2) ** 2
                 + cos_lat[i] * cos_lat[lo:hi]
                 * np.sin((radians[lo:hi, 1] - radians[i, 1]) / 2) ** 2)
            distances = 2 * EARTH_RADIUS_M * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
            outside = np.flatnonzero(distances > distance_threshold_m)
            if outside.size:
                departure = lo + int(outside[0])
                break
        if departure is not None and (points[departure].timestamp - points[i].timestamp).total_seconds() > time_threshold_s:
            mean = (prefix[departure + 1] - prefix[i]) / (departure - i + 1)
            stays.append(StayPoint(float(mean[0]), float(mean[1]), points[i].timestamp, points[departure].timestamp))
            i = departure
        else:
            i += 1
    return stays

