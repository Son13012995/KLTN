"""Existing Extra-Trees (2006) as a nonlinear robustness probe, not a new method."""
import argparse, pickle, time, importlib.util
from collections import Counter
from datetime import datetime, timezone
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from threadpoolctl import threadpool_limits
import study as s
_spec=importlib.util.spec_from_file_location('history_evaluation',s.HERE/'evaluate.py')
_evaluation=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_evaluation)
per_record=_evaluation.per_record
average_seed_records=_evaluation.average_seed_records
aggregate=_evaluation.aggregate
comparison=_evaluation.comparison
load_rows=_evaluation.load_rows

CFG=s.read(s.HERE/'nonlinear_protocol.json'); OUT=s.HERE/'outputs/nonlinear_v1'

def register():
    s.register()
    value={'created_utc':datetime.now(timezone.utc).isoformat(),'code':{p:s.sha(s.HERE/p) for p in ('nonlinear_protocol.json','nonlinear_probe.py','study.py')},'linear_registration_sha256':s.sha(s.OUT/'registration.json'),'protocol':CFG}
    dest=OUT/'registration.json'
    if dest.exists():
        assert s.read(dest)['code']==value['code']
    else:s.save(dest,value)

class Forest:
    def __init__(self,kind,seed,leaf):self.kind=kind;self.seed=seed;self.leaf=leaf
    def fit(self,samples):
        X=s.feature_matrix(s.sanitize(samples),self.kind,self.seed)
        y=np.array([x['event_info'][16]['target'] for x in samples]); counts=Counter(x['recording'] for x in samples)
        weights=np.array([len(samples)/(len(counts)*counts[x['recording']]) for x in samples])
        self.model=ExtraTreesClassifier(n_estimators=CFG['trees'],min_samples_leaf=self.leaf,max_features=1.,bootstrap=False,random_state=self.seed,n_jobs=1)
        self.model.fit(X,y,sample_weight=weights);return self
    def predict(self,samples):
        p=np.full((len(samples),15),1e-6)
        p[:,self.model.classes_]+=self.model.predict_proba(s.feature_matrix(samples,self.kind,self.seed))
        return s.legalize(p,samples)

def run(seed,phase):
    register(); start=time.perf_counter(); samples,split,_=s.load_data();train,by,recs,audit=s.splits_for(samples,split,phase)
    train=s.memory(train,seed); val=[x for r in recs for x in by[r] if 16 in x['targets']]; seen=max(x['recording'] for x in train)
    selected=s.read(OUT/'selection.json')['leaf'] if phase=='final' else None
    results=[]
    for kind in CFG['features']:
        for leaf in ([selected[kind]] if selected else CFG['min_samples_leaf_grid']):
            folder=OUT/phase/f'{kind}_{seed}_leaf{leaf}'
            if (folder/'summary.json').exists():results.append(s.read(folder/'summary.json'));continue
            tick=time.perf_counter(); model=Forest(kind,seed,leaf).fit(train); fit_seconds=time.perf_counter()-tick
            tick=time.perf_counter();p=model.predict(s.sanitize(val));predict_seconds=time.perf_counter()-tick
            rows=s.rows_for(val,p,16,'forest_'+kind+'_fixed',seed,seen,1)
            s.write_gz(folder/'predictions.jsonl.gz',rows)
            blob=pickle.dumps(model,protocol=5);(folder/'model.pkl').write_bytes(blob)
            np.testing.assert_array_equal(model.predict(s.sanitize(val[:8])),pickle.loads(blob).predict(s.sanitize(val[:8])))
            summary={'kind':kind,'seed':seed,'leaf':leaf,'phase':phase,**s.metric(val,p,16),'fit_seconds':fit_seconds,'predict_seconds':predict_seconds,'model_bytes':len(blob)}
            s.save(folder/'summary.json',summary);results.append(summary)
    print({'seed':seed,'phase':phase,'seconds':time.perf_counter()-start},flush=True)
    return results

def select():
    data=[s.read(p) for p in (OUT/'development').glob('*/summary.json')]; assert len(data)==120
    leaves={};scores={}
    for kind in CFG['features']:
        values={str(leaf):float(np.mean([r['brier'] for r in data if r['kind']==kind and r['leaf']==leaf])) for leaf in CFG['min_samples_leaf_grid']}
        leaves[kind]=int(min(values,key=lambda k:(values[k],-int(k))));scores[kind]=values
    candidate=min(('region_order','qsr_order'),key=lambda k:scores[k][str(leaves[k])])
    value={'created_utc':datetime.now(timezone.utc).isoformat(),'leaf':leaves,'development_scores':scores,'ordered_candidate':candidate}
    if (OUT/'selection.json').exists():assert s.read(OUT/'selection.json')['leaf']==leaves
    else:s.save(OUT/'selection.json',value)
    print(value)

def evaluate():
    register(); selection=s.read(OUT/'selection.json'); records={};tables=[];maxerr=0.;count=0;cohort=None
    for kind in CFG['features']:
        vals=[]
        for seed in CFG['seeds']:
            folder=OUT/'final'/f'{kind}_{seed}_leaf{selection["leaf"][kind]}'
            rows=load_rows(folder/'predictions.jsonl.gz');ids=sorted(r['id'] for r in rows)
            if cohort is None:cohort=ids
            else:assert ids==cohort
            for r in rows:
                p=np.array(r['probabilities']);assert np.isfinite(p).all() and abs(p.sum()-1)<1e-9
                assert r['last_training_recording']<r['recording']
                maxerr=max(maxerr,abs(float(((p-np.eye(15)[r['target']])**2).sum())-r['brier']))
            count+=len(rows);vals.append(per_record(rows))
        rec=average_seed_records(vals);method='forest_'+kind+'_fixed';records[(method,16)]=rec
        tables.append(dict(method=method,**aggregate(rec)))
    old=s.read(s.OUT/'recording_metrics.json')
    for v in old:records[(v['method'],v['horizon'])]=v['recordings']
    candidate='forest_'+selection['ordered_candidate']+'_fixed';family=selection['ordered_candidate'].split('_')[0]
    refs=['forest_region_dwell_fixed','forest_'+family+'_bag_fixed','forest_'+family+'_shuffled_fixed','forest_qsr_current_fixed','v7_refit','decoder_only']
    comparisons=[comparison(records,candidate,ref) for ref in refs]
    value={'selection':selection,'overall':tables,'comparisons':comparisons,'verification':{'rows':count,'max_score_error':maxerr,'same_cohort':True},'interpretation':'All forest models fixed after initial fit; no continual-learning success claim'}
    s.save(OUT/'evaluation.json',value); print(value)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['register','development','final','select','evaluate']);p.add_argument('--workers',type=int,default=2);args=p.parse_args()
    register()
    if args.phase=='select':select()
    elif args.phase=='evaluate':evaluate()
    elif args.phase!='register':
        from concurrent.futures import ProcessPoolExecutor,as_completed
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            jobs=[pool.submit(run,seed,args.phase) for seed in CFG['seeds']]
            for job in as_completed(jobs):job.result()
        if args.phase=='development':select()
