"""Separate label-based scoring, paired conditional bootstrap and main gates."""
import adaptive_common as a
from datetime import datetime,timezone
import numpy as np
import joblib
from threadpoolctl import threadpool_limits

import evaluate as e  # adaptive_common places the previous study first on sys.path

def main():
    a.register();complete=a.read(a.OUT/'training_complete.json')
    for path,h in complete['fit_hashes'].items():
        if a.sha(a.OUT/path)!=h:raise ValueError('Fit evidence changed')
    data=joblib.load(a.OUT/'prepared.joblib');meta=data['metadata'];splits=a.read(a.OUT/'splits.json');cfg=a.config()
    predictions={};rows=[];seeds=cfg['seeds'];methods=cfg['methods']+['lda','v7_2017','histogram_medoids','graphlet_dtw','phase3_spectral','pca32']
    prior=np.load(a.WORKSPACE/'_audit/temporal_phases_20261014/assignments.npz')
    for split in splits:
        name=split['name'];test=np.array(split['test'])
        for method in methods:
            if method in ['phase3_spectral','pca32']:
                key='phase3' if method=='phase3_spectral' else method
                predictions[name,method]=prior[f'{name}__{key}'];continue
            predictions[name,method]=[]
            for seed in seeds:
                dest=(a.OUT/'models'/name/f'{method}_{seed}' if method in cfg['methods'] else a.old.model_path(name,method,8,seed))
                fit=a.read(dest/'fit.json')
                for file,h in fit['files'].items():
                    if a.sha(dest/file)!=h:raise ValueError('Fit artifact changed')
                values=np.load(dest/'assignments.npz');np.testing.assert_array_equal(values['test_indices'],test)
                predictions[name,method].append(values['test_clusters'])
    first_read=datetime.now(timezone.utc).isoformat();y,_=e.read_labels(meta)
    for split in splits:
        ids=np.array(split['test'])
        for method in methods:
            for seed,pred in zip(seeds,predictions[split['name'],method]):
                rows.append({'split':split['name'],'method':method,'seed':seed,'clips':len(ids),**e.scores(y[ids],pred)})
    summary={}
    for method in methods:
        summary[method]={}
        for cohort in ['full','heldout_day_macro']:
            values=[]
            for seed in seeds:
                selected=[r for r in rows if r['method']==method and r['seed']==seed and ((r['split']=='full') if cohort=='full' else r['split']!='full')]
                values.append({m:float(np.mean([r[m] for r in selected])) for m in ['v_measure','ari','homogeneity','completeness']})
            summary[method][cohort]={m:e.stats([v[m] for v in values]) for m in values[0]}
    references=['histogram_medoids','graphlet_dtw','uniform_matched','adaptive_shuffled','phase3_spectral','phase3_medoids','fixed3_dtw']
    bs={}
    for j,split in enumerate(splits):
        ids=np.array(split['test']);selected=[meta[i] for i in ids]
        weights,recs=e.bootstrap_weights(selected,cfg['bootstrap_repetitions'],cfg['bootstrap_seed']+j)
        for method in ['adaptive',*references]:bs[split['name'],method]=e.bootstrap_v(y[ids],predictions[split['name'],method],selected,weights,recs)
    comparisons=[]
    for cohort,names in [('full',['full']),('heldout_day_macro',[s['name'] for s in splits if s['name']!='full'])]:
        for ref in references:
            delta=np.mean([bs[name,'adaptive']-bs[name,ref] for name in names],axis=0)
            comparisons.append({'cohort':cohort,'reference':ref,
                'delta_v':summary['adaptive'][cohort]['v_measure']['mean']-summary[ref][cohort]['v_measure']['mean'],
                'lower_95':float(np.quantile(delta,.025)),'upper_95':float(np.quantile(delta,.975))})
    held={r['reference']:r for r in comparisons if r['cohort']=='heldout_day_macro'}
    gates={f'gain_0.01_vs_{r}':held[r]['delta_v']>=.01 for r in ['histogram_medoids','graphlet_dtw']}
    gates.update({f'positive_lower_bound_vs_{r}':held[r]['lower_95']>0 for r in ['histogram_medoids','graphlet_dtw','uniform_matched','adaptive_shuffled']})
    e.write_csv(a.OUT/'runs.csv',rows);e.write_csv(a.OUT/'comparisons.csv',comparisons)
    result={'summary':summary,'comparisons':comparisons,'primary_success_checks':gates,'primary_success':all(gates.values()),
        'label_read_utc':first_read,'training_completed_utc':complete['completed_utc'],'activities':len(set(y)),
        'limitations':cfg['limitations']}
    a.save(a.OUT/'evaluation.json',result)
    print('Primary success:',result['primary_success'])
    for method in methods:print(method,round(summary[method]['full']['v_measure']['mean'],5),round(summary[method]['heldout_day_macro']['v_measure']['mean'],5))

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
