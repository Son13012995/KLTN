import sys
from pathlib import Path
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import duckworth.features
from temporal.encoding import capture_intervals, encode_phases, integer_word_marginals, interval_phases, phase_counts
from qsrlib_qstag import qstag


class TemporalTests(unittest.TestCase):
    def test_full_clip_occurrence_is_uniform_not_duration_amplified(self):
        np.testing.assert_allclose(interval_phases(0, 7, 8, 4), [.25] * 4)

    def test_short_and_cross_boundary_occurrences(self):
        np.testing.assert_allclose(interval_phases(0, 0, 8, 4), [1, 0, 0, 0])
        np.testing.assert_allclose(interval_phases(1, 2, 8, 4), [.5, .5, 0, 0])

    def test_clock_reversal_reverses_phases(self):
        np.testing.assert_allclose(interval_phases(1, 3, 8, 4), interval_phases(4, 6, 8, 4)[::-1])

    def test_invalid_clock_does_not_get_clipped(self):
        for start, end, frames in ((-1, 2, 4), (0, 4, 4), (2, 1, 4), (0, 0, 0)):
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                interval_phases(start, end, frames, 4)

    def test_time_order_changes_features_but_not_word_marginals(self):
        first = phase_counts([("a", 0, 0), ("b", 7, 7)], ["a", "b"], 8, 4)
        reverse = phase_counts([("b", 0, 0), ("a", 7, 7)], ["a", "b"], 8, 4)
        self.assertFalse(np.array_equal(first, reverse))
        np.testing.assert_array_equal(first.sum(axis=1), reverse.sum(axis=1))

    def test_shuffle_preserves_word_and_phase_marginals(self):
        occurrences = [("a", 0, 0), ("a", 1, 4), ("b", 7, 7), ("excluded", 2, 2)]
        original = phase_counts(occurrences, ["a", "b"], 8, 4)
        shuffled = phase_counts(occurrences, ["a", "b"], 8, 4, 2)
        np.testing.assert_allclose(original.sum(axis=0), shuffled.sum(axis=0))
        np.testing.assert_allclose(original.sum(axis=1), shuffled.sum(axis=1))
        np.testing.assert_array_equal(shuffled, phase_counts(occurrences, ["a", "b"], 8, 4, 2))

    def test_mixed_encoding_keeps_zero_words_and_exact_marginals(self):
        phases = np.array([[.25, .25, .25, .25], [0, 0, 3, 0], [0, 0, 0, 0]])
        original = np.array([1, 3, 0])
        for fraction in (0., .5):
            encoded = encode_phases(phases, original, fraction)
            blocks = 4 + int(fraction > 0)
            np.testing.assert_array_equal(encoded.reshape(blocks, 3).sum(axis=0), original)
            self.assertTrue(np.issubdtype(encoded.dtype, np.integer))

    def test_integer_allocation_rejects_changed_marginals(self):
        with self.assertRaises(ValueError):
            integer_word_marginals([[.5, .5]], [2])

    def test_callback_restored_on_exception(self):
        original = qstag.get_graphlet_selections
        with self.assertRaisesRegex(RuntimeError, "synthetic"):
            with capture_intervals(8):
                self.assertIsNot(original, qstag.get_graphlet_selections)
                raise RuntimeError("synthetic")
        self.assertIs(original, qstag.get_graphlet_selections)

    def test_source_selection_instrumentation_retains_histogram_and_intervals(self):
        episodes = [(("hand", "object"), {"argd": "Near"}, (0, 3)),
                    (("hand", "object"), {"argd": "Touch"}, (4, 7))]
        params = {"min_rows": 1, "max_rows": 1, "max_eps": 2}
        types = {"hand": "hand", "object": "object"}
        from collections import Counter
        _, hashes, _ = qstag.get_graphlet_selections(episodes, params, types)
        with capture_intervals(8) as observed:
            _, new_hashes, _ = qstag.get_graphlet_selections(episodes, params, types)
        self.assertEqual(Counter(hashes), Counter(new_hashes))
        self.assertEqual(observed["counts"], Counter(str(word) for word in hashes))
        self.assertTrue(observed["occurrences"])


if __name__ == "__main__":
    unittest.main()
