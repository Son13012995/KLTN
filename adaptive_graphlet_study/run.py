"""Fit models without activity labels; resumable frozen experiment."""
import adaptive_common as a
from adaptive_core import AdaptiveEncoder,AdaptiveLearner,distance_matrix
from datetime import datetime,timezone
from concurrent.futures import ProcessPoolExecutor,as_completed
import argparse,time
import numpy as np
import joblib
from threadpoolctl import threadpool_limits
from study import MemoryMonitor

def prepare():
    a.register();path=a.OUT/'prepared.joblib'
    if path.exists():
        if a.sha(path)!=a.read(a.OUT/'preparation.json')['prepared_sha256']:raise ValueError('Prepared data changed')
        return
    data=a.data();data['phase3']=a.phase_counts(data)
    joblib.dump(data,path,compress=3)
    a.save(a.OUT/'preparation.json',{'prepared_sha256':a.sha(path),'clips':len(data['metadata']),
                                   'atomic_windows':sum(x.shape[0] for x in data['windows'][4]),'labels_read':False})
    a.save(a.OUT/'splits.json',a.read(a.old.OUT/'splits.json'))

def group_task(task):
    split,method,shuffle_seed=task
    name=method if shuffle_seed is None else f'{method}_{shuffle_seed}'
    directory=a.OUT/'distances'/split['name']/name
    tr=np.asarray(split['train']);te=np.asarray(split['test']);seeds=[shuffle_seed] if shuffle_seed is not None else a.config()['seeds']
    with threadpool_limits(limits=1),MemoryMonitor() as memory:
        data=joblib.load(a.OUT/'prepared.joblib');tick=time.perf_counter()
        if (directory/'summary.json').exists():
            summary=a.read(directory/'summary.json')
            if a.sha(directory/'distance.npy')!=summary['distance_sha256']:raise ValueError('Distance cache changed')
            if a.sha(directory/'encoded.joblib')!=summary['encoded_sha256']:raise ValueError('Encoder cache changed')
            encoder,sequences=joblib.load(directory/'encoded.joblib');distance=np.load(directory/'distance.npy')
        else:
            encoder=AdaptiveEncoder(method,seeds[0]).fit(data,tr)
            sequences,segments=encoder.transform(data,range(len(data['metadata'])))
            distance=distance_matrix(sequences,method=='phase3_medoids')
            directory.mkdir(parents=True,exist_ok=True)
            np.save(directory/'distance.npy',distance);joblib.dump((encoder,sequences),directory/'encoded.joblib',compress=3)
            a.save(directory/'segments.json',[dict(clip_id=m['clip_id'],**s) for m,s in zip(data['metadata'],segments)])
            a.save(directory/'summary.json',{'method':method,'split':split['name'],'noise_scale_train':encoder.noise_scale,
                'seconds':time.perf_counter()-tick,'mean_segments':float(np.mean([s['segments'] for s in segments])),
                'segments_quantiles':np.quantile([s['segments'] for s in segments],[0,.25,.5,.75,1]).tolist(),
                'distance_sha256':a.sha(directory/'distance.npy'),'encoded_sha256':a.sha(directory/'encoded.joblib'),
                'peak_process_rss_bytes_sampled':memory.peak,'labels_read':False})
        for seed in seeds:
            dest=a.OUT/'models'/split['name']/f'{method}_{seed}'
            if (dest/'fit.json').exists():
                fit=a.read(dest/'fit.json')
                if any(a.sha(dest/f)!=h for f,h in fit['files'].items()):raise ValueError('Saved fit changed')
                continue
            started=time.perf_counter()
            learner=AdaptiveLearner(method,seed).fit(data,tr,encoder,sequences,distance)
            medoids=tr[learner.clusterer.medoid_indices]
            pred=learner.assignments.copy() if split['name']=='full' else distance[np.ix_(te,medoids)].argmin(axis=1)
            dest.mkdir(parents=True,exist_ok=True);joblib.dump(learner,dest/'model.joblib',compress=3)
            np.savez_compressed(dest/'assignments.npz',train_indices=tr,train_clusters=learner.assignments,
                                test_indices=te,test_clusters=pred,medoid_global_indices=medoids)
            a.save(dest/'fit.json',{'method':method,'seed':seed,'split':split['name'],
                'seconds_excluding_shared_distances':time.perf_counter()-started,'model_bytes':(dest/'model.joblib').stat().st_size,
                'peak_process_rss_bytes_sampled':memory.peak,'medoid_clips':learner.medoid_clip_ids,
                'objective':learner.clusterer.objective,'restarts':learner.clusterer.restarts,
                'files':{f:a.sha(dest/f) for f in ['model.joblib','assignments.npz']},'labels_read':False,
                'completed_utc':datetime.now(timezone.utc).isoformat()})
    return f"{split['name']}/{name}"

def main(workers):
    prepare();tasks=[]
    for split in a.read(a.OUT/'splits.json'):
        for method in a.config()['methods']:
            for seed in (a.config()['seeds'] if method=='adaptive_shuffled' else [None]):tasks.append((split,method,seed))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures=[pool.submit(group_task,t) for t in tasks]
        for i,f in enumerate(as_completed(futures),1):print(f'Completed {i}/{len(tasks)}: {f.result()}',flush=True)
    paths=sorted((a.OUT/'models').rglob('fit.json'));expected=6*len(a.config()['methods'])*len(a.config()['seeds'])
    if len(paths)!=expected:raise ValueError('Incomplete fits')
    a.save(a.OUT/'training_complete.json',{'models':len(paths),'completed_utc':datetime.now(timezone.utc).isoformat(),
        'fit_hashes':{str(p.relative_to(a.OUT)):a.sha(p) for p in paths},'labels_read':False})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=2)
    main(parser.parse_args().workers)
