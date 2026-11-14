from pathlib import Path
import tempfile
import unittest

import numpy as np

from run_temporal import build_features, model_worker


class PipelineTests(unittest.TestCase):
    def test_all_profile_marginals_and_dimensions(self):
        clips, words = ["vid1", "vid2"], ["a", "b", "absent"]
        source = np.array([[2, 1, 0], [1, 2, 0]], dtype=np.int32)
        records = [{"frames": 8, "occurrences": [("a", 0, 0), ("a", 1, 2), ("b", 6, 7)]},
                   {"frames": 8, "occurrences": [("a", 0, 0), ("b", 1, 2), ("b", 6, 7)]}]
        config = {"phase_bins": 4, "static_fraction": .5, "shuffle_seed": 20261008}
        matrices, error = build_features(clips, words, source, records, config)
        self.assertLess(error, 1e-8)
        for profile, matrix in matrices.items():
            self.assertEqual(matrix.shape[0], 2)
            np.testing.assert_array_equal(matrix.reshape(2, -1, 3).sum(axis=1), source)
        self.assertEqual(matrices["phase4_only"].shape[1], 12)
        self.assertEqual(matrices["static_phase4"].shape[1], 15)

    def test_model_keeps_zero_columns_and_declared_prior_budget(self):
        counts = np.array([[12, 0, 1, 0], [1, 0, 12, 0]], dtype=np.int32)
        config = {"n_topics": 2, "n_iter": 20, "alpha": .5, "eta": .015,
                  "class_threshold": .3, "minimum_document_frequency": 0}
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            task = ("test", 60, counts, config, root, "frozen")
            first = model_worker(task)
            file = root / "test" / "seed_60.npz"
            before = file.read_bytes()
            second = model_worker(task)
            self.assertFalse(first[-1])
            self.assertTrue(second[-1])
            self.assertEqual(before, file.read_bytes())
            with np.load(file) as saved:
                self.assertEqual(saved["topic_words"].shape, (2, 4))
                self.assertEqual(saved["token_count"], counts.sum())
                self.assertAlmostEqual(float(saved["topic_word_prior_mass"]), .06)
                self.assertEqual(saved["kept_words"], 4)

    def test_model_rejects_stale_cache_signature(self):
        counts = np.array([[2, 1], [1, 2]], dtype=np.int32)
        config = {"n_topics": 2, "n_iter": 10, "alpha": .5, "eta": .03,
                  "class_threshold": .3, "minimum_document_frequency": 0}
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            model_worker(("test", 60, counts, config, root, "old"))
            with self.assertRaises(ValueError):
                model_worker(("test", 60, counts, config, root, "changed"))


if __name__ == "__main__":
    unittest.main()
