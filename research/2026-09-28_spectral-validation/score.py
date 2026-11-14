"""Post-hoc scoring only; activity labels are read after all unsupervised outputs exist."""
from collections import defaultdict
import csv
import io
from pathlib import Path
import json
import joblib
import numpy as np
from sklearn import metrics
import pipeline as p

def stats(values):
    a=np.asarray(values,dtype=float)
    return {'mean':float(a.mean()),'sd':float(a.std(ddof=1)) if len(a)>1 else 0.,'n':len(a)}

def cluster_scores(truth,pred):
    return {'v_measure':float(metrics.v_measure_score(truth,pred)),
            'ari':float(metrics.adjusted_rand_score(truth,pred)),
            'homogeneity':float(metrics.homogeneity_score(truth,pred)),
            'completeness':float(metrics.completeness_score(truth,pred))}

def write_csv(path,rows):
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=keys);writer.writeheader();writer.writerows(rows)

def robot_score(rows):
    return {'modal_region_accuracy':float(np.mean([r['correct'] for r in rows])),
            'suffix_frame_coverage':float(np.mean([r['frame_coverage'] for r in rows])),
            'fallback_rate':float(np.mean([r.get('fallback',False) for r in rows])),
            'n':len(rows)}

def aggregate_seed_rows(rows,metrics_names):
    grouped=defaultdict(list)
    for row in rows:grouped[(row['method'],row['branch'])].append(row)
    return {f'{method}/{branch}':{k:stats([r[k] for r in rr]) for k in metrics_names}
            for (method,branch),rr in grouped.items()}

def block_interval(rows,reference,metric,seed=20261011,repetitions=2000):
    a=defaultdict(list);b=defaultdict(list);recording={}
    for r in rows:
        a[r['clip_id']].append(r[metric]);recording[r['clip_id']]=r['recording']
    for r in reference:b[r['clip_id']].append(r[metric])
    assert set(a)==set(b)
    blocks=defaultdict(list)
    for clip in sorted(a):blocks[recording[clip]].append(float(np.mean(a[clip])-np.mean(b[clip])))
    totals=np.array([sum(v) for v in blocks.values()]);sizes=np.array([len(v) for v in blocks.values()])
    rng=np.random.RandomState(seed);ids=rng.randint(len(blocks),size=(repetitions,len(blocks)))
    values=totals[ids].sum(axis=1)/sizes[ids].sum(axis=1)
    return {'difference':float(totals.sum()/sizes.sum()),'lower':float(np.quantile(values,.025)),
            'upper':float(np.quantile(values,.975)),'recordings':len(blocks),'repetitions':repetitions,
            'interpretation':'Conditional on these trained models, selected days and previously examined dataset; shared environment/persons may induce further dependence'}

def main():
    p.register();cfg=p.config();out=p.OUT
    predictions=p.read(out/'predictions_unscored.json')
    assert len(predictions)==172*len(cfg['methods'])*len(cfg['seeds'])*2*2
    meta=p.read(out/'metadata.json');clips=[m['clip_id'] for m in meta]
    # Activity labels enter only here, after model and unscored prediction files have been written.
    labels={c:(p.SOURCE/'raw/text'/c/'label.txt').read_text().splitlines()[1] for c in clips}
    observations={c:p.read(out/'observations'/f'{c}.json') for c in clips}
    full=[]
    for method in cfg['methods']:
        for seed in cfg['seeds']:
            model=joblib.load(out/'models/full/all'/f'{method}_{seed}'/'model.joblib')
            full.append(dict(method=method,seed=seed,n=len(clips),fit_seconds=model['fit_seconds'],
                 coverage=float(model['valid'].mean()),**cluster_scores([labels[c] for c in clips],model['assignments'])))
    full_summary={method:{k:stats([r[k] for r in full if r['method']==method])
                   for k in ['v_measure','ari','homogeneity','completeness','fit_seconds','coverage']} for method in cfg['methods']}
    temporal=[];grouped=defaultdict(list)
    for row in predictions:
        if row['domain']=='full':grouped[(row['method'],row['seed'],row['branch'],row['day'])].append(row)
    for (method,seed,branch,day),rr in grouped.items():
        temporal.append(dict(method=method,seed=seed,branch=branch,day=day,n=len(rr),
             fallback_rate=float(np.mean([r['fallback'] for r in rr])),
             **cluster_scores([labels[r['clip_id']] for r in rr],[r['cluster_id'] for r in rr])))
    temporal_seeds=[]
    for method in cfg['methods']:
        for seed in cfg['seeds']:
            for branch in ['frozen','updated']:
                rr=[r for r in temporal if (r['method'],r['seed'],r['branch'])==(method,seed,branch)]
                temporal_seeds.append(dict(method=method,seed=seed,branch=branch,
                    **{k:float(np.average([r[k] for r in rr],weights=[r['n'] for r in rr]))
                       for k in ['v_measure','ari','homogeneity','completeness','fallback_rate']}))
    robot=[]
    for row in predictions:
        if row['domain']!='prefix':continue
        obs=observations[row['clip_id']];region=row['predicted_region']
        robot.append(dict(row,correct=int(region==obs['suffix_modal_region']),
             frame_coverage=float(obs['suffix_region_distribution'][region]),
             truth_region=obs['suffix_modal_region'],changed_region=obs['changed_region']))
        if row['method']=='v7_2017':
            for method,region in [('train_prior',row['prior_region']),('current_region',row['current_region'])]:
                robot.append(dict(row,method=method,predicted_region=region,fallback=False,
                    correct=int(region==obs['suffix_modal_region']),frame_coverage=float(obs['suffix_region_distribution'][region]),
                    truth_region=obs['suffix_modal_region'],changed_region=obs['changed_region']))
    robot_methods=cfg['methods']+['train_prior','current_region']
    robot_seeds=[];robot_days=[];changed_seeds=[]
    for method in robot_methods:
        for seed in cfg['seeds']:
            for branch in ['frozen','updated']:
                rr=[r for r in robot if (r['method'],r['seed'],r['branch'])==(method,seed,branch)]
                robot_seeds.append(dict(method=method,seed=seed,branch=branch,**robot_score(rr)))
                changed=[r for r in rr if r['changed_region']]
                if changed:changed_seeds.append(dict(method=method,seed=seed,branch=branch,**robot_score(changed)))
                for day in cfg['test_days']:
                    robot_days.append(dict(method=method,seed=seed,branch=branch,day=day,**robot_score([r for r in rr if r['day']==day])))
    primary=[r for r in robot if r['method']=='v7_2017' and r['branch']=='updated']
    intervals={}
    for method,branch in [('v7_2017','frozen'),('train_prior','updated'),('current_region','updated'),('pca32_kmeans','updated')]:
        ref=[r for r in robot if r['method']==method and r['branch']==branch]
        intervals[f'vs_{method}/{branch}']={k:block_interval(primary,ref,k) for k in ['correct','frame_coverage']}
    test_clips=[m['clip_id'] for m in meta if m['day'] in cfg['test_days']]
    region_names=observations[test_clips[0]]['region_names']
    distributions=np.array([observations[c]['suffix_region_distribution'] for c in test_clips])
    latency={}
    for method in cfg['methods']:
        rr=[r for r in primary if r['method']==method] if method=='v7_2017' else [r for r in robot if r['method']==method and r['branch']=='updated']
        a=np.array([r['decision_latency_ms'] for r in rr]);latency[method]={'median_ms':float(np.median(a)),'p95_ms':float(np.quantile(a,.95))}
    fits=[p.read(f) for f in sorted((out/'models').rglob('fit.json'))]
    summary={'full_cohort':full_summary,
       'temporal_weighted':aggregate_seed_rows(temporal_seeds,['v_measure','ari','fallback_rate']),
       'robot':aggregate_seed_rows(robot_seeds,['modal_region_accuracy','suffix_frame_coverage','fallback_rate']),
       'robot_changed':aggregate_seed_rows(changed_seeds,['modal_region_accuracy','suffix_frame_coverage','fallback_rate']),
       'robot_paired_recording_bootstrap':intervals,'latency':latency,
       'dataset':{'clips':len(clips),'test_clips':len(test_clips),'test_recordings':len(set(m['recording'] for m in meta if m['clip_id'] in test_clips)),
           'changed_test_clips':sum(observations[c]['changed_region'] for c in test_clips),
           'none_modal_test_clips':sum(observations[c]['suffix_modal_region']==14 for c in test_clips),
           'test_mean_region_distribution':dict(zip(region_names,distributions.mean(axis=0).tolist())),
           'prefix_shorter_than_pose_filter':sum(observations[c]['cut_frame']<11 for c in clips)},
       'execution':{'models':len(fits),'fit_seconds_sum':sum(f['fit_seconds'] for f in fits),
           'training':p.read(out/'training.json'),'preparation':p.read(out/'preparation.json')},
       'scope':cfg['limitations'],'historical_v7_qr_v_measure':0.69794,
       'notes':['No activity names used for robot decision','Robot models fit PREFIX features; full-cohort V uses full-clip features',
                '5NN transfers learned cluster IDs, not true activity labels','Temporal weighted V is mean of per-day V, not pooled cluster IDs',
                'Seed SD is computational variability, not population uncertainty']}
    p.save(out/'summary.json',summary);p.save(out/'full_cohort_runs.json',full)
    p.save(out/'temporal_runs.json',temporal);p.save(out/'robot_runs.json',robot_seeds);p.save(out/'robot_day_runs.json',robot_days)
    p.save(out/'robot_scored_predictions.json',robot)
    write_csv(out/'full_cohort_runs.csv',full);write_csv(out/'temporal_runs.csv',temporal)
    write_csv(out/'robot_runs.csv',robot_seeds);write_csv(out/'robot_day_runs.csv',robot_days)
    write_csv(out/'robot_predictions.csv',[{k:v for k,v in r.items() if not isinstance(v,list)} for r in robot])
    print(json.dumps({'full':full_summary,'robot_primary':summary['robot']['v7_2017/updated'],
          'temporal_primary':summary['temporal_weighted']['v7_2017/updated'],'dataset':summary['dataset']},indent=2))

if __name__=='__main__':main()
