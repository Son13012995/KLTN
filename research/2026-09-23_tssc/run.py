"""Save every prediction before opening activity labels, including inner folds."""
import importlib.util,sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('temporal_core',Path(__file__).with_name('core.py'))
t=importlib.util.module_from_spec(spec);sys.modules['temporal_core']=t;spec.loader.exec_module(t)
c=t.c
import numpy as np, joblib, argparse, time, itertools, hashlib
from scipy import sparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits

def prepare():
    c.register();dest=c.OUT/'prepared.joblib'
    if dest.exists():
        if c.sha(dest)!=c.read(c.OUT/'preparation.json')['sha256']:raise ValueError('Prepared data modified')
        return
    source=c.WORK/'research/2026-09-07_duckworth-reproduction/outputs/author_2017/features.npz'
    z=np.load(source);clips=z['clip_ids'].tolist();words=z['words'].tolist();counts=z['counts']
    meta=c.read(c.WORK/'research/2026-09-28_spectral-validation/outputs/v1/metadata.json')
    if [m['clip_id'] for m in meta]!=clips:raise ValueError('Clip ordering differs')
    manifest=c.read(c.WORK/'research/2026-09-12_classical-sequence/outputs/v1/source_manifest.json')
    lookup={str(w):i for i,w in enumerate(words)}
    raw_specs={s['raw']:(s['bins'],s.get('mode','hard'),None) for s in c.config()['methods'] if s['raw']!='counts' and s['name']!='phase3_shuffle'}
    for seed in c.config()['seeds']:raw_specs[f'shuffle3_{seed}']=(3,'hard',seed)
    rows={name:[] for name in raw_specs};cache_hashes={};maxerr=0
    for i,m in enumerate(meta):
        p=c.WORK/f"research/2026-09-07_duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache/{m['clip_id']}.json"
        digest=c.sha(p)
        if digest!=manifest[m['clip_id']]['interval_cache_sha256']:raise ValueError('Interval cache changed')
        cache_hashes[m['clip_id']]=digest;r=c.read(p)
        salt=int.from_bytes(hashlib.sha256(m['clip_id'].encode()).digest()[:4],'little')
        for name,(bins,mode,seed) in raw_specs.items():
            row=t.phase_row(r['occurrences'],r['frames'],lookup,bins,mode,None if seed is None else (seed+salt)%2**32)
            recovered=sum((row[:,j*len(words):(j+1)*len(words)] for j in range(bins)))
            err=float(np.max(np.abs(recovered.toarray().ravel()-counts[i])))
            if err>1e-8:raise ValueError('Mass conservation failed')
            maxerr=max(maxerr,err);rows[name].append(row)
        if (i+1)%100==0:print(f'prepare {i+1}/{len(meta)}',flush=True)
    data={'counts':sparse.csr_matrix(counts),'metadata':meta,'words':words}
    data.update({k:sparse.vstack(v,format='csr') for k,v in rows.items()})
    joblib.dump(data,dest,compress=3)
    outer=c.read(c.WORK/'research/2026-09-12_classical-sequence/outputs/v1/splits.json')
    days=sorted(set(m['day'] for m in meta));splits=outer.copy()
    for left,right in itertools.combinations(days,2):
        train=[i for i,m in enumerate(meta) if m['day'] not in [left,right]]
        test=[i for i,m in enumerate(meta) if m['day'] in [left,right]]
        splits.append({'name':'inner_'+left+'_'+right,'excluded_days':[left,right],'train':train,'test':test})
    for s in splits[1:]:
        if set(meta[i]['recording'] for i in s['train'])&set(meta[i]['recording'] for i in s['test']):raise ValueError('Recording leakage')
    c.save(c.OUT/'splits.json',splits)
    c.save(c.OUT/'preparation.json',{'sha256':c.sha(dest),'clips':len(meta),'words':len(words),'cache_hashes':cache_hashes,'max_mass_error':maxerr,'labels_read':False,'created_utc':c.utc()})

def task_fn(task):
    split,method=task;dest=c.OUT/'models'/split['name']/method['name']
    if (dest/'fit.json').exists():
        v=c.read(dest/'fit.json')
        if any(c.sha(dest/f)!=h for f,h in v['files'].items()):raise ValueError('Saved artifacts changed')
        return split['name']+'/'+method['name']+' cached'
    started=time.perf_counter();data=joblib.load(c.OUT/'prepared.joblib');tr=np.asarray(split['train']);te=np.asarray(split['test'])
    encoders={};models=[];preds=[];train_preds=[];diag=[]
    with threadpool_limits(limits=1):
        for seed in c.config()['seeds']:
            key=seed if method['name']=='phase3_shuffle' else 0
            if key not in encoders:
                ms=dict(method)
                if key:ms['raw']=f'shuffle3_{seed}'
                enc=t.Encoder(ms).fit(data,tr);x=enc.transform(data,tr);xt=enc.transform(data,te)
                if np.any(np.asarray(x.power(2).sum(axis=1)).ravel()==0):raise ValueError('Unexpected zero train vector; explicit handling required')
                geom=t.spectral_geometry(x) if method['backend']=='spectral' else t.distances(x)
                encoders[key]={'encoder':enc,'train_x':x}
                diag.append(enc.diagnostics(data,te))
            model=t.cluster(x,method,seed,geom);models.append(model)
            train_preds.append(model['labels']);preds.append(model['labels'] if split['name']=='full' else t.predict(model,xt,x))
    dest.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=np.asarray(train_preds),test_clusters=np.asarray(preds))
    joblib.dump({'encoders':encoders,'models':models,'spec':method},dest/'model.joblib',compress=3)
    c.save(dest/'fit.json',{'split':split['name'],'method':method,'seconds':time.perf_counter()-started,'seeds':c.config()['seeds'],
        'diagnostics':diag,'labels_read':False,'completed_utc':c.utc(),'files':{f:c.sha(dest/f) for f in ['assignments.npz','model.joblib']}})
    return f"{split['name']}/{method['name']} {time.perf_counter()-started:.1f}s"

def main(workers):
    prepare();cfg=c.config();tasks=[]
    for split in c.read(c.OUT/'splits.json'):
        for method in cfg['methods']:
            if split['name'].startswith('inner_') and method['name'] not in cfg['nested_candidates']:continue
            tasks.append((split,method))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        fs=[pool.submit(task_fn,t) for t in tasks]
        for i,f in enumerate(as_completed(fs),1):print(f'{i}/{len(tasks)} {f.result()}',flush=True)
    paths=sorted((c.OUT/'models').rglob('fit.json'))
    if len(paths)!=len(tasks):raise ValueError('Incomplete fits')
    c.save(c.OUT/'training_complete.json',{'groups':len(paths),'models':len(paths)*len(cfg['seeds']),'completed_utc':c.utc(),
        'fit_hashes':{str(p.relative_to(c.OUT)):c.sha(p) for p in paths},'labels_read':False})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=3);parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    if args.prepare_only:prepare()
    else:main(args.workers)
