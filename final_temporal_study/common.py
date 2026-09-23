"""Final, separate retrospective experiment; never modifies historical studies."""
from pathlib import Path
import os, sys, json, hashlib
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
OUT = ROOT / 'outputs' / 'v1'
for name in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
    os.environ[name] = '1'
# Load the historical PAM implementation under its original module names.
# Our module is imported as final_common to avoid its own `common` dependency.
sys.path.insert(0, str(WORK / 'classical_sequence_study' / '_runtime'))
sys.path.insert(0, str(WORK / 'classical_sequence_study'))
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p, value):
    p=Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n',encoding='utf-8')
    tmp.replace(p)
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''): h.update(b)
    return h.hexdigest()
def utc(): return datetime.now(timezone.utc).isoformat()
def config(): return read(ROOT/'protocol.json')
def register():
    import importlib.metadata
    paths=[ROOT/n for n in ['common.py','core.py','run.py','protocol.json']]
    paths += [WORK/'classical_sequence_study'/n for n in ['core.py','common.py','outputs/v1/splits.json','outputs/v1/source_manifest.json']]
    paths += [WORK/'v7_pre2018_validation/pipeline.py', WORK/'duckworth_reproduction/outputs/author_2017/features.npz']
    value={'files':{str(p.relative_to(WORK)):sha(p) for p in paths},'protocol':config(),
           'environment':{n:importlib.metadata.version(n) for n in ['numpy','scipy','scikit-learn','joblib','numba']}}
    p=OUT/'registration.json'
    if p.exists():
        old=read(p);old.pop('created_utc')
        if value!=old:raise ValueError('Frozen training source changed; create a new version')
    else:save(p,dict(value,created_utc=utc()))
    return value
