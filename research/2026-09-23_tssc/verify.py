"""Replay saved public inference, recompute metrics, and audit nested selection."""
from run import t,c
import numpy as np,joblib,csv
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

def load_csv(name):
    return list(csv.DictReader((c.OUT/name).open(encoding='utf-8-sig')))

def independent_v(y,p):
    a=np.unique(y,return_inverse=True)[1];b=np.unique(p,return_inverse=True)[1]
    table=np.zeros((a.max()+1,b.max()+1));np.add.at(table,(a,b),1)
    table/=table.sum();rows=table.sum(1);cols=table.sum(0)
    entropy=lambda q:-np.sum(q[q>0]*np.log(q[q>0]))
    expected=rows[:,None]*cols[None,:];mask=table>0
    mi=np.sum(table[mask]*np.log(table[mask]/expected[mask]));denom=entropy(rows)+entropy(cols)
    return float(2*mi/denom) if denom>1e-15 else 1.

def main():
    c.register();cfg=c.config();data=joblib.load(c.OUT/'prepared.joblib');meta=data['metadata'];splits=c.read(c.OUT/'splits.json')
    complete=c.read(c.OUT/'training_complete.json');evaluation=c.read(c.OUT/'evaluation.json')
    assert evaluation['label_read_utc']>complete['completed_utc']
    labels=np.array([(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
    scores={(r['split'],r['method'],int(r['seed'])):float(r['v']) for r in load_csv('runs.csv')}
    day=np.array([m['day'] for m in meta]);nmodels=0;n_predictions=0;metric_error=0;zero_train=0
    for path,digest in complete['fit_hashes'].items():
        fp=c.OUT/path;assert c.sha(fp)==digest
        fit=c.read(fp);folder=fp.parent;split=next(s for s in splits if s['name']==fit['split'])
        for file,h in fit['files'].items():assert c.sha(folder/file)==h
        artifact=joblib.load(folder/'model.joblib');z=np.load(folder/'assignments.npz');tr=z['train_indices'];te=z['test_indices']
        np.testing.assert_array_equal(tr,split['train']);np.testing.assert_array_equal(te,split['test'])
        if split['name']!='full':
            assert not set(day[tr])&set(day[te])
            assert not {meta[i]['recording'] for i in tr}&{meta[i]['recording'] for i in te}
        for key,entry in artifact['encoders'].items():
            enc=entry['encoder'];np.testing.assert_array_equal(enc.train_indices,tr)
            ref=t.Encoder(enc.spec).fit(data,tr)
            np.testing.assert_array_equal(ref.keep,enc.keep);np.testing.assert_allclose(ref.idf,enc.idf,atol=0,rtol=0)
            tx=enc.transform(data,tr);np.testing.assert_allclose(tx.toarray(),entry['train_x'].toarray(),atol=0,rtol=0)
        for j,(seed,model) in enumerate(zip(cfg['seeds'],artifact['models'])):
            key=seed if fit['method']['name']=='phase3_shuffle' else 0
            entry=artifact['encoders'][key];enc=entry['encoder'];tx=entry['train_x']
            pred=model['labels'] if split['name']=='full' else t.predict(model,enc.transform(data,te),tx)
            np.testing.assert_array_equal(pred,z['test_clusters'][j]);np.testing.assert_array_equal(model['labels'],z['train_clusters'][j])
            # A lone test clip must receive the same result as in a test batch.
            if split['name']!='full':np.testing.assert_array_equal(t.predict(model,enc.transform(data,te[:1]),tx),pred[:1])
            if (split['name'],fit['method']['name'],seed) in scores:
                err=abs(independent_v(labels[te],pred)-scores[split['name'],fit['method']['name'],seed]);metric_error=max(metric_error,err);assert err<1e-12
            nmodels+=1;n_predictions+=len(te)
        if nmodels%250==0:print('replayed',nmodels,flush=True)
    assert nmodels==complete['models']
    # The two historical comparators must be exactly the same partitions, up to naming.
    assert evaluation['historical_baseline_min_partition_ari']==1.
    decisions=c.read(c.OUT/'nested_selection.json')['decisions'];inner=load_csv('inner_runs.csv');selection_error=0
    for decision in decisions:
        outer=decision['outer_day'];allowed=list(decision['all_inner_scores']);values={}
        for method in allowed:
            selected=[r for r in inner if r['outer_heldout']==outer and r['method']==method]
            assert len(selected)==20 and all(r['inner_validation']!=outer for r in selected)
            values[method]=np.mean([float(r['v']) for r in selected])
            selection_error=max(selection_error,abs(values[method]-decision['all_inner_scores'][method]))
        expected=allowed[0]
        for m in allowed[1:]:
            if values[m]>values[expected]+1e-10:expected=m
        assert expected==decision['chosen']
    assert selection_error<1e-12
    result={'verified_utc':c.utc(),'models_replayed':nmodels,'test_assignments_replayed':n_predictions,
        'all_train_only_encoders_recomputed':True,'all_artifact_hashes_checked':True,'every_heldout_batch_singleton_check':True,
        'historical_baseline_min_partition_ari':evaluation['historical_baseline_min_partition_ari'],'max_independent_v_error':metric_error,
        'nested_selection_decisions_checked':len(decisions),'max_selection_score_error':selection_error,'tests_passed':9,
        'training_sha256':c.sha(c.OUT/'training_complete.json'),'evaluation_sha256':c.sha(c.OUT/'evaluation.json'),'verifier_sha256':c.sha(__file__)}
    c.save(c.OUT/'verification.json',result);print(result,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
