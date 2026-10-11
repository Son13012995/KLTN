"""Freeze candidate choices, then rerun them on 25 additional seeds without retuning."""
import sg_common as c
import sg_core as a
import numpy as np,joblib,time,importlib.util,sys
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('sg_score_helpers',c.ROOT/'evaluate.py')
e=importlib.util.module_from_spec(loader);sys.modules['sg_score_helpers']=e;loader.loader.exec_module(e)
OUT=c.ROOT/'outputs/robustness'


def register():
    c.register();plan=c.read(c.OUT/'robustness_plan.json')
    value={'plan':plan,'source_sha256':c.sha(__file__),'initial_evaluation_sha256':c.sha(c.OUT/'evaluation.json'),'training_registration_sha256':c.sha(c.OUT/'registration.json')}
    p=OUT/'registration.json'
    if p.exists():
        old=c.read(p);old.pop('created_utc');assert old==value
    else:c.save(p,{**value,'created_utc':c.utc()})
    return plan


def task_fn(task):
    split,profile,start=task;dest=OUT/'models'/split['name']/profile['name']/str(start)
    if (dest/'fit.json').exists():
        fit=c.read(dest/'fit.json')
        for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
        return split['name']+'/'+profile['name']+'/'+str(start)+' cached'
    tick=time.perf_counter();data=c.data();tr=np.array(split['train']);te=np.array(split['test']);seeds=list(range(start,start+5))
    with threadpool_limits(limits=1):
        art=a.fit_group(data,tr,profile,seeds);train=np.array([m['labels'] for m in art['models']])
        pp={mode:train.copy() for mode in c.config()['transfers']} if split['name']=='full' else a.predict_group(art,data,te)
        dest.mkdir(parents=True,exist_ok=True);joblib.dump(art,dest/'model.joblib',compress=3)
        np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=train,**pp)
        c.save(dest/'fit.json',{'split':split['name'],'profile':profile,'seeds':seeds,'seconds':time.perf_counter()-tick,
          'labels_read':False,'completed_utc':c.utc(),'files':{fn:c.sha(dest/fn) for fn in ['model.joblib','assignments.npz']}})
    return split['name']+'/'+profile['name']+'/'+str(start)


def main():
    plan=register();profiles=[p for p in c.config()['profiles'] if p['name'] in {m.split('__')[0] for m in plan['candidates']}]
    splits=c.read(c.OUT/'splits.json')[:6];tasks=[(s,p,start) for s in splits for p in profiles for start in plan['seed_starts']]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for i,f in enumerate(as_completed([pool.submit(task_fn,t) for t in tasks]),1):print(i,'/',len(tasks),f.result(),flush=True)
    paths=sorted((OUT/'models').rglob('fit.json'));assert len(paths)==len(tasks)
    c.save(OUT/'training_complete.json',{'groups':len(paths),'base_fits':len(paths)*5,'completed_utc':c.utc(),'labels_read':False,'fit_hashes':{str(p.relative_to(OUT)):c.sha(p) for p in paths}})
    data=c.data();meta=data['metadata'];label_time=c.utc();y,_=e.e.read_labels(meta);pred={};rows=[];blocks=[];summary={};perday=[]
    allmethods=[p['name']+'__'+t for p in profiles for t in c.config()['transfers']]
    for s in splits:
        te=np.array(s['test'])
        for p in profiles:
            for start in [501]+plan['seed_starts']:
                dest=c.OUT/'models'/s['name']/p['name'] if start==501 else OUT/'models'/s['name']/p['name']/str(start)
                fit=c.read(dest/'fit.json')
                for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
                z=np.load(dest/'assignments.npz');np.testing.assert_array_equal(z['test_indices'],te)
                for transfer in c.config()['transfers']:
                    m=p['name']+'__'+transfer;pred[s['name'],start,m]=z[transfer]
                    for j,pp in enumerate(z[transfer]):rows.append({'split':s['name'],'method':m,'seed':start+j,'block':start,**e.score(y[te],pp)})
    for m in allmethods:
        summary[m]={}
        for cohort in ['full','day']:
            rr=[r for r in rows if r['method']==m and (r['split']=='full')==(cohort=='full')]
            summary[m][cohort]={key:float(np.mean([r[key] for r in rr])) for key in ['v','ari','ami']}
        for start in [501]+plan['seed_starts']:
            rr=[r for r in rows if r['method']==m and r['block']==start]
            blocks.append({'method':m,'seed_start':start,'full_v':float(np.mean([r['v'] for r in rr if r['split']=='full'])),
              'day_v':float(np.mean([r['v'] for r in rr if r['split']!='full']))})
        for s in splits[1:]:
            rr=[r for r in rows if r['method']==m and r['split']==s['name']]
            perday.append({'day':s['name'],'method':m,**{key:float(np.mean([r[key] for r in rr])) for key in ['v','ari','ami']}})
    contrasts=set()
    refs=['hard_legacy_spectral__global_mean','hard_legacy_spectral__native','linear_mix_medoids__native']
    for m in plan['candidates']:
        for ref in refs:
            if ref!=m:contrasts.add((m,ref))
        if m.endswith('_l2'):contrasts.add((m,m[:-2]+'mean'))
    # The same linear-window clusters isolate normalization in the former 0.67326 branch.
    contrasts.add(('linear_mix_medoids__feature_l2','linear_mix_medoids__feature_mean'))
    contrasts.add(('linear_mix_medoids__feature_l2','linear_mix_medoids__native'))
    best=plan['selected_after_exploration']
    if best.endswith('feature_l2'):contrasts.add((best,'linear_mix_medoids__feature_l2'))
    needed=sorted({m for pair in contrasts for m in pair});bs={}
    for j,s in enumerate(splits):
        te=np.array(s['test']);selected=[meta[i] for i in te];w,recs=e.e.bootstrap_weights(selected,5000,20261020+j)
        for m in needed:
            pp=np.concatenate([pred[s['name'],start,m] for start in [501]+plan['seed_starts']])
            bs[s['name'],m]=e.e.bootstrap_v(y[te],pp,selected,w,recs)
        print('robust bootstrap',s['name'],flush=True)
    comparisons=[]
    for m,ref in sorted(contrasts):
        for cohort,names in [('full',['full']),('day',[s['name'] for s in splits[1:]])]:
            delta=np.mean([bs[d,m]-bs[d,ref] for d in names],axis=0)
            comparisons.append({'candidate':m,'reference':ref,'cohort':cohort,'delta_v':summary[m][cohort]['v']-summary[ref][cohort]['v'],
              'lower95':float(np.quantile(delta,.025)),'upper95':float(np.quantile(delta,.975)),
              'lower97_5':float(np.quantile(delta,.0125)),'upper97_5':float(np.quantile(delta,.9875)),
              'family_lower':float(np.quantile(delta,.025/69)),'family_upper':float(np.quantile(delta,1-.025/69))})
    c.save(OUT/'evaluation.json',{'summary':summary,'rows':rows,'seed_blocks':blocks,'per_day':perday,'comparisons':comparisons,
      'label_read_utc':label_time,'initial_models_seeds':[501,502,503,504,505],'new_seed_starts':plan['seed_starts'],
      'candidate_choices_frozen_before_new_fits':True,'new_seeds_are_not_new_days':True,'plan':plan})
    for m in plan['candidates']+['linear_mix_medoids__feature_l2']:
        print(m,summary[m],[r['day_v'] for r in blocks if r['method']==m],flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
