"""Labels enter here, only after every fixed and inner model is saved."""
from run import t,c
import numpy as np,joblib,csv,itertools
from sklearn.metrics import v_measure_score, adjusted_rand_score,homogeneity_score,completeness_score
from threadpoolctl import threadpool_limits
import importlib.util,sys
spec=importlib.util.spec_from_file_location('historical_evaluator',c.WORK/'research/2026-09-12_classical-sequence/evaluate.py')
e=importlib.util.module_from_spec(spec);sys.modules['historical_evaluator']=e;spec.loader.exec_module(e)

def write_csv(path,rows):
    with Path(path).open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader();writer.writerows(rows)
from pathlib import Path

def score(y,p):
    return {key:float(fn(y,p)) for key,fn in [('v',v_measure_score),('ari',adjusted_rand_score),('homogeneity',homogeneity_score),('completeness',completeness_score)]}

def summary(rows,methods):
    result={}
    for method in methods:
        result[method]={}
        for cohort in ['full','day']:
            selected=[r for r in rows if r['method']==method and (r['split']=='full')==(cohort=='full')]
            if not selected:continue
            result[method][cohort]={key:float(np.mean([r[key] for r in selected])) for key in ['v','ari','homogeneity','completeness']}
            result[method][cohort]['v_seed_sd']=float(np.std([np.mean([r['v'] for r in selected if r['seed']==seed]) for seed in c.config()['seeds']],ddof=1))
            if cohort=='day':result[method][cohort]['v_day_sd']=float(np.std([np.mean([r['v'] for r in selected if r['split']==day]) for day in sorted(set(r['split'] for r in selected))],ddof=1))
    return result

def main():
    c.register();cfg=c.config();complete=c.read(c.OUT/'training_complete.json')
    for path,h in complete['fit_hashes'].items():
        if c.sha(c.OUT/path)!=h:raise ValueError('Training evidence changed')
    c.save(c.OUT/'scoring_registration.json',{'scoring_sha256':c.sha(__file__),'training_complete_sha256':c.sha(c.OUT/'training_complete.json'),'before_label_read_utc':c.utc()})
    data=joblib.load(c.OUT/'prepared.joblib');meta=data['metadata'];splits=c.read(c.OUT/'splits.json');outer=splits[:6]
    methods=[m['name'] for m in cfg['methods']];predictions={};diagnostics=[]
    for split in splits:
        for method in methods:
            dest=c.OUT/'models'/split['name']/method
            if not dest.exists():continue
            fit=c.read(dest/'fit.json')
            for file,h in fit['files'].items():
                if c.sha(dest/file)!=h:raise ValueError('Fit artifacts modified')
            z=np.load(dest/'assignments.npz');np.testing.assert_array_equal(z['test_indices'],split['test'])
            predictions[split['name'],method]=z['test_clusters']
            if split['name'][:6]!='inner_':
                diagnostics.append({'split':split['name'],'method':method,**{k:float(np.mean([d[k] for d in fit['diagnostics']])) for k in fit['diagnostics'][0]},'seconds_5_seeds':fit['seconds']})
    label_read_utc=c.utc();y,_=e.read_labels(meta);days=sorted(set(m['day'] for m in meta));day_values=np.array([m['day'] for m in meta])
    labels_hashes={m['clip_id']:c.sha(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt') for m in meta}
    # Two prespecified policies: number of bins alone, and broader representation/backend choice.
    selections=[];inner_rows=[]
    for held in days:
        candidates=cfg['nested_candidates'];scores={}
        for method in candidates:
            values=[]
            for validation in days:
                if validation==held:continue
                pair=sorted([held,validation]);name='inner_'+'_'.join(pair)
                split=next(s for s in splits if s['name']==name);ids=np.array(split['test']);mask=day_values[ids]==validation
                assert all(day_values[i] not in [held,validation] for i in split['train'])
                for seed,pred in zip(cfg['seeds'],predictions[name,method]):
                    val=v_measure_score(y[ids[mask]],pred[mask]);values.append(val)
                    inner_rows.append({'outer_heldout':held,'inner_validation':validation,'method':method,'seed':seed,'v':float(val)})
            scores[method]=float(np.mean(values))
        for policy,allowed in [('nested_bins',[f'phase{m}_spectral' for m in range(1,9)]),('nested_family',candidates)]:
            best=allowed[0]
            for method in allowed[1:]:
                if scores[method]>scores[best]+1e-10:best=method
            selections.append({'outer_day':held,'policy':policy,'chosen':best,'inner_macro_v':scores[best],'all_inner_scores':{m:scores[m] for m in allowed},'outer_labels_used':False})
            predictions[held,policy]=predictions[held,best].copy()
    # Selection file is written before calculating the outer metrics below.
    c.save(c.OUT/'nested_selection.json',{'decisions':selections,'saved_utc':c.utc(),'selection_uses_inner_activity_labels':True})
    rows=[];day_cluster=[]
    for split in outer:
        ids=np.asarray(split['test']);name=split['name']
        for method in methods+(['nested_bins','nested_family'] if name!='full' else []):
            for seed,pred in zip(cfg['seeds'],predictions[name,method]):
                rows.append({'split':name,'method':method,'seed':seed,'clips':len(ids),**score(y[ids],pred)})
                if name=='full':day_cluster.append({'method':method,'seed':seed,'v_with_day':float(v_measure_score(day_values,pred))})
    methods+=['nested_bins','nested_family'];sums=summary(rows,methods)
    perday=[{'method':m,'day':day,**{k:float(np.mean([r[k] for r in rows if r['method']==m and r['split']==day])) for k in ['v','ari','homogeneity','completeness']}} for m in methods for day in days]
    bootstrap={}
    for j,split in enumerate(outer):
        ids=np.asarray(split['test']);selected=[meta[i] for i in ids]
        w,recs=e.bootstrap_weights(selected,cfg['bootstrap']['repetitions'],cfg['bootstrap']['seed']+j)
        for method in methods:
            if (split['name'],method) not in predictions:continue
            bootstrap[split['name'],method]=e.bootstrap_v(y[ids],predictions[split['name'],method],selected,w,recs)
        print('bootstrap',split['name'],flush=True)
    comparisons=[]
    pairs=[(cfg['primary'],r,'primary',2) for r in ['histogram_medoids','phase3_spectral']]
    pairs += [('phase3_spectral',f'phase{m}_spectral','bins',7) for m in [1,2,4,5,6,7,8]]
    pairs += [('phase3_spectral','phase3_shuffle','temporal_control',1)]
    pairs += [(m,'histogram_medoids','exploratory_family',len(methods)-1) for m in methods if m!='histogram_medoids']
    for candidate,ref,family,factor in pairs:
        for cohort,names in [('full',['full']),('day',days)]:
            if cohort not in sums[candidate] or cohort not in sums[ref]:continue
            b=np.mean([bootstrap[name,candidate]-bootstrap[name,ref] for name in names],axis=0)
            d=np.array([np.mean([r['v'] for r in rows if r['method']==candidate and r['split']==name])-np.mean([r['v'] for r in rows if r['method']==ref and r['split']==name]) for name in names])
            alpha=.05/factor
            row={'candidate':candidate,'reference':ref,'family':family,'cohort':cohort,'delta_v':sums[candidate][cohort]['v']-sums[ref][cohort]['v'],
                 'lower95':float(np.quantile(b,.025)),'upper95':float(np.quantile(b,.975)),
                 'family_adjusted_lower':float(np.quantile(b,alpha/2)),'family_adjusted_upper':float(np.quantile(b,1-alpha/2)),
                 'family_size':factor,'wins_days':int(np.sum(d>1e-10)) if cohort=='day' else None}
            if cohort=='day':
                signs=np.array(list(itertools.product([-1,1],repeat=len(d))))
                row['day_signflip_two_sided_descriptive_p']=float(np.mean(np.abs((signs*d).mean(axis=1))>=abs(d.mean())-1e-12))
                row['per_day_delta']=d.tolist()
            comparisons.append(row)
    primary=[r for r in comparisons if r['family']=='primary' and r['cohort']=='day']
    gate=all(r['delta_v']>=.01 and r['family_adjusted_lower']>0 and r['wins_days']>=4 for r in primary)
    # Historical baseline check: partitions can be arbitrarily renamed.
    old=np.load(c.WORK/'archive/progress-reports/12_BAO_CAO_2026_10_17/_build/temporal_rechecked_assignments.npz')
    baseline=[]
    for split in outer:
        name=split['name']
        for i,seed in enumerate(cfg['seeds']):
            for method,oldpred in [('phase3_spectral',old[name+'__phase3_spectral'][i]),('histogram_medoids',np.load(c.WORK/f'research/2026-09-12_classical-sequence/outputs/v1/models/{name}/histogram_medoids_{seed}/assignments.npz')['test_clusters'])]:
                baseline.append({'split':name,'method':method,'seed':seed,'ari_between_partitions':float(adjusted_rand_score(oldpred,predictions[name,method][i]))})
    for name,values in [('runs',rows),('per_day',perday),('diagnostics',diagnostics),('comparisons',comparisons),('inner_runs',inner_rows),('day_association',day_cluster),('baseline_reproduction',baseline)]:write_csv(c.OUT/f'{name}.csv',values)
    c.save(c.OUT/'evaluation.json',{'summary':sums,'primary':cfg['primary'],'primary_success':gate,'primary_comparisons':primary,'comparisons':comparisons,
        'historical_baseline_min_partition_ari':min(r['ari_between_partitions'] for r in baseline),'label_read_utc':label_read_utc,
        'training_completed_utc':complete['completed_utc'],'models':complete['models'],'labels_hashes':labels_hashes,'limitations':cfg['limits']})
    for m in methods:print(m,round(sums[m].get('full',{}).get('v',0),5),round(sums[m]['day']['v'],5),flush=True)
    print('PRIMARY_SUCCESS',gate,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
