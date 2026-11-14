"""Paths and immutable provenance for the cross-day-focused follow-up."""
from pathlib import Path
import os,sys,importlib.util,json,hashlib
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1];OUT=ROOT/'outputs/v1'
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
spec=importlib.util.spec_from_file_location('temporal_core',WORK/'research/2026-09-23_tssc/core.py')
t=importlib.util.module_from_spec(spec);sys.modules['temporal_core']=t;spec.loader.exec_module(t)
read,save,sha=t.c.read,t.c.save,t.c.sha
def utc():return datetime.now(timezone.utc).isoformat()
def config():return read(ROOT/'protocol.json')
def data():
    import joblib
    path=WORK/'research/2026-09-23_tssc/outputs/v1/prepared.joblib'
    if sha(path)!=read(WORK/'research/2026-09-23_tssc/outputs/v1/preparation.json')['sha256']:raise ValueError('Input observations changed')
    return joblib.load(path)
def register():
    import importlib.metadata
    files=[ROOT/n for n in ['cd_common.py','cd_core.py','run.py','protocol.json']]
    files += [WORK/'research/2026-09-23_tssc'/n for n in ['core.py','common.py','outputs/v1/prepared.joblib','outputs/v1/splits.json']]
    files += [WORK/'research/2026-09-12_classical-sequence'/n for n in ['core.py','common.py']]
    value={'files':{str(p.relative_to(WORK)):sha(p) for p in files},'protocol':config(),
      'versions':{p:importlib.metadata.version(p) for p in ['numpy','scipy','scikit-learn','numba','joblib']}}
    path=OUT/'registration.json'
    if path.exists():
        old=read(path);old.pop('created_utc')
        if old!=value:raise ValueError('Frozen implementation changed; create a new version')
    else:save(path,{**value,'created_utc':utc()})
