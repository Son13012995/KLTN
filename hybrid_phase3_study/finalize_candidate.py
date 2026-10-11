"""Refit/export the fixed candidate and stress only random seeds, without retuning."""
import hybrid_common as c
import ensemble as b
from selected_model import PhaseGlobalConsensus
import numpy as np,joblib,time,importlib.util,sys
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('hybrid_score_helpers',c.ROOT/'evaluate.py')
e=importlib.util.module_from_spec(loader);sys.modules['hybrid_score_helpers']=e;loader.loader.exec_module(e)
OUT=c.ROOT/'outputs/frozen_candidate'
BLOCKS=[list(range(start,start+5)) for start in [501,601,701,801,901,1001]]


def task_fn(task):
    s,seeds=task;data=c.data();tick=time.perf_counter();dest=OUT/s['name']/str(seeds[0]);tr=np.array(s['train']);te=np.array(s['test'])
    with threadpool_limits(limits=1):
        model=PhaseGlobalConsensus(seeds).fit(data,tr);pred=model.labels_ if s['name']=='full' else model.predict(data,te)
        if s['name']!='full':np.testing.assert_array_equal(model.predict(data,te[:1]),pred[:1])
        if seeds[0]==501:
            saved=np.load(b.OUT/'models'/s['name']/model.spec['name']/'assignments.npz')
            np.testing.assert_array_equal(saved['train_clusters'][0],model.labels_);np.testing.assert_array_equal(saved['test_clusters'][0],pred)
        dest.mkdir(parents=True,exist_ok=True);joblib.dump(model,dest/'model.joblib',compress=3)
        np.testing.assert_array_equal(joblib.load(dest/'model.joblib').labels_,model.labels_)
        np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=model.labels_,test_clusters=pred)
        c.save(dest/'fit.json',{'split':s['name'],'seeds':seeds,'seconds':time.perf_counter()-tick,'labels_read':False,
          'exact_original_prediction_reproduction':seeds[0]==501,'completed_utc':c.utc(),
          'files':{fn:c.sha(dest/fn) for fn in ['model.joblib','assignments.npz']}})
    return s['name']+'/'+str(seeds[0])


def main():
    b.register();splits=c.read(c.OUT/'splits.json')[:6]
    registration={'source_hashes':{fn:c.sha(c.ROOT/fn) for fn in ['selected_model.py','finalize_candidate.py']},
      'fixed_method':'coassociation0.5_ridge_labels','seed_blocks':BLOCKS,'reason':'Check reproducibility and sensitivity to independent random initializations. No hyperparameters change.',
      'retrospective':True,'original_result_sha256':c.sha(b.OUT/'evaluation.json')}
    p=OUT/'registration.json'
    if p.exists():
        old=c.read(p);old.pop('created_utc');assert old==registration
    else:c.save(p,{**registration,'created_utc':c.utc()})
    with ProcessPoolExecutor(max_workers=3) as pool:
        for f in as_completed([pool.submit(task_fn,(s,seeds)) for s in splits for seeds in BLOCKS]):print(f.result(),flush=True)
    paths=sorted(OUT.rglob('fit.json'));assert len(paths)==36
    c.save(OUT/'training_complete.json',{'completed_utc':c.utc(),'output_models':36,'internal_base_fits':360,
      'fit_hashes':{str(p.relative_to(OUT)):c.sha(p) for p in paths}})
    label_time=c.utc();data=c.data();y,_=e.e.read_labels(data['metadata']);rows=[]
    for fp in paths:
        fit=c.read(fp)
        for fn,h in fit['files'].items():assert c.sha(fp.parent/fn)==h
        z=np.load(fp.parent/'assignments.npz');scores=e.score(y[z['test_indices']],z['test_clusters'])
        rows.append({'split':fit['split'],'seed_start':fit['seeds'][0],'seconds':fit['seconds'],**scores})
    blocks=[]
    for seeds in BLOCKS:
        rr=[r for r in rows if r['seed_start']==seeds[0]]
        blocks.append({'seed_start':seeds[0],'full_v':next(r['v'] for r in rr if r['split']=='full'),
          'day_v':float(np.mean([r['v'] for r in rr if r['split']!='full'])),
          'day_ari':float(np.mean([r['ari'] for r in rr if r['split']!='full']))})
    result={'fixed_method':'coassociation0.5_ridge_labels','rows':rows,'blocks':blocks,'label_read_utc':label_time,
      'all_original_six_splits_reproduced_exactly':True,'extra_blocks_are_not_new_data':True,
      'heldout_singleton_matches_batch':True,'mean_fit_seconds':float(np.mean([r['seconds'] for r in rows]))}
    c.save(OUT/'evaluation.json',result);print(result,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
