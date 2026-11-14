"""Read activity labels only after all registered fits have finished."""
import st_common as c
import numpy as np,csv,sys,importlib.util
from sklearn import metrics
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('st_score_helpers',c.WORK/'research/2026-09-12_classical-sequence/evaluate.py')
e=importlib.util.module_from_spec(loader);sys.modules[loader.name]=e;loader.loader.exec_module(e)


def write_csv(name,rows):
    with (c.OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader();writer.writerows(rows)


def score(y,p):
    return {k:float(fn(y,p)) for k,fn in [('v',metrics.v_measure_score),('ari',metrics.adjusted_rand_score),('ami',metrics.adjusted_mutual_info_score)]}


def load():
    complete=c.read(c.OUT/'training_complete.json');pred={};train={}
    for name,digest in complete['fit_hashes'].items():
        path=c.OUT/name;assert c.sha(path)==digest;fit=c.read(path)
        for fn,h in fit['files'].items():assert c.sha(path.parent/fn)==h
        z=np.load(path.parent/'assignments.npz');start=fit['seeds'][0]
        for mode in c.transfers(fit['profile']):
            key=(fit['split'],fit['profile']['name']+'__'+mode,start)
            pred[key]=z[mode];train[key]=z['train_clusters']
    return pred,train,complete


def summarize(rows):
    summary={};perday=[];blocks=[]
    for method in sorted({r['method'] for r in rows}):
        rr=[r for r in rows if r['method']==method];summary[method]={}
        for cohort in ['full','day']:
            sel=[r for r in rr if (r['split']=='full')==(cohort=='full')]
            if sel:
                summary[method][cohort]={k:float(np.mean([r[k] for r in sel])) for k in ['v','ari','ami']}
                summary[method][cohort]['seeds']=len({r['seed'] for r in sel})
        for day in sorted({r['split'] for r in rr if r['split']!='full'}):
            sel=[r for r in rr if r['split']==day]
            perday.append(dict(method=method,day=day,**{k:float(np.mean([r[k] for r in sel])) for k in ['v','ari','ami']}))
        for block in sorted({r['block'] for r in rr}):
            sel=[r for r in rr if r['block']==block]
            blocks.append(dict(method=method,block=block,**{cohort+'_v':float(np.mean([r['v'] for r in sel if (r['split']=='full')==(cohort=='full')])) for cohort in ['full','day'] if any((r['split']=='full')==(cohort=='full') for r in sel)}))
    return summary,perday,blocks


def main():
    c.register();cfg=c.config();pred,train,complete=load();splits=c.read(c.OUT/'splits.json');outer=splits[:6]
    methods=[p['name']+'__'+mode for p in cfg['profiles'] for mode in c.transfers(p)]
    c.save(c.OUT/'scoring_registration.json',dict(source_sha256=c.sha(__file__),training_sha256=c.sha(c.OUT/'training_complete.json'),before_label_read_utc=c.utc()))
    data=c.data();meta=data['metadata'];days=sorted({m['day'] for m in meta});day=np.array([m['day'] for m in meta])
    y,_=e.read_labels(meta);inner=[];decisions=[]
    for held in days:
        means={};trmeans={}
        for m in methods:
            vv=[];tv=[]
            for val in days:
                if val==held:continue
                name='inner_'+'_'.join(sorted([held,val]));s=next(s for s in splits if s['name']==name)
                tr=np.array(s['train']);te=np.array(s['test']);mask=day[te]==val
                assert not set(day[tr])&{held,val}
                v=float(np.mean([metrics.v_measure_score(y[te[mask]],p[mask]) for p in pred[name,m,501]]))
                t=float(np.mean([metrics.v_measure_score(y[tr],p) for p in train[name,m,501]]))
                vv.append(v);tv.append(t);inner.append(dict(outer_day=held,validation_day=val,method=m,v=v,train_v=t))
            means[m]=float(np.mean(vv));trmeans[m]=float(np.mean(tv))
        threshold=trmeans['preserve__native']-.005
        for policy,allowed in [('nested_preserve',[m for m in methods if m.startswith('preserve__')]),
                               ('nested_all',methods),
                               ('nested_train_guard',[m for m in methods if trmeans[m]>=threshold-1e-10])]:
            chosen=allowed[0]
            for m in allowed[1:]:
                if means[m]>means[chosen]+1e-10:chosen=m
            decisions.append(dict(day=held,policy=policy,chosen=chosen,inner_v=means[chosen],threshold=threshold,
                inner_means=means,inner_train_means=trmeans,outer_labels_used=False))
            pred[held,policy,501]=pred[held,chosen,501].copy()
    c.save(c.OUT/'nested_selection.json',dict(decisions=decisions,saved_before_outer_scoring_utc=c.utc()))
    # Frozen PAM references are benchmarks, never donors of labels to our spectral models.
    references=['pam_native','pam_l2']
    for s in outer:
        for start in [501]+cfg['extra_starts']:
            src=c.prior.ROOT/'outputs'/('v1' if start==501 else 'robustness')/'models'/s['name']/'linear_mix_medoids'
            if start!=501:src=src/str(start)
            fit=c.read(src/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(src/fn)==h
            z=np.load(src/'assignments.npz')
            for m,field in [('pam_native','native'),('pam_l2','feature_l2')]:pred[s['name'],m,start]=z[field]
    rows=[]
    for s in outer:
        te=np.array(s['test'])
        for (split,m,start),pp in pred.items():
            if split!=s['name']:continue
            for j,p in enumerate(pp):rows.append(dict(split=split,method=m,block=start,seed=start+j,**score(y[te],p)))
    initial,initial_days,initial_blocks=summarize([r for r in rows if r['block']==501])
    robust_methods=[m for m in methods if m.split('__')[0] in cfg['robust_profiles']]+references
    robust,perday,blocks=summarize([r for r in rows if r['method'] in robust_methods])
    best_preserve=max([m for m in robust if m.startswith('preserve__')],key=lambda m:robust[m]['day']['v'])
    best_smooth=max([m for m in robust if m.startswith('blend')],key=lambda m:robust[m]['day']['v'])
    needed=list(dict.fromkeys([cfg['primary'],cfg['secondary'],'preserve__mix25_g0','preserve__mix0_g0','preserve__native',best_preserve,best_smooth,'pam_l2','pam_native']))
    c.save(c.OUT/'comparison_plan.json',dict(primary=cfg['primary'],secondary=cfg['secondary'],
        exploratory_best_preserve=best_preserve,exploratory_best_smooth=best_smooth,needed=needed,
        posthoc_selection_disclosed=True,created_utc=c.utc()))
    bs={}
    for j,s in enumerate(outer):
        te=np.array(s['test']);selected=[meta[i] for i in te]
        w,recs=e.bootstrap_weights(selected,cfg['bootstrap']['repetitions'],cfg['bootstrap']['seed']+j)
        for m in needed:
            pp=np.concatenate([pred[s['name'],m,start] for start in [501]+cfg['extra_starts']])
            bs[s['name'],m]=e.bootstrap_v(y[te],pp,selected,w,recs)
        print('bootstrap',s['name'],flush=True)
    contrasts={(m,'preserve__mix0_g0') for m in needed if m!='preserve__mix0_g0'}
    contrasts|={(cfg['primary'],'preserve__mix25_g0'),(cfg['secondary'],'preserve__mix25_g0'),(cfg['primary'],'pam_l2')}
    comparisons=[]
    for m,ref in sorted(contrasts):
        for cohort,names in [('full',['full']),('day',days)]:
            delta=np.mean([bs[d,m]-bs[d,ref] for d in names],axis=0)
            comparisons.append(dict(candidate=m,reference=ref,cohort=cohort,delta_v=robust[m][cohort]['v']-robust[ref][cohort]['v'],
                lower95=float(np.quantile(delta,.025)),upper95=float(np.quantile(delta,.975)),
                lower97_5=float(np.quantile(delta,.0125)),upper97_5=float(np.quantile(delta,.9875))))
    tests=[]
    for m in [cfg['primary'],cfg['secondary']]:
        comp=next(r for r in comparisons if r['candidate']==m and r['reference']=='preserve__mix0_g0' and r['cohort']=='day')
        wins=sum(next(r['v'] for r in perday if r['day']==d and r['method']==m)>
                 next(r['v'] for r in perday if r['day']==d and r['method']=='preserve__mix0_g0')+1e-10 for d in days)
        tests.append(dict(method=m,comparison=comp,day_wins=wins,success=comp['delta_v']>=.01 and comp['lower97_5']>0 and wins>=4))
    for name,values in [('runs.csv',rows),('per_day_30.csv',perday),('inner_runs.csv',inner),('comparisons.csv',comparisons),('seed_blocks.csv',blocks)]:write_csv(name,values)
    c.save(c.OUT/'evaluation.json',dict(initial=initial,robust=robust,initial_per_day=initial_days,per_day=perday,blocks=blocks,
        comparisons=comparisons,primary_tests=tests,best_preserve=best_preserve,best_smooth=best_smooth,
        counts={k:v for k,v in complete.items() if k not in ['fit_hashes']},limits=cfg['limits']))
    for m in sorted(initial,key=lambda m:-initial[m]['day']['v']):
        print(m,'initial',initial[m].get('full',{}).get('v'),initial[m]['day']['v'],'30seed',robust.get(m,{}).get('day',{}).get('v'),flush=True)
    print('PRIMARY',tests,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
