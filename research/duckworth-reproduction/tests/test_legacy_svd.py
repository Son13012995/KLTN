
import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

import numpy as np
from scipy.sparse import csr_matrix

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "sklearn_0171"
SPEC = importlib.util.spec_from_file_location("legacy_svd", VENDOR / "legacy_extmath.py")
LEGACY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LEGACY)


class LegacySvdTests(unittest.TestCase):
    def test_pinned_port_identity(self):
        manifest = _layout_json.loads((VENDOR / "provenance.json").read_text())
        self.assertEqual(hashlib.sha256((VENDOR / "legacy_extmath.py").read_bytes()).hexdigest(),
                         manifest["port_sha256"])

    def test_low_rank_dense_and_sparse(self):
        random = np.random.RandomState(3)
        matrix = random.normal(size=(8, 2)) @ random.normal(size=(2, 15))
        for value in (matrix, csr_matrix(matrix)):
            with self.subTest(sparse=hasattr(value, "toarray")):
                u, singular, vt = LEGACY.randomized_svd(value, n_components=2, n_iter=5, random_state=1)
                np.testing.assert_allclose((u * singular) @ vt, matrix, atol=1e-10)
                np.testing.assert_allclose(u.T @ u, np.eye(2), atol=1e-10)
                np.testing.assert_allclose(vt @ vt.T, np.eye(2), atol=1e-10)

    def test_sign_rule_and_seed_determinism(self):
        matrix = np.random.RandomState(7).normal(size=(6, 10))
        first = LEGACY.randomized_svd(matrix, n_components=3, n_iter=5, random_state=2)
        second = LEGACY.randomized_svd(matrix, n_components=3, n_iter=5, random_state=2)
        for a, b in zip(first, second, strict=True):
            np.testing.assert_array_equal(a, b)
        u = first[0]
        self.assertTrue(np.all(u[np.argmax(np.abs(u), axis=0), np.arange(3)] >= 0))


if __name__ == "__main__":
    unittest.main()
