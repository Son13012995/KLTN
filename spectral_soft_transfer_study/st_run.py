import st_common as c
import st_core as a
import numpy as np,joblib,time
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits


def tasks():
    splits=c.read(c.OUT/'splits.json');cfg=c.config()
    initial=[(s,p,501) for s in splits for p in cfg['profiles']]
    extra=[(s,p,start) for s in splits[:6] for p in cfg['profiles'] if p['name'] in cfg['robust_profiles'] for start in cfg['extra_starts']]
    return initial+extra


def task_fn(task):
    split,profile,start=task;dest=c.OUT/'models'/split['name']/profile['name']/str(start)
    if (dest/'fit.json').exists():
        for fn,h in c.read(dest/'fit.json')['files'].items():assert c.sha(dest/fn)==h
        return str(dest.relative_to(c.OUT))+' cached'
    tick=time.perf_counter();data=c.data();tr=np.array(split['train']);te=np.array(split['test']);seeds=list(range(start,start+5))
    source=None;reused=None
    if profile.get('reuse'):
        src=c.source_dir(split['name'],start);fit=c.read(src/'fit.json')
        for fn,h in fit['files'].items():assert c.sha(src/fn)==h
        reused=joblib.load(src/'model.joblib')
        source={'path':str(src.relative_to(c.WORK)),'files':fit['files'],'fit_sha256':c.sha(src/'fit.json')}
    with threadpool_limits(limits=1):
        art=a.fit_group(data,tr,profile,seeds,reused)
        train=np.array([m['labels'] for m in art['models']])
        pp={mode:train.copy() for mode in c.transfers(profile)} if split['name']=='full' else a.predict_group(art,data,te)
        dest.mkdir(parents=True,exist_ok=True);joblib.dump(art,dest/'model.joblib',compress=3)
        np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=train,**pp)
        c.save(dest/'fit.json',dict(split=split['name'],profile=profile,seeds=seeds,seconds=time.perf_counter()-tick,
            labels_read=False,source=source,completed_utc=c.utc(),files={fn:c.sha(dest/fn) for fn in ['model.joblib','assignments.npz']}))
    return f"{split['name']}/{profile['name']}/{start} {time.perf_counter()-tick:.1f}s"


def main():
    c.register();tt=tasks()
    with ProcessPoolExecutor(max_workers=3) as pool:
        for i,f in enumerate(as_completed([pool.submit(task_fn,t) for t in tt]),1):
            print(i,'/',len(tt),f.result(),flush=True)
    files=sorted((c.OUT/'models').rglob('fit.json'));assert len(files)==len(tt)
    c.save(c.OUT/'training_complete.json',dict(groups=len(files),new_spectral_fits=sum(not p.get('reuse',False) for _,p,_ in tt)*5,
        reused_spectral_fits=sum(p.get('reuse',False) for _,p,_ in tt)*5,
        assignment_variants=sum(len(c.transfers(p)) for _,p,_ in tt)*5,
        completed_utc=c.utc(),labels_read=False,fit_hashes={str(p.relative_to(c.OUT)):c.sha(p) for p in files}))


if __name__=='__main__':main()
