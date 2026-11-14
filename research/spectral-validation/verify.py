"""Independent result checks and real-data counterfactual leakage checks."""
from collections import defaultdict
import io
import json
from pathlib import Path
from unittest.mock import patch
import joblib
import numpy as np
from sklearn import metrics
import pipeline as p

def main():
    p.register();out=p.OUT;cfg=p.config();meta=p.read(out/'metadata.json');clips=[r['clip_id'] for r in meta]
    pred=p.read(out/'predictions_unscored.json');full=p.read(out/'full_cohort_runs.json')
    temporal=p.read(out/'temporal_runs.json');summary=p.read(out/'summary.json')
    labels={c:(p.SOURCE/'raw/text'/c/'label.txt').read_text().splitlines()[1] for c in clips}
    checks={};seen=set()
    for row in pred:
        key=tuple(row[k] for k in ['domain','method','seed','branch','clip_id'])
        assert key not in seen;seen.add(key)
    assert len(seen)==172*5*5*2*2;checks['complete_unique_predictions']=len(seen)
    bykey={tuple(r[k] for k in ['domain','method','seed','branch','clip_id']):r for r in pred}
    first=[m['clip_id'] for m in meta if m['day']==cfg['test_days'][0]]
    for domain in ['full','prefix']:
        for method in cfg['methods']:
            for seed in cfg['seeds']:
                for c in first:
                    a=bykey[(domain,method,seed,'frozen',c)];b=bykey[(domain,method,seed,'updated',c)]
                    for key in ['model_id','cluster_id','fallback']+(['predicted_region','region_probabilities'] if domain=='prefix' else []):assert a[key]==b[key]
    checks['first_day_frozen_updated_identical']=True
    for s in p.read(out/'splits.json'):
        train=[meta[i] for i in s['train_indices']];test=[meta[i] for i in s['test_indices']]
        assert max(r['day'] for r in train)<s['day'];assert not set(r['recording'] for r in train)&set(r['recording'] for r in test)
    checks['chronology_recording_disjoint']=True
    for r in full:
        m=joblib.load(out/'models/full/all'/f"{r['method']}_{r['seed']}"/'model.joblib')
        y=[labels[c] for c in m['train_clip_ids']]
        np.testing.assert_allclose(metrics.v_measure_score(y,m['assignments']),r['v_measure'],atol=1e-12)
        np.testing.assert_allclose(metrics.adjusted_rand_score(y,m['assignments']),r['ari'],atol=1e-12)
    for r in temporal:
        rr=[x for x in pred if x['domain']=='full' and all(x[k]==r[k] for k in ['method','seed','branch','day'])]
        y=[labels[x['clip_id']] for x in rr];a=[x['cluster_id'] for x in rr]
        np.testing.assert_allclose(metrics.v_measure_score(y,a),r['v_measure'],atol=1e-12)
        np.testing.assert_allclose(metrics.adjusted_rand_score(y,a),r['ari'],atol=1e-12)
    checks['clustering_metrics_recomputed']={'full':len(full),'temporal':len(temporal)}
    robot=p.read(out/'robot_scored_predictions.json');cache={c:p.read(out/'observations'/f'{c}.json') for c in clips}
    for row in robot:
        o=cache[row['clip_id']];region=row['predicted_region']
        assert row['correct']==int(region==o['suffix_modal_region'])
        np.testing.assert_allclose(row['frame_coverage'],o['suffix_region_distribution'][region],atol=1e-12)
    for key,value in summary['robot'].items():
        method,branch=key.split('/');rr=[r for r in robot if r['method']==method and r['branch']==branch]
        np.testing.assert_allclose(np.mean([r['correct'] for r in rr]),value['modal_region_accuracy']['mean'],atol=1e-12)
        np.testing.assert_allclose(np.mean([r['frame_coverage'] for r in rr]),value['suffix_frame_coverage']['mean'],atol=1e-12)
    checks['robot_predictions_recomputed']=len(robot)
    original_open=Path.open
    def poisoned_open(path,*args,**kwargs):
        if path.name=='label.txt':
            with original_open(path,encoding='utf-8') as f:recording=f.readline()
            return io.StringIO(recording+'POISONED_ACTIVITY_LABEL\n')
        return original_open(path,*args,**kwargs)
    with patch.object(Path,'open',poisoned_open):assert p.metadata(clips)==meta
    checks['metadata_independent_of_label_line']=True
    def no_label_access(path,*args,**kwargs):
        if path.name=='label.txt':raise AssertionError('Activity label opened during learning/prediction')
        return original_open(path,*args,**kwargs)
    splits=p.read(out/'splits.json');initial=np.array(splits[0]['train_indices']);added=np.array(splits[0]['test_indices']);test=np.array(splits[1]['test_indices'])
    replay=[]
    for domain in ['full','prefix']:
        counts,cc=p.load_domain(domain);regions=np.asarray([cache[c]['suffix_region_distribution'] for c in cc]) if domain=='prefix' else None
        with patch.object(Path,'open',no_label_access):
            learner=p.BatchLearner('v7_2017',101,cfg).fit(counts[initial],[cc[i] for i in initial],None if regions is None else regions[initial])
            before=learner.model['model_id']
            learner.update(counts[added],[cc[i] for i in added],None if regions is None else regions[added])
            replay_predictions=learner.predict(counts[test])
        saved=joblib.load(out/'models'/domain/splits[1]['day']/'v7_2017_101/model.joblib')
        # Update API preserves arrival order; stored independent fits use original clip order.
        # Refit on the same sorted original order checks exact cached model reproducibility.
        tr=np.array(splits[1]['train_indices'])
        with patch.object(Path,'open',no_label_access):
            repeated=p.train_model(counts[tr],[cc[i] for i in tr],'v7_2017',101,cfg,None if regions is None else regions[tr])
            repeated_predictions=p.predict(repeated,counts[test])
        assert metrics.adjusted_rand_score(saved['assignments'],repeated['assignments'])==1
        expected=p.predict(saved,counts[test]);np.testing.assert_array_equal(expected['assignments'],repeated_predictions['assignments'])
        if domain=='prefix':np.testing.assert_array_equal(expected['regions'],repeated_predictions['regions'])
        replay.append({'domain':domain,'initial_n':len(initial),'updated_n':len(learner.model['train_clip_ids']),
                       'model_id_changed':before!=learner.model['model_id'],'exact_saved_refit_partition':True})
    checks['real_data_label_blocked_fit_predict_update']=replay
    objects=p.read(p.SOURCE/'raw/objects.json')['objects'];source_cfg=p.read(p.SOURCE/'configs/author_2017.json')
    future_checks=[]
    last_day_clip=next(m['clip_id'] for m in meta if m['day']==cfg['test_days'][-1])
    for c in ['vid1',first[-1],last_day_clip]:
        obs=p.load_clip(p.SOURCE/'raw/text'/c);a,cut=p.prefix_histogram(obs,objects,source_cfg)
        modified=(obs[0].copy(),{k:v.copy() for k,v in obs[1].items()},obs[2].copy(),obs[3].copy())
        for arr in [modified[0],*modified[1].values(),modified[2],modified[3]]:arr[cut:]+=1234.5
        b,_=p.prefix_histogram(modified,objects,source_cfg)
        assert a['histogram']==b['histogram']==cache[c]['prefix']['histogram']
        assert a['observation_arrays_sha256']==b['observation_arrays_sha256']
        future_checks.append(c)
    checks['suffix_changes_do_not_change_prefix_features']=future_checks
    for domain in ['full','prefix']:
        counts,cc=p.load_domain(domain)
        for s in splits:
            tr=np.array(s['train_indices']);keep,idf=p.fit_weighting(counts[tr],cfg['minimum_document_frequency'])
            for method in cfg['methods']:
                model=joblib.load(out/'models'/domain/s['day']/f'{method}_101/model.joblib')
                np.testing.assert_array_equal(keep,model['keep']);np.testing.assert_allclose(idf,model['idf'])
    checks['train_only_df_idf_verified']=True
    profile_checks=0
    for file in sorted((out/'models/prefix').rglob('model.joblib')):
        model=joblib.load(file)
        target=np.array([cache[c]['suffix_region_distribution'] for c in model['train_clip_ids']])
        np.testing.assert_allclose(target.mean(axis=0),model['region_prior'],atol=1e-12)
        for cluster,probability in model['cluster_region_probabilities'].items():
            np.testing.assert_allclose(target[model['assignments']==cluster].mean(axis=0),probability,atol=1e-12)
        profile_checks+=1
    checks['robot_cluster_profiles_recomputed_from_train_only']=profile_checks
    p.save(out/'verification.json',{'passed':True,'checks':checks})
    # Scope the manifest to study sources and experiment outputs, not renderer dependencies.
    candidates=list(p.ROOT.glob('*'))+list(out.rglob('*'))
    manifest={str(f.relative_to(p.ROOT)).replace('\\','/'):p.sha(f) for f in candidates
              if f.is_file() and f.suffix in ['.py','.json','.npz','.joblib','.csv'] and f.name!='evidence_manifest.json'}
    p.save(out/'evidence_manifest.json',manifest)
    print(json.dumps({'passed':True,'checks':checks,'hashed_artifacts':len(manifest)},indent=2))

if __name__=='__main__':main()
