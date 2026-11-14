"""Causal features and targets from original paired skeleton/robot text.

No activity-label reader is imported here. Window targets are future geometric
observations, used only by update/scoring after the recording has completed.
"""
from common import *
import sys, numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0,str(SOURCE/'src'))
from duckworth.observations import parse_skeleton, parse_robot, camera_to_map

def causal_median(a,width=5):
    return np.asarray([np.median(a[max(0,i-width+1):i+1],axis=0) for i in range(len(a))])

def features(camera,positions,yaws,objects):
    names=sorted(objects); centers=np.array([objects[n] for n in names])
    hands=['left_hand','right_hand']; n=len(positions)
    valid=np.column_stack([np.isfinite(camera[h]).all(axis=1)&(camera[h][:,2]>0) for h in hands])
    raw=camera_to_map({h:camera[h] for h in hands},positions,yaws)
    d=np.stack([np.linalg.norm(raw[h][:,None,:]-centers,axis=2) for h in hands],axis=1)
    rd=np.where(valid[:,:,None],d,np.inf).min(axis=1)
    regions=rd.argmin(axis=1).astype(np.int16)
    regions[rd.min(axis=1)>0.5]=len(names)
    # Conservative target: both hands must be observable to identify closest.
    regions[~valid.all(axis=1)]=-1
    smooth={h:causal_median(camera[h]) for h in hands}
    mapped=camera_to_map(smooth,positions,yaws)
    dist=np.stack([np.linalg.norm(mapped[h][:,None,:]-centers,axis=2) for h in hands],axis=1)
    qdc=np.digitize(dist,[0.25,0.5,1.0]);qdc=np.where(valid[:,:,None],qdc,4)
    delta=np.concatenate([np.zeros_like(dist[:1]),np.diff(dist,axis=0)])
    motion=np.digitize(delta,[-0.1,0.1]);motion=np.where(valid[:,:,None],motion,3)
    q=np.concatenate([np.eye(5)[qdc].reshape(n,-1),np.eye(4)[motion].reshape(n,-1)],axis=1)
    joints=['left_hand','right_hand','left_shoulder','right_shoulder','left_knee','right_knee']
    scale=np.maximum(np.linalg.norm(camera['left_shoulder']-camera['right_shoulder'],axis=1),0.1)
    body=np.concatenate([np.clip((camera[j]-camera['torso'])/scale[:,None],-3,3)/3 for j in joints],axis=1)
    body=causal_median(body)
    x=np.concatenate([q/np.sqrt(2*2*len(names)),body/np.sqrt(18),valid.astype(float)/np.sqrt(2)],axis=1)
    return x.astype(np.float32),regions

def prepare_one(meta):
    dest=CACHE/'clips'/f"{meta['clip_id']}.npz"
    manifest=dest.with_suffix('.json')
    if dest.exists() and manifest.exists(): return read(manifest)
    folder=SOURCE/'raw/text'/meta['clip_id']; hash_=hashlib.sha256()
    sk={int(p.stem):p for p in (folder/'skeleton').glob('*.txt')}
    ro={int(p.stem):p for p in (folder/'robot').glob('*.txt')}
    assert set(sk)==set(ro) and sk
    ts=[];frames=[];positions=[];yaws=[]; ids=sorted(sk)
    for idx in ids:
        a=sk[idx].read_bytes();b=ro[idx].read_bytes()
        hash_.update(str(idx).encode()+b'\0'+a+b'\0'+b)
        t,j=parse_skeleton(a.decode()); p,y=parse_robot(b.decode())
        ts.append(t);frames.append(j);positions.append(p);yaws.append(y)
    camera={j:np.asarray([f[j] for f in frames]) for j in frames[0]}
    positions=np.array(positions);yaws=np.array(yaws)
    objects=read(SOURCE/'raw/objects.json')['objects']
    x,regions=features(camera,positions,yaws,objects)
    dt=np.diff(ts)
    m=dict(meta,frames=len(ts),source_pairs_sha256=hash_.hexdigest(),negative_dt=int((dt<0).sum()),zero_dt=int((dt==0).sum()),unknown_frames=int((regions<0).sum()),none_frames=int((regions==len(objects)).sum()),frame_gaps=int((np.diff(ids)!=1).sum()))
    dest.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(dest,x=x,regions=regions,timestamps=ts,frame_ids=ids)
    save(manifest,m);return m

def prepare(workers=8):
    meta=read(WORK/'research/2026-09-28_spectral-validation/outputs/v1/metadata.json')
    results=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures=[pool.submit(prepare_one,m) for m in meta]
        for f in as_completed(futures):
            results.append(f.result())
            if len(results)%25==0:print('prepared',len(results),flush=True)
    results.sort(key=lambda x:int(x['clip_id'][3:]))
    save(CACHE/'data_manifest.json',{'clips':results,'objects_sha256':sha(SOURCE/'raw/objects.json'),'data_code_sha256':sha(__file__),'original_source':read(SOURCE/'source_manifest.json')})
    print('prepared all',len(results),flush=True)

def split_recordings(meta):
    cfg=protocol(); initial=sorted({m['recording'] for m in meta if m['day'] in cfg['initial_days']})
    audit=set(sorted(initial,key=lambda r:key('audit:'+r))[:int(np.ceil(len(initial)*cfg['audit_fraction']))])
    day5=[r for r in initial if r not in audit and r.startswith(cfg['initial_days'][0])]
    anchors=set(sorted(day5,key=lambda r:key('anchor:'+r))[:cfg['anchor_recordings']])
    return {'audit':sorted(audit),'anchor':sorted(anchors),'train':sorted(set(initial)-audit-anchors),'test':sorted({m['recording'] for m in meta if m['day'] in cfg['test_days']})}

def load_samples():
    cfg=protocol(); manifest=read(CACHE/'data_manifest.json'); samples=[]
    for m in manifest['clips']:
        z=np.load(CACHE/'clips'/f"{m['clip_id']}.npz");x=z['x'];r=z['regions'];n=len(r);ids=z['frame_ids']
        cuts={t:['grid'] for t in range(cfg['history_steps'],n-min(cfg['horizons'])+1,cfg['stride'])}
        for f in cfg['prefix_fractions']:
            t=max(1,int(n*f))
            if t<n: cuts.setdefault(t,[]).append('prefix_'+str(f))
        for t,tags in sorted(cuts.items()):
            a=max(0,t-cfg['history_steps'])
            if np.any(np.diff(ids[a:t])!=1): continue
            targets={};counts={}
            for h in cfg['horizons']:
                if t+h>n or np.any(np.diff(ids[t-1:t+h])!=1):continue
                future=r[t:t+h]; good=future[future>=0]
                if len(good):targets[h]=np.bincount(good,minlength=15).astype(float)/len(good);counts[h]=len(good)
            if not targets:continue
            current=int(r[t-1]);duration=1
            for j in range(t-2,-1,-1):
                if r[j]!=current:break
                duration+=1
            bucket=0 if duration<=4 else 1 if duration<=16 else 2
            seq=x[a:t].copy();seq=np.pad(seq,((cfg['history_steps']-len(seq),0),(0,0)),mode='edge')
            samples.append(dict(id=f"{m['clip_id']}:{t}",clip=m['clip_id'],recording=m['recording'],day=m['day'],cut=t,observed_frame=int(ids[t-1]),seq=seq,current=current,duration=bucket,tags=tags,targets=targets,counts=counts,valid_input=bool(current>=0)))
    return samples,manifest,split_recordings(manifest['clips'])

if __name__=='__main__':prepare()
