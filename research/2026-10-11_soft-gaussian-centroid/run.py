import sg_common as c
import sg_core as a
import numpy as np,joblib,time,argparse
from scipy import sparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits


def prepare():
    c.register();p=c.OUT/'prepared.joblib'
    if p.exists():
        assert c.sha(p)==c.read(c.OUT/'preparation.json')['sha256'];return
    data=c.prior.data();widths=c.config()['sigma'];lookup={str(w):i for i,w in enumerate(data['words'])};rows={w:[] for w in widths};hashes={};maxerr=0.
    source=c.read(c.WORK/'research/2026-09-23_tssc/outputs/v1/preparation.json')['cache_hashes']
    for i,m in enumerate(data['metadata']):
        path=c.WORK/'research/2026-09-07_duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache'/f"{m['clip_id']}.json"
        h=c.sha(path);assert h==source[m['clip_id']];hashes[m['clip_id']]=h;record=c.read(path)
        for w,sigma in widths.items():
            row=a.gaussian_row(record['occurrences'],record['frames'],lookup,sigma)
            recovered=sum(row[:,j*len(lookup):(j+1)*len(lookup)] for j in range(3))
            error=float(abs((recovered-data['counts'][i]).toarray()).max());assert error<1e-9;maxerr=max(maxerr,error);rows[w].append(row)
    kept={k:data[k] for k in ['counts','hard3','soft3','words','metadata']}
    kept.update({f'gauss_{w}':sparse.vstack(v,format='csr') for w,v in rows.items()})
    joblib.dump(kept,p,compress=3);c.save(c.OUT/'preparation.json',{'sha256':c.sha(p),'cache_hashes':hashes,'max_mass_error':maxerr,'labels_read':False,'created_utc':c.utc()})
    c.save(c.OUT/'splits.json',c.read(c.WORK/'research/2026-09-23_tssc/outputs/v1/splits.json'))
    print('Gaussian representations prepared; mass error',maxerr,flush=True)


def task_fn(task):
    split,profile=task;dest=c.OUT/'models'/split['name']/profile['name']
    if (dest/'fit.json').exists():
        fit=c.read(dest/'fit.json')
        for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
        return split['name']+'/'+profile['name']+' cached'
    tick=time.perf_counter();data=c.data();tr=np.array(split['train']);te=np.array(split['test'])
    with threadpool_limits(limits=1):
        artifact=a.fit_group(data,tr,profile,c.config()['seeds']);train=np.array([m['labels'] for m in artifact['models']])
        pred={mode:train.copy() for mode in c.config()['transfers']} if split['name']=='full' else a.predict_group(artifact,data,te)
        dest.mkdir(parents=True,exist_ok=True);joblib.dump(artifact,dest/'model.joblib',compress=3)
        np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=train,**pred)
        c.save(dest/'fit.json',{'split':split['name'],'profile':profile,'seconds':time.perf_counter()-tick,'labels_read':False,'completed_utc':c.utc(),
          'files':{fn:c.sha(dest/fn) for fn in ['model.joblib','assignments.npz']}})
    return f"{split['name']}/{profile['name']} {time.perf_counter()-tick:.1f}s"


def main(workers):
    prepare();splits=c.read(c.OUT/'splits.json');tasks=[(s,p) for s in splits for p in c.config()['profiles']]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,f in enumerate(as_completed([pool.submit(task_fn,t) for t in tasks]),1):print(f'{i}/{len(tasks)} {f.result()}',flush=True)
    files=sorted((c.OUT/'models').rglob('fit.json'));assert len(files)==len(tasks)
    c.save(c.OUT/'training_complete.json',{'groups':len(files),'base_fits':len(files)*5,'assignment_variants':len(files)*5*5,
      'completed_utc':c.utc(),'labels_read':False,'fit_hashes':{str(p.relative_to(c.OUT)):c.sha(p) for p in files}})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=3);main(parser.parse_args().workers)
