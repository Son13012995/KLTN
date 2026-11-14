"""Retrospective history diagnostic using original Leeds caches, never action labels.

New geometric event targets are NOT comparable with the V8 occupancy target.
The frozen V8 model implementations are imported, never edited.
"""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from pathlib import Path
import os
for env_key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[env_key] = '1'
import sys, json, hashlib, time, gzip, pickle, copy, argparse, warnings
from collections import Counter, defaultdict
from datetime import datetime, timezone
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'research/2026-10-26_predictive-structure'
OUT = HERE / 'outputs' / 'v1'
sys.path.insert(0, str(OLD))
from models import Baseline, GWRModel, visible
from runner import graphlet_data

def read(path):
    return _layout_json.loads(Path(path).read_text(encoding='utf-8'))

def save(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def key(value):
    return hashlib.sha256(str(value).encode()).hexdigest()

CFG = read(HERE / 'protocol.json')

def register():
    old = read(OLD / 'outputs/v2/registration.json')
    assert all(sha(OLD / p) == h for p, h in old['code'].items()), 'Frozen V8 changed'
    value = {'registered_utc': datetime.now(timezone.utc).isoformat(),
             'code': {p: sha(HERE / p) for p in ('protocol.json', 'study.py', 'test_study.py')},
             'v8_code': old['code'], 'v8_evaluation_sha256': sha(OLD/'outputs/v2/evaluation.json'),
             'source_manifest_sha256': sha(OLD/'cache/data_manifest.json'),
             'split_sha256': sha(OLD/'outputs/v2/final_splits.json'), 'protocol': CFG}
    path = OUT / 'registration.json'
    if path.exists():
        original = read(path)
        assert {k:v for k,v in original.items() if k!='registered_utc'} == {k:v for k,v in value.items() if k!='registered_utc'}, 'Registered files changed; new output version required'
    else:
        save(path, value)

def event_target(regions, cut, horizon, persistence=3):
    """None means unavailable, 14 means fully observed horizon without new object."""
    if cut < 1 or cut+horizon > len(regions): return None
    future = np.asarray(regions[cut:cut+horizon]); current = int(regions[cut-1])
    if current < 0 or np.any(future < 0): return None
    for j in range(horizon-persistence+1):
        obj = int(future[j])
        if obj < 14 and obj != current and np.all(future[j:j+persistence] == obj):
            return obj, j+1, j+persistence
    return 14, None, None

def past_view(x, regions, cut):
    """All computations use indices strictly less than cut."""
    r = np.asarray(regions[cut-16:cut]).copy()
    current = int(r[-1]); dwell = 1
    for i in range(cut-2, -1, -1):
        if regions[i] != current: break
        dwell += 1
    return dict(seq=np.asarray(x[cut-16:cut]).copy(), past_regions=r,
                current=current, dwell_steps=dwell,
                duration=0 if dwell<=4 else 1 if dwell<=16 else 2)

def load_data():
    manifest = read(OLD/'cache/data_manifest.json'); samples=[]; exclusions=Counter()
    source_hashes={}
    for m in manifest['clips']:
        path=OLD/'cache/clips'/f"{m['clip_id']}.npz"
        source_hashes[m['clip_id']]=sha(path)
        with np.load(path) as z:
            x=z['x']; r=z['regions']; frames=z['frame_ids']; n=len(r)
        # Grid depends only on enough observed history; eligibility checked per H.
        for t in range(16, n, 8):
            if np.any(r[t-16:t]<0) or np.any(np.diff(frames[t-16:t])!=1):
                exclusions['past_unknown_or_gap']+=1; continue
            targets={}; event_info={}
            for h in CFG['horizons']:
                target=event_target(r,t,h,CFG['persistence_steps'])
                if target is None:
                    exclusions[f'h{h}_unavailable_or_unknown']+=1; continue
                if np.any(np.diff(frames[t-1:t+h])!=1):
                    exclusions[f'h{h}_future_gap']+=1; continue
                y,onset,confirmation=target
                targets[h]=np.eye(15)[y]; event_info[h]={'target':y,'onset_steps':onset,'confirmation_steps':confirmation}
            if not targets: continue
            samples.append(dict(id=f"{m['clip_id']}:{t}",clip=m['clip_id'],recording=m['recording'],
                day=m['day'],cut=t,observed_frame=int(frames[t-1]),tags=['grid'],valid_input=True,
                targets=targets,counts={h:1 for h in targets},event_info=event_info,**past_view(x,r,t)))
    split=read(OLD/'outputs/v2/final_splits.json')['all_split']
    return samples, split, {'exclusions':dict(exclusions),'source_hashes':source_hashes,
                           'total_clips':len(manifest['clips']),'eligible_windows':len(samples)}

def memory(samples, seed):
    by=defaultdict(dict)
    for s in samples:
        if 16 in s['targets']: by[s['recording']][s['id']]=s
    selected=[]
    for r, vals in by.items():
        selected.extend(sorted(vals.values(),key=lambda s:key(f'{seed}:{s["id"]}'))[:16])
    selected=sorted(selected,key=lambda s:key(f'memory:{seed}:{s["id"]}'))[:2048]
    return sorted(selected,key=lambda s:(s['recording'],int(s['clip'][3:]),s['cut']))

def sanitize(samples):
    allowed=('id','clip','recording','day','cut','observed_frame','tags','valid_input',
             'seq','past_regions','current','dwell_steps','duration','histogram')
    return [{k:s[k] for k in allowed if k in s} for s in samples]

def feature_matrix(samples, kind, seed):
    rows=[]
    for s in samples:
        current=s['current']; dwell=s['dwell_steps']; base=np.zeros(120)
        bucket=np.searchsorted([1,2,4,8,16,32],dwell,side='left')
        base[current*7+bucket]=1
        base[105+current]=np.log1p(min(dwell,256))/np.log(257)
        r=s['past_regions'].copy(); x=s['seq'].copy()
        if kind.endswith('shuffled'):
            rng=np.random.default_rng(int(key(f'order:{seed}:{s["id"]}')[:16],16))
            order=np.r_[rng.permutation(15),15]
            r=r[order]; x=x[order]
        blocks=[base]
        if kind.startswith('region_') and kind!='region_dwell':
            onehot=np.eye(15)[r]
            blocks.append(onehot.mean(axis=0) if kind=='region_bag' else onehot.ravel()/4)
        elif kind.startswith('qsr_'):
            blocks.append(x[-1])
            if kind=='qsr_bag': blocks.append(x.mean(axis=0))
            elif kind in ('qsr_order','qsr_shuffled'): blocks.append(x.reshape(4,4,-1).mean(axis=1).ravel()/2)
        rows.append(np.concatenate(blocks))
    return np.asarray(rows)

def legalize(p,samples):
    p=np.asarray(p,dtype=float).copy()
    for i,s in enumerate(samples):
        if s['current']<14: p[i,s['current']]=0
    return p/p.sum(axis=1,keepdims=True)

class Logit:
    def __init__(self,kind,seed,C,horizon):
        self.kind=kind; self.seed=seed; self.C=C; self.horizon=horizon; self.version=0
    def fit(self,samples):
        samples=[s for s in samples if self.horizon in s['targets']]
        X=feature_matrix(sanitize(samples),self.kind,self.seed)
        y=np.array([int(s['targets'][self.horizon].argmax()) for s in samples])
        self.classes=np.unique(y)
        counts=Counter(s['recording'] for s in samples)
        weights=np.array([len(samples)/(len(counts)*counts[s['recording']]) for s in samples])
        self.model=None; self.iterations=0
        if len(self.classes)>1:
            with warnings.catch_warnings():
                warnings.simplefilter('error',ConvergenceWarning)
                self.model=LogisticRegression(C=self.C,max_iter=CFG['logit_max_iter'],tol=CFG['logit_tol'],solver='lbfgs',random_state=self.seed)
                self.model.fit(X,y,sample_weight=weights)
            self.iterations=int(self.model.n_iter_.max())
        self.version+=1
        return self
    def predict(self,samples):
        X=feature_matrix(samples,self.kind,self.seed); p=np.full((len(samples),15),1e-6)
        if self.model is None: p[:,self.classes[0]]+=1
        else: p[:,self.model.classes_]+=self.model.predict_proba(X)
        return legalize(p,samples)

def scores(p,y):
    y=np.asarray(y,dtype=int)
    bs=(p*p).sum(axis=1)-2*p[np.arange(len(y)),y]+1
    event=y<14; pe=1-p[:,14]
    return bs,(pe-event)**2,-np.log(np.maximum(1e-15,p[np.arange(len(y)),y]))

def macro(samples,values):
    by=defaultdict(list)
    for s,v in zip(samples,values): by[s['recording']].append(float(v))
    return float(np.mean([np.mean(v) for v in by.values()])) if by else None

def metric(samples,p,h):
    y=np.array([s['event_info'][h]['target'] for s in samples]); bs,eb,nll=scores(p,y)
    return {'brier':macro(samples,bs),'event_brier':macro(samples,eb),'log_loss':macro(samples,nll)}

def write_gz(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(path,'wt',encoding='utf-8') as f:
        for r in rows: f.write(json.dumps(r,allow_nan=False)+'\n')

def rows_for(samples,p,h,method,seed,seen,version,role='stream'):
    y=np.array([s['event_info'][h]['target'] for s in samples]); bs,eb,nll=scores(p,y); rows=[]
    for i,s in enumerate(samples):
        rows.append(dict(id=s['id'],recording=s['recording'],clip=s['clip'],day=s['day'],cut=s['cut'],
            current=s['current'],dwell_steps=s['dwell_steps'],horizon=h,method=method,seed=seed,
            last_training_recording=seen,model_version=version,role=role,probabilities=p[i].tolist(),
            **s['event_info'][h],brier=float(bs[i]),event_brier=float(eb[i]),log_loss=float(nll[i])))
    return rows

def splits_for(samples,split,phase):
    train_recs=set(split['train'])
    if phase=='development':
        stream_recs=sorted(r for r in train_recs if r.startswith('2016-04-06'))
        train_recs={r for r in train_recs if r.startswith('2016-04-05')}
    else: stream_recs=sorted(split['test'])
    train=[s for s in samples if s['recording'] in train_recs]; by=defaultdict(list)
    for s in samples: by[s['recording']].append(s)
    stream_recs=[r for r in stream_recs if by[r]]
    audit=[s for s in samples if s['recording'] in set(split['audit'])]
    return train,by,stream_recs,audit

def attach_graphlets(samples):
    hist,full=graphlet_data(samples)
    for s in samples:
        s['histogram']=hist[s['id']]; s['full_histogram']=full[s['clip']]

def run_development(seed):
    register(); start=time.perf_counter(); samples,split,diagnostics=load_data()
    train,by,recs,audit=splits_for(samples,split,'development')
    train=memory(train,seed); val=[s for r in recs for s in by[r] if 16 in s['targets']]
    results=[]
    for kind in CFG['logit_features']:
        for C in CFG['logit_C_grid']:
            model=Logit(kind,seed,C,16).fit(train); p=model.predict(sanitize(val))
            result=dict(kind=kind,C=C,seed=seed,**metric(val,p,16),iterations=model.iterations)
            results.append(result)
            write_gz(OUT/'development'/f'selection_predictions_{kind}_{seed}_C{C}.jsonl.gz',
                     rows_for(val,p,16,kind+'_fixed',seed,max(s['recording'] for s in train),model.version))
    save(OUT/'development'/f'logit_selection_{seed}.json',results)
    print(json.dumps({'development_seed':seed,'seconds':time.perf_counter()-start}),flush=True)
    return results

def lock_selection():
    data=sum([read(OUT/'development'/f'logit_selection_{s}.json') for s in CFG['seeds']],[])
    selected={}; all_scores={}
    for kind in CFG['logit_features']:
        values={str(C):float(np.mean([r['brier'] for r in data if r['kind']==kind and r['C']==C])) for C in CFG['logit_C_grid']}
        selected[kind]=float(min(values,key=lambda c:(values[c],float(c)))); all_scores[kind]=values
    best=min(('region_order','qsr_order'),key=lambda k:all_scores[k][str(selected[k])])
    references={k+'_fixed':all_scores[k][str(selected[k])] for k in ('region_dwell','region_bag','qsr_current','qsr_bag')}
    for method in CFG['baseline_methods']:
        references[method]=float(np.mean([read(OUT/'development'/f'{method}_{seed}'/'summary.json')['brier']['16'] for seed in CFG['seeds']]))
    dest=OUT/'selection.json'
    value={'created_utc':datetime.now(timezone.utc).isoformat(),'selected_C':selected,
           'development_scores':all_scores,'ordered_candidate':best,'reference_scores':references,
           'best_reference':min(references,key=references.get),'protocol_sha256':sha(HERE/'protocol.json')}
    if dest.exists():
        existing=read(dest); assert existing['selected_C']==selected and existing['ordered_candidate']==best
    else: save(dest,value)
    return value

def run_logit(seed,kind,mode,phase,h):
    register(); folder=OUT/phase/f'{kind}_{mode}_{seed}_h{h}'
    if (folder/'summary.json').exists(): return read(folder/'summary.json')
    start=time.perf_counter(); samples,split,diag=load_data(); train,by,recs,audit=splits_for(samples,split,phase)
    mem=memory(train,seed); selection=read(OUT/'selection.json')
    model=Logit(kind,seed,selection['selected_C'][kind],h).fit(mem)
    initial_fit=time.perf_counter()-start; seen=max(s['recording'] for s in train); method=f'{kind}_{mode}'
    rows=[]; updates=[]; block=[]; update_seconds=0; prediction_seconds=0
    audits=[s for s in audit if h in s['targets']]
    audit_before=model.predict(sanitize(audits)) if phase=='final' else None
    for i,r in enumerate(recs):
        eligible=[s for s in by[r] if h in s['targets']]
        if eligible:
            tick=time.perf_counter(); p=model.predict(sanitize(eligible)); prediction_seconds+=time.perf_counter()-tick
            rows.extend(rows_for(eligible,p,h,method,seed,seen,model.version))
        block.extend(by[r])
        if mode=='refit' and (i+1)%5==0:
            tick=time.perf_counter(); mem=memory(mem+block,seed); model.fit(mem); seen=r
            update_seconds+=time.perf_counter()-tick
            updates.append({'through':r,'version':model.version,'windows':len(mem),'iterations':model.iterations})
            block=[]
    write_gz(folder/'predictions.jsonl.gz',rows); save(folder/'updates.json',updates)
    forgetting=None
    if phase=='final':
        after=model.predict(sanitize(audits)); before_m=metric(audits,audit_before,h); after_m=metric(audits,after,h)
        forgetting=after_m['brier']-before_m['brier']
        write_gz(folder/'audit_predictions.jsonl.gz',rows_for(audits,audit_before,h,method,seed,'initial',0,'audit_initial')+rows_for(audits,after,h,method,seed,seen,model.version,'audit_final'))
    blob=pickle.dumps(model,protocol=5); folder.mkdir(parents=True,exist_ok=True); (folder/'model.pkl').write_bytes(blob)
    if audits: assert np.array_equal(model.predict(sanitize(audits[:5])),pickle.loads(blob).predict(sanitize(audits[:5])))
    result={'method':method,'seed':seed,'horizon':h,'phase':phase,'windows':len(rows),'recordings':len({r['recording'] for r in rows}),
            'brier':macro(rows,[r['brier'] for r in rows]),'event_brier':macro(rows,[r['event_brier'] for r in rows]),
            'forgetting':forgetting,'initial_seconds_including_data_load':initial_fit,'update_seconds':update_seconds,
            'prediction_seconds':prediction_seconds,'wall_seconds':time.perf_counter()-start,'model_bytes':len(blob),'updates':len(updates)}
    save(folder/'summary.json',result); print(json.dumps(result),flush=True); return result

def run_baseline(seed,method,phase):
    register(); folder=OUT/phase/f'{method}_{seed}'
    if (folder/'summary.json').exists(): return read(folder/'summary.json')
    start=time.perf_counter(); samples,split,diag=load_data()
    if method.startswith('v7'): attach_graphlets(samples)
    train,by,recs,audit=splits_for(samples,split,phase); mem=memory(train,seed); all_past=list(train)
    if method=='decoder_only': model=GWRModel(seed).fit(mem)
    elif method=='no_transition': model=None
    else: model=Baseline(method,seed).fit(train if method.startswith('v7') else mem)
    fit_seconds=time.perf_counter()-start; seen=max(s['recording'] for s in train)
    def predict(xs,h):
        if model is None: return np.tile(np.eye(15)[14],(len(xs),1))
        return legalize(model.predict(sanitize(xs),h)[0],xs)
    before={h:predict([s for s in audit if h in s['targets']],h) for h in CFG['horizons']} if phase=='final' else {}
    rows=[]; block=[]; updates=[]; prediction_seconds=0; update_seconds=0
    for i,r in enumerate(recs):
        for h in CFG['horizons']:
            eligible=[s for s in by[r] if h in s['targets']]
            if eligible:
                tick=time.perf_counter(); p=predict(eligible,h); prediction_seconds+=time.perf_counter()-tick
                rows.extend(rows_for(eligible,p,h,method,seed,seen,0 if model is None else model.version))
        block.extend(memory(by[r],seed))
        if (i+1)%5==0 and method not in ('no_transition','v7_frozen'):
            tick=time.perf_counter(); mem=memory(mem+block,seed)
            if method=='decoder_only': model.update(block,mem,decoder_only=True)
            else:
                if method=='v7_refit': all_past.extend(block)
                model.update(block,mem,all_past)
            seen=r; update_seconds+=time.perf_counter()-tick
            updates.append({'through':r,'version':model.version,'windows':len(mem),'all_past_windows':len(all_past) if method=='v7_refit' else None})
            block=[]
    write_gz(folder/'predictions.jsonl.gz',rows); save(folder/'updates.json',updates)
    audits=[]; forgetting={}
    for h in CFG['horizons']:
        if phase=='final':
            xs=[s for s in audit if h in s['targets']]; after=predict(xs,h)
            forgetting[h]=metric(xs,after,h)['brier']-metric(xs,before[h],h)['brier']
            audits.extend(rows_for(xs,before[h],h,method,seed,'initial',0,'audit_initial')+rows_for(xs,after,h,method,seed,seen,0 if model is None else model.version,'audit_final'))
    if audits: write_gz(folder/'audit_predictions.jsonl.gz',audits)
    blob=pickle.dumps(model,protocol=5); (folder/'model.pkl').write_bytes(blob)
    result={'method':method,'seed':seed,'phase':phase,'windows':len(rows),'brier':{h:macro([r for r in rows if r['horizon']==h],[r['brier'] for r in rows if r['horizon']==h]) for h in CFG['horizons']},
            'forgetting':forgetting,'initial_seconds_including_data_load':fit_seconds,'update_seconds':update_seconds,
            'prediction_seconds':prediction_seconds,'wall_seconds':time.perf_counter()-start,'model_bytes':len(blob),'updates':len(updates)}
    save(folder/'summary.json',result); print(json.dumps(result),flush=True); return result

def run_seed_phase(seed,phase):
    with threadpool_limits(limits=1):
        if phase=='development': run_development(seed)
        else:
            for h in CFG['horizons']:
                for kind in CFG['logit_features']:
                    for mode in CFG['logit_modes']: run_logit(seed,kind,mode,phase,h)
        for method in CFG['baseline_methods']: run_baseline(seed,method,phase)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('phase',choices=['register','development','select','final'])
    parser.add_argument('--seed',type=int); parser.add_argument('--workers',type=int,default=3); args=parser.parse_args()
    if args.phase=='register': register(); print('registered')
    elif args.phase=='select': print(json.dumps(lock_selection()))
    elif args.seed: run_seed_phase(args.seed,args.phase)
    else:
        register()
        from concurrent.futures import ProcessPoolExecutor, as_completed
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            jobs=[pool.submit(run_seed_phase,s,args.phase) for s in CFG['seeds']]
            for job in as_completed(jobs): job.result()
        if args.phase=='development': print(json.dumps(lock_selection()))
