import importlib.util
import math
from pathlib import Path
import unittest

import numpy as np
from sklearn.metrics import homogeneity_score, mutual_info_score

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("source_metrics", ROOT / "scripts" / "audit_source_metrics.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)
COUNTS = [82, 81, 70, 65, 45, 35, 35, 26, 24, 19, 11]


class SourceMetricTests(unittest.TestCase):
    def test_source_lsa_metrics_have_disjoint_rounding_intervals(self):
        check = AUDIT.check_homogeneity_mi(COUNTS, .66, 1.46)
        self.assertFalse(check["compatible_under_stated_assumptions"])
        self.assertAlmostEqual(check["ground_truth_entropy_nats"], 2.246127092589171)
        self.assertGreater(check["disjoint_interval_gap_nats"], .006)

    def test_compatible_metrics_are_not_reported_as_a_contradiction(self):
        check = AUDIT.check_homogeneity_mi(COUNTS, .66, 1.48)
        self.assertTrue(check["compatible_under_stated_assumptions"])
        self.assertEqual(check["disjoint_interval_gap_nats"], 0)

    def test_rounding_envelopes_conservatively_include_both_boundaries(self):
        self.assertEqual(AUDIT.rounding_envelope(.66), (.655, .665))
        self.assertEqual(AUDIT.rounding_envelope(1.46), (1.455, 1.465))

    def test_identity_survives_averaging_on_a_fixed_cohort(self):
        labels = np.repeat(np.arange(len(COUNTS)), COUNTS)
        entropy = AUDIT.label_entropy(COUNTS)
        rng = np.random.RandomState(7)
        mi, h = [], []
        for _ in range(5):
            predicted = labels.copy()
            indices = rng.choice(len(labels), 180, replace=False)
            predicted[indices] = rng.randint(0, len(COUNTS), len(indices))
            mi.append(mutual_info_score(labels, predicted))
            h.append(homogeneity_score(labels, predicted))
        self.assertAlmostEqual(float(np.mean(mi)), float(np.mean(h)) * entropy)

    def test_invalid_or_constant_cohorts_are_not_audited_as_normal_cases(self):
        for counts in ([], [0, 0], [-1, 2], [1.5, 2], [True, 2]):
            with self.subTest(counts=counts), self.assertRaises(ValueError):
                AUDIT.label_entropy(counts)
        self.assertAlmostEqual(AUDIT.label_entropy([2, 2, 0]), math.log(2))
        with self.assertRaises(ValueError):
            AUDIT.check_homogeneity_mi([493], 1, 0)


if __name__ == "__main__":
    unittest.main()
