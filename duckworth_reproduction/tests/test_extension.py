from collections import Counter
import copy
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extract_clip
from extension.capture import capture_graphlets, observer_function
from extension.learning import conserve_integer_mass, consensus, scale_factors
from extension.reliability import episode_reliability, graphlet_reliability, pose_reliability
from qsrlib_qstag import qstag


class ReliabilityTests(unittest.TestCase):
    def test_stationary_valid_pose_has_full_reliability(self):
        poses = {"left_hand": np.tile([0., 0., 2.], (20, 1))}
        before = copy.deepcopy(poses)
        quality = pose_reliability(poses, poses, {"noise_floor_metres": .02, "outlier_mad_cutoff": 3})
        np.testing.assert_array_equal(quality["left_hand"], np.ones(20))
        np.testing.assert_array_equal(poses["left_hand"], before["left_hand"])

    def test_isolated_pose_spike_and_invalid_depth_are_downweighted(self):
        raw = np.tile([0., 0., 2.], (20, 1))
        filtered = raw.copy()
        raw[10, 0] = 1
        raw[12, 2] = 0
        quality = pose_reliability({"left_hand": raw}, {"left_hand": filtered},
                                   {"noise_floor_metres": .02, "outlier_mad_cutoff": 3})["left_hand"]
        self.assertLess(quality[10], .01)
        self.assertEqual(quality[12], 0)
        self.assertEqual(quality[0], 1)

    def test_combined_tpcc_plane_and_occurrence_use_original_joint_identities(self):
        quality = {"head": np.ones(8), "torso": np.ones(8), "left_hand": np.full(8, .25)}
        episode = (["head-torso", "left_hand"], {"tpcc": "rf"}, (2, 5))
        self.assertEqual(episode_reliability(episode, quality), .25)
        self.assertEqual(graphlet_reliability([episode], quality), .25)
        with self.assertRaises(ValueError):
            episode_reliability((["left_hand"], {}, (0, 8)), quality)


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.episodes = [(["object_1", "left_hand"], {"argd": "Touch", "qtcbs": "0,0"}, (0, 2)),
                         (["object_1", "left_hand"], {"argd": "Near", "qtcbs": "0,+"}, (3, 6)),
                         (["object_2", "right_hand"], {"argd": "Away", "qtcbs": "0,0"}, (1, 5))]
        self.types = {"object_1": "object_1", "object_2": "object_2", "left_hand": "hand", "right_hand": "hand"}
        self.params = {"min_rows": 1, "max_rows": 2, "max_eps": 4}

    def test_instrumented_selections_exactly_preserve_counts(self):
        graphs, hashes, _ = qstag.get_graphlet_selections(self.episodes, self.params, self.types)
        quality = {"left_hand": np.ones(7), "right_hand": np.ones(7)}
        original = qstag.get_graphlet_selections
        with capture_graphlets(quality) as observed:
            _, instrumented_hashes, _ = qstag.get_graphlet_selections(self.episodes, self.params, self.types)
        expected = Counter(str(word) for word in hashes)
        self.assertEqual(hashes, instrumented_hashes)
        self.assertEqual(observed["counts"], expected)
        self.assertEqual(observed["weighted"], expected)
        self.assertIs(qstag.get_graphlet_selections, original)
        self.assertEqual(sum(expected.values()), len(graphs))

    def test_lower_reliability_cannot_add_occurrence_mass(self):
        with capture_graphlets({"left_hand": np.full(7, .2), "right_hand": np.ones(7)}) as observed:
            qstag.get_graphlet_selections(self.episodes, self.params, self.types)
        self.assertLess(sum(observed["weighted"].values()), sum(observed["counts"].values()))
        for word, mass in observed["weighted"].items():
            self.assertGreaterEqual(mass, 0)
            self.assertLessEqual(mass, observed["counts"][word])

    def test_exception_restores_library_function(self):
        original = qstag.get_graphlet_selections
        with self.assertRaises(RuntimeError):
            with capture_graphlets({}):
                raise RuntimeError("test")
        self.assertIs(qstag.get_graphlet_selections, original)

    def test_unrecognized_source_function_is_not_instrumented(self):
        with self.assertRaises(ValueError):
            observer_function(extract_clip, lambda *args: None)


class WeightingTests(unittest.TestCase):
    def test_all_one_weights_are_exactly_the_source_integer_counts(self):
        counts = np.asarray([[0, 3, 2], [5, 0, 1]])
        np.testing.assert_array_equal(conserve_integer_mass(counts, counts.sum(axis=1)), counts)

    def test_weighting_preserves_document_mass_and_zero_support(self):
        weights = np.asarray([[0., 1.3, 2.5], [.7, 0, .1]])
        result = conserve_integer_mass(weights, np.asarray([9, 11]))
        np.testing.assert_array_equal(result.sum(axis=1), [9, 11])
        np.testing.assert_array_equal(result[weights == 0], 0)
        np.testing.assert_array_equal(result, conserve_integer_mass(weights, np.asarray([9, 11])))

    def test_invalid_mass_is_not_silently_dropped(self):
        for weights, targets in (([[0, 0]], [1]), ([[1, -1]], [1]), ([[np.nan, 2]], [1]), ([[1, 2]], [1.5])):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                conserve_integer_mass(weights, targets)

    def test_group_weights_are_bounded_and_label_free(self):
        counts = np.asarray([[100, 5, 1], [100, 5, 1]])
        factors, weights = scale_factors(counts, np.asarray(["map", "camera", "map"]), np.asarray([1, 1, 4]), .5, 2)
        self.assertTrue(np.all((factors >= .5) & (factors <= 2)))
        self.assertLess(factors[0], factors[2])
        self.assertEqual(len(weights), 3)


class ConsensusTests(unittest.TestCase):
    def test_topic_permutation_does_not_change_consensus(self):
        theta = np.asarray([[.9, .05, .05], [.05, .9, .05], [.05, .05, .9], [.7, .2, .1]])
        beta = np.asarray([[.8, .1, .1], [.1, .8, .1], [.1, .1, .8]])
        permutation = [2, 0, 1]
        result = consensus([theta, theta[:, permutation]], [beta, beta[permutation]])
        np.testing.assert_allclose(result["probabilities"], theta)
        np.testing.assert_array_equal(result["assignments"], theta.argmax(axis=1))
        self.assertAlmostEqual(float(result["weights"].sum()), 1)

    def test_consensus_rejects_non_distributions(self):
        with self.assertRaises(ValueError):
            consensus([[[2, 0]]], [[[.5, .5], [.5, .5]]])


if __name__ == "__main__":
    unittest.main()
