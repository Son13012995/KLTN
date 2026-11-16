"""Security and no-overwrite checks for the supplementary raw text installer."""
import csv
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import stat
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

SCRIPT = Path(__file__).resolve().parents[1] / 'tools/install_raw_observations.py'
loader = importlib.util.spec_from_file_location('raw_installer', SCRIPT)
installer = importlib.util.module_from_spec(loader)
loader.loader.exec_module(installer)
builder_loader = importlib.util.spec_from_file_location('raw_builder', SCRIPT.with_name('build_raw_observation_bundle.py'))
builder = importlib.util.module_from_spec(builder_loader)
builder_loader.loader.exec_module(builder)
PREFIX = 'research/duckworth-reproduction/raw/'
FIRST = PREFIX + 'text/vid1/robot/00001.txt'
SECOND = PREFIX + 'text/vid1/skeleton/00001.txt'


class RawObservationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.archive = self.base / 'raw.zip'
        self.spec = self.base / 'pin.json'
        self.root = self.base / 'fresh'

    def bundle(self, records=None, symlink=False, duplicate=False, bad_hash=False):
        records = records or [(FIRST, b'robot\r\n'), (SECOND, b'skeleton\n')]
        buffer = io.StringIO(newline='')
        writer = csv.DictWriter(buffer, fieldnames=['path', 'bytes', 'sha256', 'role'], lineterminator='\n')
        writer.writeheader()
        for name, value in records:
            writer.writerow(dict(path=name, bytes=len(value), sha256=('0' * 64 if bad_hash else hashlib.sha256(value).hexdigest()), role='test'))
        manifest = buffer.getvalue().encode()
        with ZipFile(self.archive, 'w') as zipped:
            for name, value in records:
                item = ZipInfo(name)
                item.external_attr = (0o120777 if symlink else 0o100644) << 16
                zipped.writestr(item, value)
            if duplicate:
                zipped.writestr(records[0][0], records[0][1])
            zipped.writestr(installer.MANIFEST, manifest)
        self.spec.write_text(json.dumps(dict(sha256=hashlib.sha256(self.archive.read_bytes()).hexdigest(),
            bytes=self.archive.stat().st_size, files=len(records), uncompressed_bytes=sum(len(v) for _, v in records),
            manifest=dict(bytes=len(manifest), sha256=hashlib.sha256(manifest).hexdigest()))), encoding='utf-8')

    def install(self, check_only=False):
        return installer.install(self.archive, self.root, check_only, self.spec)

    def test_fresh_round_trip_and_identical_files_are_skipped(self):
        self.bundle()
        self.assertEqual(self.install()['installed'], 2)
        self.assertEqual((self.root / FIRST).read_bytes(), b'robot\r\n')
        self.assertEqual((self.root / SECOND).read_bytes(), b'skeleton\n')
        self.assertEqual(self.install()['installed'], 0)

    def test_check_only_creates_nothing(self):
        self.bundle()
        self.assertEqual(self.install(True)['status'], 'verified')
        self.assertFalse(self.root.exists())

    def test_conflict_detected_before_any_write(self):
        self.bundle()
        conflict = self.root / SECOND
        conflict.parent.mkdir(parents=True)
        conflict.write_bytes(b'preserve this')
        with self.assertRaisesRegex(ValueError, 'overwrite'):
            self.install()
        self.assertEqual(conflict.read_bytes(), b'preserve this')
        self.assertFalse((self.root / FIRST).exists())

    def test_archive_tampering(self):
        self.bundle()
        with self.archive.open('ab') as stream:
            stream.write(b'changed')
        with self.assertRaisesRegex(ValueError, 'repository pin'):
            self.install()
        self.assertFalse(self.root.exists())

    def test_member_hash_verified_before_write(self):
        self.bundle(bad_hash=True)
        with self.assertRaisesRegex(ValueError, 'Member SHA-256'):
            self.install()
        self.assertFalse(self.root.exists())

    def test_traversal_and_non_observation_paths(self):
        for name in ('../escape.txt', '/absolute.txt', 'C:/escape.txt',
                     PREFIX + 'text/vid1/robot/../../outside.txt',
                     PREFIX + 'text\\vid1\\robot\\00001.txt', 'credentials.txt'):
            with self.subTest(name=name):
                self.bundle([(name, b'no')])
                # Windows ZipInfo may normalize backslashes before validation.
                with self.assertRaises(ValueError):
                    self.install()
                self.assertFalse(self.root.exists())

    def test_archive_symlink_rejected(self):
        self.bundle(symlink=True)
        with self.assertRaisesRegex(ValueError, 'regular files'):
            self.install()

    def test_duplicate_members_rejected(self):
        self.bundle(duplicate=True)
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            self.install()

    def test_destination_symlink_rejected(self):
        self.bundle()
        outside = self.base / 'outside'
        outside.mkdir()
        parent = self.root / PREFIX / 'text/vid1'
        parent.mkdir(parents=True)
        try:
            (parent / 'robot').symlink_to(outside, target_is_directory=True)
        except OSError:
            if os.name != 'nt':
                self.skipTest('This session cannot create symlinks')
            result = subprocess.run(['cmd', '/c', 'mklink', '/J', str(parent / 'robot'), str(outside)],
                                    capture_output=True, text=True)
            if result.returncode:
                self.skipTest('This Windows session cannot create symlinks or junctions')
            self.addCleanup((parent / 'robot').rmdir)
        with self.assertRaisesRegex(ValueError, 'symlink|junction'):
            self.install()
        self.assertFalse(list(outside.iterdir()))

    def test_windows_reparse_attribute_rejected(self):
        self.bundle()
        actual_lstat = Path.lstat
        junction = self.root / PREFIX / 'text/vid1/robot'

        def lstat(path, *args, **kwargs):
            if path == junction:
                class WindowsReparsePoint:
                    st_mode = stat.S_IFDIR
                    st_file_attributes = 0x400
                return WindowsReparsePoint()
            return actual_lstat(path, *args, **kwargs)

        with patch.object(Path, 'lstat', lstat):
            with self.assertRaisesRegex(ValueError, 'symlink or junction'):
                installer.safe_target(self.root.resolve(), FIRST)

    def test_manifest_hash_pin_rejected(self):
        self.bundle()
        pin = json.loads(self.spec.read_text())
        pin['manifest']['sha256'] = '0' * 64
        self.spec.write_text(json.dumps(pin))
        with self.assertRaisesRegex(ValueError, 'manifest SHA-256'):
            self.install()
        self.assertFalse(self.root.exists())

    def test_builder_preserves_existing_archive_and_metadata(self):
        self.archive.write_bytes(b'preserve original archive')
        with self.assertRaises(FileExistsError):
            builder.build(self.root, self.archive, self.spec)
        self.assertEqual(self.archive.read_bytes(), b'preserve original archive')
        self.archive.unlink()
        self.spec.write_bytes(b'preserve original pin')
        with self.assertRaises(FileExistsError):
            builder.build(self.root, self.archive, self.spec)
        self.assertEqual(self.spec.read_bytes(), b'preserve original pin')
        self.assertFalse(self.archive.exists())


if __name__ == '__main__':
    unittest.main()
