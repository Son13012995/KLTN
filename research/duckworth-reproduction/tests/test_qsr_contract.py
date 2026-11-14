import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("qsr_contract", ROOT / "scripts" / "audit_qsr_contract.py")
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class QsrContractTests(unittest.TestCase):
    def test_effective_shared_override_is_used_without_source_file_output(self):
        source = '''def get_point_cloud_objects(path):
    allowed_objects = ['21']
    return {}
if __name__ == "__main__":
    data_subset = False
    frame_rate_reduce = 1
    mean_window = 11
    qsr_median_window = 5
    objects_used = ['left_hand', 'right_hand']
    which_qsr = ['argd', 'qtcbs']
    tpcc = True
    dynamic_args = {'qstag': {'params': {'max_eps': 3}}}
    with open('must_not_be_created', 'w') as stream:
        stream.write('should not execute')
    if tpcc:
        objects_used_tpcc = ['left_hand', 'left_knee']
        dynamic_args['qstag'] = {'params': {'max_eps': 4}}
        with open('must_not_be_created', 'w') as stream:
            stream.write('should not execute')
'''
        profile = AUDIT.source_profile(source, {})
        self.assertEqual(profile["dynamic_args"]["qstag"]["params"]["max_eps"], 4)
        self.assertEqual(profile["selected_object_ids"], ["21"])
        self.assertFalse((ROOT / "must_not_be_created").exists())

    def test_missing_region_is_not_verified(self):
        with self.assertRaises(ValueError):
            AUDIT.source_profile('if __name__ == "__main__":\n    data_subset = False\n', {})


if __name__ == "__main__":
    unittest.main()
