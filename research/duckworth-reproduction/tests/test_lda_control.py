import importlib.util
from pathlib import Path
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("lda_control", ROOT / "run_lda_control.py")
CONTROL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CONTROL)


class TopicTests(unittest.TestCase):
    def setUp(self):
        self.config = {"minimum_document_frequency": 1, "n_topics": 2, "n_iter": 30,
                       "alpha": .5, "eta": .03, "class_threshold": .3}
        self.counts = np.array([[12, 5, 0, 0], [9, 4, 0, 1], [0, 0, 7, 5], [0, 1, 5, 9]])

    def test_distribution_and_determinism(self):
        first = CONTROL.fit_lda(self.counts, self.config, 1)
        second = CONTROL.fit_lda(self.counts, self.config, 1)
        np.testing.assert_array_equal(first["document_topics"], second["document_topics"])
        np.testing.assert_allclose(first["document_topics"].sum(axis=1), 1)
        np.testing.assert_allclose(first["topic_words"].sum(axis=1), 1)
        self.assertEqual(first["document_topics"].shape, (4, 2))
        np.testing.assert_array_equal(first["accepted"], np.max(first["document_topics"], axis=1) > .3)

    def test_input_counts_not_modified(self):
        before = self.counts.copy()
        CONTROL.fit_lda(self.counts, self.config, 1)
        np.testing.assert_array_equal(before, self.counts)

    def test_invalid_event_counts_fail(self):
        for matrix in (np.array([[.5, 1]]), np.array([[-1, 2]]), np.array([[np.nan, 1]]), np.zeros((2, 3))):
            with self.subTest(matrix=matrix), self.assertRaises(ValueError):
                CONTROL.fit_lda(matrix, self.config, 1)


if __name__ == "__main__":
    unittest.main()
