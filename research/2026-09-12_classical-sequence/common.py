"""Paths, immutable registration, and data-independent helpers."""
from __future__ import annotations

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import hashlib
import importlib.util
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / 'research/2026-09-07_duckworth-reproduction'
OUT = ROOT / 'outputs' / 'v1'
CACHE = SOURCE / 'outputs/global_temporal_graphlets_v4/cache'
sys.path.insert(0, str(ROOT / '_runtime'))
sys.path.insert(0, str(SOURCE / 'src'))
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')

def read(path):
    return _layout_json.loads(Path(path).read_text(encoding='utf-8'))

def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    tmp.replace(path)

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(2**20), b''):
            h.update(block)
    return h.hexdigest()

def config():
    return read(ROOT / 'protocol.json')

def legacy():
    name = 'classical_legacy_v7'
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT.parents[1] / 'research/2026-09-28_spectral-validation/pipeline.py')
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]

def registered_files():
    own = [ROOT / n for n in ['protocol.json', 'common.py', 'core.py', 'study.py', 'evaluate.py']]
    sources = [SOURCE / p for p in ['outputs/author_2017/features.npz', 'raw/objects.json',
                'configs/author_2017.json', 'src/duckworth/observations.py', 'src/duckworth/features.py',
                'src/duckworth/learning.py', 'temporal/encoding.py']]
    sources += [ROOT.parents[1] / 'research/2026-09-28_spectral-validation/pipeline.py']
    return own + sources

def register():
    files = {str(p.relative_to(ROOT.parents[1])).replace('\\', '/'): sha(p) for p in registered_files()}
    manifest = {'protocol': config(), 'files': files,
                'packages': {p: importlib.metadata.version(p) for p in
                             ['numpy', 'scipy', 'scikit-learn', 'lda', 'joblib', 'numba', 'llvmlite', 'psutil']},
                'python': platform.python_version(), 'platform': platform.platform(),
                'labels_used_to_select_configuration': False}
    path = OUT / 'registration.json'
    if path.exists():
        old = read(path)
        old.pop('created_utc')
        if old != manifest:
            raise ValueError('Registered implementation changed; preserve this run and use a new version')
    else:
        save(path, dict(manifest, created_utc=datetime.now(timezone.utc).isoformat()))
    return manifest

def experiment_specs():
    cfg = config()
    return [(m, 8) for m in cfg['primary_methods']] + [('graphlet_dtw', w) for w in cfg['sensitivity_windows']]

def method_key(method, window):
    return method if window == 8 else f'{method}_w{window}'

def model_path(split, method, window, seed):
    return OUT / 'models' / split / f'{method_key(method, window)}_{seed}'
