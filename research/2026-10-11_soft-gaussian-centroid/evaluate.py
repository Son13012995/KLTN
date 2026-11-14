"""Score only after every frozen fit; separate normalization, window and selection effects."""
import sg_common as c
import sg_core as a
import numpy as np,joblib,csv,importlib.util,sys
from sklearn import metrics
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('sg_historical_eval',c.WORK/'research/2026-09-12_classical-sequence/evaluate.py')
e=importlib.util.module_from_spec(loader);sys.modules['sg_historical_eval']=e;loader.loader.exec_module(e)


def write_csv(name,rows):
    with (c.OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)


def score(y,p):
    return {name:float(fn(y,p)) for name,fn in [('v',metrics.v_measure_score),('ari',metrics.adjusted_rand_score),('ami',metrics.adjusted_mutual_info_score)]}


def load_predictions():
    pred={};train={};diagnostics=[];splits=c.read(c.OUT/'splits.json');complete=c.read(c.OUT/'training_complete.json')
    for name,h in complete['fit_hashes'].items():
        fp=c.OUT/name;assert c.sha(fp)==h;fit=c.read(fp);s=next(s for s in splits if s['name']==fit['split'])
        for fn,digest in fit['files'].items():assert c.sha(fp.parent/fn)==digest
        z=np.load(fp.parent/'assignments.npz');np.testing.assert_array_equal(z['test_indices'],s['test']);np.testing.assert_array_equal(z['train_indices'],s['train'])
        for transfer in c.config()['transfers']:
            key=(s['name'],fit['profile']['name']+'__'+transfer);pred[key]=z[transfer];train[key]=z['train_clusters']
        if not s['name'].startswith('inner'):
            art=joblib.load(fp.parent/'model.joblib')
            for j,m in enumerate(art['models']):
                for view in ['global','feature']:
                    centers=m['centers'][view]
                    for k,norm in enumerate(centers['norms']):
                        diagnostics.append({'split':s['name'],'profile':fit['profile']['name'],'seed':c.config()['seeds'][j],
                          'view':view,'cluster':k,'size':int(np.sum(m['labels']==k)),'mean_norm':float(norm),
                          'unit_norm':float(np.sqrt(centers['unit'][k].power(2).sum()))})
    return pred,train,diagnostics,splits,complete


def main():
    c.register();cfg=c.config();pred,train,diagnostics,splits,complete=load_predictions();outer=splits[:6];data=c.data();meta=data['metadata'];day=np.array([m['day'] for m in meta]);days=sorted(set(day))
    methods=[p['name']+'__'+t for p in cfg['profiles'] for t in cfg['transfers']]
    c.save(c.OUT/'scoring_registration.json',{'source_sha256':c.sha(__file__),'training_sha256':c.sha(c.OUT/'training_complete.json'),'before_label_read_utc':c.utc()})
    label_time=c.utc();y,_=e.read_labels(meta);selections=[];inner=[]
    for held in days:
        means={};trmeans={}
        for m in methods:
            vv=[];tv=[]
            for val in days:
                if val==held:continue
                name='inner_'+'_'.join(sorted([held,val]));s=next(s for s in splits if s['name']==name);tr=np.array(s['train']);te=np.array(s['test']);mask=day[te]==val
                assert not set(day[tr])&{held,val}
                v=float(np.mean([metrics.v_measure_score(y[te[mask]],p[mask]) for p in pred[name,m]]))
                t=float(np.mean([metrics.v_measure_score(y[tr],p) for p in train[name,m]]));vv.append(v);tv.append(t)
                inner.append({'outer_day':held,'validation_day':val,'method':m,'v':v,'train_v':t})
            means[m]=float(np.mean(vv));trmeans[m]=float(np.mean(tv))
        threshold=trmeans['hard_legacy_spectral__native']-.005
        for policy,allowed in [('nested_day',methods),('nested_preserve',[m for m in methods if trmeans[m]>=threshold-1e-10])]:
            best=allowed[0]
            for m in allowed[1:]:
                if means[m]>means[best]+1e-10:best=m
            selections.append({'day':held,'policy':policy,'chosen':best,'inner_day_v':means[best],'inner_train_v':trmeans[best],
              'threshold':threshold,'all_inner_day_means':means,'all_inner_train_means':trmeans,'uses_outer_labels':False})
            pred[held,policy]=pred[held,best].copy()
    c.save(c.OUT/'nested_selection.json',{'decisions':selections,'saved_before_outer_scoring_utc':c.utc(),'inner_labels_used_for_selection':True})
    allmethods=methods+['nested_day','nested_preserve'];rows=[];summary={};perday=[]
    for s in outer:
        te=np.array(s['test'])
        for m in allmethods:
            if (s['name'],m) not in pred:continue
            for seed,p in zip(cfg['seeds'],pred[s['name'],m]):rows.append({'split':s['name'],'method':m,'seed':seed,**score(y[te],p)})
    for m in allmethods:
        summary[m]={}
        for cohort in ['full','day']:
            selected=[r for r in rows if r['method']==m and (r['split']=='full')==(cohort=='full')]
            if not selected:continue
            summary[m][cohort]={metric:float(np.mean([r[metric] for r in selected])) for metric in ['v','ari','ami']}
            summary[m][cohort]['v_seed_sd']=float(np.std([np.mean([r['v'] for r in selected if r['seed']==seed]) for seed in cfg['seeds']],ddof=1))
        for d in days:
            rr=[r for r in rows if r['method']==m and r['split']==d];perday.append({'day':d,'method':m,**{k:float(np.mean([r[k] for r in rr])) for k in ['v','ari','ami']}})
    baseline=[]
    for s in outer:
        for m,root,old,field in [
          ('hard_legacy_spectral__native','research/2026-10-11_hybrid-phase3/outputs/v1','phase3_baseline','test_clusters'),
          ('hard_legacy_spectral__global_mean','research/2026-10-11_hybrid-phase3/outputs/v1','phase3_global_average','test_clusters'),
          ('linear_mix_medoids__native','research/2026-09-23_tssc/outputs/v1','sqrt_mix25_medoids','test_clusters')]:
            dest=c.WORK/root/'models'/s['name']/old;fit=c.read(dest/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
            z=np.load(dest/'assignments.npz')
            for seed,p,q in zip(cfg['seeds'],pred[s['name'],m],z[field]):baseline.append({'split':s['name'],'method':m,'seed':seed,'partition_ari':float(metrics.adjusted_rand_score(p,q))})
    assert min(r['partition_ari'] for r in baseline)==1.,'Historical controls differ'
    bs={}
    for j,s in enumerate(outer):
        te=np.array(s['test']);selected=[meta[i] for i in te];w,recs=e.bootstrap_weights(selected,cfg['bootstrap']['repetitions'],cfg['bootstrap']['seed']+j)
        for m in allmethods:
            if (s['name'],m) in pred:bs[s['name'],m]=e.bootstrap_v(y[te],pred[s['name'],m],selected,w,recs)
        print('bootstrap',s['name'],flush=True)
    contrasts=set()
    refs=['hard_legacy_spectral__native','hard_legacy_spectral__global_mean','linear_mix_medoids__native']
    for m in allmethods:
        for ref in refs:
            if m!=ref:contrasts.add((m,ref,'benchmark'))
    for p in cfg['profiles']:
        for view in ['global','feature']:contrasts.add((p['name']+'__'+view+'_l2',p['name']+'__'+view+'_mean','normalization'))
    for width in cfg['sigma']:
        for transfer in ['global_mean','global_l2']:
            contrasts.add((f'gauss_{width}_log_spectral__{transfer}',f'hard_shared_spectral__{transfer}','window_hard'))
            contrasts.add((f'gauss_{width}_log_spectral__{transfer}',f'linear_log_spectral__{transfer}','window_linear'))
        for transfer in cfg['transfers']:contrasts.add((f'gauss_{width}_mix_medoids__{transfer}',f'linear_mix_medoids__{transfer}','window_linear'))
    comparisons=[]
    for m,ref,family in sorted(contrasts):
        for cohort,names in [('full',['full']),('day',days)]:
            if cohort not in summary[m]:continue
            delta=np.mean([bs[d,m]-bs[d,ref] for d in names],axis=0)
            comparisons.append({'candidate':m,'reference':ref,'family':family,'cohort':cohort,'delta_v':summary[m][cohort]['v']-summary[ref][cohort]['v'],
              'lower95':float(np.quantile(delta,.025)),'upper95':float(np.quantile(delta,.975)),
              'lower97_5':float(np.quantile(delta,.0125)),'upper97_5':float(np.quantile(delta,.9875)),
              'family_lower':float(np.quantile(delta,.025/69)),'family_upper':float(np.quantile(delta,1-.025/69))})
    basefull=summary['hard_legacy_spectral__native']['full']['v']
    gaussian=[m for m in methods if m.startswith('gauss_') and m.endswith('_l2')]
    acceptable=[m for m in gaussian if summary[m]['full']['v']>=basefull-.005]
    best=max(acceptable or gaussian,key=lambda m:summary[m]['day']['v'])
    robust=list(dict.fromkeys([cfg['primary'],cfg['secondary'],'hard_legacy_spectral__global_l2',best,'linear_mix_medoids__native']))
    c.save(c.OUT/'robustness_plan.json',{'candidates':robust,'seed_starts':[601,701,801,901,1001],
      'selected_after_exploration':best,'acceptable_full_point_loss':bool(acceptable),'no_hyperparameter_changes':True,'created_utc':c.utc()})
    changed=[]
    for s in outer[1:]:
        for p in cfg['profiles']:
            for view in ['global','feature']:
                raw=pred[s['name'],p['name']+'__'+view+'_mean'];norm=pred[s['name'],p['name']+'__'+view+'_l2']
                changed.append({'day':s['name'],'profile':p['name'],'view':view,'fraction_changed':float(np.mean(raw!=norm))})
    primary=[]
    for m in [cfg['primary'],cfg['secondary']]:
        ref='hard_legacy_spectral__global_mean' if m==cfg['primary'] else 'linear_mix_medoids__native'
        r=next(r for r in comparisons if r['candidate']==m and r['reference']==ref and r['cohort']=='day' and r['family']=='benchmark')
        wins=sum(next(r['v'] for r in perday if r['method']==m and r['day']==d)>next(r['v'] for r in perday if r['method']==ref and r['day']==d)+1e-10 for d in days)
        primary.append({'method':m,'reference':ref,'day_wins':wins,'comparison':r,'full_point_loss':basefull-summary[m]['full']['v'],
          'cross_day_success':r['delta_v']>=.01 and r['lower97_5']>0 and wins>=4,
          'acceptable_observed_full_tradeoff':summary[m]['full']['v']>=basefull-.005})
    for fn,values in [('runs.csv',rows),('per_day.csv',perday),('inner_runs.csv',inner),('comparisons.csv',comparisons),('center_diagnostics.csv',diagnostics),('baseline_reproduction.csv',baseline),('changed_assignments.csv',changed)]:write_csv(fn,values)
    c.save(c.OUT/'evaluation.json',{'summary':summary,'comparisons':comparisons,'primary_tests':primary,'robustness_candidates':robust,
      'baseline_min_partition_ari':1.,'label_read_utc':label_time,'training_completed_utc':complete['completed_utc'],'base_fits':complete['base_fits'],
      'limits':cfg['limits'],'conditional_intervals_only':True})
    for m in sorted(methods,key=lambda m:-summary[m]['day']['v']):
        print(m,round(summary[m]['full']['v'],5),round(summary[m]['day']['v'],5),flush=True)
    print('PRIMARY',primary,flush=True);print('ROBUSTNESS',robust,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
