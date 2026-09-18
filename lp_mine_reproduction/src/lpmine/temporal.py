"""Temporal-annotation reference objective from LP-Mine Section V.C.

The paper uses a coreset approximation. This module solves the stated rectangle
objective exactly when HiGHS certifies optimality. It is a reference solver, not
an implementation of the unpublished experimental coreset settings.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import ceil

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from .mining import Pattern


@dataclass(frozen=True)
class Visit:
    place: int
    arrival_minutes: float
    duration_minutes: float


def embeddings(pattern: Pattern, visits: list[Visit]) -> list[tuple[int, ...]]:
    result: list[tuple[int, ...]] = []

    def extend(prefix: tuple[int, ...], start: int) -> None:
        if len(prefix) == len(pattern):
            result.append(prefix)
            return
        item = pattern[len(prefix)]
        for i in range(start, len(visits)):
            if visits[i].place == item:
                extend(prefix + (i,), i + 1)

    extend((), 0)
    return result


def temporal_vectors(pattern: Pattern, days: list[list[Visit]]) -> dict[int, np.ndarray]:
    result = {}
    for day_id, visits in enumerate(days):
        points = [[value for i in indices
                   for value in (visits[i].arrival_minutes, visits[i].duration_minutes)]
                  for indices in embeddings(pattern, visits)]
        if points:
            result[day_id] = np.unique(np.asarray(points, dtype=float), axis=0)
    return result


@dataclass(frozen=True)
class TemporalBox:
    lower: np.ndarray
    upper: np.ndarray
    required_days: int
    fitted_days: int
    objective_minutes: float
    solver_status: int
    certified_optimal: bool
    mip_gap: float | None
    solver: str = "HiGHS MILP"

    def contains(self, points: np.ndarray, tolerance: float = 1e-6) -> np.ndarray:
        return ((points >= self.lower - tolerance) & (points <= self.upper + tolerance)).all(axis=1)

    def count_days(self, vectors: dict[int, np.ndarray]) -> int:
        return sum(bool(self.contains(points).any()) for points in vectors.values())


def _exact_two_dimensional_box(points: np.ndarray, owners: list[int], required: int) -> TemporalBox:
    """Enumerate x-boundaries and scan y with distinct-day sliding windows."""
    order_y = np.argsort(points[:, 1], kind="stable")
    xs = np.unique(points[:, 0])
    owner_array = np.asarray(owners)
    best = float("inf")
    lower = upper = None
    for low_index, x_low in enumerate(xs):
        for x_high in xs[low_index:]:
            x_width = x_high - x_low
            if x_width >= best:
                break
            active = order_y[(points[order_y, 0] >= x_low) & (points[order_y, 0] <= x_high)]
            if len(set(owner_array[active])) < required:
                continue
            counts: dict[int, int] = {}
            left = 0
            for right, idx in enumerate(active):
                owner = int(owner_array[idx])
                counts[owner] = counts.get(owner, 0) + 1
                while len(counts) >= required:
                    y_low, y_high = points[active[left], 1], points[idx, 1]
                    objective = float(x_width + y_high - y_low)
                    if objective < best:
                        best = objective
                        lower = np.array([x_low, y_low])
                        upper = np.array([x_high, y_high])
                    first_owner = int(owner_array[active[left]])
                    counts[first_owner] -= 1
                    if counts[first_owner] == 0:
                        del counts[first_owner]
                    left += 1
    if lower is None:
        raise RuntimeError("No feasible two-dimensional rectangle found")
    covered = sum(any(np.all(p >= lower) and np.all(p <= upper)
                      for p, own in zip(points, owners, strict=True) if own == owner)
                  for owner in sorted(set(owners)))
    return TemporalBox(lower, upper, required, covered, best, 0, True, 0.0, "Exact 2D boundary scan")


def fit_minimum_box(
    vectors: dict[int, np.ndarray],
    total_days: int,
    min_support: float,
    time_limit_s: float = 30.0,
) -> TemporalBox:
    """Minimize sum of side lengths while covering ceil(support * total_days).

    A day counts once even if it has many embeddings. Every embedding remains
    eligible. Inputs use minutes for both arrival and duration dimensions; no
    per-dimension standardization changes the paper's stated objective.
    """
    if not 0 < min_support <= 1 or total_days <= 0:
        raise ValueError("Need positive total_days and min_support in (0, 1]")
    required = ceil(min_support * total_days - 1e-12)
    if len(vectors) < required:
        raise ValueError("Symbolic support is below the requested temporal support")
    owners, arrays = [], []
    for owner, points in sorted(vectors.items()):
        values = np.asarray(points, dtype=float)
        if values.ndim != 2 or not len(values) or not np.isfinite(values).all():
            raise ValueError("Each supported day needs a nonempty finite point matrix")
        arrays.append(values)
        owners.extend([owner] * len(values))
    points = np.concatenate(arrays)
    dimension = points.shape[1]
    mins, maxs = points.min(axis=0), points.max(axis=0)
    if not dimension:
        raise ValueError("Temporal vectors must have at least one dimension")
    if dimension == 2:
        return _exact_two_dimensional_box(points, owners, required)
    if required == len(vectors) and all(len(v) == 1 for v in vectors.values()):
        return TemporalBox(mins, maxs, required, required, float((maxs - mins).sum()), 0, True, 0.0)

    # Variables: lower[D], upper[D], select_embedding[N]. At most one selected
    # embedding per day makes sum(z) a count of distinct covered days.
    count = len(points)
    variables = 2 * dimension + count
    c = np.r_[-np.ones(dimension), np.ones(dimension), np.zeros(count)]
    integrality = np.r_[np.zeros(2 * dimension), np.ones(count)]
    variable_bounds = Bounds(np.r_[mins, mins, np.zeros(count)], np.r_[maxs, maxs, np.ones(count)])
    rows, columns, values, lower_bounds, upper_bounds = [], [], [], [], []

    def add(coefficients: list[tuple[int, float]], lower: float, upper: float) -> None:
        row = len(lower_bounds)
        for column, value in coefficients:
            rows.append(row)
            columns.append(column)
            values.append(value)
        lower_bounds.append(lower)
        upper_bounds.append(upper)

    for d in range(dimension):
        add([(d, 1), (dimension + d, -1)], -np.inf, 0)
    for i, point in enumerate(points):
        for d, x in enumerate(point):
            lower_m = float(maxs[d] - x)
            upper_m = float(x - mins[d])
            add([(d, 1), (2 * dimension + i, lower_m)], -np.inf, float(x + lower_m))
            add([(dimension + d, -1), (2 * dimension + i, upper_m)], -np.inf, float(upper_m - x))
    for owner in sorted(vectors):
        add([(2 * dimension + i, 1) for i, day in enumerate(owners) if day == owner], -np.inf, 1)
    add([(2 * dimension + i, 1) for i in range(count)], required, np.inf)
    matrix = coo_matrix((values, (rows, columns)), shape=(len(lower_bounds), variables)).tocsc()
    result = milp(c, integrality=integrality, bounds=variable_bounds,
                  constraints=LinearConstraint(matrix, lower_bounds, upper_bounds),
                  options={"time_limit": time_limit_s, "mip_rel_gap": 0.0})
    if result.x is None:
        raise RuntimeError(f"No feasible box returned: {result.message}")
    chosen = points[result.x[2 * dimension:] > 0.5]
    if len(chosen) < required:
        raise RuntimeError("Solver returned too few selected embeddings")
    # Snap bounds to selected input coordinates, avoiding big-M feasibility
    # tolerances excluding the very points the solver intended to cover.
    lo, hi = chosen.min(axis=0), chosen.max(axis=0)
    objective = float((hi - lo).sum())
    agrees_with_objective = abs(objective - result.fun) <= max(1e-5, abs(result.fun) * 1e-8)
    fitted = sum(bool(((p >= lo - 1e-6) & (p <= hi + 1e-6)).all(axis=1).any()) for p in vectors.values())
    if fitted < required:
        raise RuntimeError("Solver returned a box below required distinct-day support")
    gap = getattr(result, "mip_gap", None)
    return TemporalBox(lo, hi, required, fitted, objective, int(result.status),
                       result.status == 0 and agrees_with_objective, float(gap) if gap is not None else None)
