"""Recompute the examples used by the explanatory note, without training."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import gzip, hashlib, json, pathlib, subprocess
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT/'outputs/v2'
DEST = ROOT/'cad120_investigation_20261012'

def read(path): return _layout_json.loads(path.read_text(encoding='utf-8'))
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

registration = read(OUT/'registration.json')
frozen = {name:digest(ROOT/name)==expected for name,expected in registration['code'].items()}
assert all(frozen.values())
objects = sorted(read(ROOT.parents[1]/'research/2026-09-07_duckworth-reproduction/raw/objects.json')['objects'])+['none']
with gzip.open(OUT/'final/v8_101/predictions.jsonl.gz','rt',encoding='utf-8') as handle:
    rows = (_layout_json.loads(line) for line in handle)
    # Deterministic illustrative selection, not a representative-success sample.
    row = next(r for r in rows if r['horizon']==16 and 'grid' in r['tags']
               and r['model_version']>0 and sum(v>0 for v in r['target_frequency'])>1)
p=np.asarray(row['probabilities']); y=np.asarray(row['target_frequency'])
z=np.load(ROOT/'cache/clips'/f"{row['clip']}.npz")
regions=z['regions'][row['cut']:row['cut']+16]; regions=regions[regions>=0]
assert np.allclose(np.bincount(regions,minlength=15)/len(regions),y)
frame_score=float(np.mean(np.sum((p-np.eye(15)[regions])**2,axis=1)))
expected=float(p@p-2*p@y+1)
assert abs(frame_score-row['brier'])<1e-12
assert abs(expected-row['brier'])<1e-12
events=read(OUT/'final/v8_101/updates.json')
accepted=next(e for e in events if e.get('accepted') and e.get('split'))
rejected=next(e for e in events if not e.get('accepted') and e.get('enough_recordings'))
evaluation=read(OUT/'evaluation.json')
toy_p=np.array([.5,.3,.2]);toy_y=np.array([.75,.25,0.])
toy_decoder=(np.array([6.,1.,1.])+10*np.array([.4,.4,.2]))/18
repo=DEST/'author_code'
git_head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
tracked=subprocess.check_output(['git','-C',str(repo),'ls-files'],text=True).splitlines()
result={
 'purpose':'explanatory examples from unchanged V8 v2; not a new benchmark',
 'frozen_code_matches_registration':frozen,
 'real_prediction':row,
 'real_prediction_check':{'class_order':objects,'regions':regions.tolist(),'per_frame_mean_brier':frame_score,
                         'expected_brier':expected,'squared_frequency_distance':float(np.sum((p-y)**2)),
                         'target_intrinsic_term':float(1-y@y)},
 'real_update_accepted':accepted,'real_update_rejected':rejected,
 'toy_examples_explicitly_not_benchmark':{'p':toy_p.tolist(),'y':toy_y.tolist(),
 'brier':float(toy_p@toy_p-2*toy_p@toy_y+1),'squared_frequency_distance':float(np.sum((toy_p-toy_y)**2)),
 'smoothed_decoder':toy_decoder.tolist()},
 'evaluation_source_sha256':digest(OUT/'evaluation.json'),
 'aggregate':evaluation['aggregate'],
 'author_code':{'url':'https://github.com/hemakoppula/human_activity_labeling','commit':git_head,
 'tracked_files':len(tracked),'readme_sha256':digest(repo/'README.md'),
 'geometry_readme_sha256':digest(repo/'feature_generation/README'),
 'data_archive_paths':[p for p in tracked if 'Subject' in p or p.endswith(('.zip','.tar.gz','.npz'))]},
}
(DEST/'explanation_evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('aggregate',)},ensure_ascii=False,indent=2))
