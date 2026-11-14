"""Migration must retain strict integrity and install old archives at new paths."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from project_layout import historical_view, layout, relocate
import test_install_delivery_artifacts as fixtures


class LayoutTests(unittest.TestCase):
    def test_dates_and_targets_are_unique_and_stay_inside_repository(self):
        targets = [row['new'] for row in layout()['directories']]
        self.assertEqual(len(targets), len(set(targets)))
        for target in targets:
            self.assertTrue((ROOT / target).resolve().is_relative_to(ROOT))
        for row in layout()['directories']:
            if row['new'].startswith('research/'):
                self.assertIn(row['date'], row['new'])
                self.assertEqual(len(row['first_commit']), 40)

    def test_translate_windows_and_posix_paths_but_not_similar_names(self):
        new = next(r['new'] for r in layout()['directories'] if r['old'] == 'final_temporal_study')
        self.assertEqual(relocate('final_temporal_study/core.py'), new + '/core.py')
        self.assertEqual(relocate('final_temporal_study\\core.py'), new.replace('/', '\\') + '\\core.py')
        self.assertEqual(relocate('my_final_temporal_study/core.py'), 'my_final_temporal_study/core.py')
        self.assertEqual(relocate(new + '/core.py'), new + '/core.py')

    def test_registered_source_changes_match_actual_bytes(self):
        ledger = json.loads((ROOT / 'docs/REFACTOR_SOURCE_CHANGES.json').read_text())
        for row in ledger['changes']:
            actual = hashlib.sha256((ROOT / row['new_path']).read_bytes()).hexdigest()
            self.assertEqual(actual, row['after_sha256'], row['new_path'])
            adapted = historical_view({'files': {row['old_path']: row['before_sha256']}})
            self.assertEqual(adapted['files'][row['new_path']], actual)
            self.assertNotEqual(hashlib.sha256(b'changed source').hexdigest(), adapted['files'][row['new_path']])


class RelocatedArchiveTests(unittest.TestCase):
    def test_legacy_archive_installs_only_at_new_location(self):
        case = fixtures.ArtifactInstallerTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.name = 'final_temporal_study/outputs/v1/model.joblib'
        case.fixture()
        self.assertEqual(case.run_install()['installed'], 1)
        self.assertTrue((case.dest / relocate(case.name)).is_file())
        self.assertFalse((case.dest / 'final_temporal_study').exists())


if __name__ == '__main__':
    unittest.main()
