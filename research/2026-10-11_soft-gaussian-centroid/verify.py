"""Replay all assignments, independently check scores, fit masks and Gaussian mass."""
import sg_common as c
import sg_core as a
import numpy as np,joblib,csv,importlib.util,sys
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('sg_independent_metric',c.WORK/'research/2026-10-11_hybrid-phase3/verify.py')
v=importlib.util.module_from_spec(loader);sys.modules['sg_independent_metric']=v;loader.loader.exec_module(v)


def csvrows(name):
    with (c.OUT/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))


def replay(task):
    name,digest,split,y,observed=task
    with threadpool_limits(limits=1):
        data=c.data();meta=data['metadata'];day=np.array([m['day'] for m in meta]);fp=c.OUT/name;assert c.sha(fp)==digest;fit=c.read(fp);profile=fit['profile'];tr=np.array(split['train']);te=np.array(split['test'])
        assert fit['labels_read'] is False
        for fn,h in fit['files'].items():assert c.sha(fp.parent/fn)==h
        art=joblib.load(fp.parent/'model.joblib');z=np.load(fp.parent/'assignments.npz');np.testing.assert_array_equal(z['train_indices'],tr);np.testing.assert_array_equal(z['test_indices'],te)
        if split['name']!='full':
            assert not set(day[tr])&set(day[te])
            assert not {meta[i]['recording'] for i in tr}&{meta[i]['recording'] for i in te}
        for enc,spec,key in [(art['encoder'],profile,'train_x'),(art['global_encoder'],{'raw':'counts','bins':1,'weighting':'sqrt'},'train_global')]:
            np.testing.assert_array_equal(enc.train_indices,tr);ref=c.t.Encoder(spec).fit(data,tr)
            np.testing.assert_array_equal(enc.keep,ref.keep);np.testing.assert_allclose(enc.idf,ref.idf,rtol=0,atol=0)
            np.testing.assert_allclose(enc.transform(data,tr).toarray(),art[key].toarray(),rtol=0,atol=1e-14)
        weights=a.cd_core.sample_weights(meta,tr,'day');np.testing.assert_array_equal(weights,art['weights'])
        sums=[weights[day[tr]==d].sum() for d in sorted(set(day[tr]))];np.testing.assert_allclose(sums,np.mean(sums),rtol=1e-13)
        train=np.array([m['labels'] for m in art['models']]);np.testing.assert_array_equal(train,z['train_clusters'])
        for model in art['models']:
            for view,key in [('global','train_global'),('feature','train_x')]:
                recomputed=a.mean_centers(art[key],model['labels'],weights);centers=model['centers'][view]
                for part in ['raw','unit']:np.testing.assert_allclose(recomputed[part].toarray(),centers[part].toarray(),rtol=0,atol=1e-14)
                np.testing.assert_allclose(centers['norms'],recomputed['norms'],rtol=0,atol=1e-14)
                np.testing.assert_allclose(np.sqrt(np.asarray(centers['unit'].power(2).sum(1)).ravel()),1,atol=1e-13)
                np.testing.assert_allclose(centers['unit'].multiply(centers['norms'][:,None]).toarray(),centers['raw'].toarray(),rtol=0,atol=1e-14)
        pp={mode:train for mode in c.config()['transfers']} if split['name']=='full' else a.predict_group(art,data,te)
        single=None if split['name']=='full' else a.predict_group(art,data,te[:1]);error=0;count=0
        for mode,rows in pp.items():
            np.testing.assert_array_equal(rows,z[mode])
            if single is not None:np.testing.assert_array_equal(single[mode],rows[:,:1])
            for seed,p in zip(c.config()['seeds'],rows):
                key=(split['name'],profile['name']+'__'+mode,seed)
                if key in observed:
                    delta=abs(v.v_score(y[te],p)-observed[key]);assert delta<1e-12;error=max(error,delta)
                count+=len(p)
        return {'models':len(art['models']),'variants':len(art['models'])*5,'assignments':count,'v_error':error}


def main():
    c.register();data=c.data();meta=data['metadata'];prep=c.read(c.OUT/'preparation.json');lookup={str(w):i for i,w in enumerate(data['words'])};masserr=0
    for i,m in enumerate(meta):
        p=c.WORK/'research/2026-09-07_duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache'/f"{m['clip_id']}.json"
        assert c.sha(p)==prep['cache_hashes'][m['clip_id']];source=c.read(p)
        for width,sigma in c.config()['sigma'].items():
            rebuilt=a.gaussian_row(source['occurrences'],source['frames'],lookup,sigma);raw=data[f'gauss_{width}'][i]
            np.testing.assert_allclose(rebuilt.toarray(),raw.toarray(),rtol=0,atol=1e-14)
            err=float(abs((sum(raw[:,j*len(lookup):(j+1)*len(lookup)] for j in range(3))-data['counts'][i]).toarray()).max());assert err<1e-9;masserr=max(masserr,err)
    done=c.read(c.OUT/'training_complete.json');ev=c.read(c.OUT/'evaluation.json');assert ev['label_read_utc']>done['completed_utc'];assert ev['baseline_min_partition_ari']==1.
    y=np.array([(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
    splits=c.read(c.OUT/'splits.json');observed={(r['split'],r['method'],int(r['seed'])):float(r['v']) for r in csvrows('runs.csv')};tasks=[]
    for name,h in done['fit_hashes'].items():
        fit=c.read(c.OUT/name);s=next(s for s in splits if s['name']==fit['split']);tasks.append((name,h,s,y,observed))
    result=[]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for i,f in enumerate(as_completed([pool.submit(replay,t) for t in tasks]),1):
            result.append(f.result())
            if i%40==0:print('verified',i,'/',len(tasks),flush=True)
    assert sum(r['models'] for r in result)==done['base_fits'];assert sum(r['variants'] for r in result)==done['assignment_variants']
    inner=csvrows('inner_runs.csv');choices=c.read(c.OUT/'nested_selection.json')['decisions'];methods=[p['name']+'__'+t for p in c.config()['profiles'] for t in c.config()['transfers']]
    for choice in choices:
        means={};trmeans={}
        for method in methods:
            rr=[r for r in inner if r['outer_day']==choice['day'] and r['method']==method];assert len(rr)==4 and all(r['validation_day']!=choice['day'] for r in rr)
            means[method]=np.mean([float(r['v']) for r in rr]);trmeans[method]=np.mean([float(r['train_v']) for r in rr])
            np.testing.assert_allclose(means[method],choice['all_inner_day_means'][method],atol=1e-14)
            np.testing.assert_allclose(trmeans[method],choice['all_inner_train_means'][method],atol=1e-14)
        threshold=trmeans['hard_legacy_spectral__native']-.005
        allowed=[m for m in methods if choice['policy']=='nested_day' or trmeans[m]>=threshold-1e-10];best=allowed[0]
        for m in allowed[1:]:
            if means[m]>means[best]+1e-10:best=m
        assert best==choice['chosen'] and choice['uses_outer_labels'] is False
    tests=(c.ROOT/'tests.log').read_text(encoding='utf-8');assert 'Ran 7 tests' in tests and '\nOK' in tests
    output={'base_models_verified':sum(r['models'] for r in result),'assignment_variants_verified':sum(r['variants'] for r in result),
      'assignments_replayed':sum(r['assignments'] for r in result),'max_independent_v_error':max(r['v_error'] for r in result),
      'all_gaussian_raw_features_reconstructed':True,'max_occurrence_mass_error':masserr,'train_only_encoders_recomputed':True,
      'all_centers_recomputed_and_unit_length_verified':True,'heldout_singletons_match_batch':True,'historical_partition_ari':1.,
      'nested_choices_verified':len(choices),'tests_passed':7,'training_sha256':c.sha(c.OUT/'training_complete.json'),
      'evaluation_sha256':c.sha(c.OUT/'evaluation.json'),'verifier_sha256':c.sha(__file__),'verified_utc':c.utc()}
    c.save(c.OUT/'verification.json',output);print(output,flush=True)


if __name__=='__main__':main()
