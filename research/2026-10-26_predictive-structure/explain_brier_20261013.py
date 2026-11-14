"""Post-hoc arithmetic explanation from saved predictions; never trains or tunes."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import collections,gzip,hashlib,json,pathlib
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'outputs/v2'
DEST=ROOT/'explanations_20261013'
def read(p):return _layout_json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def primary(method,seed):
    with gzip.open(OUT/'final'/f'{method}_{seed}'/'predictions.jsonl.gz','rt',encoding='utf-8') as f:
        return [r for line in f if (r:=_layout_json.loads(line))['horizon']==16 and 'grid' in r['tags']]
def macro(records):return float(np.mean([np.mean(v) for v in records.values()]))
registration=read(OUT/'registration.json')
assert all(sha(ROOT/f)==h for f,h in registration['code'].items())
evaluation=read(OUT/'evaluation.json');methods={r['method']:r for r in evaluation['aggregate']}
reference=primary('v7_refit',101)
base={r['id']:r for r in reference}
floor=collections.defaultdict(list)
for r in reference:
    y=np.array(r['target_frequency']);floor[r['recording']].append(float(1-y@y))
lower=macro(floor)
metrics=[];exact_rows={}
for method in ['v7_refit','online_lda','gamma_gwr','decoder_only','v8_frozen','v8_no_split','v8']:
    bs=[];excess=[];discrepancy=0.
    for seed in [101,102,103,104,105]:
        saved=primary(method,seed);b=collections.defaultdict(list);e=collections.defaultdict(list)
        assert len(saved)==len(reference)
        for r in saved:
            assert r['target_frequency']==base[r['id']]['target_frequency']
            p=np.array(r['probabilities']);y=np.array(r['target_frequency'])
            actual=float(p@p-2*p@y+1);distance=float(np.sum((p-y)**2));constant=float(1-y@y)
            discrepancy=max(discrepancy,abs(actual-r['brier']),abs(actual-distance-constant))
            assert discrepancy<1e-12
            b[r['recording']].append(actual);e[r['recording']].append(distance)
            if seed==101 and r['id']=='vid12:16':exact_rows[method]=r
        bs.append(macro(b));excess.append(macro(e))
    assert abs(np.mean(bs)-methods[method]['brier'])<1e-12
    metrics.append({'method':method,'macro_brier':float(np.mean(bs)),
                    'macro_squared_distance_to_future_frequency':float(np.mean(excess)),
                    'same_posthoc_constant_prediction_floor':lower,'maximum_identity_error':discrepancy})
truth=np.array([1.,0.,0.])
toy_single=[{'p':list(p),'truth':truth.tolist(),'brier':float(np.sum((np.array(p)-truth)**2))}
            for p in [[1.,0.,0.],[.9,.05,.05],[.7,.2,.1],[.4,.35,.25],[.1,.8,.1],[0.,1.,0.]]]
q=np.array([.75,.25,0.]);labels=np.array([0,0,0,1])
toy_window=[]
for p in [q,np.array([.5,.5,0.]),np.array([1.,0.,0.])]:
    losses=np.sum((p-np.eye(3)[labels])**2,axis=1)
    toy_window.append({'p':p.tolist(),'future':['A','A','A','B'],'per_frame_brier':losses.tolist(),'mean_brier':float(losses.mean())})
result={'analysis_type':'post-hoc explanation; not a new benchmark',
 'source_evaluation_sha256':sha(OUT/'evaluation.json'),'frozen_code_unchanged':True,
 'primary_windows':len(reference),'recordings':len(floor),'oracle_floor_macro':lower,
 'floor_warning':'Hindsight lower bound only for a single probability vector shared across all future frames of each window. Not achievable from past-only inputs in general; not a bound for per-step future predictions; not a replacement preregistered metric.',
 'decomposition':metrics,'real_example_same_window':exact_rows,
 'toy_examples_not_data':{'single_observation':toy_single,'four_observation_window':toy_window,
 'recording_macro':(.2+.8)/2,'incorrect_window_micro_for_this_protocol':(.1+.3+4*.8)/6,
 'uniform_15_classes':1-1/15}}
DEST.mkdir(exist_ok=True)
(DEST/'brier_explanation_checks.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='real_example_same_window'},indent=2,ensure_ascii=False))
