"""Separated scoring and nested choices. No new fitting occurs here."""
import cd_common as c
import cd_core as a
import numpy as np,joblib,csv,itertools,importlib.util,sys
from sklearn import metrics
from threadpoolctl import threadpool_limits
spec=importlib.util.spec_from_file_location('hist_eval',c.WORK/'research/2026-09-12_classical-sequence/evaluate.py')
e=importlib.util.module_from_spec(spec);sys.modules['hist_eval']=e;spec.loader.exec_module(e)
def write_csv(name,rows):
    with (c.OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def scores(y,p):
    return {key:float(fn(y,p)) for key,fn in [('v',metrics.v_measure_score),('ari',metrics.adjusted_rand_score),('ami',metrics.adjusted_mutual_info_score),('homogeneity',metrics.homogeneity_score),('completeness',metrics.completeness_score)]}

def main():
    c.register();cfg=c.config();complete=c.read(c.OUT/'training_complete.json');data=c.data();meta=data['metadata'];splits=c.read(c.OUT/'splits.json');outer=splits[:6]
    predictions={};methods=[m['name'] for m in cfg['methods']];diagnostics=[]
    for path,digest in complete['fit_hashes'].items():
        fp=c.OUT/path;assert c.sha(fp)==digest;fit=c.read(fp);dest=fp.parent
        for filename,h in fit['files'].items():assert c.sha(dest/filename)==h
        z=np.load(dest/'assignments.npz');split=next(s for s in splits if s['name']==fit['split']);np.testing.assert_array_equal(z['test_indices'],split['test'])
        predictions[fit['split'],fit['spec']['name']]=z['test_clusters']
        if not fit['split'].startswith('inner_'):diagnostics.append({'split':fit['split'],'method':fit['spec']['name'],'features_kept':fit['features_kept'],'discarded_mass':fit['test_discarded_mass'],'seconds_5_seeds':fit['seconds']})
    c.save(c.OUT/'scoring_registration.json',{'source_sha256':c.sha(__file__),'training_sha256':c.sha(c.OUT/'training_complete.json'),'before_label_read_utc':c.utc()})
    label_time=c.utc();y,_=e.read_labels(meta);day=np.array([m['day'] for m in meta]);days=sorted(set(day));selections=[];inner=[]
    for heldout in days:
        values={}
        for m in cfg['nested_candidates']:
            values[m]=[]
            for val in days:
                if val==heldout:continue
                name='inner_'+'_'.join(sorted([heldout,val]));split=next(s for s in splits if s['name']==name);ids=np.array(split['test']);mask=day[ids]==val
                assert all(day[i] not in [heldout,val] for i in split['train'])
                scores_seed=[metrics.v_measure_score(y[ids[mask]],p[mask]) for p in predictions[name,m]]
                values[m].append(float(np.mean(scores_seed)))
                for seed,v in zip(cfg['seeds'],scores_seed):inner.append({'outer_day':heldout,'validation_day':val,'method':m,'seed':seed,'v':float(v)})
        best=cfg['nested_candidates'][0]
        for m in cfg['nested_candidates'][1:]:
            if np.mean(values[m])>np.mean(values[best])+1e-10:best=m
        diff=np.asarray(values[best])-values['root_baseline'];accept=bool(diff.mean()>=.02 and (diff>1e-10).sum()>=3)
        for policy,chosen in [('nested_best',best),('nested_guarded',best if accept else 'root_baseline')]:
            predictions[heldout,policy]=predictions[heldout,chosen].copy()
            selections.append({'day':heldout,'policy':policy,'chosen':chosen,'best_candidate':best,'best_inner_mean_gain_over_root':float(diff.mean()),'best_inner_days_improved':int((diff>1e-10).sum()),'guard_passes':accept,
             'all_inner_day_scores':values,'uses_outer_day_labels':False})
    c.save(c.OUT/'nested_selection.json',{'decisions':selections,'saved_before_outer_scoring_utc':c.utc(),'inner_labels_used_for_hyperparameter_selection':True})
    methods+=['nested_best','nested_guarded'];rows=[]
    for split in outer:
        ids=np.array(split['test'])
        for method in methods:
            if (split['name'],method) not in predictions:continue
            for seed,pred in zip(cfg['seeds'],predictions[split['name'],method]):rows.append({'split':split['name'],'method':method,'seed':seed,'clips':len(ids),**scores(y[ids],pred)})
    summary={};day_rows=[]
    for method in methods:
        summary[method]={}
        for cohort in ['full','day']:
            chosen=[r for r in rows if r['method']==method and (r['split']=='full')==(cohort=='full')]
            if not chosen:continue
            summary[method][cohort]={key:float(np.mean([r[key] for r in chosen])) for key in ['v','ari','ami','homogeneity','completeness']}
            summary[method][cohort]['v_seed_sd']=float(np.std([np.mean([r['v'] for r in chosen if r['seed']==seed]) for seed in cfg['seeds']],ddof=1))
        for date in days:
            chosen=[r for r in rows if r['method']==method and r['split']==date]
            day_rows.append({'day':date,'method':method,**{key:float(np.mean([r[key] for r in chosen])) for key in ['v','ari','ami','homogeneity','completeness']}})
    bs={}
    for j,split in enumerate(outer):
        ids=np.array(split['test']);meta_test=[meta[i] for i in ids];w,recs=e.bootstrap_weights(meta_test,cfg['bootstrap']['repetitions'],cfg['bootstrap']['seed']+j)
        for method in methods:
            if (split['name'],method) in predictions:bs[split['name'],method]=e.bootstrap_v(y[ids],predictions[split['name'],method],meta_test,w,recs)
        print('bootstrap',split['name'],flush=True)
    comparisons=[];factor=len(methods)-1
    for method in methods:
        for ref in ['log_baseline','root_baseline','root_mix25']:
            if method==ref:continue
            b=np.mean([bs[d,method]-bs[d,ref] for d in days],axis=0)
            d=np.array([next(r['v'] for r in day_rows if r['day']==date and r['method']==method)-next(r['v'] for r in day_rows if r['day']==date and r['method']==ref) for date in days])
            signs=np.asarray(list(itertools.product([-1,1],repeat=5)))
            comparisons.append({'candidate':method,'reference':ref,'delta_v':summary[method]['day']['v']-summary[ref]['day']['v'],
              'lower95':float(np.quantile(b,.025)),'upper95':float(np.quantile(b,.975)),
              'family_adjusted_lower':float(np.quantile(b,.025/factor)),'family_adjusted_upper':float(np.quantile(b,1-.025/factor)),
              'family_size':factor,'wins_days':int((d>1e-10).sum()),'day_delta':d.tolist(),
              'delta_ari':summary[method]['day']['ari']-summary[ref]['day']['ari'],
              'day_signflip_descriptive_p':float(np.mean(abs((signs*d).mean(1))>=abs(d.mean())-1e-12))})
    primary=next(r for r in comparisons if r['candidate']==cfg['primary'] and r['reference']=='root_mix25')
    success=bool(primary['delta_v']>=.01 and primary['lower95']>0 and primary['wins_days']>=4 and primary['delta_ari']>=0)
    baseline=[]
    for current,previous in [('log_baseline','histogram_medoids'),('root_baseline','sqrt_global_medoids'),('root_mix25','sqrt_mix25_medoids')]:
        for split in outer:
            before=np.load(c.WORK/'research/2026-09-23_tssc/outputs/v1/models'/split['name']/previous/'assignments.npz')['test_clusters']
            for seed,p,q in zip(cfg['seeds'],predictions[split['name'],current],before):baseline.append({'method':current,'split':split['name'],'seed':seed,'partition_ari':float(metrics.adjusted_rand_score(p,q))})
    for name,items in [('runs.csv',rows),('per_day.csv',day_rows),('inner_runs.csv',inner),('comparisons.csv',comparisons),('baseline_reproduction.csv',baseline),('diagnostics.csv',diagnostics)]:write_csv(name,items)
    c.save(c.OUT/'evaluation.json',{'summary':summary,'comparisons':comparisons,'primary':cfg['primary'],'primary_comparison':primary,'primary_success':success,
      'historical_baseline_min_partition_ari':min(r['partition_ari'] for r in baseline),'training_completed_utc':complete['completed_utc'],'label_read_utc':label_time,'models':complete['models'],'limits':cfg['limits']})
    for method in sorted(methods,key=lambda m:-summary[m]['day']['v']):print(method,round(summary[method]['day']['v'],5),round(summary[method]['day']['ari'],5),flush=True)
    print('PRIMARY_SUCCESS',success,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
