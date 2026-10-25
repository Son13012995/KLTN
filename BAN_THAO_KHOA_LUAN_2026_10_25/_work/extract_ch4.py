from pathlib import Path
import sys,csv,json
from statistics import mean,stdev
from collections import Counter
sys.dont_write_bytecode=True
ROOT=Path(r'C:\KLTN\KLTN')
sys.path.insert(0,str(ROOT))
from thesis_protocol.runner import Protocol
OUT=Path(__file__).parent
RUN=ROOT/'thesis_protocol/results/fresh_20261025_124951_791989'
def rows(path):
 with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
run=rows(RUN/'fresh_runs.csv'); seg=rows(RUN/'fresh_segments.csv'); summary=rows(RUN/'fresh_summary.csv')
methods=['source_gibbs','map_joint_spectral_r1','map_joint_spectral','map_overlap_spectral_r1','map_duration_spectral_r1','spectral_native','pam_l2']
data={'run':str(RUN),'main':[],'all_summary':summary,'segments':[],'convergence':[]}
days=['2016-04-05','2016-04-06','2016-04-07','2016-04-08','2016-04-11']
for m in methods:
 r={'method':m,'days':{}}
 for metric in ['v','ari','ami']:
  r['full_'+metric]=mean(float(x[metric]) for x in run if x['method']==m and x['split']=='full')
  r['macro_'+metric]=mean(float(x[metric]) for x in run if x['method']==m and x['split'] in days)
 for day in days:r['days'][day]=mean(float(x['v']) for x in run if x['method']==m and x['split']==day)
 data['main'].append(r)
for m in range(1,9):
 a=[x for x in seg if int(x['m'])==m]
 data['segments'].append({'m':m,'full_v':mean(float(x['v']) for x in a if x['split']=='full'),'macro_v':mean(float(x['v']) for x in a if x['split'] in days)})
for split in ['full']+days:
 a=[x for x in run if x['method']=='map_joint_spectral_r1' and x['split']==split]
 data['convergence'].append({'split':split,'not_converged':sum(x['converged']=='False' for x in a),'total':len(a),'iterations':[int(x['iterations']) for x in a]})
p=Protocol(ROOT,OUT); d=p.data(); np=p.np
data['classes']=dict(Counter(p.labels));data['class_by_day']={day:dict(Counter(p.labels[s['test']])) for s in p.splits[:6] if (day:=s['name']) in days}
data['vocabulary']={'unfiltered':d['counts'].shape[1],'split':[]}
for s in p.splits[:6]:
 v=int(np.asarray((d['counts'][s['train']]>0).sum(0)).ravel().astype(int).__ge__(6).sum())
 data['vocabulary']['split'].append({'split':s['name'],'train':len(s['train']),'test':len(s['test']),'vocabulary':v,'joint_dimensions':4*v})
model=p.joblib.load(RUN/'models/full/map_joint_spectral_r1/501/model.joblib')
data['objective_trace']=model.artifact_['models'][0]['objective'].tolist()
data['theta_final_change']=float(model.artifact_['models'][0]['theta_change'])
data['objective_final_relative_change']=float(model.artifact_['models'][0]['relative_objective_change'])
data['model_keys']=list(model.__dict__) if not isinstance(model,dict) else list(model)
print(data['model_keys'])
with np.load(RUN/'models/full/map_joint_spectral_r1/501/assignments.npz') as z:
 data['assignment_keys']=z.files
 pred=z['train_clusters']
 data['main_topics_used']=len(np.unique(pred))
with np.load(RUN/'models/full/spectral_native/501/assignments.npz') as z:
 data['main_init_ari']=float(p.metrics.adjusted_rand_score(pred,z['train_clusters']))
for method in ['map_joint_spectral_r1','map_joint_spectral','pam_l2']:
 s=next(s for s in p.splits if s['name']=='2016-04-08')
 with np.load(RUN/f'models/2016-04-08/{method}/501/assignments.npz') as z:
  pred=z['test_clusters'];labels=p.labels[s['test']]
  counts=Counter(zip(labels,pred.tolist()))
  data.setdefault('failure',{})[method]={'matrix':[{'label':str(label),'topic':int(topic),'n':n} for (label,topic),n in sorted(counts.items())],'print_v':float(p.metrics.v_measure_score(labels[np.char.startswith(labels,'printing')],pred[np.char.startswith(labels,'printing')]))}
data['nested']=json.loads((RUN/'audit/verification.json').read_text())['nested_decisions']
data['map_convergence']={'not_converged':922,'total':1280}
(OUT/'plot_data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k not in ['all_summary','class_by_day']},ensure_ascii=False,indent=2))
