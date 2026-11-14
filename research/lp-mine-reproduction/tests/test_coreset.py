from __future__ import annotations

import sys
import unittest
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lpmine.coreset import CandidateBudgetExceeded, fit_candidate_box  # noqa: E402
from lpmine.temporal import fit_minimum_box  # noqa: E402


class CandidateTests(unittest.TestCase):
    def test_matches_independent_subset_oracle(self):
        vectors = {0: np.array([[0, 0, 2, 3], [3, 1, 7, 2]]),
                   1: np.array([[1, 2, 3, 4]]), 2: np.array([[8, 9, 8, 9]])}
        pool = np.unique(np.concatenate(list(vectors.values())), axis=0)
        for factor in (1, 1.5, 3):
            optimum = float("inf")
            for size in (1, 2, 3):
                for subset in combinations(pool, size):
                    subset = np.asarray(subset)
                    lo, hi = subset.min(axis=0), subset.max(axis=0)
                    low = lo - (factor - 1) * (hi - lo) / 2
                    high = hi + (factor - 1) * (hi - lo) / 2
                    count = sum(any(all(low <= p) and all(p <= high) for p in a) for a in vectors.values())
                    if count >= 2:
                        optimum = min(optimum, sum(high - low))
            box = fit_candidate_box(vectors, 3, 0.5, 3, factor)
            self.assertAlmostEqual(box.objective_minutes, optimum)
            self.assertEqual(box.count_days(vectors), box.fitted_days)
            exact = fit_minimum_box(vectors, 3, 0.5)
            self.assertGreaterEqual(box.objective_minutes + 1e-6, exact.objective_minutes)

    def test_one_day_many_occurrences_is_not_many_days(self):
        vectors = {0: np.array([[0, 0], [0, 1], [1, 0]]), 1: np.array([[10, 10]])}
        box = fit_candidate_box(vectors, 2, 1, 2, 2)
        self.assertEqual(box.count_days(vectors), 2)
        self.assertGreater(box.objective_minutes, 0)

    def test_duplicate_points_reduce_candidates_not_day_support(self):
        vectors = {0: np.array([[4, 5], [4, 5]]), 1: np.array([[4, 5]])}
        box = fit_candidate_box(vectors, 2, 1, 2, 2)
        self.assertEqual(box.candidate_count, 1)
        self.assertEqual(box.fitted_days, 2)
        self.assertEqual(box.objective_minutes, 0)

    def test_budget_is_a_failure_not_a_partial_search(self):
        vectors = {i: np.array([[i, i]]) for i in range(5)}
        with self.assertRaises(CandidateBudgetExceeded):
            fit_candidate_box(vectors, 5, 0.5, 2, 2, max_candidates=10)

    def test_zero_width_is_not_artificially_widened(self):
        vectors = {0: np.array([[0, 0]]), 1: np.array([[1, 1]])}
        with self.assertRaisesRegex(RuntimeError, "No feasible candidate"):
            fit_candidate_box(vectors, 2, 1, 1, 100)

    def test_box_subset_size_cannot_ignore_dimension(self):
        # Each input point varies in only one coordinate. A two-point subset
        # leaves some coordinates constant, regardless of the expansion factor.
        points = np.concatenate((100 + np.eye(4), 100 - np.eye(4)))
        vectors = {i: p.reshape(1, -1) for i, p in enumerate(points)}
        with self.assertRaisesRegex(RuntimeError, "No feasible candidate"):
            fit_candidate_box(vectors, 8, 1, 2, 100)
        box = fit_candidate_box(vectors, 8, 1, 4, 3)
        self.assertEqual(box.count_days(vectors), 8)


if __name__ == "__main__":
    unittest.main()
