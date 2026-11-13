"""Run the existing protocol in its own interpreter and process."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def run_protocol(arguments):
    # The original launcher selects .venv-thesis if available. No model is loaded here.
    return subprocess.call([sys.executable, '-B', str(ROOT / 'CHAY_THUC_NGHIEM.py'), *arguments], cwd=ROOT)
