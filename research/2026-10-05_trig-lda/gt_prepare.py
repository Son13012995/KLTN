import gt_common as c
import numpy as np,joblib
from scipy import sparse


def interval_row(occurrences,frames,lookup,power=0,shuffle_seed=None):
    words=np.array([lookup[str(o[0])] for o in occurrences]);starts=np.array([o[1] for o in occurrences]);ends=np.array([o[2] for o in occurrences])
    if shuffle_seed is not None:
        perm=np.random.RandomState(shuffle_seed).permutation(len(words));starts,ends=starts[perm],ends[perm]
    if frames<1 or np.any(starts<0) or np.any(ends<starts) or np.any(ends>=frames):raise ValueError('Invalid inclusive frame interval')
    durations=ends-starts+1
    edges=np.linspace(0,frames,4)
    overlap=np.maximum(0,np.minimum(ends[:,None]+1,edges[1:])-np.maximum(starts[:,None],edges[:-1]))
    mass=overlap/durations[:,None]*durations[:,None]**power
    i,j=np.nonzero(mass)
    return sparse.coo_matrix((mass[i,j],(np.zeros(len(i),dtype=int),j*len(lookup)+words[i])),shape=(1,3*len(lookup))).tocsr()


def main():
    c.register();path=c.OUT/'prepared.joblib'
    if path.exists():assert c.sha(path)==c.read(c.OUT/'preparation.json')['sha256'];return
    old=joblib.load(c.WORK/'research/2026-09-23_tssc/outputs/v1/prepared.joblib')
    source=c.read(c.WORK/'research/2026-09-23_tssc/outputs/v1/preparation.json')['cache_hashes']
    lookup={str(w):i for i,w in enumerate(old['words'])};cfg=c.config()
    kinds={'overlap':(0,False),'duration':(1,False),'sqrt_duration':(.5,False),'overlap_shuffle':(0,True),'duration_shuffle':(1,True)}
    rows={key:[] for key in kinds};hashes={};maxerr=0.;durations=[];fullhulls=0;events=0
    for i,m in enumerate(old['metadata']):
        path0=c.WORK/'research/2026-09-07_duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache'/f"{m['clip_id']}.json"
        hashes[m['clip_id']]=c.sha(path0);assert hashes[m['clip_id']]==source[m['clip_id']]
        r=c.read(path0);events+=len(r['occurrences'])
        durations.extend([(o[2]-o[1]+1)/r['frames'] for o in r['occurrences']])
        fullhulls+=sum(o[1]==0 and o[2]==r['frames']-1 for o in r['occurrences'])
        for key,(power,shuffle) in kinds.items():
            row=interval_row(r['occurrences'],r['frames'],lookup,power,cfg['shuffle_seed']+int(m['clip_id'][3:]) if shuffle else None)
            rows[key].append(row)
            if power==0:
                recovered=sum(row[:,j*len(lookup):(j+1)*len(lookup)] for j in range(3))
                err=float(abs((recovered-old['counts'][i]).toarray()).max());maxerr=max(maxerr,err);assert err<1e-9
        assert abs((rows['overlap'][-1]-old['overlap3'][i]).toarray()).max()<1e-12
    kept={k:old[k] for k in ['counts','hard3','words','metadata']}
    kept.update({key:sparse.vstack(value,format='csr') for key,value in rows.items()})
    joblib.dump(kept,path,compress=3)
    c.save(c.OUT/'preparation.json',dict(sha256=c.sha(path),cache_hashes=hashes,max_overlap_mass_error=maxerr,
        matches_previous_overlap3=True,interval_semantics='Hull of selected QSR episodes; inclusive endpoints, not continuous presence of composite graphlet.',
        events=events,full_clip_hulls=fullhulls,duration_fraction_quantiles=np.quantile(durations,[0,.25,.5,.75,1]).tolist(),labels_read=False,created_utc=c.utc()))
    c.save(c.OUT/'splits.json',c.read(c.WORK/'research/2026-09-23_tssc/outputs/v1/splits.json'))
    print('prepared',events,'occurrences, overlap mass error',maxerr,flush=True)


if __name__=='__main__':main()
