"""Small checks for the independent confirmation reconstruction."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_temporal_confirmation import rebuild_consensus, rebuild_shuffle


class ConfirmationAuditTests(unittest.TestCase):
    def test_topic_permutation_has_identical_consensus(self):
        theta = np.asarray([[.9, .1], [.2, .8], [.7, .3]])
        beta = np.asarray([[.8, .2], [.1, .9]])
        result = rebuild_consensus([theta, theta[:, ::-1]], [beta, beta[::-1]])
        np.testing.assert_allclose(result["probabilities"], theta)
        np.testing.assert_array_equal(result["assignments"], theta.argmax(axis=1))
        np.testing.assert_array_equal(result["topic_permutations"], [[0, 1], [1, 0]])

    def test_shuffled_encoding_keeps_per_word_marginals(self):
        record = {"frames": 8, "occurrences": [("a", 0, 1), ("b", 6, 7), ("a", 2, 3), ("b", 4, 5)]}
        source = np.asarray([2, 2])
        result = rebuild_shuffle(record, ["a", "b"], source, 4, .5, 42)
        np.testing.assert_array_equal(result.reshape(5, 2).sum(axis=0), source)
        np.testing.assert_array_equal(result, rebuild_shuffle(record, ["a", "b"], source, 4, .5, 42))

    def test_shuffle_rejects_out_of_clock_interval(self):
        record = {"frames": 8, "occurrences": [("a", 0, 8)]}
        with self.assertRaises(ValueError):
            rebuild_shuffle(record, ["a"], np.asarray([1]), 4, .5, 42)


if __name__ == "__main__":
    unittest.main()
