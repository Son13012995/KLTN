import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("cohort", Path(__file__).resolve().parents[1]
                                            / "scripts" / "verify_leeds_cohort.py")
COHORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COHORT)


class CohortTests(unittest.TestCase):
    def fixture(self):
        clips, expected = {}, {}
        for label, count in COHORT.TABLE_6_4_COUNTS.items():
            for _ in range(count):
                clip = f"vid{len(clips) + 1}"
                expected[clip] = "2016-04-05"
                clips[clip] = {"ground_truth_for_scoring_only": {
                    "date": "2016-04-05", "label": label}}
        return {"clips": clips, "structurally_complete_clips": 493}, expected

    def test_matching_cohort_is_not_a_verified_model(self):
        report, expected = self.fixture()
        result = COHORT.verify(report, expected)
        self.assertTrue(result["clip_identifiers_dates_and_class_counts_match"])
        self.assertFalse(result["source_feature_matrix_reproduced"])
        self.assertFalse(result["baseline_verified"])

    def test_same_count_wrong_label_fails(self):
        report, expected = self.fixture()
        report["clips"]["vid1"]["ground_truth_for_scoring_only"]["label"] = "not-a-source-class"
        self.assertFalse(COHORT.verify(report, expected)["clip_identifiers_dates_and_class_counts_match"])

    def test_same_classes_wrong_date_fails(self):
        report, expected = self.fixture()
        report["clips"]["vid1"]["ground_truth_for_scoring_only"]["date"] = "2016-04-06"
        result = COHORT.verify(report, expected)
        self.assertFalse(result["clip_identifiers_dates_and_class_counts_match"])
        self.assertIn("vid1", result["date_mismatches"])


if __name__ == "__main__":
    unittest.main()
