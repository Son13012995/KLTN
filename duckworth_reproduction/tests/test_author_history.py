import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("author_history", ROOT / "scripts" / "audit_author_history.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class HistoryTests(unittest.TestCase):
    def test_original_style_signature_and_gate(self):
        source = "def svd_clusters(data, labels, threshold=0.01, random=False):\n    for doc in data:\n        if np.max(abs(doc)) > threshold:\n            print np.argmax(doc)\n"
        result = AUDIT.inspect_default(source)
        self.assertEqual(result["defaults"]["threshold"], .01)
        self.assertEqual(result["assignment_gates"], ["np.max(abs(doc)) > threshold"])
        self.assertTrue(result["all_gates_use_strict_greater_than_threshold"])

    def test_changed_gate_not_hidden(self):
        source = "def svd_clusters(data, labels, threshold=0.0):\n    if np.max(abs(data)) >= threshold:\n        return data\n"
        result = AUDIT.inspect_default(source)
        self.assertEqual(result["defaults"]["threshold"], 0)
        self.assertFalse(result["all_gates_use_strict_greater_than_threshold"])


if __name__ == "__main__":
    unittest.main()
