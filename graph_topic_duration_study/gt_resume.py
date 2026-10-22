"""Equivalent execution: deduplicate identical MAP query fits, preserve frozen core."""
import gt_common as c
import gt_core as a
import gt_run as runner
import gt_prepare
import numpy as np,joblib,argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits
ORIGINAL_PREDICT=a.predict_group


def predict_unique(artifact,data,indices):
    if artifact['profile']['engine']!='map':return ORIGINAL_PREDICT(artifact,data,indices)
    unique=[];positions=[];lookup={}
    for member in artifact['models']:
        key=(member['theta'].tobytes(),member['phi'].tobytes(),member['lam'],member['alpha_excess'])
        if key not in lookup:lookup[key]=len(unique);unique.append(member)
        positions.append(lookup[key])
    if len(unique)==len(artifact['models']):return ORIGINAL_PREDICT(artifact,data,indices)
    reduced={**artifact,'models':unique,'seeds':[m['seed'] for m in unique]}
    theta,diagnostics=ORIGINAL_PREDICT(reduced,data,indices)
    return theta[positions], [dict(diagnostics[i]) for i in positions]


def install():a.predict_group=predict_unique


def check():
    c.register();data=c.data();rows=[]
    for profile in ['map_joint_spectral_r1','map_duration_spectral_r1','map_joint_random']:
        base=c.OUT/'models/2016-04-05'/profile/'501';fit=c.read(base/'fit.json')
        for fn,h in fit['files'].items():assert c.sha(base/fn)==h
        art=joblib.load(base/'model.joblib');z=np.load(base/'assignments.npz')
        theta,diagnostics=predict_unique(art,data,z['test_indices'])
        np.testing.assert_array_equal(theta,z['test_theta'])
        assert diagnostics==fit['inference']
        rows.append(dict(profile=profile,seed_models=5,clips=len(z['test_indices']),bitwise_equal=True))
    result=dict(checks=rows,core_sha256=c.sha(c.ROOT/'gt_core.py'),source_sha256=c.sha(__file__),completed_utc=c.utc())
    c.save(c.OUT/'execution_equivalence.json',result);print(result,flush=True)


def main(extra=False):
    c.register();gt_prepare.main()
    evidence=c.read(c.OUT/'execution_equivalence.json');assert evidence['source_sha256']==c.sha(__file__)
    value=dict(source_sha256=c.sha(__file__),core_sha256=c.sha(c.ROOT/'gt_core.py'),workers=5,
        change='Only reuse query inference for bitwise-identical MAP theta/phi and identical lambda/alpha. Same frozen functions, seed models, objectives and stopping rules. All results replayed by unmodified core in gt_verify.',
        original_fit_function_sha256=c.sha(c.ROOT/'gt_run.py'))
    path=c.OUT/'execution_registration.json'
    if path.exists():
        previous=c.read(path);previous.pop('created_utc');assert previous==value
    else:c.save(path,dict(value,created_utc=c.utc()))
    cfg=c.config();splits=c.read(c.OUT/'splits.json')
    if extra:
        profiles=[p for p in cfg['profiles'] if p['name'] in c.read(c.OUT/'robustness_plan.json')['profiles']]
        tasks=[(s,p,601) for s in splits[:6] for p in profiles];donefile='robustness_complete.json'
    else:
        tasks=[(s,p,501) for s in splits for p in cfg['profiles'] if p['engine']=='map' or not s['name'].startswith('inner')]
        donefile='training_complete.json'
    with ProcessPoolExecutor(max_workers=5,initializer=install) as pool:
        for i,future in enumerate(as_completed([pool.submit(runner.task_fn,t) for t in tasks]),1):
            print(i,'/',len(tasks),future.result(),flush=True)
    files=[c.OUT/'models'/s['name']/p['name']/str(start)/'fit.json' for s,p,start in tasks]
    c.save(c.OUT/donefile,dict(groups=len(files),seed_models=len(files)*5,
        actual_optimizations=sum(c.read(p)['actual_optimizations'] for p in files),labels_read=False,completed_utc=c.utc(),
        execution_registration_sha256=c.sha(path),fit_hashes={str(p.relative_to(c.OUT)):c.sha(p) for p in files}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--extra',action='store_true');parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    with threadpool_limits(limits=1):
        if args.check:check()
        else:main(args.extra)
