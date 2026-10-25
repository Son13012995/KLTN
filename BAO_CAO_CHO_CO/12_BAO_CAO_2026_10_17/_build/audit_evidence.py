from pathlib import Path
import sys, json, csv, gzip, hashlib, importlib.util
import numpy as np
from sklearn.metrics import v_measure_score
from threadpoolctl import threadpool_limits

ROOT=Path('D:/KLTN')
OUT=Path(__file__).parent
def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
meta=read('v7_pre2018_validation/outputs/v1/metadata.json')
labels=np.array([(ROOT/'duckworth_reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
assert len(meta)==493 and len(set(labels))==11
report={'clips':len(meta),'classes':len(set(labels)),'day_count':len(set(m['day'] for m in meta)),'existing_assignments_checked':0,'max_metric_error':0.,'brier_rows_checked':0,'max_brier_error':0.}
for study in ['classical_sequence_study','adaptive_graphlet_study']:
 rows=list(csv.DictReader((ROOT/study/'outputs/v1/runs.csv').open(encoding='utf-8-sig')))
 for row in rows:
  if study=='adaptive_graphlet_study' and row['method'] not in read(study+'/protocol.json')['methods']:continue
  method=row['method']
  folder=ROOT/study/'outputs/v1/models'/row['split']/f"{method}_{row['seed']}"
  if not folder.exists():
   folders=list((ROOT/study/'outputs/v1/models'/row['split']).glob(f"{method}*{row['seed']}"))
   if not folders: raise FileNotFoundError(folder)
   folder=folders[0]
  pred=np.load(folder/'assignments.npz')
  v=v_measure_score(labels[pred['test_indices']],pred['test_clusters'])
  err=abs(v-float(row['v_measure']))
  assert err<1e-12,(folder,err)
  report['existing_assignments_checked']+=1
  report['max_metric_error']=max(err,report['max_metric_error'])
for method in ['v7_refit','online_lda','v8','decoder_only','v8_frozen']:
 for seed in range(101,106):
  byrec={}
  folder=ROOT/'v8_predictive_structure/outputs/v2/final'/f'{method}_{seed}'
  with gzip.open(folder/'predictions.jsonl.gz','rt',encoding='utf-8') as f:
   for line in f:
    row=json.loads(line)
    if report['brier_rows_checked']==0: report['prediction_fields']=list(row)
    p=np.asarray(row.get('probabilities',row.get('p')))
    y=np.asarray(row['target_frequency'])
    if p.ndim==0 or y.ndim==0:
     report['brier_schema']=row
     break
    b=float(p@p-2*p@y+1)
    err=abs(b-row['brier']);assert err<1e-12
    report['brier_rows_checked']+=1
    report['max_brier_error']=max(err,report['max_brier_error'])

# Recreate only the deleted temporal audit inputs in the new report folder.
# The historical source tree and completed model files remain untouched.
sys.path.insert(0,str(ROOT/'adaptive_graphlet_study'))
import adaptive_common as a
data=a.data();phase=a.phase_counts(data);legacy=a.old.legacy()
splits=read('classical_sequence_study/outputs/v1/splits.json')
cfg=read('classical_sequence_study/protocol.json')['baseline'];cfg['pca_components']=32
expected=read('adaptive_graphlet_study/outputs/v1/evaluation.json')['summary']
assignments={};newrows=[]
with threadpool_limits(limits=1):
 for split in splits:
  tr=np.array(split['train']);te=np.array(split['test'])
  for name,counts,method in [('phase3_spectral',phase,'v7_2017'),('pca32',data['counts'],'pca32_kmeans')]:
   preds=[]
   for seed in range(501,506):
    model=legacy.train_model(counts[tr],[meta[i]['clip_id'] for i in tr],method,seed,cfg)
    pred=model['assignments'] if split['name']=='full' else legacy.predict(model,counts[te])['assignments']
    preds.append(pred);newrows.append({'split':split['name'],'method':name,'seed':seed,'v_measure':v_measure_score(labels[te],pred)})
   assignments[split['name']+'__'+name]=np.asarray(preds)
   print('Rechecked',split['name'],name,flush=True)
report['temporal_recheck']={}
for name in ['phase3_spectral','pca32']:
 report['temporal_recheck'][name]={}
 for cohort in ['full','heldout_day_macro']:
  vals=[r['v_measure'] for r in newrows if r['method']==name and ((r['split']=='full')==(cohort=='full'))]
  actual=float(np.mean(vals));target=expected[name][cohort]['v_measure']['mean']
  report['temporal_recheck'][name][cohort]={'recomputed':actual,'saved':target,'difference':actual-target}
  if name=='phase3_spectral' or cohort=='full':
   assert abs(actual-target)<1e-8,(name,cohort,actual,target)
  else:
   report['pca_transfer_note']='The available legacy 5NN adapter does not reproduce the historical heldout PCA comparator. The deleted temporal audit implementation is unavailable. Do not present this rerun as the original comparator or use its heldout value in slides.'
np.savez_compressed(OUT/'temporal_rechecked_assignments.npz',**assignments)
(OUT/'temporal_rechecked_runs.json').write_text(json.dumps(newrows,indent=2),encoding='utf-8')
(OUT/'evidence_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
