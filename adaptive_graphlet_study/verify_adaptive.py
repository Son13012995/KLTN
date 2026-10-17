"""Independent numerical checks and replay through persisted public models."""
import adaptive_common as a
from adaptive_core import pool,distance_between
import csv,time
import numpy as np
import joblib
from threadpoolctl import threadpool_limits
from verify import independent_scores
import evaluate as prior_evaluate

def main():
    started=time.perf_counter();a.register();a.old.register()
    complete=a.read(a.OUT/'training_complete.json');data=joblib.load(a.OUT/'prepared.joblib');meta=data['metadata']
    y,_=prior_evaluate.read_labels(meta)
    with (a.OUT/'runs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    scores={(r['split'],r['method'],int(r['seed'])):r for r in rows}
    checked=0;api_predictions=0;max_metric_error=0.;max_distance_error=0.;max_mass_error=0.
    for path,h in complete['fit_hashes'].items():
        fitfile=a.OUT/path
        if a.sha(fitfile)!=h:raise ValueError('Fit changed')
        fit=a.read(fitfile);directory=fitfile.parent
        for file,digest in fit['files'].items():
            if a.sha(directory/file)!=digest:raise ValueError('Model or assignments changed')
        values=np.load(directory/'assignments.npz');tr=values['train_indices'];te=values['test_indices']
        model=joblib.load(directory/'model.joblib')
        n=len(te);sample=np.unique([0,n//2,n-1]);actual=model.predict(data,te[sample])
        np.testing.assert_array_equal(actual,values['test_clusters'][sample]);api_predictions+=len(sample)
        expected=independent_scores(y[te],values['test_clusters']);reported=scores[fit['split'],fit['method'],fit['seed']]
        max_metric_error=max(max_metric_error,max(abs(v-float(reported[k])) for k,v in expected.items()))
        counts=data['phase3'] if fit['method']=='phase3_medoids' else data['counts']
        df=(counts[tr]>0).sum(axis=0);keep=df>=6
        np.testing.assert_array_equal(model.encoder.weighting.keep,keep)
        np.testing.assert_allclose(model.encoder.weighting.idf,np.log(len(tr)/df[keep]),rtol=0,atol=1e-14)
        if fit['split']!='full':
            assert not set(meta[i]['recording'] for i in tr)&set(meta[i]['recording'] for i in te)
        group=fit['method']+(f"_{fit['seed']}" if fit['method']=='adaptive_shuffled' else '')
        cached=np.load(a.OUT/'distances'/fit['split']/group/'distance.npy',mmap_mode='r')
        left,_=model.encoder.transform(data,te[sample[:2]])
        if len(left)==2:
            error=abs(distance_between(*left,static=fit['method']=='phase3_medoids')-cached[te[sample[0]],te[sample[1]]])
            max_distance_error=max(max_distance_error,error)
        checked+=1
    for split in a.read(a.OUT/'splits.json'):
        segments=a.read(a.OUT/'distances'/split['name']/'adaptive'/'segments.json')
        matched=a.read(a.OUT/'distances'/split['name']/'uniform_matched'/'segments.json')
        for i,(row,control) in enumerate(zip(segments,matched)):
            assert row['segments']==control['segments']
            raw=data['windows'][4][i];pooled=pool(raw,row['ends_atomic'])
            error=np.max(np.abs(np.asarray(pooled.sum(axis=0)).ravel()-data['counts'][i]))
            max_mass_error=max(max_mass_error,float(error))
    assert max_metric_error<1e-10 and max_distance_error<1e-10 and max_mass_error<1e-8
    evaluation=a.read(a.OUT/'evaluation.json')
    assert evaluation['training_completed_utc']<evaluation['label_read_utc']
    result={'status':'passed','models_verified':checked,'public_api_predictions_checked':api_predictions,
        'max_independent_metric_error':max_metric_error,'max_scalar_vs_cached_distance_error':max_distance_error,
        'max_mass_reconstruction_error':max_mass_error,'train_only_vocabulary_idf_verified':True,
        'matched_number_of_segments_verified_all_clips_all_splits':True,'original_study_registration_unchanged':True,
        'seconds':time.perf_counter()-started}
    a.save(a.OUT/'verification.json',result);print(result,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
