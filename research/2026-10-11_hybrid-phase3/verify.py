"""Replay held-out predictions and audit both endpoints of the same joint model."""
import hybrid_common as c
import hybrid_core as a
import numpy as np, joblib, csv
from concurrent.futures import ProcessPoolExecutor, as_completed
from threadpoolctl import threadpool_limits


def v_score(y,p):
    y=np.unique(y,return_inverse=True)[1];p=np.unique(p,return_inverse=True)[1]
    table=np.zeros((y.max()+1,p.max()+1));np.add.at(table,(y,p),1);table/=table.sum()
    row=table.sum(1);col=table.sum(0);nz=table>0
    mutual=np.sum(table[nz]*np.log(table[nz]/(row[:,None]*col[None,:])[nz]))
    entropy=-np.sum(row[row>0]*np.log(row[row>0]))-np.sum(col[col>0]*np.log(col[col>0]))
    return 2*mutual/entropy if entropy>1e-15 else 1.


def csvrows(name):
    with (c.OUT/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))


def replay(task):
    name,h,split,observed,labels=task
    with threadpool_limits(limits=1):
        data=c.data();meta=data['metadata'];day=np.array([m['day'] for m in meta]);file=c.OUT/name
        assert c.sha(file)==h;fit=c.read(file);dest=file.parent;spec=fit['spec']
        assert fit['labels_read'] is False
        for fn,digest in fit['files'].items():assert c.sha(dest/fn)==digest
        artifact=joblib.load(dest/'model.joblib');z=np.load(dest/'assignments.npz');tr=z['train_indices'];te=z['test_indices']
        np.testing.assert_array_equal(tr,split['train']);np.testing.assert_array_equal(te,split['test'])
        if split['name']!='full':
            assert not set(day[tr])&set(day[te])
            assert not {meta[i]['recording'] for i in tr}&{meta[i]['recording'] for i in te}
        encoders=artifact['encoders'];x=artifact['train_x'];state=artifact['state']
        for enc,ref,view in zip(encoders,a.fit_encoders(data,tr),x):
            np.testing.assert_array_equal(enc.train_indices,tr)
            np.testing.assert_array_equal(ref.keep,enc.keep)
            np.testing.assert_array_equal(ref.idf,enc.idf)
            np.testing.assert_allclose(ref.transform(data,tr).toarray(),view.toarray(),atol=1e-14,rtol=0)
        weights=a.cd_core.sample_weights(meta,tr,spec.get('weights','clip'))
        if spec.get('weights')=='day':
            totals=[weights[day[tr]==d].sum() for d in sorted(set(day[tr]))]
            np.testing.assert_allclose(totals,np.mean(totals),rtol=1e-13)
        train_extension=a.nystrom(state['graph'],state['embedding'],state['eigenvalues'])
        nystrom_error=float(abs(train_extension-state['embedding']).max());assert nystrom_error<1e-9
        xt=[enc.transform(data,te) for enc in encoders];query=a.query_state(xt,x,state,spec)
        single=[enc.transform(data,te[:1]) for enc in encoders];error=0.;predcount=0
        for j,model in enumerate(artifact['models']):
            np.testing.assert_array_equal(model['weights'],weights)
            np.testing.assert_array_equal(model['labels'],z['train_clusters'][j]);assert model['spec']==spec
            pred=model['labels'] if split['name']=='full' else a.predict(model,xt,x,state,query)
            np.testing.assert_array_equal(pred,z['test_clusters'][j])
            if split['name']!='full':np.testing.assert_array_equal(a.predict(model,single,x,state),pred[:1])
            if split['name'] in observed:
                delta=abs(v_score(labels[te],pred)-observed[split['name'],spec['name'],model['seed']]);error=max(error,delta);assert delta<1e-12
            predcount+=len(pred)
        # Auxiliary consensus models assign both train and test using their own saved medoids.
        if spec['fusion']=='consensus':
            d=np.clip(1-(x[1]@x[1].T).toarray(),0,2);np.fill_diagonal(d,0)
            for medoids,p in zip(state['global_medoids'],state['global_labels']):np.testing.assert_array_equal(d[:,medoids].argmin(1),p)
        return {'models':len(artifact['models']),'assignments':predcount,'v_error':error,'nystrom_error':nystrom_error}


def main():
    c.register();cfg=c.config();data=c.data();meta=data['metadata'];day=np.array([m['day'] for m in meta]);splits=c.read(c.OUT/'splits.json')
    done=c.read(c.OUT/'training_complete.json');ev=c.read(c.OUT/'evaluation.json')
    assert ev['label_read_utc']>done['completed_utc'];assert ev['historical_baseline_min_partition_ari']==1.
    labels=np.array([(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
    observed={(r['split'],r['method'],int(r['seed'])):float(r['v']) for r in csvrows('runs.csv')}
    # A set of split names lives alongside tuple keys solely to avoid scoring unreported inner cohorts.
    observed.update({r['split']:True for r in csvrows('runs.csv')})
    tasks=[]
    for name,h in done['fit_hashes'].items():
        fit=c.read(c.OUT/name);split=next(s for s in splits if s['name']==fit['split']);tasks.append((name,h,split,observed,labels))
    results=[]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for i,f in enumerate(as_completed([pool.submit(replay,t) for t in tasks]),1):
            results.append(f.result())
            if i%50==0:print('verified groups',i,'/',len(tasks),flush=True)
    assert sum(r['models'] for r in results)==done['models']
    inner=csvrows('inner_runs.csv');choices=c.read(c.OUT/'nested_selection.json')['decisions']
    for choice in choices:
        means={};trmeans={}
        for method in cfg['nested_candidates']:
            selected=[r for r in inner if r['outer_day']==choice['day'] and r['method']==method]
            assert len(selected)==20 and all(r['validation_day']!=choice['day'] for r in selected)
            means[method]=np.mean([float(r['validation_v']) for r in selected]);trmeans[method]=np.mean([float(r['train_v']) for r in selected])
            np.testing.assert_allclose(means[method],choice['all_inner_day_means'][method],atol=1e-14)
            np.testing.assert_allclose(trmeans[method],choice['all_inner_train_means'][method],atol=1e-14)
        threshold=trmeans['phase3_baseline']-.005
        allowed=[m for m in cfg['nested_candidates'] if choice['policy']=='nested_day' or trmeans[m]>=threshold-1e-10]
        best=allowed[0]
        for m in allowed[1:]:
            if means[m]>means[best]+1e-10:best=m
        assert best==choice['chosen'];assert choice['uses_outer_labels'] is False
        np.testing.assert_allclose(threshold,choice['train_threshold'],atol=1e-14)
    tests=(c.ROOT/'tests.log').read_text(encoding='utf-8');assert 'Ran 7 tests' in tests and '\nOK' in tests
    result={'models_verified':sum(r['models'] for r in results),'assignments_replayed':sum(r['assignments'] for r in results),
      'max_independent_v_error':max(r['v_error'] for r in results),'max_nystrom_reconstruction_error':max(r['nystrom_error'] for r in results),
      'baseline_partition_ari':1.,'encoder_fits_weights_and_consensus_assignments_recomputed':True,'heldout_singleton_predictions_match_batch':True,
      'nested_choices_verified':len(choices),'tests_passed':7,'training_sha256':c.sha(c.OUT/'training_complete.json'),
      'evaluation_sha256':c.sha(c.OUT/'evaluation.json'),'verifier_sha256':c.sha(__file__),'verified_utc':c.utc()}
    c.save(c.OUT/'verification.json',result);print(result,flush=True)


if __name__=='__main__':main()
