import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("lda_contract", ROOT / "scripts" / "audit_lda_contract.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class ContractTests(unittest.TestCase):
    def test_snapshot_is_taken_at_lda_call_not_later_online_parameters(self):
        source = '''def run_topic_model(X):
    return lda.LDA(n_topics=n_topics, n_iter=n_iters, alpha=alpha, eta=eta, random_state=1)

if __name__ == "__main__":
    n_topics = 11
    n_iters = 1000
    alpha, eta = .5, .03
    class_thresh = .3
    low_pass_instance = 5
    run_topic_model(X)
    alpha, eta = .1, .9
'''
        expected = {"n_topics": 11, "n_iter": 1000, "alpha": .5, "eta": .03,
                    "class_threshold": .3, "source_primary_seed": 1, "low_pass_instance": 5}
        self.assertEqual(AUDIT.source_contract(source), expected)

    def test_missing_call_site_is_not_verified(self):
        with self.assertRaises(ValueError):
            AUDIT.source_contract('if __name__ == "__main__":\n    n_topics=11\n')


if __name__ == "__main__":
    unittest.main()
