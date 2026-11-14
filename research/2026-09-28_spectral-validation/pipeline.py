"""Frozen pre-2018 study. Observation/fit/predict stages never access activity labels."""
from __future__ import annotations

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import logging
import math
from pathlib import Path
import platform
import sys
import time

import joblib
import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import KMeans, SpectralClustering
from sklearn.decomposition import PCA
from sklearn.metrics import pairwise_distances
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / 'research/2026-09-07_duckworth-reproduction'
OUT = ROOT / 'outputs' / 'v1'
sys.path.insert(0, str(SOURCE / 'src'))
from duckworth import features
from duckworth.observations import load_clip, camera_to_map

def read(path):
    return _layout_json.loads(Path(path).read_text(encoding='utf-8'))

def save(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def config():
    return read(ROOT / 'protocol.json')

def register():
    OUT.mkdir(parents=True, exist_ok=True)
    source_files = [SOURCE/'src/duckworth/features.py', SOURCE/'src/duckworth/observations.py',
                    SOURCE/'outputs/author_2017/features.npz', SOURCE/'raw/objects.json', SOURCE/'configs/author_2017.json']
    manifest = {'protocol':config(), 'protocol_sha256':sha(ROOT/'protocol.json'),
                'implementation_sha256':sha(__file__),
                'source_sha256':{str(p):sha(p) for p in source_files},
                'environment':{n:importlib.metadata.version(n) for n in ['numpy','scipy','scikit-learn','lda','joblib']},
                'python':platform.python_version(), 'platform':platform.platform(),
                'thread_limit':1, 'activity_labels_used_in_training':False}
    p=OUT/'registration.json'
    if p.exists():
        old=read(p); old.pop('created_utc')
        if old != manifest: raise ValueError('Frozen protocol/code/source changed; use a separate study version')
    else: save(p, dict(manifest, created_utc=datetime.now(timezone.utc).isoformat()))
    return manifest

def metadata(clips):
    result=[]
    for clip in clips:
        # Only first line is metadata. Do NOT read the second, activity-label line.
        with (SOURCE/'raw/text'/str(clip)/'label.txt').open(encoding='utf-8') as f:
            recording=f.readline().strip()
        result.append({'clip_id':str(clip),'recording':recording,'day':recording.split('/')[0]})
    return result

def prefix_histogram(observation, objects, source_config):
    timestamps,camera,positions,yaws=observation
    cut=len(timestamps)//2
    if cut < 2: raise ValueError('Clip too short for prefix/suffix protocol')
    truncated=(timestamps[:cut].copy(), {n:a[:cut].copy() for n,a in camera.items()},
               positions[:cut].copy(),yaws[:cut].copy())
    original=features.load_clip
    try:
        # Process-local injection reuses the source extractor without modifying its code/files.
        features.load_clip=lambda _path: truncated
        result=features.extract_clip('in_memory_prefix', objects, source_config)
    finally: features.load_clip=original
    return result,cut

def region_series(observation, objects, radius):
    timestamps,camera,positions,yaws=observation
    mapped=camera_to_map({n:camera[n] for n in ['left_hand','right_hand']},positions,yaws)
    names=sorted(objects); centers=np.array([objects[n] for n in names])
    distances=[]
    for name in ['left_hand','right_hand']:
        d=np.linalg.norm(mapped[name][:,None,:]-centers[None,:,:],axis=2)
        d[camera[name][:,2]<=0,:]=np.inf
        distances.append(d)
    d=np.minimum(*distances)
    nearest=d.argmin(axis=1)
    nearest[d.min(axis=1)>radius]=len(names)
    return nearest,names, mapped

def prepare_clip(clip):
    tick=time.perf_counter()
    cfg=config(); scfg=read(SOURCE/'configs/author_2017.json')
    objects=read(SOURCE/'raw/objects.json')['objects']
    observation=load_clip(SOURCE/'raw/text'/clip)
    extracted,cut=prefix_histogram(observation,objects,scfg)
    regions,names,mapped=region_series(observation,objects,cfg['region_radius_m'])
    hist=np.bincount(regions[cut:],minlength=len(names)+1).astype(float)
    hist/=hist.sum()
    timestamps,camera,positions,yaws=observation
    value={'clip_id':clip,'prefix':extracted,'frames':len(timestamps),'cut_frame':cut,
           'cut_timestamp':float(timestamps[cut-1]),'current_region':int(regions[cut-1]),
           'suffix_modal_region':int(hist.argmax()),'suffix_region_distribution':hist.tolist(),
           'changed_region':bool(hist.argmax()!=regions[cut-1]),'regions':regions.tolist(),
           'region_names':names+['none'],'timestamps':timestamps.tolist(),
           'robot_xy':positions[:,:2].tolist(),
           'left_hand_xy':mapped['left_hand'][:,:2].tolist(),
           'right_hand_xy':mapped['right_hand'][:,:2].tolist(),
           'seconds':time.perf_counter()-tick}
    save(OUT/'observations'/f'{clip}.json',value)
    return clip,value['seconds']

def prepare(workers):
    register(); started=time.perf_counter()
    data=np.load(SOURCE/'outputs/author_2017/features.npz')
    clips=data['clip_ids'].tolist()
    save(OUT/'metadata.json',metadata(clips))
    todo=[c for c in clips if not (OUT/'observations'/f'{c}.json').exists()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures=[pool.submit(prepare_clip,c) for c in todo]
        for i,f in enumerate(as_completed(futures),1):
            c,seconds=f.result()
            if i%25==0 or i==len(todo): print(f'Prefix extraction {i}/{len(todo)}; {c}; {seconds:.2f}s',flush=True)
    values=[read(OUT/'observations'/f'{c}.json') for c in clips]
    words=sorted({w for v in values for w in v['prefix']['histogram']})
    lookup={w:i for i,w in enumerate(words)}
    counts=np.zeros((len(clips),len(words)),dtype=np.int32)
    for i,v in enumerate(values):
        for w,n in v['prefix']['histogram'].items():counts[i,lookup[w]]=n
    np.savez_compressed(OUT/'prefix_features.npz',counts=counts,words=np.asarray(words),clip_ids=np.asarray(clips))
    save(OUT/'preparation.json',{'clips':len(clips),'prefix_words':len(words),
         'frames':sum(v['frames'] for v in values),'prefix_frames':sum(v['cut_frame'] for v in values),
         'new_extractions':len(todo),'wall_seconds_this_invocation':time.perf_counter()-started,
         'prefix_extraction_seconds_sum':sum(v['prefix']['seconds'] for v in values),
         'zero_raw_histograms':[v['clip_id'] for v in values if not v['prefix']['histogram']],
         'changed_region_count_all':sum(v['changed_region'] for v in values)})

def fit_weighting(counts,minimum_df):
    df=np.count_nonzero(counts,axis=0);keep=df>=minimum_df
    if not keep.any():raise ValueError('Empty train vocabulary')
    return keep,np.log(len(counts)/df[keep])

def transform(counts,keep,idf):
    return normalize(np.log1p(counts[:,keep])*idf)

def graph(x,k,global_bandwidth=False):
    d=pairwise_distances(x); np.fill_diagonal(d,np.inf)
    order=np.argsort(d,axis=1,kind='stable')[:,:min(k,len(x)-1)]
    sigma=np.take_along_axis(d,order[:,-1:],axis=1).ravel()
    positive=sigma[sigma>1e-12];fallback=float(np.median(positive)) if len(positive) else 1.
    sigma=np.where(sigma>1e-12,sigma,fallback)
    support=np.zeros_like(d,dtype=bool);np.put_along_axis(support,order,True,axis=1);support|=support.T
    scale=np.full_like(d,np.median(sigma)**2) if global_bandwidth else sigma[:,None]*sigma[None,:]
    a=np.zeros_like(d);a[support]=np.exp(-d[support]**2/scale[support]);a/=a.sum()/len(a)
    if not np.isfinite(a).all() or (a.sum(axis=1)<=0).any():raise ValueError('Invalid graph')
    return a,int(connected_components(a,directed=False)[0])

def train_model(counts,clip_ids,method,seed,cfg,region_distributions=None):
    """Unlabeled fit API; no activity labels are accepted."""
    tick=time.perf_counter()
    keep,idf=fit_weighting(counts,cfg['minimum_document_frequency']);x=transform(counts,keep,idf)
    valid=np.linalg.norm(x,axis=1)>0
    if valid.sum()<=cfg['n_clusters']:raise ValueError('Not enough valid training observations')
    model={'method':method,'seed':seed,'keep':keep,'idf':idf,'train_x':x,
           'train_clip_ids':list(clip_ids),'valid':valid,'config':cfg}
    with threadpool_limits(limits=1):
        if method in ['v7_2017','spectral_global']:
            a,components=graph(x[valid],math.ceil(math.sqrt(len(counts))),method=='spectral_global')
            estimator=SpectralClustering(n_clusters=cfg['n_clusters'],n_components=cfg['n_clusters'],
                affinity='precomputed',assign_labels='kmeans',n_init=cfg['kmeans_n_init'],
                eigen_solver='arpack',eigen_tol=0.,random_state=seed)
            assignment=estimator.fit_predict(a)
            model.update(affinity=a,connected_components=components,estimator=estimator)
        elif method=='lda':
            import lda
            logging.getLogger('lda').setLevel(logging.ERROR)
            estimator=lda.LDA(n_topics=cfg['n_clusters'],random_state=seed,refresh=1000,**cfg['lda'])
            estimator.fit(np.ascontiguousarray(counts[valid][:,keep],dtype=np.intc))
            assignment=estimator.doc_topic_.argmax(axis=1)
            model.update(topic_words=estimator.topic_word_,document_topics=estimator.doc_topic_,
                         log_likelihood=estimator.loglikelihoods_)
        else:
            z=x[valid]
            if method=='pca32_kmeans':
                pca=PCA(n_components=cfg['pca_components'],svd_solver='randomized',random_state=seed)
                z=normalize(pca.fit_transform(z));model['pca']=pca
            elif method!='tfidf_kmeans':raise ValueError(method)
            estimator=KMeans(n_clusters=cfg['n_clusters'],n_init=cfg['kmeans_n_init'],random_state=seed,algorithm='lloyd')
            assignment=estimator.fit_predict(z);model['estimator']=estimator
    assignments=np.full(len(counts),-1,dtype=int);assignments[valid]=assignment
    model['assignments']=assignments
    model['fit_seconds']=time.perf_counter()-tick
    if region_distributions is not None:
        p=np.asarray(region_distributions)
        if p.shape[0]!=len(counts) or not np.allclose(p.sum(axis=1),1):raise ValueError('Bad region distributions')
        model['region_prior']=p.mean(axis=0)
        model['cluster_region_probabilities']={int(c):p[assignments==c].mean(axis=0) for c in np.unique(assignment)}
    signature={'clips':list(clip_ids),'method':method,'seed':seed,'protocol':cfg}
    model['model_id']=hashlib.sha256(json.dumps(signature,sort_keys=True).encode()).hexdigest()[:16]
    return model

def predict(model,counts):
    """Out-of-graph transfer using only training cluster assignments, never activity labels."""
    tick=time.perf_counter();x=transform(counts,model['keep'],model['idf'])
    valid=np.linalg.norm(x,axis=1)>0
    result=np.full(len(x),-1,dtype=int)
    tx=model['train_x'][model['valid']];ty=model['assignments'][model['valid']]
    with threadpool_limits(limits=1):
        d=pairwise_distances(x,tx)
    ids=np.argsort(d,axis=1,kind='stable')[:,:model['config']['transfer_neighbors']]
    for i in np.flatnonzero(valid):
        votes=Counter(ty[ids[i]].tolist());best=max(votes.values())
        result[i]=next(int(c) for c in ty[ids[i]] if votes[c]==best)
    region=None;prob=None
    if 'region_prior' in model:
        prob=np.asarray([model['cluster_region_probabilities'].get(int(c),model['region_prior']) for c in result])
        region=prob.argmax(axis=1)
    return {'assignments':result,'fallback':~valid,'regions':region,'probabilities':prob,
            'batch_predict_seconds':time.perf_counter()-tick}

class BatchLearner:
    """Fit, predict, update-by-refit interface. Labels are deliberately absent."""
    def __init__(self,method,seed,cfg):self.method,self.seed,self.cfg=method,seed,cfg
    def fit(self,counts,clip_ids,region_distributions=None):
        self.counts=np.asarray(counts).copy();self.clip_ids=list(clip_ids)
        self.region_distributions=None if region_distributions is None else np.asarray(region_distributions).copy()
        self.model=train_model(self.counts,self.clip_ids,self.method,self.seed,self.cfg,self.region_distributions)
        return self
    def predict(self,counts):return predict(self.model,counts)
    def update(self,counts,clip_ids,region_distributions=None):
        if set(clip_ids)&set(self.clip_ids):raise ValueError('Repeated clip in update')
        combined=np.vstack([self.counts,counts])
        regions=None if self.region_distributions is None else np.vstack([self.region_distributions,region_distributions])
        return self.fit(combined,self.clip_ids+list(clip_ids),regions)

def load_domain(domain):
    file=SOURCE/'outputs/author_2017/features.npz' if domain=='full' else OUT/'prefix_features.npz'
    data=np.load(file);return data['counts'],data['clip_ids'].tolist()

def fit_task(task):
    domain,train_name,indices,method,seed=task
    directory=OUT/'models'/domain/train_name/f'{method}_{seed}'
    model_path=directory/'model.joblib'
    if model_path.exists():return str(directory),True
    counts,clips=load_domain(domain);indices=np.asarray(indices,dtype=int)
    selected=[clips[i] for i in indices];p=None
    if domain=='prefix':p=[read(OUT/'observations'/f'{c}.json')['suffix_region_distribution'] for c in selected]
    learner=BatchLearner(method,seed,config()).fit(counts[indices],selected,p)
    model=learner.model
    model['domain']=domain;model['train_name']=train_name
    directory.mkdir(parents=True,exist_ok=True)
    joblib.dump(model,model_path,compress=3)
    save(directory/'fit.json',{'model_id':model['model_id'],'method':method,'seed':seed,'domain':domain,
         'train_clips':selected,'fit_seconds':model['fit_seconds'],'train_n':len(selected),
         'features_kept':int(model['keep'].sum()),'train_zero_vectors':int((~model['valid']).sum()),
         'connected_components':model.get('connected_components'), 'model_sha256':sha(model_path)})
    return str(directory),False

def splits(meta):
    cfg=config();days=np.asarray([x['day'] for x in meta]);recordings=np.asarray([x['recording'] for x in meta])
    result=[]
    for i,day in enumerate(cfg['test_days']):
        tr=np.flatnonzero(days<day);te=np.flatnonzero(days==day)
        assert len(tr)==cfg['expected_train_sizes'][i] and len(te)==cfg['expected_test_sizes'][i]
        assert not set(recordings[tr])&set(recordings[te])
        result.append({'day':day,'train_indices':tr.tolist(),'test_indices':te.tolist(),
                       'train_days':sorted(set(days[tr])),'recording_overlap':0})
    return result

def train(workers):
    register();cfg=config();meta=read(OUT/'metadata.json');split=splits(meta)
    save(OUT/'splits.json',split);tasks=[]
    for method in cfg['methods']:
        for seed in cfg['seeds']:tasks.append(('full','all',list(range(493)),method,seed))
    for domain in ['full','prefix']:
        for s in split:
            for method in cfg['methods']:
                for seed in cfg['seeds']:tasks.append((domain,s['day'],s['train_indices'],method,seed))
    tick=time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures=[pool.submit(fit_task,t) for t in tasks]
        for i,f in enumerate(as_completed(futures),1):
            path,cached=f.result()
            print(f'Model {i}/{len(tasks)}: {Path(path).relative_to(OUT)}; cached={cached}',flush=True)
    save(OUT/'training.json',{'model_count':len(tasks),'wall_seconds_this_invocation':time.perf_counter()-tick,'workers':workers})

def predict_all():
    register();cfg=config();meta=read(OUT/'metadata.json');split=read(OUT/'splits.json')
    rows=[]
    for domain in ['full','prefix']:
        counts,clips=load_domain(domain)
        for s in split:
            indices=np.asarray(s['test_indices']);test_clips=[clips[i] for i in indices]
            for method in cfg['methods']:
                for seed in cfg['seeds']:
                    for branch in ['frozen','updated']:
                        train_name=split[0]['day'] if branch=='frozen' else s['day']
                        path=OUT/'models'/domain/train_name/f'{method}_{seed}'/'model.joblib'
                        model=joblib.load(path);result=predict(model,counts[indices])
                        assert not set(model['train_clip_ids'])&set(test_clips)
                        for j,(idx,clip) in enumerate(zip(indices,test_clips)):
                            row={'domain':domain,'day':s['day'],'clip_id':clip,'recording':meta[idx]['recording'],
                                 'method':method,'seed':seed,'branch':branch,'model_id':model['model_id'],
                                 'train_n':len(model['train_clip_ids']),'cluster_id':int(result['assignments'][j]),
                                 'fallback':bool(result['fallback'][j]),'batch_amortized_predict_ms':result['batch_predict_seconds']*1000/len(indices)}
                            if domain=='prefix':
                                obs=read(OUT/'observations'/f'{clip}.json')
                                # Timed single-request path; cached graphlet extraction is reported separately.
                                tick=time.perf_counter();single=predict(model,counts[idx:idx+1]);elapsed=(time.perf_counter()-tick)*1000
                                assert single['regions'][0]==result['regions'][j]
                                row.update(predicted_region=int(result['regions'][j]),
                                    region_probabilities=result['probabilities'][j].tolist(),
                                    prior_region=int(model['region_prior'].argmax()),
                                    current_region=obs['current_region'],cut_frame=obs['cut_frame'],cut_timestamp=obs['cut_timestamp'],
                                    decision_latency_ms=elapsed,prefix_extraction_seconds=obs['prefix']['seconds'])
                            rows.append(row)
    save(OUT/'predictions_unscored.json',rows)
    print(f'Saved {len(rows)} predictions without reading activity labels',flush=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['register','prepare','train','predict','all'])
    parser.add_argument('--workers',type=int,default=4);args=parser.parse_args()
    if args.stage=='register':register()
    if args.stage in ['prepare','all']:prepare(args.workers)
    if args.stage in ['train','all']:train(args.workers)
    if args.stage in ['predict','all']:predict_all()

if __name__=='__main__':main()
