from __future__ import annotations

import sys
import unittest
from itertools import combinations, product
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lpmine.geolife import GPSPoint, detect_stay_points  # noqa: E402
from lpmine.mining import (  # noqa: E402
    closed_patterns,
    is_subsequence,
    mine_frequent_sequences,
    predictability,
    select_cv_representatives,
)


class CoreTests(unittest.TestCase):
    def test_unlimited_miner_against_independent_enumeration(self) -> None:
        # Enumerate all subsequences independently, including repeats and empty days.
        pool = [[], [1], [2], [1, 1], [1, 2], [2, 1], [1, 2, 1]]
        for rows in product(pool, repeat=3):
            sequences = list(rows)
            expected: dict[tuple[int, ...], int] = {}
            for seq in sequences:
                seen = {tuple(seq[i] for i in indices)
                        for length in range(1, len(seq) + 1)
                        for indices in combinations(range(len(seq)), length)}
                for pat in seen:
                    expected[pat] = expected.get(pat, 0) + 1
            expected = {p: c for p, c in expected.items() if c >= 2}
            self.assertEqual(mine_frequent_sequences(sequences, 0.5), expected)
            expected_closed = {p: c for p, c in expected.items()
                               if not any(len(q) > len(p) and c == n and is_subsequence(p, q)
                                          for q, n in expected.items())}
            self.assertEqual(closed_patterns(expected), expected_closed)

    def test_length_cap_can_give_false_global_closure(self) -> None:
        rows = [[1, 2, 3, 4, 5], [1, 2, 3, 4, 5]]
        full = closed_patterns(mine_frequent_sequences(rows, 1.0))
        self.assertEqual(full, {(1, 2, 3, 4, 5): 2})
        bounded = closed_patterns(mine_frequent_sequences(rows, 1.0, max_length=4))
        self.assertIn((1, 2, 3, 4), bounded)

    def test_stay_point_detector_matches_paper_shape(self) -> None:
        t0 = datetime(2008, 1, 1, 8, 0, 0)
        points = [
            GPSPoint(39.0, 116.0, t0),
            GPSPoint(39.0001, 116.0001, t0 + timedelta(minutes=10)),
            GPSPoint(39.0001, 116.0001, t0 + timedelta(minutes=25)),
            GPSPoint(39.01, 116.01, t0 + timedelta(minutes=35)),
        ]
        stays = detect_stay_points(points)
        self.assertEqual(len(stays), 1)
        self.assertEqual(stays[0].arrival, t0)
        self.assertEqual(stays[0].leaving, t0 + timedelta(minutes=35))

    def test_prefix_miner_and_closed_filter(self) -> None:
        sequences = [[1, 2, 3], [1, 2, 4], [1, 2, 3]]
        mined = mine_frequent_sequences(sequences, min_support=2 / 3, max_length=3)
        self.assertEqual(mined[(1, 2)], 3)
        self.assertEqual(mined[(1, 3)], 2)
        closed = closed_patterns(mined)
        self.assertNotIn((1,), closed)
        self.assertIn((1, 2), closed)
        self.assertTrue(is_subsequence((1, 3), (1, 2, 3)))

    def test_predictability_formula(self) -> None:
        self.assertAlmostEqual(predictability(0.5, 0.4), 0.8)
        self.assertEqual(predictability(0.5, 0.0), 0.0)

    def test_cv_representative_selection_respects_budget(self) -> None:
        train = [[1, 2], [1], [1, 2], [1], [1, 2], [1]]
        candidates = [(1,), (2,), (1, 2)]
        selected = select_cv_representatives(
            candidates,
            train,
            retention=0.5,
            block_count=3,
        )
        self.assertEqual(len(selected), 2)
        self.assertIn((1,), selected)


if __name__ == "__main__":
    unittest.main()

