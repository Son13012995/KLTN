"""Auditable candidate enumeration for LP-Mine's under-specified coreset step.

The caller supplies a maximum subset size and an expansion factor. No theorem
for minimum enclosing balls is claimed for these axis-aligned rectangles.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, islice
from math import ceil, comb

import numpy as np


class CandidateBudgetExceeded(RuntimeError):
    pass


@dataclass(frozen=True)
class CandidateBox:
    lower: np.ndarray
    upper: np.ndarray
    required_days: int
    fitted_days: int
    objective_minutes: float
    expansion_factor: float
    max_subset_size: int
    candidate_count: int
    unique_points: int
    subset: np.ndarray

    def contains(self, points: np.ndarray) -> np.ndarray:
        return ((points >= self.lower - 1e-6) & (points <= self.upper + 1e-6)).all(axis=1)

    def count_days(self, vectors: dict[int, np.ndarray]) -> int:
        return sum(bool(self.contains(points).any()) for points in vectors.values())


def fit_candidate_box(vectors: dict[int, np.ndarray], total_days: int,
                      min_support: float, max_subset_size: int,
                      expansion_factor: float, max_candidates: int = 100000) -> CandidateBox:
    """Enumerate all unique-point subsets of sizes 1 through the supplied cap.

    Expand around the bounding-box midpoint, including zero-width dimensions.
    Select minimum sum of expanded widths among distinct-day-feasible candidates.
    A budget failure rejects the whole search, never a truncated 'best' result.
    """
    if total_days < 1 or not 0 < min_support <= 1:
        raise ValueError("Invalid support or total days")
    if max_subset_size < 1 or max_candidates < 1:
        raise ValueError("Subset size and candidate budget must be positive")
    if not np.isfinite(expansion_factor) or expansion_factor < 1:
        raise ValueError("Expansion must be finite and at least one")
    required = ceil(total_days * min_support - 1e-12)
    if len(vectors) < required:
        raise ValueError("Not enough supported days")
    arrays = []
    owners = []
    dimension = None
    for day_id, values in sorted(vectors.items()):
        points = np.asarray(values, dtype=float)
        if points.ndim != 2 or not len(points) or not np.isfinite(points).all():
            raise ValueError("Each day needs a nonempty finite matrix")
        if dimension is None:
            dimension = points.shape[1]
        if not dimension or points.shape[1] != dimension:
            raise ValueError("Inconsistent or empty dimensions")
        arrays.append(points)
        owners.extend([day_id] * len(points))
    points = np.concatenate(arrays)
    pool = np.unique(points, axis=0)
    owner_array = np.asarray(owners)
    cap = min(max_subset_size, len(pool))
    candidate_count = sum(comb(len(pool), size) for size in range(1, cap + 1))
    if candidate_count > max_candidates:
        raise CandidateBudgetExceeded(f"{candidate_count} candidates exceed budget {max_candidates}")
    best = None
    objective = float("inf")
    for size in range(1, cap + 1):
        iterator = combinations(range(len(pool)), size)
        while indices := list(islice(iterator, 256)):
            subsets = pool[np.asarray(indices)]
            original_lo, original_hi = subsets.min(axis=1), subsets.max(axis=1)
            midpoints = (original_lo + original_hi) / 2
            half_widths = (original_hi - original_lo) * expansion_factor / 2
            lows, highs = midpoints - half_widths, midpoints + half_widths
            objectives = (highs - lows).sum(axis=1)
            for i in np.argsort(objectives, kind="stable"):
                if objectives[i] >= objective:
                    break
                inside = ((points >= lows[i] - 1e-6) & (points <= highs[i] + 1e-6)).all(axis=1)
                covered = len(np.unique(owner_array[inside]))
                if covered >= required:
                    objective = float(objectives[i])
                    best = (lows[i], highs[i], covered, subsets[i])
    if best is None:
        raise RuntimeError("No feasible candidate at the supplied subset size and expansion")
    lo, hi, covered, subset = best
    return CandidateBox(lo, hi, required, covered, objective, expansion_factor,
                        max_subset_size, candidate_count, len(pool), subset)
