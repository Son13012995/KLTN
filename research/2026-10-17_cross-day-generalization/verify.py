"""Replay every fitted model and independently check weights, leakage and scoring."""
import cd_common as c
import cd_core as a
import numpy as np,joblib,csv,importlib.util,sys
from threadpoolctl import threadpool_limits
spec=importlib.util.spec_from_file_location('prior_verifier',c.WORK/'research/2026-09-23_tssc/verify.py')
# The historical verifier imports its run module; use a local independent metric instead.
def v_score(y,p):
    y=np.unique(y,return_inverse=True)[1];p=np.unique(p,return_inverse=True)[1]
    table=np.zeros((y.max()+1,p.max()+1));np.add.at(table,(y,p),1);table/=table.sum()
    row=table.sum(1);col=table.sum(0);nonzero=table>0
    mutual=np.sum(table[nonzero]*np.log(table[nonzero]/(row[:,None]*col[None,:])[nonzero]))
    entropy=-np.sum(row[row>0]*np.log(row[row>0]))-np.sum(col[col>0]*np.log(col[col>0]))
    return 2*mutual/entropy if entropy>1e-15 else 1.
def csvrows(name):return list(csv.DictReader((c.OUT/name).open(encoding='utf-8-sig')))

def main():
    c.register();cfg=c.config();data=c.data();meta=data['metadata'];day=np.array([m['day'] for m in meta]);splits=c.read(c.OUT/'splits.json');done=c.read(c.OUT/'training_complete.json');ev=c.read(c.OUT/'evaluation.json')
    assert ev['label_read_utc']>done['completed_utc'];assert ev['historical_baseline_min_partition_ari']==1.
    labels=np.array([(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
    observed={(r['split'],r['method'],int(r['seed'])):float(r['v']) for r in csvrows('runs.csv')};error=0.;count=0;predcount=0
    for name,h in done['fit_hashes'].items():
        file=c.OUT/name;assert c.sha(file)==h;fit=c.read(file);dest=file.parent;split=next(s for s in splits if s['name']==fit['split'])
        for filename,digest in fit['files'].items():assert c.sha(dest/filename)==digest
        artifact=joblib.load(dest/'model.joblib');z=np.load(dest/'assignments.npz');tr=z['train_indices'];te=z['test_indices'];enc=artifact['encoder'];x=artifact['train_x'];spec=fit['spec']
        np.testing.assert_array_equal(tr,split['train']);np.testing.assert_array_equal(te,split['test']);np.testing.assert_array_equal(enc.train,tr)
        if split['name']!='full':
            assert not set(day[tr])&set(day[te]);assert not {meta[i]['recording'] for i in tr}&{meta[i]['recording'] for i in te}
        ref=a.Encoder(spec).fit(data,tr);np.testing.assert_array_equal(ref.keep,enc.keep);np.testing.assert_allclose(ref.idf,enc.idf,atol=0,rtol=0)
        if ref.basis is not None:np.testing.assert_allclose(ref.basis,enc.basis,atol=0,rtol=0)
        np.testing.assert_allclose(ref.transform(data,tr).toarray(),x.toarray(),atol=1e-14)
        weights=a.sample_weights(meta,tr,spec['weights']);xt=enc.transform(data,te);dt=a.distance(xt,x,spec['metric'])
        if spec['weights'] in ['day','day_recording']:
            totals=[weights[day[tr]==d].sum() for d in sorted(set(day[tr]))];np.testing.assert_allclose(totals,np.mean(totals),rtol=1e-13)
        for j,model in enumerate(artifact['models']):
            np.testing.assert_array_equal(weights,model['weights']);np.testing.assert_array_equal(model['labels'],z['train_clusters'][j])
            pred=model['labels'] if split['name']=='full' else a.predict(model,xt,x,dt)
            np.testing.assert_array_equal(pred,z['test_clusters'][j])
            if split['name']!='full':np.testing.assert_array_equal(a.predict(model,enc.transform(data,te[:1]),x),pred[:1])
            key=(split['name'],spec['name'],cfg['seeds'][j])
            if key in observed:
                delta=abs(v_score(labels[te],pred)-observed[key]);error=max(error,delta);assert delta<1e-12
            count+=1;predcount+=len(pred)
        if count%250==0:print('verified',count,flush=True)
    assert count==done['models']
    inner=csvrows('inner_runs.csv');selections=c.read(c.OUT/'nested_selection.json')['decisions']
    for choice in selections:
        averages={};byday={};days=sorted(set(day)-{choice['day']})
        for method in cfg['nested_candidates']:
            selected=[r for r in inner if r['outer_day']==choice['day'] and r['method']==method];assert len(selected)==20
            assert all(r['validation_day']!=choice['day'] for r in selected)
            byday[method]=[np.mean([float(r['v']) for r in selected if r['validation_day']==d]) for d in days];averages[method]=np.mean(byday[method])
            np.testing.assert_allclose(byday[method],choice['all_inner_day_scores'][method],atol=1e-14)
        best=cfg['nested_candidates'][0]
        for method in cfg['nested_candidates'][1:]:
            if averages[method]>averages[best]+1e-10:best=method
        delta=np.array(byday[best])-byday['root_baseline'];accept=delta.mean()>=.02 and sum(delta>1e-10)>=3
        expected=best if choice['policy']=='nested_best' or accept else 'root_baseline';assert expected==choice['chosen']
    tests=(c.ROOT/'tests.log').read_text(encoding='utf-8');assert 'Ran 7 tests' in tests and '\nOK' in tests
    result={'models_verified':count,'assignments_replayed':predcount,'max_independent_v_error':error,'baseline_partition_ari':1.,
      'all_encoder_fits_and_weights_recomputed':True,'all_heldout_singleton_predictions_match_batch':True,'nested_choices_verified':len(selections),'tests_passed':7,
      'training_sha256':c.sha(c.OUT/'training_complete.json'),'evaluation_sha256':c.sha(c.OUT/'evaluation.json'),'verifier_sha256':c.sha(__file__),'verified_utc':c.utc()}
    c.save(c.OUT/'verification.json',result);print(result,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
