"""Separate scoring, matched controls, nested MAP selection and seed confirmation."""
import gt_common as c
import numpy as np,joblib,importlib.util,sys,csv,argparse
from sklearn import metrics
from threadpoolctl import threadpool_limits
spec=importlib.util.spec_from_file_location('gt_old_evaluation',c.WORK/'research/2026-09-12_classical-sequence/evaluate.py')
e=importlib.util.module_from_spec(spec);sys.modules[spec.name]=e;spec.loader.exec_module(e)


def score(y,p):
    return {k:float(fn(y,p)) for k,fn in [('v',metrics.v_measure_score),('ari',metrics.adjusted_rand_score),('ami',metrics.adjusted_mutual_info_score)]}


def csv_write(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));writer.writeheader();writer.writerows(rows)


def load(extra):
    pred={};train={};fitrows=[];sources={}
    for filename in ['training_complete.json']+(['robustness_complete.json'] if extra else []):
        complete=c.read(c.OUT/filename)
        for name,digest in complete['fit_hashes'].items():
            path=c.OUT/name;assert c.sha(path)==digest;fit=c.read(path)
            for fn,h in fit['files'].items():assert c.sha(path.parent/fn)==h
            z=np.load(path.parent/'assignments.npz');key=(fit['split'],fit['profile']['name'],fit['seeds'][0])
            pred[key]=z['test_clusters'];train[key]=z['train_clusters']
            art=joblib.load(path.parent/'model.joblib')
            for j,m in enumerate(art['models']):
                fitrows.append(dict(split=fit['split'],method=fit['profile']['name'],seed=m['seed'],engine=m['engine'],
                    iterations=m['iterations'],converged=m.get('converged'),actual_optimization=not m['reused_deterministic_optimization'],
                    initial_final_ari=float(metrics.adjusted_rand_score(z['initial_clusters'][j],z['train_clusters'][j])),
                    spectral_final_ari=float(metrics.adjusted_rand_score(z['spectral_clusters'][j],z['train_clusters'][j])),
                    clusters=int(len(set(z['train_clusters'][j]))),
                    objective_gain=float(m['objective'][-1]-m['objective'][0]) if m['engine']=='map' else None,
                    min_objective_step=float(np.diff(m['objective']).min()) if m['engine']=='map' else None,
                    theta_change=m.get('theta_change')))
            sources[str(path.relative_to(c.OUT))]=digest
    return pred,train,fitrows,sources


def summaries(rows):
    result={};perday=[];blocks=[]
    for m in sorted({r['method'] for r in rows}):
        rr=[r for r in rows if r['method']==m];result[m]={}
        for cohort in ['full','day']:
            sub=[r for r in rr if (r['split']=='full')==(cohort=='full')]
            if sub:result[m][cohort]={**{k:float(np.mean([r[k] for r in sub])) for k in ['v','ari','ami']},
                'seed_count':len({r['seed'] for r in sub})}
        for day in sorted({r['split'] for r in rr if r['split']!='full'}):
            sub=[r for r in rr if r['split']==day]
            perday.append(dict(method=m,day=day,**{k:float(np.mean([r[k] for r in sub])) for k in ['v','ari','ami']}))
        for block in sorted({r['block'] for r in rr}):
            sub=[r for r in rr if r['block']==block]
            blocks.append(dict(method=m,block=block,**{cohort+'_v':float(np.mean([r['v'] for r in sub if (r['split']=='full')==(cohort=='full')])) for cohort in ['full','day'] if any((r['split']=='full')==(cohort=='full') for r in sub)}))
    return result,perday,blocks


def main(extra=False):
    c.register();cfg=c.config();pred,train,fitrows,sources=load(extra)
    suffix='confirmation' if extra else 'initial';splits=c.read(c.OUT/'splits.json');outer=splits[:6]
    c.save(c.OUT/f'{suffix}_scoring_registration.json',dict(source_sha256=c.sha(__file__),fit_hashes=sources,created_before_labels_utc=c.utc()))
    data=c.data();meta=data['metadata'];day=np.array([m['day'] for m in meta]);days=sorted(set(day));y,_=e.read_labels(meta)
    methods=[p['name'] for p in cfg['profiles']];mapmethods=[p['name'] for p in cfg['profiles'] if p['engine']=='map']
    decisions=[];innerrows=[]
    if not extra:
        for held in days:
            means={}
            for m in mapmethods:
                values=[]
                for val in days:
                    if val==held:continue
                    name='inner_'+'_'.join(sorted([held,val]));s=next(s for s in splits if s['name']==name)
                    te=np.array(s['test']);mask=day[te]==val
                    assert not set(day[s['train']])&{held,val}
                    value=float(np.mean([metrics.v_measure_score(y[te[mask]],p[mask]) for p in pred[name,m,501]]))
                    values.append(value);innerrows.append(dict(outer_day=held,validation_day=val,method=m,v=value))
                means[m]=float(np.mean(values))
            selected=mapmethods[0]
            for m in mapmethods[1:]:
                if means[m]>means[selected]+1e-10:selected=m
            decisions.append(dict(day=held,chosen=selected,inner_means=means,outer_labels_used=False))
            pred[held,'nested_map',501]=pred[held,selected,501].copy()
        c.save(c.OUT/'nested_selection.json',dict(decisions=decisions,saved_before_outer_scoring_utc=c.utc()))
    # Historical baselines, all using matching seed blocks and test indices.
    baseline_sources={}
    for s in outer:
        for start in [501,601] if extra else [501]:
            src=c.old.source_dir(s['name'],start);fit=c.read(src/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(src/fn)==h
            z=np.load(src/'assignments.npz')
            np.testing.assert_array_equal(z['test_indices'],s['test'])
            baseline_sources[str((src/'fit.json').relative_to(c.WORK))]=c.sha(src/'fit.json')
            pred[s['name'],'spectral_native',start]=z['native']
            pred[s['name'],'spectral_global_mean',start]=z['global_mean']
            src=c.WORK/'research/2026-10-11_soft-gaussian-centroid/outputs'/('v1' if start==501 else 'robustness')/'models'/s['name']/'linear_mix_medoids'
            if start!=501:src=src/str(start)
            fit=c.read(src/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(src/fn)==h
            z=np.load(src/'assignments.npz');np.testing.assert_array_equal(z['test_indices'],s['test'])
            baseline_sources[str((src/'fit.json').relative_to(c.WORK))]=c.sha(src/'fit.json')
            pred[s['name'],'pam_l2',start]=z['feature_l2']
        values=[]
        for seed in cfg['seeds']:
            src=c.WORK/'research/2026-09-12_classical-sequence/outputs/v1/models'/s['name']/f'lda_{seed}'
            fit=c.read(src/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(src/fn)==h
            z=np.load(src/'assignments.npz');np.testing.assert_array_equal(z['test_indices'],s['test'])
            baseline_sources[str((src/'fit.json').relative_to(c.WORK))]=c.sha(src/'fit.json')
            values.append(z['test_clusters'])
        pred[s['name'],'source_gibbs',501]=np.array(values)
    rows=[]
    for s in outer:
        for (split,m,start),pp in pred.items():
            if split!=s['name']:continue
            for j,p in enumerate(pp):rows.append(dict(split=split,method=m,seed=start+j,block=start,**score(y[s['test']],p)))
    summary,perday,blocks=summaries(rows)
    if not extra:
        best_full=max(mapmethods,key=lambda m:summary[m]['full']['v'])
        best_day=max(mapmethods,key=lambda m:summary[m]['day']['v'])
        robust=list(dict.fromkeys(cfg['primary']+[best_full,best_day,'gibbs_joint_random','map_joint_spectral','map_overlap_spectral_r1']))
        c.save(c.OUT/'robustness_plan.json',dict(profiles=robust,best_map_full=best_full,best_map_day=best_day,
            primary=cfg['primary'],matched_controls_added=True,seed_start=601,selected_after_exploration=True,created_utc=c.utc()))
    else:
        plan=c.read(c.OUT/'robustness_plan.json');best_full=plan['best_map_full'];best_day=plan['best_map_day']
    # Fixed, matched ablations. Confidence uses only shared seed blocks for each pair.
    contrasts=[('gibbs_hard_spectral','gibbs_hard_random'),('gibbs_joint_spectral','gibbs_joint_random'),
        ('map_joint_spectral','map_joint_random'),('map_joint_spectral_r1','map_joint_spectral'),
        ('map_joint_spectral_r1','map_joint_random_r1'),('map_overlap_spectral_r1','map_joint_spectral_r1'),
        ('map_duration_spectral_r1','map_overlap_spectral_r1'),
        ('map_duration_spectral_r0','map_overlap_spectral_r0'),
        ('map_sqrt_duration_spectral_r1','map_overlap_spectral_r1'),
        ('map_overlap_spectral_r1','map_overlap_shuffle_spectral_r1'),
        ('map_duration_spectral_r1','map_duration_shuffle_spectral_r1')]
    contrasts += [(m,'source_gibbs') for m in list(dict.fromkeys(cfg['primary']+[best_full,best_day]))]
    contrasts += [(m,'spectral_native') for m in list(dict.fromkeys(cfg['primary']+[best_full,best_day]))]
    contrasts += [(m,'pam_l2') for m in list(dict.fromkeys(cfg['primary']+[best_full,best_day]))]
    if extra:contrasts=[(m,r) for m,r in contrasts if all((s['name'],m,601) in pred and (s['name'],r,601) in pred for s in outer)]
    needed=sorted({m for pair in contrasts for m in pair});bs={};starts=[501,601] if extra else [501]
    for j,s in enumerate(outer):
        te=np.array(s['test']);selected=[meta[i] for i in te];w,recs=e.bootstrap_weights(selected,5000,cfg['bootstrap']['seed']+j)
        for m in needed:
            pp=np.concatenate([pred[s['name'],m,start] for start in starts])
            bs[s['name'],m]=e.bootstrap_v(y[te],pp,selected,w,recs)
        print('bootstrap',suffix,s['name'],flush=True)
    comparisons=[]
    for m,ref in contrasts:
        for cohort,names in [('full',['full']),('day',days)]:
            delta=np.mean([bs[d,m]-bs[d,ref] for d in names],axis=0)
            comparisons.append(dict(candidate=m,reference=ref,cohort=cohort,
                delta_v=summary[m][cohort]['v']-summary[ref][cohort]['v'],
                lower95=float(np.quantile(delta,.025)),upper95=float(np.quantile(delta,.975)),
                lower98_33=float(np.quantile(delta,.05/6)),upper98_33=float(np.quantile(delta,1-.05/6)),
                seed_count=5*len(starts),conditional_fixed_model_interval=True))
    csv_write(c.OUT/f'{suffix}_runs.csv',rows);csv_write(c.OUT/f'{suffix}_fit_diagnostics.csv',fitrows)
    csv_write(c.OUT/f'{suffix}_comparisons.csv',comparisons);csv_write(c.OUT/f'{suffix}_per_day.csv',perday)
    if innerrows:csv_write(c.OUT/'inner_runs.csv',innerrows)
    c.save(c.OUT/f'{suffix}_evaluation.json',dict(summary=summary,per_day=perday,blocks=blocks,comparisons=comparisons,
        best_map_full=best_full,best_map_day=best_day,limits=cfg['limits'],source_gibbs_has_only_initial_five_seeds=True,
        rows_count=len(rows),fit_diagnostics=fitrows,baseline_sources=baseline_sources))
    for m in sorted(summary,key=lambda m:-summary[m]['day']['v']):
        print(m,summary[m].get('full',{}).get('v'),summary[m]['day']['v'],summary[m]['day']['seed_count'],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--extra',action='store_true')
    with threadpool_limits(limits=1):main(parser.parse_args().extra)
