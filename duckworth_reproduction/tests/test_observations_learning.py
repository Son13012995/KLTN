import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.observations import camera_to_map, filter_camera, parse_robot, parse_skeleton
from duckworth.learning import fit_lsa, score_clusters, source_tfidf


class ObservationTests(unittest.TestCase):
    @staticmethod
    def skeleton():
        block = "{name}\nposition\nx:1\ny:2\nz:3\norientation\nx:0\ny:0\nz:0\nw:1\n"
        return "time:123\n" + "".join(block.format(name=f"joint_{i}") for i in range(15))

    def test_complete_skeleton(self):
        timestamp, joints = parse_skeleton(self.skeleton())
        self.assertEqual(timestamp, 123)
        self.assertEqual(len(joints), 15)
        np.testing.assert_array_equal(joints["joint_3"], [1, 2, 3])

    def test_reject_invalid_skeleton(self):
        for text in (self.skeleton().replace("joint_1\n", "joint_0\n"),
                     self.skeleton().replace("x:1", "x:nan", 1),
                     self.skeleton().replace("time:123", "time:inf"),
                     self.skeleton().replace("position", "wrong", 1)):
            with self.subTest(text=text[:50]), self.assertRaises(ValueError):
                parse_skeleton(text)

    def test_robot_yaw(self):
        text = "position\nx:1\ny:2\nz:3\norientation\nx:0\ny:0\nz:{z}\nw:{w}"
        position, yaw = parse_robot(text.format(z=math.sqrt(0.5), w=math.sqrt(0.5)))
        np.testing.assert_array_equal(position, [1, 2, 3])
        self.assertAlmostEqual(yaw, math.pi / 2)

    def test_zero_quaternion_rejected(self):
        with self.assertRaises(ValueError):
            parse_robot("position\nx:0\ny:0\nz:0\norientation\nx:0\ny:0\nz:0\nw:0")

    def test_map_transform_matches_source_matrix(self):
        camera = {"hand": np.array([[0.3, -0.4, 2], [-1.1, 0.2, 0.8]])}
        positions = np.array([[1., 2., 0.], [3., 4., 0.1]])
        yaws = np.array([0., math.pi / 2])
        expected = []
        pitch = math.radians(10)
        ry = np.array([[math.cos(pitch), 0, math.sin(pitch)], [0, 1, 0],
                       [-math.sin(pitch), 0, math.cos(pitch)]])
        for raw, position, yaw in zip(camera["hand"], positions, yaws, strict=True):
            rz = np.array([[math.cos(yaw), -math.sin(yaw), 0],
                           [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
            expected.append(rz @ ry @ np.array([raw[2], -raw[0], raw[1]]) + position + [0, 0, 1.66])
        np.testing.assert_allclose(camera_to_map(camera, positions, yaws)["hand"], expected, atol=1e-14)
        np.testing.assert_array_equal(positions, [[1, 2, 0], [3, 4, 0.1]])

    def test_median_padding_and_depth_repair(self):
        raw = np.array([[8., 1, 2], [2, 1, 2], [3, 1, 2]])
        np.testing.assert_array_equal(filter_camera({"hand": raw}, 3)["hand"],
                                      [[2, 1, 2], [3, 1, 2], [2, 1, 2]])
        repaired = filter_camera({"hand": np.zeros((3, 3))}, 3)["hand"]
        np.testing.assert_array_equal(repaired[:, 2], [.5, .5, .5])


class LearningTests(unittest.TestCase):
    def test_exact_source_tfidf(self):
        counts = np.array([[1, 2, 0], [1, 0, 0], [1, 1, 0]])
        expected = np.array([[0, math.log(3)*math.log(1.5), 0],
                             [0, 0, 0], [0, math.log(2)*math.log(1.5), 0]])
        np.testing.assert_allclose(source_tfidf(counts), expected, atol=1e-15)

    def test_invalid_counts_rejected(self):
        for counts in (np.array([[1, -1]]), np.array([[np.nan]]), np.array([1, 2])):
            with self.subTest(counts=counts), self.assertRaises(ValueError):
                source_tfidf(counts)

    def test_signed_u_assignment_and_document_filter(self):
        counts = np.array([[1, 0, 1], [0, 1, 1], [1, 0, 0]])
        u = np.array([[-.9, .2], [.3, -.8], [.005, -.004]])
        config = {"minimum_document_frequency": 2, "lsa_components": 2,
                  "lsa_assignment_threshold": .01}
        with patch("duckworth.learning.randomized_svd", return_value=(u, np.ones(2), np.eye(2))) as mocked:
            fitted = fit_lsa(counts, config, 7)
        np.testing.assert_array_equal(fitted["assignments"], [1, 0, 0])
        np.testing.assert_array_equal(fitted["accepted"], [True, True, False])
        self.assertEqual(fitted["features_kept"], 2)
        self.assertEqual(mocked.call_args.kwargs["random_state"], 7)
        self.assertEqual(mocked.call_args.kwargs["n_iter"], 5)
        np.testing.assert_allclose(mocked.call_args.args[0], source_tfidf(counts[:, [0, 2]]))

    def test_scores_invariant_to_cluster_names(self):
        fitted = {"accepted": np.ones(4, dtype=bool), "assignments": np.array([9, 9, 7, 7])}
        result = score_clusters(["a", "a", "b", "b"], fitted)
        self.assertEqual(result["v_measure"], 1)
        self.assertEqual(result["classified"], 4)


if __name__ == "__main__":
    unittest.main()
