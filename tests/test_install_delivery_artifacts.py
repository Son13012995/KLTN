import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

spec = importlib.util.spec_from_file_location('installer', Path(__file__).resolve().parents[1]/'tools/install_delivery_artifacts.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class ArtifactInstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/'docs').mkdir()
        self.archive = self.root/'models.zip'
        self.dest = self.root/'destination'
        self.content = b'not unpickled; integrity fixture'
        self.name = 'models/model.joblib'

    def fixture(self, extra=False, bad_member=False, name=None):
        name = name or self.name
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=['path','bytes','sha256','tracked'])
        writer.writeheader()
        writer.writerow(dict(path=name, bytes=len(self.content), sha256=hashlib.sha256(self.content).hexdigest(), tracked='False'))
        manifest = stream.getvalue()
        (self.root/'docs/DATA_MANIFEST.csv').write_text(manifest,encoding='utf-8',newline='')
        with ZipFile(self.archive,'w') as z:
            z.writestr(name, b'x'*len(self.content) if bad_member else self.content)
            z.writestr('docs/DATA_MANIFEST.csv', manifest)
            if extra:
                z.writestr('extra.txt','unexpected')
        (self.root/'docs/LOCAL_ARTIFACT_BUNDLE.json').write_text(json.dumps({'sha256':hashlib.sha256(self.archive.read_bytes()).hexdigest()}))

    def run_install(self, check_only=False):
        with patch.object(installer,'ROOT',self.root):
            return installer.install(self.archive,self.dest,check_only)

    def test_install_and_idempotent_repeat(self):
        self.fixture()
        self.assertEqual(self.run_install()['installed'],1)
        self.assertEqual((self.dest/self.name).read_bytes(),self.content)
        self.assertEqual(self.run_install()['installed'],0)

    def test_check_only_writes_nothing(self):
        self.fixture()
        self.assertEqual(self.run_install(True)['status'],'verified')
        self.assertFalse(self.dest.exists())

    def test_rejects_wrong_archive_hash(self):
        self.fixture()
        with self.archive.open('ab') as out:
            out.write(b'changed')
        with self.assertRaisesRegex(ValueError,'Archive SHA'):
            self.run_install()
        self.assertFalse(self.dest.exists())

    def test_rejects_extra_member(self):
        self.fixture(extra=True)
        with self.assertRaisesRegex(ValueError,'members differ'):
            self.run_install()
        self.assertFalse(self.dest.exists())

    def test_rejects_corrupt_member(self):
        self.fixture(bad_member=True)
        with self.assertRaisesRegex(ValueError,'Member hash'):
            self.run_install()
        self.assertFalse(self.dest.exists())

    def test_preserves_conflicting_existing_file(self):
        self.fixture()
        target=self.dest/self.name
        target.parent.mkdir(parents=True)
        target.write_bytes(b'user content')
        with self.assertRaisesRegex(ValueError,'overwrite'):
            self.run_install()
        self.assertEqual(target.read_bytes(),b'user content')

    def test_rejects_traversal_even_in_manifest(self):
        self.fixture(name='../outside.joblib')
        with self.assertRaisesRegex(ValueError,'Unsafe'):
            self.run_install()
        self.assertFalse((self.root/'outside.joblib').exists())


if __name__=='__main__':
    unittest.main()
