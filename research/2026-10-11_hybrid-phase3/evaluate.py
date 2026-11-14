"""Joint full/day evaluation; all configurations remain the same for both endpoints."""
import hybrid_common as c
import hybrid_core as a
import numpy as np,joblib,csv,importlib.util,sys
from sklearn import metrics
from threadpoolctl import threadpool_limits
es=importlib.util.spec_from_file_location('hybrid_hist_eval',c.WORK/'research/2026-09-12_classical-sequence/evaluate.py')
e=importlib.util.module_from_spec(es);sys.modules['hybrid_hist_eval']=e;es.loader.exec_module(e)
def write_csv(name,rows):
    with (c.OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def score(y,p):return {k:float(fn(y,p)) for k,fn in [('v',metrics.v_measure_score),('ari',metrics.adjusted_rand_score),('ami',metrics.adjusted_mutual_info_score)]}

def main():
    c.register();cfg=c.config();data=c.data();meta=data['metadata'];splits=c.read(c.OUT/'splits.json');outer=splits[:6];methods=[m['name'] for m in cfg['methods']]
    complete=c.read(c.OUT/'training_complete.json');pred={};trainpred={};diagnostics=[]
    for name,h in complete['fit_hashes'].items():
        fp=c.OUT/name;assert c.sha(fp)==h;fit=c.read(fp);dest=fp.parent;split=next(s for s in splits if s['name']==fit['split'])
        for fn,digest in fit['files'].items():assert c.sha(dest/fn)==digest
        z=np.load(dest/'assignments.npz');np.testing.assert_array_equal(z['test_indices'],split['test']);np.testing.assert_array_equal(z['train_indices'],split['train'])
        pred[fit['split'],fit['spec']['name']]=z['test_clusters'];trainpred[fit['split'],fit['spec']['name']]=z['train_clusters']
        if not fit['split'].startswith('inner_'):diagnostics.append({'split':fit['split'],'method':fit['spec']['name'],'seconds_5_seeds':fit['seconds'],'nystrom_reconstruction_error':fit['nystrom_train_operator_reconstruction_error']})
    for method,previous in [('global_root_reference','sqrt_global_medoids'),('global_mix_reference','sqrt_mix25_medoids')]:
        for split in outer:
            dest=c.WORK/'research/2026-09-23_tssc/outputs/v1/models'/split['name']/previous
            fit=c.read(dest/'fit.json')
            for filename,h in fit['files'].items():assert c.sha(dest/filename)==h
            z=np.load(dest/'assignments.npz');np.testing.assert_array_equal(z['test_indices'],split['test']);pred[split['name'],method]=z['test_clusters']
    c.save(c.OUT/'scoring_registration.json',{'source_sha256':c.sha(__file__),'training_sha256':c.sha(c.OUT/'training_complete.json'),'before_label_read_utc':c.utc()})
    label_time=c.utc();y,_=e.read_labels(meta);day=np.array([m['day'] for m in meta]);days=sorted(set(day));selections=[];inner=[]
    for held in days:
        daymean={};trainmean={}
        for method in cfg['nested_candidates']:
            vals=[];trvals=[]
            for val in days:
                if held==val:continue
                name='inner_'+'_'.join(sorted([held,val]));split=next(s for s in splits if s['name']==name);ids=np.array(split['test']);tr=np.array(split['train']);mask=day[ids]==val
                assert all(day[i] not in [held,val] for i in tr)
                for seed,p,tp in zip(cfg['seeds'],pred[name,method],trainpred[name,method]):
                    v=metrics.v_measure_score(y[ids[mask]],p[mask]);tv=metrics.v_measure_score(y[tr],tp);vals.append(v);trvals.append(tv)
                    inner.append({'outer_day':held,'validation_day':val,'method':method,'seed':seed,'validation_v':float(v),'train_v':float(tv)})
            daymean[method]=float(np.mean(vals));trainmean[method]=float(np.mean(trvals))
        threshold=trainmean['phase3_baseline']-.005
        for policy,allowed in [('nested_day',cfg['nested_candidates']),('nested_preserve_phase3',[m for m in cfg['nested_candidates'] if trainmean[m]>=threshold-1e-10])]:
            best=allowed[0]
            for m in allowed[1:]:
                if daymean[m]>daymean[best]+1e-10:best=m
            selections.append({'day':held,'policy':policy,'chosen':best,'inner_day_v':daymean[best],'inner_train_v':trainmean[best],'train_threshold':threshold,'all_inner_day_means':daymean,'all_inner_train_means':trainmean,'uses_outer_labels':False})
            pred[held,policy]=pred[held,best].copy()
    c.save(c.OUT/'nested_selection.json',{'decisions':selections,'saved_before_outer_scoring_utc':c.utc(),'inner_activity_labels_used':True})
    allmethods=methods+['global_root_reference','global_mix_reference','nested_day','nested_preserve_phase3'];rows=[]
    for split in outer:
        ids=np.array(split['test'])
        for method in allmethods:
            if (split['name'],method) not in pred:continue
            for seed,p in zip(cfg['seeds'],pred[split['name'],method]):rows.append({'split':split['name'],'method':method,'seed':seed,'clips':len(ids),**score(y[ids],p)})
    summary={};per_day=[]
    for method in allmethods:
        summary[method]={}
        for cohort in ['full','day']:
            chosen=[r for r in rows if r['method']==method and (r['split']=='full')==(cohort=='full')]
            if not chosen:continue
            summary[method][cohort]={k:float(np.mean([r[k] for r in chosen])) for k in ['v','ari','ami']}
            summary[method][cohort]['v_seed_sd']=float(np.std([np.mean([r['v'] for r in chosen if r['seed']==seed]) for seed in cfg['seeds']],ddof=1))
        for date in days:
            chosen=[r for r in rows if r['method']==method and r['split']==date];per_day.append({'day':date,'method':method,**{k:float(np.mean([r[k] for r in chosen])) for k in ['v','ari','ami']}})
    baseline=[];prior=np.load(c.WORK/'archive/progress-reports/12_BAO_CAO_2026_10_17/_build/temporal_rechecked_assignments.npz')
    for split in outer:
        before=prior[split['name']+'__phase3_spectral']
        for seed,p,q in zip(cfg['seeds'],pred[split['name'],'phase3_baseline'],before):baseline.append({'split':split['name'],'seed':seed,'partition_ari':float(metrics.adjusted_rand_score(p,q))})
    bs={}
    for j,split in enumerate(outer):
        ids=np.array(split['test']);selected=[meta[i] for i in ids];w,recs=e.bootstrap_weights(selected,cfg['bootstrap']['repetitions'],cfg['bootstrap']['seed']+j)
        for method in allmethods:
            if (split['name'],method) in pred:bs[split['name'],method]=e.bootstrap_v(y[ids],pred[split['name'],method],selected,w,recs)
        print('bootstrap',split['name'],flush=True)
    comparisons=[];factor=len(methods)-1
    for method in methods+['nested_day','nested_preserve_phase3']:
        for ref in ['phase3_baseline','global_mix_reference']:
            if method==ref:continue
            for cohort,names in [('full',['full']),('day',days)]:
                if cohort not in summary[method]:continue
                b=np.mean([bs[d,method]-bs[d,ref] for d in names],axis=0)
                comparisons.append({'candidate':method,'reference':ref,'cohort':cohort,'delta_v':summary[method][cohort]['v']-summary[ref][cohort]['v'],
                  'lower95':float(np.quantile(b,.025)),'upper95':float(np.quantile(b,.975)),
                  'two_endpoint_lower97_5':float(np.quantile(b,.0125)),'two_endpoint_upper97_5':float(np.quantile(b,.9875)),
                  'family_adjusted_lower':float(np.quantile(b,.025/factor)),'family_adjusted_upper':float(np.quantile(b,1-.025/factor)),
                  'delta_ari':summary[method][cohort]['ari']-summary[ref][cohort]['ari']})
    primary=[r for r in comparisons if r['candidate']==cfg['primary'] and r['reference']=='phase3_baseline']
    success=all(r['delta_v']>=(.005 if r['cohort']=='full' else .01) and r['two_endpoint_lower97_5']>0 for r in primary)
    points=[]
    for method in methods:
        f=summary[method]['full']['v'];d=summary[method]['day']['v']
        dominated=any(summary[m]['full']['v']>=f-1e-10 and summary[m]['day']['v']>=d-1e-10 and (summary[m]['full']['v']>f+1e-10 or summary[m]['day']['v']>d+1e-10) for m in methods if m!=method)
        points.append({'method':method,'full_v':f,'day_v':d,'delta_full_vs_phase3':f-summary['phase3_baseline']['full']['v'],'delta_day_vs_phase3':d-summary['phase3_baseline']['day']['v'],
          'delta_day_vs_global_mix':d-summary['global_mix_reference']['day']['v'],'pareto':not dominated,
          'both_improve_vs_phase3':f>summary['phase3_baseline']['full']['v']+1e-10 and d>summary['phase3_baseline']['day']['v']+1e-10,
          'both_exceed_best_historical_endpoints':f>summary['phase3_baseline']['full']['v']+1e-10 and d>summary['global_mix_reference']['day']['v']+1e-10})
    for name,values in [('runs.csv',rows),('per_day.csv',per_day),('inner_runs.csv',inner),('comparisons.csv',comparisons),('pareto.csv',points),('baseline_reproduction.csv',baseline),('diagnostics.csv',diagnostics)]:write_csv(name,values)
    c.save(c.OUT/'evaluation.json',{'summary':summary,'comparisons':comparisons,'pareto':points,'primary_comparisons':primary,'primary_success':success,
       'historical_baseline_min_partition_ari':min(r['partition_ari'] for r in baseline),'training_completed_utc':complete['completed_utc'],'label_read_utc':label_time,
       'output_models':complete['models'],'auxiliary_consensus_fits':sum(m.get('fusion')=='consensus' for m in cfg['methods'])*len(splits)*5,'limits':cfg['limits']})
    for point in sorted(points,key=lambda p:-p['day_v']):print(point['method'],round(point['full_v'],5),round(point['day_v'],5),'JOINT',point['both_improve_vs_phase3'],'STRONG',point['both_exceed_best_historical_endpoints'],flush=True)
    print('NESTED',summary['nested_day']['day']['v'],summary['nested_preserve_phase3']['day']['v'],flush=True)
    print('PRIMARY_SUCCESS',success,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
