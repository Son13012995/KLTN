import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run_pipeline


class IntegrationTests(unittest.TestCase):
    def make_fixture(self, root):
        def write(path, value):
            file = root / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(json.dumps(value), encoding="utf-8")
            return file
        file = write("outputs/author_2017/features.npz", "synthetic fixture, not scientific data")
        model = write("outputs/graphlet_manifold_confirmation_v7/batch_0/partition.npz", "synthetic test partition")
        for path in ("configs/manifold_confirmation_v7.json", "configs/manifold_v6.json", "configs/lda_control.json"):
            write(path, {})
        plan = {"config": {}, "v6_config": {}, "source_lda_config": {}, "implementation_sha256": {},
                "existing_source_lsa_diagnostics_sha256": {},
                "original_features_sha256": hashlib.sha256(file.read_bytes()).hexdigest()}
        mean, checks = {"local_word_graph": .7}, {"synthetic_gain_check": True}
        write("outputs/graphlet_manifold_confirmation_v7/plan.json", dict(plan, created_utc="synthetic"))
        write("outputs/graphlet_manifold_confirmation_v7/results.json", {"plan": plan, "mean_v": mean, "confirmation_checks": checks,
                                                                     "confirmation_gain_passed": True})
        write("outputs/graphlet_manifold_confirmation_v7/independent_audit.json", {"mean_v": mean, "confirmation_checks": checks,
                                                                                "confirmation_gain_passed": True,
                                                                                "artifact_sha256": {model.relative_to(root).as_posix(): hashlib.sha256(model.read_bytes()).hexdigest()}})
        return model

    def test_matching_audited_files_are_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.make_fixture(root)
            with patch.object(run_pipeline, "ROOT", root):
                self.assertTrue(run_pipeline.verify_manifold_outputs()["v7_gain_confirmation_passed"])

    def test_changed_partition_is_not_hidden_by_positive_flags(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            model = self.make_fixture(root)
            model.write_bytes(b"changed")
            with patch.object(run_pipeline, "ROOT", root), self.assertRaises(ValueError):
                run_pipeline.verify_manifold_outputs()


if __name__ == "__main__":
    unittest.main()
