from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from itertools import combinations, product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lpmine.geolife import GPSPoint, detect_stay_points, detect_stay_points_vectorized  # noqa: E402
from lpmine.temporal import Visit, embeddings, fit_minimum_box, temporal_vectors  # noqa: E402
from lpmine.preprocessing import prepare_temporal_user, split_visit_days  # noqa: E402


class TemporalTests(unittest.TestCase):
    def test_raw_clock_boundaries_empty_days_and_cache_invalidation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            user = root / "000"
            (user / "Trajectory").mkdir(parents=True)
            path = user / "Trajectory" / "20080101155959.plt"
            header = "\n".join(["ignored"] * 6) + "\n"
            records = ["39,116,0,0,0,2008-01-01,15:59:59",
                       "39,116,0,0,0,2008-01-01,16:00:00",
                       "39,116,0,0,0,2008-01-01,16:00:00",
                       "39,116,0,0,0,2008-01-02,15:59:59",
                       "39,116,0,0,0,2008-01-02,16:00:00",
                       "inf,116,0,0,0,2008-01-01,18:00:00"]
            path.write_text(header + "\n".join(records), encoding="utf-8")
            start, end = datetime(2008, 1, 2).date(), datetime(2008, 1, 3).date()
            first = prepare_temporal_user(user, start, end, 8, root / "cache")
            self.assertEqual(first["selected_points"], 2)
            self.assertEqual(first["duplicate_points"], 1)
            self.assertEqual(first["invalid_rows"], 1)
            self.assertEqual(first["daily_visits"], {"2008-01-02": []})
            records.append("39,116,0,0,0,2008-01-02,10:00:00")
            path.write_text(header + "\n".join(records), encoding="utf-8")
            second = prepare_temporal_user(user, start, end, 8, root / "cache")
            self.assertNotEqual(first["source_key"], second["source_key"])
            self.assertEqual(second["selected_points"], 3)

    def test_calendar_split_keeps_empty_observed_days_and_gap_parity(self):
        days = {"2008-01-01": [], "2008-01-03": [{"place": 1, "arrival_minutes": 20, "duration_minutes": 30}],
                "2008-01-04": []}
        train, test, train_dates, test_dates = split_visit_days(days)
        self.assertEqual(train_dates, ["2008-01-01", "2008-01-03"])
        self.assertEqual(test_dates, ["2008-01-04"])
        self.assertEqual(train[0], [])
        self.assertEqual(test[0], [])

    def test_vectorized_detector_agrees_with_scalar(self):
        rng = np.random.default_rng(912)
        start = datetime(2008, 1, 1)
        for _ in range(15):
            xy = rng.normal(0, 0.0003, (50, 2)) + (39, 116)
            xy[20:35] += 0.01
            points = [GPSPoint(float(x), float(y), start + timedelta(minutes=i * 3))
                      for i, (x, y) in enumerate(xy)]
            scalar = detect_stay_points(points)
            fast = detect_stay_points_vectorized(points)
            self.assertEqual(len(scalar), len(fast))
            for a, b in zip(scalar, fast, strict=True):
                self.assertEqual((a.arrival, a.leaving), (b.arrival, b.leaving))
                self.assertAlmostEqual(a.lat, b.lat, places=9)
                self.assertAlmostEqual(a.lon, b.lon, places=9)

    def test_keeps_late_embeddings_and_duration(self):
        days = [[Visit(1, 1, 10), Visit(2, 2, 20), Visit(1, 30, 40), Visit(2, 50, 60)]]
        self.assertEqual(embeddings((1, 2), days[0]), [(0, 1), (0, 3), (2, 3)])
        vectors = temporal_vectors((1, 2), days)
        np.testing.assert_array_equal(vectors[0][-1], [30, 40, 50, 60])

    def test_box_counts_days_not_occurrences(self):
        # Three embeddings from the first day cannot satisfy support on two days.
        vectors = {0: np.array([[0, 0], [0, 1], [1, 0]]), 1: np.array([[10, 10]])}
        box = fit_minimum_box(vectors, 2, 1.0)
        self.assertTrue(box.certified_optimal)
        self.assertEqual(box.count_days(vectors), 2)
        self.assertAlmostEqual(box.objective_minutes, 19.0)

    def test_milp_matches_exhaustive_rectangle_oracle(self):
        vectors = {0: np.array([[0, 0], [7, 7]]), 1: np.array([[1, 2]]),
                   2: np.array([[3, 1]]), 3: np.array([[10, 10]])}
        xs = sorted({x for array in vectors.values() for x in array[:, 0]})
        ys = sorted({y for array in vectors.values() for y in array[:, 1]})
        optimum = float("inf")
        for x1, x2, y1, y2 in product(xs, xs, ys, ys):
            if x1 > x2 or y1 > y2:
                continue
            covered = sum(any(x1 <= x <= x2 and y1 <= y <= y2 for x, y in a) for a in vectors.values())
            if covered >= 3:
                optimum = min(optimum, x2 - x1 + y2 - y1)
        box = fit_minimum_box(vectors, 4, 0.75)
        self.assertTrue(box.certified_optimal)
        self.assertGreaterEqual(box.fitted_days, 3)
        self.assertAlmostEqual(box.objective_minutes, optimum)

    def test_high_dimensional_milp_against_embedding_subset_oracle(self):
        vectors = {0: np.array([[0, 0, 0, 0], [7, 7, 7, 7]]), 1: np.array([[1, 2, 1, 2]]),
                   2: np.array([[3, 1, 3, 1]]), 3: np.array([[10, 10, 10, 10]])}
        optimum = float("inf")
        for owners in combinations(vectors, 3):
            for choices in product(*(vectors[owner] for owner in owners)):
                a = np.array(choices)
                optimum = min(optimum, float((a.max(axis=0) - a.min(axis=0)).sum()))
        box = fit_minimum_box(vectors, 4, 0.75)
        self.assertEqual(box.solver, "HiGHS MILP")
        self.assertTrue(box.certified_optimal)
        self.assertAlmostEqual(box.objective_minutes, optimum)

    def test_two_dimensional_scan_handles_large_duration_and_repeats(self):
        vectors = {0: np.array([[0, 100000], [7, 200000]]), 1: np.array([[1, 100002]]),
                   2: np.array([[3, 100001]])}
        box = fit_minimum_box(vectors, 3, 1.0)
        self.assertTrue(box.certified_optimal)
        self.assertEqual(box.count_days(vectors), 3)
        self.assertAlmostEqual(box.objective_minutes, 5)


if __name__ == "__main__":
    unittest.main()
