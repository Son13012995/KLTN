"""Check delivery boundaries: no silent training or misleading success reports."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from thesis_app.reporting import export_report


class DeliveryTests(unittest.TestCase):
    def test_help_from_unrelated_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            result=subprocess.run([sys.executable,str(ROOT/'src/run_thesis.py'),'--help'],cwd=temp,capture_output=True)
        self.assertEqual(result.returncode,0)
        self.assertIn(b'train',result.stdout)

    def test_invalid_model_and_seed_fail_before_protocol(self):
        for options in [['train','--model','invalid'],['train','--model','trig-lda','--seed','-1']]:
            result=subprocess.run([sys.executable,str(ROOT/'src/run_thesis.py'),*options],capture_output=True)
            self.assertEqual(result.returncode,2)
            self.assertNotIn(b'run_manifest',result.stdout)

    def test_failed_run_cannot_be_reported_as_success(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);(p/'run_manifest.json').write_text(json.dumps({'status':'failed'}))
            with self.assertRaises(ValueError):
                export_report(p,p/'report.md')
            self.assertFalse((p/'report.md').exists())

    def test_report_excludes_heldout_results_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);(p/'run_manifest.json').write_text(json.dumps({'status':'passed','new_benchmark_fits':0}))
            row=dict(method='spectral_native',full_v='0.71271',full_sd_across_seeds='0',seed_count='5',heldout_day_macro_v='SECRET_HELDOUT_VALUE')
            with (p/'scores_initial.csv').open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader();writer.writerow(row)
            export_report(p,p/'report.md')
            s=(p/'report.md').read_text(encoding='utf-8')
            self.assertIn('0.71271',s)
            self.assertNotIn('SECRET_HELDOUT_VALUE',s)
            with self.assertRaises(FileExistsError):
                export_report(p,p/'report.md')


if __name__=='__main__':
    unittest.main()
