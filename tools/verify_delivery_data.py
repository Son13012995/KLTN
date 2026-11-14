"""Verify locally supplied data against the delivery manifest."""
import csv
import hashlib
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from project_layout import relocate, changed_hashes
failures = []
with (root / 'docs/DATA_MANIFEST.csv').open(encoding='utf-8-sig', newline='') as stream:
    rows = list(csv.DictReader(stream))
for row in rows:
    p = (root / relocate(row['path'])).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        failures.append(row['path'] + ': missing or outside repository')
        continue
    h = hashlib.sha256()
    with p.open('rb') as stream:
        for block in iter(lambda: stream.read(2**20), b''):
            h.update(block)
    if h.hexdigest() != changed_hashes().get(row['sha256'], row['sha256']):
        failures.append(row['path'] + ': hash mismatch')
print(f'Checked {len(rows)} files; failures={len(failures)}')
for failure in failures:
    print(failure)
sys.exit(bool(failures))
