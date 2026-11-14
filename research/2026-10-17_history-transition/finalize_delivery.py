"""Check locked code and write a post-experiment delivery manifest.

This is not a new preregistration and never rewrites frozen benchmark artifacts.
"""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

def sha(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()

def read(path):
    return _layout_json.loads(Path(path).read_text(encoding='utf-8'))

def main():
    tests = subprocess.run([sys.executable, '-m', 'unittest', 'test_online_v7', '-v'],
                           cwd=HERE, capture_output=True, text=True)
    (HERE / 'online-api-tests.log').write_text(tests.stdout + tests.stderr, encoding='utf-8')
    if tests.returncode:
        raise RuntimeError(tests.stdout + tests.stderr)
    locked = []
    for name in ('v1', 'nonlinear_v1', 'v7_update_v1', 'incremental_v1'):
        registration = read(HERE / 'outputs' / name / 'registration.json')
        for relative, expected in registration['code'].items():
            actual = sha(HERE / relative)
            assert actual == expected, (name, relative, expected, actual)
            locked.append({'registration': name, 'file': relative, 'sha256': actual})
    first = read(HERE / 'outputs/v1/registration.json')
    for relative, expected in first['v8_code'].items():
        assert sha(ROOT / 'research/2026-10-26_predictive-structure' / relative) == expected, relative
    historical = {
        'v8_evaluation_sha256': ROOT / 'research/2026-10-26_predictive-structure/outputs/v2/evaluation.json',
        'source_manifest_sha256': ROOT / 'research/2026-10-26_predictive-structure/cache/data_manifest.json',
        'split_sha256': ROOT / 'research/2026-10-26_predictive-structure/outputs/v2/final_splits.json',
    }
    for name, path in historical.items():
        assert sha(path) == first[name], name
    files = set(HERE.glob('*.py')) | set(HERE.glob('*protocol.json')) | set(HERE.glob('*.md'))
    files |= {HERE / 'online-api-tests.log'}
    for folder in ('v1', 'nonlinear_v1', 'v7_update_v1', 'incremental_v1'):
        out = HERE / 'outputs' / folder
        files |= set(out.glob('*.json')) | set(out.glob('*.csv'))
        files |= set(out.rglob('predictions.jsonl.gz')) | set(out.rglob('audit.jsonl.gz'))
        files |= set(out.rglob('updates.jsonl')) | set(out.rglob('summary.json'))
    versions = {}
    for name in ('numpy', 'scipy', 'scikit-learn', 'networkx', 'pandas'):
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    manifest = {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'kind': 'post-experiment delivery verification; not preregistration',
        'python': sys.version, 'executable': sys.executable,
        'platform': platform.platform(), 'libraries': versions,
        'api_tests': {'returncode': tests.returncode, 'log': 'online-api-tests.log'},
        'locked_code_verified': locked,
        'historical_v8_and_registered_cache_manifest_and_splits_unchanged': True,
        'original_source_manifest_current_sha256': sha(ROOT / 'research/2026-09-07_duckworth-reproduction/source_manifest.json'),
        'historical_files': {str(path.relative_to(ROOT)): sha(path) for path in historical.values()},
        'files': {str(path.relative_to(HERE)): {'sha256': sha(path), 'bytes': path.stat().st_size}
                  for path in sorted(files)},
        'limitations': ['Retrospective Leeds evaluation', 'No original-source CAD-120 external benchmark',
                        'No physical robot benchmark', 'Serialized model size is not process RAM',
                        'Incremental sufficient statistics is established mathematics, not a new estimator'],
    }
    (HERE / 'delivery_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'api_tests_passed': True, 'locked_hash_checks': len(locked),
                      'historical_files_unchanged': True, 'delivery_files': len(files)}))

if __name__ == '__main__':
    main()
