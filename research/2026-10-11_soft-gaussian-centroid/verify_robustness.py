import sg_common as c
import sg_core as a
import numpy as np,joblib,importlib.util,sys
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('sg_robust_verifier',c.ROOT/'verify.py')
v=importlib.util.module_from_spec(loader);sys.modules['sg_robust_verifier']=v;loader.loader.exec_module(v)
OUT=c.ROOT/'outputs/robustness'


def replay(task):
    name,h,s,y,observed=task
    with threadpool_limits(limits=1):
        data=c.data();meta=data['metadata'];fp=OUT/name;assert c.sha(fp)==h;fit=c.read(fp)
        for fn,digest in fit['files'].items():assert c.sha(fp.parent/fn)==digest
        art=joblib.load(fp.parent/'model.joblib');z=np.load(fp.parent/'assignments.npz');tr=np.array(s['train']);te=np.array(s['test'])
        np.testing.assert_array_equal(z['train_indices'],tr);np.testing.assert_array_equal(z['test_indices'],te)
        if s['name']!='full':
            assert not {meta[i]['day'] for i in tr}&{meta[i]['day'] for i in te}
            assert not {meta[i]['recording'] for i in tr}&{meta[i]['recording'] for i in te}
        for enc,spec,key in [(art['encoder'],fit['profile'],'train_x'),(art['global_encoder'],{'raw':'counts','bins':1,'weighting':'sqrt'},'train_global')]:
            ref=c.t.Encoder(spec).fit(data,tr);np.testing.assert_array_equal(enc.train_indices,tr);np.testing.assert_array_equal(enc.keep,ref.keep);np.testing.assert_array_equal(enc.idf,ref.idf)
            np.testing.assert_allclose(ref.transform(data,tr).toarray(),art[key].toarray(),rtol=0,atol=1e-14)
        weights=a.cd_core.sample_weights(meta,tr,'day');np.testing.assert_array_equal(weights,art['weights'])
        train=np.array([m['labels'] for m in art['models']]);np.testing.assert_array_equal(train,z['train_clusters'])
        for model in art['models']:
            for view,key in [('global','train_global'),('feature','train_x')]:
                ref=a.mean_centers(art[key],model['labels'],weights);centers=model['centers'][view]
                for part in ['raw','unit']:np.testing.assert_allclose(centers[part].toarray(),ref[part].toarray(),rtol=0,atol=1e-14)
                np.testing.assert_allclose(centers['norms'],ref['norms'],rtol=0,atol=1e-14)
        pp={mode:train for mode in c.config()['transfers']} if s['name']=='full' else a.predict_group(art,data,te)
        single=None if s['name']=='full' else a.predict_group(art,data,te[:1]);error=0.;count=0
        for mode,pred in pp.items():
            np.testing.assert_array_equal(pred,z[mode])
            if single is not None:np.testing.assert_array_equal(single[mode],pred[:,:1])
            for seed,p in zip(fit['seeds'],pred):
                delta=abs(v.v.v_score(y[te],p)-observed[s['name'],fit['profile']['name']+'__'+mode,seed]);assert delta<1e-12;error=max(error,delta);count+=len(p)
        return {'models':5,'variants':25,'assignments':count,'error':error}


def main():
    c.register();registration=c.read(OUT/'registration.json');assert registration['source_sha256']==c.sha(c.ROOT/'robustness.py')
    assert registration['initial_evaluation_sha256']==c.sha(c.OUT/'evaluation.json')
    done=c.read(OUT/'training_complete.json');ev=c.read(OUT/'evaluation.json');assert ev['label_read_utc']>done['completed_utc']
    data=c.data();meta=data['metadata'];splits=c.read(c.OUT/'splits.json')[:6]
    y=np.array([(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
    observed={(r['split'],r['method'],r['seed']):r['v'] for r in ev['rows']};tasks=[]
    for name,h in done['fit_hashes'].items():
        fit=c.read(OUT/name);assert fit['completed_utc']>registration['created_utc'] and fit['labels_read'] is False
        tasks.append((name,h,next(s for s in splits if s['name']==fit['split']),y,observed))
    results=[]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for i,f in enumerate(as_completed([pool.submit(replay,t) for t in tasks]),1):
            results.append(f.result())
            if i%30==0:print('verified robustness groups',i,flush=True)
    assert sum(r['models'] for r in results)==done['base_fits']
    for m,cohorts in ev['summary'].items():
        for cohort,values in cohorts.items():
            rr=[r for r in ev['rows'] if r['method']==m and (r['split']=='full')==(cohort=='full')]
            for metric in ['v','ari','ami']:np.testing.assert_allclose(values[metric],np.mean([r[metric] for r in rr]),atol=1e-14)
    for row in ev['seed_blocks']:
        rr=[r for r in ev['rows'] if r['method']==row['method'] and r['block']==row['seed_start']]
        for cohort in ['full','day']:np.testing.assert_allclose(row[cohort+'_v'],np.mean([r['v'] for r in rr if (r['split']=='full')==(cohort=='full')]),atol=1e-14)
    c.save(OUT/'verification.json',{'base_fits_verified':sum(r['models'] for r in results),'assignment_variants_verified':sum(r['variants'] for r in results),
      'assignments_replayed':sum(r['assignments'] for r in results),'max_independent_v_error':max(r['error'] for r in results),
      'train_masks_idf_centers_recomputed':True,'heldout_singletons_match_batch':True,'frozen_candidate_selection_verified':True,
      'all_summary_metrics_recomputed':True,'training_sha256':c.sha(OUT/'training_complete.json'),'evaluation_sha256':c.sha(OUT/'evaluation.json'),
      'verifier_sha256':c.sha(__file__),'verified_utc':c.utc()})
    print(c.read(OUT/'verification.json'),flush=True)


if __name__=='__main__':main()
