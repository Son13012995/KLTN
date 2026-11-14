"""Post-selection component removal only; no retuning or replacement of the candidate."""
import hybrid_common as c
import ensemble as b
from selected_model import PhaseGlobalConsensus
import numpy as np,joblib,time,importlib.util,sys
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('ablation_score_helpers',c.ROOT/'evaluate.py')
e=importlib.util.module_from_spec(loader);sys.modules['ablation_score_helpers']=e;loader.loader.exec_module(e)
OUT=c.ROOT/'outputs/ablation'
METHODS=[('phase_phase',0,0),('phase_joint',0,.5),('joint_phase',.5,0),('joint_global',.5,1),('global_global',1,1),('global_joint',1,.5),('joint_joint',.5,.5)]


def main():
    b.register();data=c.data();splits=c.read(c.OUT/'splits.json')[:6];source=c.ROOT/'outputs/frozen_candidate'
    value={'source_sha256':c.sha(__file__),'methods':METHODS,'purpose':'Fixed ablation of the selected 0.5/0.5 consensus and 0.5/0.5 transfer; no tuning.',
      'registered_after_selection':True,'candidate_sha256':c.sha(b.OUT/'evaluation.json')}
    p=OUT/'registration.json'
    if p.exists():
        old=c.read(p);old.pop('created_utc');value['methods']=[list(m) for m in METHODS];assert old==value
    else:c.save(p,{**value,'created_utc':c.utc()})
    for s in splits:
        base=joblib.load(source/s['name']/'501/model.joblib');tr=np.array(s['train']);te=np.array(s['test']);x=base.train_x_
        xt=[enc.transform(data,te) for enc in base.encoders_]
        for name,alpha,beta in METHODS:
            spec={**base.spec,'name':name,'global_fraction':alpha,'transfer_global_fraction':beta}
            labels,diagnostics=b.consolidate(base.phase_partitions_,base.global_partitions_,spec)
            model=b.transfer_model(labels,x,spec,np.ones(len(tr)))
            pred=labels if s['name']=='full' else ((1-beta)*(xt[0]@x[0].T).toarray()+beta*(xt[1]@x[1].T).toarray())@model['coefficients']
            if s['name']!='full':pred=pred.argmax(1)
            if name=='joint_joint':
                expected=np.load(source/s['name']/'501/assignments.npz');np.testing.assert_array_equal(pred,expected['test_clusters'])
            dest=OUT/s['name']/name;dest.mkdir(parents=True,exist_ok=True)
            joblib.dump(model,dest/'model.joblib',compress=3)
            np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=labels,test_clusters=pred)
            c.save(dest/'fit.json',{'split':s['name'],'spec':spec,'labels_read':False,'completed_utc':c.utc(),
                'files':{fn:c.sha(dest/fn) for fn in ['model.joblib','assignments.npz']}})
    paths=sorted(OUT.rglob('fit.json'));assert len(paths)==42
    c.save(OUT/'training_complete.json',{'models':42,'completed_utc':c.utc(),'fit_hashes':{str(p.relative_to(OUT)):c.sha(p) for p in paths}})
    label_time=c.utc();y,_=e.e.read_labels(data['metadata']);rows=[];class_rows=[]
    for fp in paths:
        fit=c.read(fp)
        for fn,h in fit['files'].items():assert c.sha(fp.parent/fn)==h
        z=np.load(fp.parent/'assignments.npz');ids=z['test_indices'];scores=e.score(y[ids],z['test_clusters'])
        rows.append({'split':fit['split'],'method':fit['spec']['name'],**scores})
        if fit['spec']['name']=='joint_joint':
            for activity in sorted(set(y[ids])):
                counts={int(k):int(np.sum((y[ids]==activity)&(z['test_clusters']==k))) for k in np.unique(z['test_clusters'])}
                class_rows.append({'split':fit['split'],'activity':activity,'test_cluster_counts':{k:v for k,v in counts.items() if v}})
    summary={name:{cohort:{metric:float(np.mean([r[metric] for r in rows if r['method']==name and (r['split']=='full')==(cohort=='full')])) for metric in ['v','ari','ami']} for cohort in ['full','day']} for name,_,_ in METHODS}
    c.save(OUT/'evaluation.json',{'summary':summary,'rows':rows,'label_read_utc':label_time,'interpretation_only_cluster_composition':class_rows})
    print(summary,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
