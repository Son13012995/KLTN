import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "vendor" / "ros_transformations"
SPEC = importlib.util.spec_from_file_location("ros_helpers", DIRECTORY / "quaternion_helpers.py")
ROS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ROS)


class RosDependencyTests(unittest.TestCase):
    def test_historical_source_and_excerpts_match_provenance(self):
        provenance = json.loads((DIRECTORY / "provenance.json").read_text())
        self.assertEqual(hashlib.sha256((DIRECTORY / "original_transformations.py").read_bytes()).hexdigest(), provenance["source_sha256"])
        self.assertEqual(hashlib.sha256((DIRECTORY / "quaternion_helpers.py").read_bytes()).hexdigest(), provenance["helper_sha256"])
        self.assertIn("Redistribution", (DIRECTORY / "LICENSE").read_text())

    def test_euler_and_quaternion_order_match_independent_library(self):
        rotations = Rotation.random(50, random_state=11)
        for quaternion, expected_matrix in zip(rotations.as_quat(), rotations.as_matrix(), strict=True):
            matrix = ROS.quaternion_matrix(quaternion)
            np.testing.assert_allclose(matrix[:3, :3], expected_matrix, atol=1e-14)
            reconstructed = Rotation.from_euler("xyz", ROS.euler_from_quaternion(quaternion)).as_matrix()
            np.testing.assert_allclose(reconstructed, expected_matrix, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
