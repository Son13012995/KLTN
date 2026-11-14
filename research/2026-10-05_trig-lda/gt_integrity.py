"""Independent scalar interval reconstruction and post-fit optimizer audit."""
import gt_common as c
import numpy as np,joblib,argparse
from scipy import sparse
from threadpoolctl import threadpool_limits


def preparation():
    c.register();data=c.data();manifest=c.read(c.OUT/'preparation.json')
    lookup={str(word):i for i,word in enumerate(data['words'])};v=len(lookup)
    kinds={'overlap':(0,False),'duration':(1,False),'sqrt_duration':(.5,False),
           'overlap_shuffle':(0,True),'duration_shuffle':(1,True)}
    errors={key:0. for key in kinds};events=0;total_mass_errors={key:0. for key in kinds}
    for row,meta in enumerate(data['metadata']):
        path=c.WORK/'research/2026-09-07_duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache'/f"{meta['clip_id']}.json"
        assert c.sha(path)==manifest['cache_hashes'][meta['clip_id']]
        raw=c.read(path);occ=raw['occurrences'];frames=raw['frames'];events+=len(occ)
        counts=np.zeros(v)
        for word,start,end in occ:
            assert 0<=start<=end<frames
            counts[lookup[str(word)]]+=1
        np.testing.assert_array_equal(counts,data['counts'][row].toarray().ravel())
        perm=np.random.RandomState(c.config()['shuffle_seed']+int(meta['clip_id'][3:])).permutation(len(occ))
        for key,(power,shuffle) in kinds.items():
            expected=np.zeros((3,v));mass=0.
            for j,(word,_,_) in enumerate(occ):
                _,start,end=occ[perm[j] if shuffle else j];length=end-start+1
                weight=length**power;mass+=weight
                for phase in range(3):
                    left=max(float(start),phase*frames/3)
                    right=min(float(end)+1,(phase+1)*frames/3)
                    expected[phase,lookup[str(word)]]+=max(0.,right-left)/length*weight
            actual=data[key][row].toarray().reshape(3,v)
            error=float(np.max(abs(expected-actual)));errors[key]=max(errors[key],error)
            np.testing.assert_allclose(expected,actual,rtol=1e-12,atol=1e-9)
            total_mass_errors[key]=max(total_mass_errors[key],abs(float(actual.sum())-mass))
            if power==0:np.testing.assert_allclose(actual.sum(0),counts,rtol=1e-12,atol=1e-10)
    assert events==manifest['events']
    result=dict(clips=len(data['metadata']),events=events,representations=len(kinds),max_entry_errors=errors,
        max_total_mass_errors=total_mass_errors,independent_scalar_implementation=True,labels_read=False,
        source_sha256=c.sha(__file__),prepared_sha256=manifest['sha256'],completed_utc=c.utc())
    c.save(c.OUT/'preparation_verification.json',result);print(result,flush=True)


def convergence():
    from gt_verify import labels,independent_v,independent_objective
    assert (c.OUT/'initial_evaluation.json').exists()
    data=c.data();y=labels(data['metadata']);directory=c.ROOT/'outputs/convergence';rows=[]
    for entry in c.read(directory/'complete.json')['entries']:
        profile=entry['profile'];source=c.OUT/'models/full'/profile/'501/model.joblib'
        assert c.sha(source)==entry['source_artifact_sha256']
        path=directory/profile/'model.joblib';assert c.sha(path)==entry['artifact_sha256']
        art=joblib.load(source);base=art['models'][0];model=joblib.load(path)
        tr=art['encoder'].train_indices;x=art['encoder'].transform(data,tr)
        err=abs(independent_objective(x,model,art['graph'])-model['objective'][-1])
        assert err<1e-6 and np.diff(model['objective']).min()>-1e-6
        for prob in [model['theta'],model['phi']]:
            assert (prob>0).all();np.testing.assert_allclose(prob.sum(1),1,atol=1e-12)
        row=dict(profile=profile,initial_iterations=base['iterations'],final_iterations=model['iterations'],
            converged=model['converged'],initial_v=independent_v(y[tr],base['theta'].argmax(1)),
            final_v=independent_v(y[tr],model['theta'].argmax(1)),independent_objective_error=err,
            changed_assignments=int(np.sum(base['theta'].argmax(1)!=model['theta'].argmax(1))))
        rows.append(row)
    result=dict(rows=rows,seed=501,full_cohort_only=True,does_not_replace_main_budget_results=True,
        source_sha256=c.sha(__file__),completed_utc=c.utc())
    c.save(directory/'evaluation.json',result);print(result,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['preparation','convergence'])
    with threadpool_limits(limits=1):globals()[parser.parse_args().mode]()
