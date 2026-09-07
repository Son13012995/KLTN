from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_consensus_confirmation import paired_interval, stratified_bootstrap


class ConfirmationTests(unittest.TestCase):
    def test_constant_positive_and_zero_differences(self):
        result = paired_interval([.02, .02, .02, .02])
        self.assertAlmostEqual(result["mean"], .02)
        self.assertAlmostEqual(result["lower"], .02)
        self.assertEqual(paired_interval([0, 0, 0, 0])["upper"], 0)
        with self.assertRaises(ValueError):
            paired_interval([.1])

    def test_paired_bootstrap_identical_models_has_no_false_gain(self):
        labels = ["a", "a", "b", "b", "c", "c"]
        predictions = np.asarray([[0, 0, 1, 1, 2, 2], [0, 1, 1, 1, 2, 2]])
        result = stratified_bootstrap(labels, predictions, predictions, 20, 7)
        self.assertEqual(result["lower"], 0)
        self.assertEqual(result["upper"], 0)
        self.assertEqual(result, stratified_bootstrap(labels, predictions, predictions, 20, 7))
        self.assertFalse(result["out_of_sample_generalization_interval"])


if __name__ == "__main__":
    unittest.main()
