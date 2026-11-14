"""Exact author graphlets at each requested causal cut; independent processes."""
from common import *
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor,as_completed
sys.path.insert(0,str(SOURCE/'src'))
from duckworth import features
from duckworth.observations import load_clip

def one(job):
    clip,cuts=job; dest=CACHE/'graphlets'/f'{clip}.json'
    if dest.exists():return clip,len(read(dest)['histograms'])
    obs=load_clip(SOURCE/'raw/text'/clip)
    obj=read(SOURCE/'raw/objects.json')['objects'];cfg=read(SOURCE/'configs/author_2017.json')
    hist={}; proof={}; original=features.load_clip
    try:
        for t in cuts:
            sliced=(obs[0][:t],{k:v[:t] for k,v in obs[1].items()},obs[2][:t],obs[3][:t])
            features.load_clip=lambda p:sliced
            value=features.extract_clip('prefix_in_memory',obj,cfg)
            hist[str(t)]=value['histogram'];proof[str(t)]=value['observation_arrays_sha256']
    finally:features.load_clip=original
    save(dest,{'clip':clip,'histograms':hist,'prefix_observation_sha256':proof})
    return clip,len(cuts)

def prepare(workers=4):
    cfg=protocol();meta=read(WORK/'research/2026-09-28_spectral-validation/outputs/v1/metadata.json');jobs=[]
    for m in meta:
        old=read(WORK/'research/2026-09-28_spectral-validation/outputs/v1/observations'/f"{m['clip_id']}.json");n=old['frames']
        cuts=set(range(cfg['history_steps'],n-min(cfg['horizons'])+1,cfg['stride']))
        cuts.update(max(1,int(n*f)) for f in cfg['prefix_fractions'])
        cuts={t for t in cuts if t+min(cfg['horizons'])<=n}
        jobs.append((m['clip_id'],sorted(cuts)))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        fs=[pool.submit(one,j) for j in jobs]
        for i,f in enumerate(as_completed(fs),1):
            f.result()
            if i%25==0:print('graphlets',i,'/',len(jobs),flush=True)
if __name__=='__main__':prepare()
