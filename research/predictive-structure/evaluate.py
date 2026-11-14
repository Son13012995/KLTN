"""Independent rescoring of saved real predictions; no fitting or test tuning."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from common import *
import gzip, csv
import numpy as np
from collections import defaultdict
from datetime import datetime,timezone

def rows(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:
        return [_layout_json.loads(line) for line in f]

def rec_values(rs,field='brier'):
    by=defaultdict(list)
    for r in rs:by[r['recording']].append(r[field])
    return {k:float(np.mean(v)) for k,v in by.items()}

def mean_rec(rs,field='brier'):
    d=rec_values(rs,field)
    return float(np.mean(list(d.values()))) if d else None

def robot_metrics(rs):
    by=defaultdict(list)
    for r in rs:by[r['recording']].append(r)
    hits=[];switch_hits=[]
    for group in by.values():
        obj=sum(r['object_mass'] for r in group)
        if obj>0:hits.append(sum(r['object_hit'] for r in group)/obj)
        foreign_mass=foreign_hit=0.
        for r in group:
            y=np.array(r['target_frequency']);y[-1]=0
            if r['current_region']>=0:y[r['current_region']]=0
            foreign_mass+=y.sum()
            if r['choice']<14:foreign_hit+=y[r['choice']]
        if foreign_mass>0:switch_hits.append(foreign_hit/foreign_mass)
    return {'object_accuracy_macro':float(np.mean(hits)) if hits else None,
            'object_eligible_recordings':len(hits),
            'new_object_accuracy_macro':float(np.mean(switch_hits)) if switch_hits else None,
            'new_object_eligible_recordings':len(switch_hits),
            'none_choice_rate_macro':mean_rec(rs,'none_choice'),
            'dominant_region_change_brier':mean_rec([r for r in rs if r['changed']])}

def run():
    cfg=protocol();reg=read(OUT/'registration.json')
    for f,digest in reg['code'].items():assert sha(ROOT/f)==digest,('changed frozen source',f)
    assert sha(CACHE/'data_manifest.json')==reg['data_manifest_sha256']
    summaries=[];profiles={};details=[];cohort=None;checked=0;max_err=0
    seed_cohorts={};row_ids={};gate_checked=0
    for phase in ['development','final']:
        splits=read(OUT/f'{phase}_splits.json');rec_order=splits['stream_recordings']
        split_groups=[set(splits[k]) for k in ['train_recordings','anchor_recordings','audit_recordings','stream_recordings']]
        for i,a in enumerate(split_groups):
            for b in split_groups[i+1:]:assert not a&b
        for method in cfg['methods']:
            for seed in cfg['seeds']:
                folder=OUT/phase/f'{method}_{seed}';summary=read(folder/'summary.json');rs=rows(folder/'predictions.jsonl.gz')
                identity=[(r['id'],r['horizon'],r['valid_target_frames'],r['target_frequency']) for r in rs]
                if phase not in seed_cohorts:
                    seed_cohorts[phase]=identity;regions={}
                    for r in rs:
                        if r['clip'] not in regions:regions[r['clip']]=np.load(CACHE/'clips'/f"{r['clip']}.npz")['regions']
                        observed=regions[r['clip']][r['cut']:r['cut']+r['horizon']]
                        good=observed[observed>=0]
                        assert len(observed)==r['horizon'] and len(good)==r['valid_target_frames']
                        np.testing.assert_array_equal(np.bincount(good,minlength=15)/len(good),r['target_frequency'])
                assert identity==seed_cohorts[phase],('cohort differs',phase,method,seed)
                for r in rs:
                    p=np.array(r['probabilities']);y=np.array(r['target_frequency'])
                    assert np.isfinite(p).all() and p.min()>=0 and abs(p.sum()-1)<1e-8
                    assert r['last_training_recording']<r['recording']
                    computed=float(np.sum(p*p)-2*np.sum(p*y)+1)
                    max_err=max(max_err,abs(computed-r['brier']));assert abs(computed-r['brier'])<1e-12
                    r['brier']=computed;checked+=1
                primary=[r for r in rs if r['horizon']==16 and 'grid' in r['tags']]
                score=mean_rec(primary);assert abs(score-summary['brier'])<1e-12
                summaries.append(summary)
                events=read(folder/'updates.json')
                if method in ('v8','v8_no_guard','v8_no_split','v8_shuffle'):
                    shadows=rows(folder/'candidate_predictions.jsonl.gz')
                    for r in shadows:
                        assert r['last_training_recording']<r['recording']
                        p=np.array(r['probabilities']);y=np.array(r['target_frequency'])
                        assert abs(float(p@p-2*p@y+1)-r['brier'])<1e-12
                    for e in events:
                        if 'validated_through' not in e:continue
                        i=rec_order.index(e['trained_through']);end=rec_order.index(e['validated_through'])
                        assert end-i==5
                        gate=set(rec_order[i+1:end+1])
                        a=[r for r in primary if r['recording'] in gate]
                        b=[r for r in shadows if r['recording'] in gate and r['last_training_recording']==e['trained_through'] and r['horizon']==16 and 'grid' in r['tags']]
                        assert abs(mean_rec(a)-e['active_loss'])<1e-12
                        assert abs(mean_rec(b)-e['candidate_loss'])<1e-12
                        accept=bool(e['enough_recordings'] and e['active_loss']-e['candidate_loss']>=cfg['gate_min_gain'] and (method=='v8_no_guard' or e['anchor_after']-e['anchor_before']<=cfg['max_anchor_deterioration']))
                        assert e['accepted']==accept;gate_checked+=1
                if phase=='final':
                    profiles[(method,seed)]=rec_values(primary)
                    for horizon in cfg['horizons']:
                        for tag in ['grid','prefix_0.25','prefix_0.5','prefix_0.75']:
                            sub=[r for r in rs if r['horizon']==horizon and tag in r['tags']]
                            for day in ['all']+cfg['test_days']:
                                cut=sub if day=='all' else [r for r in sub if r['day']==day]
                                details.append({'method':method,'seed':seed,'horizon':horizon,'tag':tag,'day':day,'recordings':len({r['recording'] for r in cut}),'windows':len(cut),'brier':mean_rec(cut),**robot_metrics(cut)})
    records=sorted(profiles[('v8',101)])
    vectors={m:np.mean([[profiles[(m,s)][r] for r in records] for s in cfg['seeds']],axis=0) for m in cfg['methods']}
    rng=np.random.default_rng(8101);ix=rng.integers(0,len(records),(5000,len(records)))
    def ci(a):return [float(v) for v in np.quantile(a,[.025,.975])]
    aggregate=[]
    for m in cfg['methods']:
        ss=[s for s in summaries if s['phase']=='final' and s['method']==m]
        dd=[d for d in details if d['method']==m and d['horizon']==16 and d['tag']=='grid' and d['day']=='all']
        mean=lambda name:float(np.mean([s[name] for s in ss]))
        aggregate.append({'method':m,'brier':float(vectors[m].mean()),'brier_ci95':ci(vectors[m][ix].mean(axis=1)),
            'seed_brier':[s['brier'] for s in ss],'forgetting':mean('forgetting'),
            'forgetting_per_seed':[s['forgetting'] for s in ss],
            'accepted_updates_per_seed':[s['accepted_updates'] for s in ss],
            'accepted_splits_per_seed':[s['accepted_splits'] for s in ss],
            'final_states_per_seed':[s['states'] for s in ss],
            'wall_seconds_mean':mean('wall_seconds'),'update_seconds_mean':mean('update_seconds'),
            'predict_ms_per_saved_row':1000*mean('prediction_seconds')/mean('predictions'),
            **{k:float(np.mean([d[k] for d in dd])) for k in ['object_accuracy_macro','new_object_accuracy_macro','none_choice_rate_macro','dominant_region_change_brier']}})
    comparisons=[]
    for m in cfg['methods']:
        if m=='v8':continue
        a=vectors[m];b=vectors['v8'];boot_a=a[ix].mean(axis=1);boot_b=b[ix].mean(axis=1)
        comparisons.append({'comparator':m,'brier_gain':float((a-b).mean()),'gain_ci95':ci((a-b)[ix].mean(axis=1)),
          'relative_gain':float(1-b.mean()/a.mean()),'relative_gain_ci95':ci(1-boot_b/boot_a)})
    strongest=read(OUT/'baseline_selection.json')['selected'];comparison={r['comparator']:r for r in comparisons};v8=next(a for a in aggregate if a['method']=='v8')
    verdict={'gain_5pct_vs_frozen':comparison['v8_frozen']['relative_gain']>=.05,
             'gain_5pct_vs_selected_baseline':comparison[strongest]['relative_gain']>=.05,
             'forgetting_at_most_001_mean':v8['forgetting']<=.01,
             'forgetting_at_most_001_every_seed':max(v8['forgetting_per_seed'])<=.01,
             'accepted_split_at_least_one':sum(v8['accepted_splits_per_seed'])>0,
             'better_than_decoder_only':comparison['decoder_only']['brier_gain']>0,
             'better_than_no_split':comparison['v8_no_split']['brier_gain']>0}
    result={'evaluated_utc':datetime.now(timezone.utc).isoformat(),'selected_baseline':strongest,'recordings':len(records),
      'bootstrap':{'unit':'recording; paired methods; average five seeds within each recording before resampling','draws':5000,'seed':8101,'interval':'percentile 95%; retrospective finite-recording uncertainty, not independent seed replications'},
      'aggregate':aggregate,'comparisons':comparisons,'verdict':verdict,
      'verification':{'runs':len(summaries),'saved_active_predictions_rescored':checked,'maximum_brier_discrepancy':max_err,'gates_recomputed':gate_checked,'cohorts_identical':True,'recording_splits_disjoint':True,'frozen_source_hashes_match':True,'past_training_watermarks_verified':True,'saved_targets_recomputed_from_region_cache':True},
      'metric_definitions':{'brier':'Mean expected one-hot multiclass Brier across valid future observations, windows within recording then recordings; h16 grid primary. Range 0..2.',
        'object_accuracy_macro':'Per recording sum target mass on chosen object / sum mass on any of 14 objects, then average eligible recordings. Choosing none earns zero. Observations may belong to overlapping windows.',
        'new_object_accuracy_macro':'Same ratio restricted to future object mass different from current region; excludes none. Average eligible recordings.',
        'none_choice_rate_macro':'Fraction of windows whose argmax is none, recording macro; an abstention proxy, no calibrated reject option.',
        'dominant_region_change_brier':'Brier where dominant future region differs from region at cut; macro over recordings with such windows.',
        'predict_ms_per_saved_row':'Batch prediction plus record assembly time / saved horizon rows; excludes extraction and shadow candidate predictions; not live end-to-end latency.',
        'forgetting':'Final independent held-out audit Brier minus initial audit Brier, macro by recording. Positive is deterioration.'}}
    save(OUT/'evaluation.json',result);save(OUT/'stratified_metrics.json',details);save(OUT/'all_summaries.json',summaries)
    for name,rr in [('results',aggregate),('comparisons',comparisons),('stratified_metrics',details)]:
        with (OUT/f'{name}.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rr[0]));writer.writeheader();writer.writerows(rr)
    print(json.dumps({'verification':result['verification'],'verdict':verdict,'v8':v8,'comparisons':[c for c in comparisons if c['comparator'] in [strongest,'v8_frozen','decoder_only','v8_no_split']]},indent=2))

if __name__=='__main__':run()
