"""Descriptive, post-scoring comparisons; no new models or revised selection."""
from run import t,c
import importlib.util,sys
espec=importlib.util.spec_from_file_location('final_evaluator',c.ROOT/'evaluate.py')
ev=importlib.util.module_from_spec(espec);sys.modules['final_evaluator']=ev;espec.loader.exec_module(ev)
e,write_csv=ev.e,ev.write_csv
import numpy as np,joblib
from collections import Counter
from sklearn.metrics import v_measure_score
from threadpoolctl import threadpool_limits

def main():
    data=joblib.load(c.OUT/'prepared.joblib');meta=data['metadata'];y,_=e.read_labels(meta)
    splits=c.read(c.OUT/'splits.json')[:6];cfg=c.config();methods=['phase3_spectral','histogram_medoids','sqrt_global_medoids','sqrt_mix25_medoids']
    bs={};predictions={};composition=[];confusions=[]
    for j,split in enumerate(splits):
        ids=np.array(split['test']);selected=[meta[i] for i in ids]
        w,recs=e.bootstrap_weights(selected,cfg['bootstrap']['repetitions'],cfg['bootstrap']['seed']+j)
        composition.append({'day':split['name'],'clips':len(ids),'recordings':len(recs),'activities':dict(Counter(y[ids]))})
        for method in methods:
            pred=np.load(c.OUT/'models'/split['name']/method/'assignments.npz')['test_clusters']
            predictions[split['name'],method]=pred
            bs[split['name'],method]=e.bootstrap_v(y[ids],pred,selected,w,recs)
            if split['name']=='2016-04-08':
                for seed,p in zip(cfg['seeds'],pred):
                    for label in sorted(set(y[ids])):
                        confusions.append({'day':split['name'],'method':method,'seed':seed,'activity':label,'predicted_cluster_counts':dict(Counter(map(int,p[y[ids]==label])))})
    comparisons=[];days=[s['name'] for s in splits[1:]]
    for candidate,reference in [('sqrt_mix25_medoids','sqrt_global_medoids'),('sqrt_global_medoids','phase3_spectral'),('sqrt_mix25_medoids','phase3_spectral')]:
        for cohort,names in [('full',['full']),('day',days)]:
            delta=np.mean([bs[d,candidate]-bs[d,reference] for d in names],axis=0)
            observed=[]
            for d in names:
                ids=np.asarray(next(s for s in splits if s['name']==d)['test'])
                observed.append(np.mean([v_measure_score(y[ids],p) for p in predictions[d,candidate]])-np.mean([v_measure_score(y[ids],p) for p in predictions[d,reference]]))
            comparisons.append({'candidate':candidate,'reference':reference,'cohort':cohort,'delta_v':float(np.mean(observed)),
                'lower95':float(np.quantile(delta,.025)),'upper95':float(np.quantile(delta,.975)),
                'status':'Post-scoring explanatory comparison, not a new confirmatory endpoint'})
    c.save(c.OUT/'supplement.json',{'composition':composition,'april8_confusions':confusions,'comparisons':comparisons,
        'notes':'No days removed from primary reporting; small-day composition explains sensitivity of macro average but is not a reason to change the endpoint.'})
    write_csv(c.OUT/'supplement_comparisons.csv',comparisons)
    print(comparisons,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
