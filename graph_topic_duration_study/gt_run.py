import gt_common as c
import gt_core as a
import gt_prepare
import numpy as np,joblib,time,argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits


def task_fn(task):
    split,profile,start=task;dest=c.OUT/'models'/split['name']/profile['name']/str(start)
    if (dest/'fit.json').exists():
        for fn,h in c.read(dest/'fit.json')['files'].items():assert c.sha(dest/fn)==h
        return f"{split['name']}/{profile['name']}/{start} cached"
    tick=time.perf_counter();data=c.data();tr=np.array(split['train']);te=np.array(split['test']);seeds=list(range(start,start+5))
    src=c.old.source_dir(split['name'],start);fit=c.read(src/'fit.json')
    for fn,h in fit['files'].items():assert c.sha(src/fn)==h
    source=np.load(src/'assignments.npz');np.testing.assert_array_equal(source['train_indices'],tr)
    reuse=None
    if start!=501 and profile['engine']=='map' and profile['init']=='spectral':
        initial=dest.parent/'501';oldfit=c.read(initial/'fit.json')
        for fn,h in oldfit['files'].items():assert c.sha(initial/fn)==h
        reuse=joblib.load(initial/'model.joblib')['models']
    with threadpool_limits(limits=1):
        art=a.fit_group(data,tr,profile,seeds,source['train_clusters'],reuse)
        theta=np.array([m['theta'] for m in art['models']]);labels=theta.argmax(2)
        if split['name']=='full':testtheta=theta.copy();infer=[]
        else:testtheta,infer=a.predict_group(art,data,te)
        dest.mkdir(parents=True,exist_ok=True);joblib.dump(art,dest/'model.joblib',compress=3)
        np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=labels,test_clusters=testtheta.argmax(2),
                            train_theta=theta,test_theta=testtheta,initial_clusters=np.array([m['initial_theta'].argmax(1) for m in art['models']]),
                            spectral_clusters=source['train_clusters'])
        c.save(dest/'fit.json',dict(split=split['name'],profile=profile,seeds=seeds,seconds=time.perf_counter()-tick,
            labels_read=False,inference=infer,actual_optimizations=art['actual_optimizations'],completed_utc=c.utc(),spectral_source=str(src.relative_to(c.WORK)),
            spectral_sha256=c.sha(src/'assignments.npz'),files={fn:c.sha(dest/fn) for fn in ['model.joblib','assignments.npz']}))
    return f"{split['name']}/{profile['name']}/{start} {time.perf_counter()-tick:.1f}s"


def main(extra=False):
    c.register();gt_prepare.main();cfg=c.config();splits=c.read(c.OUT/'splits.json')
    if extra:
        plan=c.read(c.OUT/'robustness_plan.json')
        profiles=[p for p in cfg['profiles'] if p['name'] in plan['profiles']]
        tasks=[(s,p,601) for s in splits[:6] for p in profiles];donefile='robustness_complete.json'
    else:
        tasks=[(s,p,501) for s in splits for p in cfg['profiles'] if p['engine']=='map' or not s['name'].startswith('inner')]
        donefile='training_complete.json'
    with ProcessPoolExecutor(max_workers=4) as pool:
        for i,f in enumerate(as_completed([pool.submit(task_fn,t) for t in tasks]),1):print(i,'/',len(tasks),f.result(),flush=True)
    files=[c.OUT/'models'/s['name']/p['name']/str(start)/'fit.json' for s,p,start in tasks]
    c.save(c.OUT/donefile,dict(groups=len(files),seed_models=len(files)*5,actual_optimizations=sum(c.read(p)['actual_optimizations'] for p in files),labels_read=False,completed_utc=c.utc(),
        fit_hashes={str(p.relative_to(c.OUT)):c.sha(p) for p in files}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--extra',action='store_true');main(parser.parse_args().extra)
