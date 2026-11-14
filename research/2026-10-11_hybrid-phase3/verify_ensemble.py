"""Audit deterministic consensus, strict day exclusion, and all reported joint scores."""
import ensemble as b
import hybrid_common as c
import numpy as np,joblib,csv,importlib.util,sys
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('hybrid_first_verifier',c.ROOT/'verify.py')
v=importlib.util.module_from_spec(loader);sys.modules['hybrid_first_verifier']=v;loader.loader.exec_module(v)


def rows(name):
    with (b.OUT/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))


def main():
    b.register();done=c.read(b.OUT/'training_complete.json');ev=c.read(b.OUT/'evaluation.json');prior=c.read(c.OUT/'verification.json')
    assert prior['evaluation_sha256']==c.sha(c.OUT/'evaluation.json')
    assert ev['label_read_utc']>done['completed_utc']
    data=c.data();meta=data['metadata'];days=np.array([m['day'] for m in meta]);splits=c.read(b.OUT/'splits.json')
    y=np.array([(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
    observed={(r['split'],r['method']):float(r['v']) for r in rows('runs.csv') if r['method'] in {s['name'] for s in b.protocol()['methods']}}
    total=0;assignments=0;error=0.;cache={}
    for name,h in done['fit_hashes'].items():
        fp=b.OUT/name;assert c.sha(fp)==h;fit=c.read(fp);spec=fit['spec'];dest=fp.parent
        assert fit['labels_read'] is False
        for fn,digest in fit['files'].items():assert c.sha(dest/fn)==digest
        artifact=joblib.load(dest/'model.joblib');s=next(s for s in splits if s['name']==fit['split']);tr=np.array(s['train']);te=np.array(s['test'])
        if s['name'] not in cache:
            phase=joblib.load(c.WORK/artifact['source_phase']/'model.joblib');glob=joblib.load(c.WORK/artifact['source_global']/'model.joblib')
            cache[s['name']]=(phase,glob)
        phase,glob=cache[s['name']];pp=np.array([m['labels'] for m in phase['models']]);gp=glob['state']['global_labels']
        labels,diag=b.consolidate(pp,gp,spec);model=artifact['model'];np.testing.assert_array_equal(labels,model['labels'])
        for key in diag:np.testing.assert_array_equal(diag[key],artifact['diagnostics'][key])
        weights=b.a.cd_core.sample_weights(meta,tr,spec['weights']);np.testing.assert_array_equal(weights,model['weights'])
        rebuilt=b.transfer_model(labels,phase['train_x'],spec,weights)
        if 'coefficients' in rebuilt:np.testing.assert_allclose(rebuilt['coefficients'],model['coefficients'],atol=1e-14,rtol=0)
        z=np.load(dest/'assignments.npz');np.testing.assert_array_equal(z['train_indices'],tr);np.testing.assert_array_equal(z['test_indices'],te)
        np.testing.assert_array_equal(z['train_clusters'][0],labels)
        if s['name']=='full':pred=labels
        else:
            assert not set(days[tr])&set(days[te]);assert not {meta[i]['recording'] for i in tr}&{meta[i]['recording'] for i in te}
            for enc in phase['encoders']:np.testing.assert_array_equal(enc.train_indices,tr)
            xt=[enc.transform(data,te) for enc in phase['encoders']];pred=b.predict(model,xt,phase['train_x'],phase['state'])
            single=[enc.transform(data,te[:1]) for enc in phase['encoders']]
            np.testing.assert_array_equal(b.predict(model,single,phase['train_x'],phase['state']),pred[:1])
        np.testing.assert_array_equal(z['test_clusters'][0],pred)
        key=(s['name'],spec['name'])
        if key in observed:
            delta=abs(v.v_score(y[te],pred)-observed[key]);error=max(error,delta);assert delta<1e-12
        total+=1;assignments+=len(pred)
    assert total==done['models']
    # Independently regroup all scores, keeping each day equally weighted in variable-size ensembles.
    runs=rows('runs.csv')
    for method,cohorts in ev['summary'].items():
        for cohort,values in cohorts.items():
            selected=[r for r in runs if r['method']==method and (r['split']=='full')==(cohort=='full')]
            for metric in ['v','ari','ami']:
                mean=np.mean([np.mean([float(r[metric]) for r in selected if r['split']==d]) for d in sorted({r['split'] for r in selected})])
                np.testing.assert_allclose(mean,values[metric],atol=1e-14,rtol=0)
    methods=[s['name'] for s in c.config()['methods']]+[s['name'] for s in b.protocol()['methods']]
    inner=rows('inner_runs.csv');choices=c.read(b.OUT/'nested_selection.json')['decisions']
    for choice in choices:
        means={};trmeans={}
        for method in methods:
            selected=[r for r in inner if r['outer_day']==choice['day'] and r['method']==method]
            assert len(selected)==4 and all(r['validation_day']!=choice['day'] for r in selected)
            means[method]=np.mean([float(r['validation_v']) for r in selected]);trmeans[method]=np.mean([float(r['train_v']) for r in selected])
            np.testing.assert_allclose(means[method],choice['all_inner_day_means'][method],atol=1e-14)
            np.testing.assert_allclose(trmeans[method],choice['all_inner_train_means'][method],atol=1e-14)
        allowed=[m for m in methods if choice['policy']=='nested_joint_day' or trmeans[m]>=trmeans['phase3_baseline']-.005-1e-10]
        best=allowed[0]
        for m in allowed[1:]:
            if means[m]>means[best]+1e-10:best=m
        assert best==choice['chosen'] and choice['uses_outer_labels'] is False
    tests=(c.ROOT/'ensemble_tests.log').read_text(encoding='utf-8');assert 'Ran 4 tests' in tests and '\nOK' in tests
    result={'models_verified':total,'assignments_replayed':assignments,'max_independent_v_error':error,
      'consensus_and_transfer_rebuilt':True,'strict_day_and_recording_disjointness':True,'singleton_predictions_match_batch':True,
      'nested_choices_verified':len(choices),'all_summary_metrics_recomputed':True,'tests_passed':4,
      'training_sha256':c.sha(b.OUT/'training_complete.json'),'evaluation_sha256':c.sha(b.OUT/'evaluation.json'),
      'verifier_sha256':c.sha(__file__),'verified_utc':c.utc()}
    c.save(b.OUT/'verification.json',result);print(result,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
