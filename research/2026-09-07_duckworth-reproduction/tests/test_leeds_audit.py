import importlib.util
import io
from pathlib import Path
import unittest
import zipfile

SPEC = importlib.util.spec_from_file_location("audit_leeds", Path(__file__).resolve().parents[1]
                                            / "scripts" / "audit_leeds.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class AuditTests(unittest.TestCase):
    def test_real_layout_and_non_observation_media(self):
        self.assertEqual(AUDIT.clip_member("dataset/vid1/skeleton/00001.txt"),
                         ("vid1", "skeleton", "dataset/vid1", 1))
        self.assertIsNone(AUDIT.clip_member("dataset/vid1/images/00001.jpg"))

    def test_unsafe_paths_fail(self):
        for name in ("../vid1/label.txt", "/vid1/label.txt", "dataset\\vid1\\label.txt"):
            with self.assertRaises(ValueError):
                AUDIT.clip_member(name)

    def test_label_is_separate_ground_truth(self):
        label = AUDIT.parse_label(b"2016-04-05/17:01:01_identifier\r\nwashing_up")
        self.assertEqual(label["date"], "2016-04-05")
        self.assertEqual(label["label"], "washing_up")

    def test_malformed_label_rejected(self):
        for data in (b"class_only", b"2016-04-05/id\nclass\nextra", b"date/id\nclass"):
            with self.assertRaises(ValueError):
                AUDIT.parse_label(data)

    def test_duplicate_clip_roots_fail(self):
        infos = [zipfile.ZipInfo("a/vid1/label.txt"), zipfile.ZipInfo("b/vid1/robot/00001.txt")]
        for info in infos:
            info.CRC = 0
        with self.assertRaises(ValueError):
            AUDIT.inventory(infos)

    def test_structural_audit_is_not_model_verification(self):
        memory = io.BytesIO()
        with zipfile.ZipFile(memory, "w") as archive:
            for name in ("label.txt", "skeleton/00001.txt", "robot/00001.txt", "images/00001.jpg"):
                archive.writestr("dataset/vid1/" + name, b"fixture")
        memory.seek(0)
        with zipfile.ZipFile(memory) as archive:
            report = AUDIT.audit(archive, "test fixture")
        self.assertEqual(report["structurally_complete_clips"], 1)
        self.assertEqual(report["labels_read"], 0)
        self.assertFalse(report["baseline_verified"])
        self.assertFalse(report["goal_complete"])

    def test_missing_frame_is_not_complete(self):
        memory = io.BytesIO()
        with zipfile.ZipFile(memory, "w") as archive:
            archive.writestr("dataset/vid1/label.txt", b"fixture")
            archive.writestr("dataset/vid1/skeleton/00001.txt", b"fixture")
            archive.writestr("dataset/vid1/robot/00002.txt", b"fixture")
        memory.seek(0)
        with zipfile.ZipFile(memory) as archive:
            report = AUDIT.audit(archive, "test fixture")
        self.assertEqual(report["structurally_complete_clips"], 0)
        self.assertEqual(report["clips"]["vid1"]["missing_robot_frames"], [1])

    def test_partial_response_accepts_only_pinned_archive(self):
        from types import SimpleNamespace
        response = SimpleNamespace(status_code=206,
                                   headers={"Content-Range": f"bytes 0-63/{AUDIT.ARCHIVE_BYTES}",
                                            "ETag": AUDIT.ETAG}, close=lambda: None)
        self.assertIs(AUDIT.validate_partial_response(response), response)
        response.headers["ETag"] = "different-version"
        with self.assertRaises(ValueError):
            AUDIT.validate_partial_response(response)

    def test_full_download_response_rejected_before_reading(self):
        from types import SimpleNamespace
        closed = []
        response = SimpleNamespace(status_code=200, headers={}, close=lambda: closed.append(True))
        with self.assertRaises(ValueError):
            AUDIT.validate_partial_response(response)
        self.assertEqual(closed, [True])

    def test_oversized_range_rejected(self):
        from types import SimpleNamespace
        response = SimpleNamespace(status_code=206,
                                   headers={"Content-Range": f"bytes 0-67108864/{AUDIT.ARCHIVE_BYTES}",
                                            "ETag": AUDIT.ETAG}, close=lambda: None)
        with self.assertRaises(ValueError):
            AUDIT.validate_partial_response(response)


if __name__ == "__main__":
    unittest.main()
