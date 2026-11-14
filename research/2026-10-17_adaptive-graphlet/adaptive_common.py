"""Shared paths; previous studies remain immutable."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[1]
sys.path.insert(0, str(WORKSPACE / 'research/2026-09-12_classical-sequence'))
import common as old
import core as classic
import joblib
import numpy as np
OUT = ROOT / 'outputs' / 'v1'
save, read, sha = old.save, old.read, old.sha

def data():
    source=old.OUT/'prepared.joblib'
    if sha(source)!=read(old.OUT/'preparation.json')['prepared_sha256']:
        raise ValueError('Source prepared observations changed')
    return joblib.load(source)

def phase_counts(observations):
    """Reproduce the audited midpoint thirds, not a semantic phase estimator."""
    words={w:i for i,w in enumerate(observations['words'])}
    result=np.zeros((len(observations['metadata']),3,len(words)),dtype=np.float32)
    manifest=read(old.OUT/'source_manifest.json')
    for i,m in enumerate(observations['metadata']):
        path=old.CACHE/f"{m['clip_id']}.json"
        if sha(path)!=manifest[m['clip_id']]['interval_cache_sha256']:
            raise ValueError('Graphlet interval cache changed')
        record=read(path)
        for word,start,end in record['occurrences']:
            phase=min(int(((start+end)/2)/(record['frames']/3)),2)
            result[i,phase,words[word]]+=1
    np.testing.assert_allclose(result.sum(axis=1),observations['counts'])
    return result.reshape(len(result),-1)

def config():return read(ROOT/'protocol.json')

def register():
    from datetime import datetime,timezone
    paths=[ROOT/n for n in ['protocol.json','adaptive_common.py','adaptive_core.py','run.py','evaluate.py']]
    paths += old.registered_files()
    manifest={'protocol':config(),'files':{str(p.relative_to(WORKSPACE)):sha(p) for p in paths},
              'prepared_sha256':sha(old.OUT/'prepared.joblib')}
    path=OUT/'registration.json'
    if path.exists():
        previous=read(path);previous.pop('created_utc')
        if previous!=manifest:raise ValueError('Registered implementation changed')
    else:save(path,{**manifest,'created_utc':datetime.now(timezone.utc).isoformat()})

