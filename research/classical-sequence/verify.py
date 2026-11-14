"""Independent post-fit checks against raw inputs, persisted predictions and APIs."""
from __future__ import annotations
import common as c
from collections import Counter
import argparse
import ast
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
import time
import joblib
import numpy as np
from scipy import sparse
from threadpoolctl import threadpool_limits
from core import dtw,local_cost
from study import distance_path

def independent_scores(y,pred):
    yi=np.unique(y,return_inverse=True)[1];pi=np.unique(pred,return_inverse=True)[1]
    table=np.zeros((yi.max()+1,pi.max()+1),dtype=float)
    np.add.at(table,(yi,pi),1)
    n=table.sum();rows=table.sum(axis=1);cols=table.sum(axis=0)
    entropy=lambda a:-sum((v/n)*np.log(v/n) for v in a if v>0)
    ht,hp=entropy(rows),entropy(cols)
    mi=sum(table[i,j]/n*np.log(table[i,j]*n/(rows[i]*cols[j])) for i,j in zip(*np.nonzero(table)))
    h=1. if ht==0 else mi/ht;co=1. if hp==0 else mi/hp
    v=2*h*co/(h+co) if h+co else 0.
    choose=lambda x:x*(x-1)/2
    both=choose(table).sum();a=choose(rows).sum();b=choose(cols).sum()
    expected=a*b/choose(n) if n>1 else 0.;den=(a+b)/2-expected
    ari=(both-expected)/den if abs(den)>1e-12 else 1.
    return {'v_measure':float(v),'ari':float(ari),'homogeneity':float(h),'completeness':float(co)}

def frame_reference(record,words,window):
    """Independent frame-by-frame integration, only for small original clips."""
    index={w:i for i,w in enumerate(words)}
    frames=np.zeros((record['frames'],len(words)))
    for word,start,end in record['occurrences']:
        if start!=int(start) or end!=int(end):raise ValueError('Expected original integer frame clock')
        frames[int(start):int(end)+1,index[word]]+=1./(end-start+1)
    return np.stack([frames[i:i+window].sum(axis=0) for i in range(0,len(frames),window)])

def verify(raw_reextract=True):
    c.register();start=time.perf_counter();data=joblib.load(c.OUT/'prepared.joblib')
    prep=c.read(c.OUT/'preparation.json');manifest=c.read(c.OUT/'source_manifest.json')
    if c.sha(c.OUT/'prepared.joblib')!=prep['prepared_sha256']:raise ValueError('Prepared data hash mismatch')
    evaluation=c.read(c.OUT/'evaluation.json');meta=data['metadata'];cfg=c.config();splits=c.read(c.OUT/'splits.json')
    y=np.asarray([(c.SOURCE/'raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
    if len(set(y))!=11:raise ValueError('Incorrect activity labels')
    for row in meta:
        cid=row['clip_id']
        if c.sha(c.CACHE/f'{cid}.json')!=manifest[cid]['interval_cache_sha256']:raise ValueError('Source interval cache modified')
        if c.sha(c.SOURCE/'raw/text'/cid/'label.txt')!=manifest[cid]['label_file_sha256']:raise ValueError('Source labels modified')
    max_mass=0.
    for width,seqs in data['windows'].items():
        for i,a in enumerate(seqs):
            error=float(abs(np.asarray(a.sum(axis=0)).ravel()-data['counts'][i]).max());max_mass=max(max_mass,error)
    if max_mass>1e-8:raise ValueError('Histogram mass not conserved')
    # Select one small real recording clip from every day, plus typical vid1.
    selected=[min([i for i,m in enumerate(meta) if m['day']==day],key=lambda i:len(data['skeleton'][i])) for day in sorted(set(m['day'] for m in meta))]
    selected=sorted(set(selected+[next(i for i,m in enumerate(meta) if m['clip_id']=='vid1')]))
    reextractions=[]
    if raw_reextract:
        sys.path.insert(0,str(c.SOURCE))
        from duckworth.features import extract_clip
        from temporal.encoding import capture_intervals
        objects=c.read(c.SOURCE/'raw/objects.json')['objects'];source_cfg=c.read(c.SOURCE/'configs/author_2017.json')
        for i in selected:
            cid=meta[i]['clip_id'];record=c.read(c.CACHE/f'{cid}.json')
            with capture_intervals(record['frames']) as observed:
                fresh=extract_clip(c.SOURCE/'raw/text'/cid,objects,source_cfg)
            if Counter(tuple(o) for o in observed['occurrences'])!=Counter(tuple(o) for o in record['occurrences']):
                raise ValueError(f'Fresh original QSR occurrences changed for {cid}')
            if fresh['histogram']!=record['counts']:raise ValueError('Fresh graphlet histogram differs')
            for width in [4,8,16]:np.testing.assert_allclose(frame_reference(record,data['words'],width),data['windows'][width][i].toarray(),atol=1e-10)
            reextractions.append({'clip_id':cid,'frames':record['frames'],'histogram_and_interval_identity':True})
            print(f'Fresh raw QSR verified: {cid}',flush=True)
    import csv
    with (c.OUT/'runs.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    recorded={(r['split'],r['method'],int(r['seed'])):r for r in rows}
    checks=[];times={};max_metric_error=0.;distance_errors=[]
    for split in splits:
        tr=np.asarray(split['train']);te=np.asarray(split['test'])
        if split['name']!='full' and set(meta[i]['recording'] for i in tr)&set(meta[i]['recording'] for i in te):raise ValueError('Recording overlap')
        for method,width in c.experiment_specs():
            key=c.method_key(method,width)
            for seed in cfg['seeds']:
                directory=c.model_path(split['name'],method,width,seed);fit=c.read(directory/'fit.json')
                for file,digest in fit['files'].items():
                    if c.sha(directory/file)!=digest:raise ValueError('Persisted model/assignments changed')
                assignment=np.load(directory/'assignments.npz');model=joblib.load(directory/'model.joblib')
                own=independent_scores(y[te],assignment['test_clusters'])
                for metric,value in own.items():max_metric_error=max(max_metric_error,abs(value-float(recorded[split['name'],key,seed][metric])))
                positions=np.unique(np.linspace(0,len(te)-1,min(5,len(te)),dtype=int));ids=te[positions]
                if method in ['lda','v7_2017']:
                    keep=(data['counts'][tr]>0).sum(axis=0)>=cfg['minimum_document_frequency']
                    np.testing.assert_array_equal(model['keep'],keep)
                    np.testing.assert_allclose(model['idf'],np.log(len(tr)/(data['counts'][tr][:,keep]>0).sum(axis=0)))
                    if split['name']=='full':
                        np.testing.assert_array_equal(model['assignments'],assignment['test_clusters'])
                    else:
                        predicted=[]
                        for i in ids:
                            tick=time.perf_counter();result=c.legacy().predict(model,data['counts'][i:i+1]);elapsed=time.perf_counter()-tick
                            times.setdefault(key,[]).append(elapsed*1000);predicted.append(result['assignments'][0])
                        np.testing.assert_array_equal(predicted,assignment['test_clusters'][positions])
                else:
                    if method.startswith('skeleton'):
                        from core import SkeletonScaling
                        reference=SkeletonScaling().fit([data['skeleton'][i] for i in tr],method=='skeleton_object_dtw')
                        for name in ['median','mean','scale']:np.testing.assert_allclose(getattr(model.weighting,name),getattr(reference,name))
                    else:
                        df=(data['counts'][tr]>0).sum(axis=0);keep=df>=cfg['minimum_document_frequency']
                        np.testing.assert_array_equal(model.weighting.keep,keep)
                        np.testing.assert_allclose(model.weighting.idf,np.log(len(tr)/df[keep]))
                    predicted=[]
                    for i in ids:
                        tick=time.perf_counter();result=model.predict(data,[i]);elapsed=time.perf_counter()-tick
                        times.setdefault(key,[]).append(elapsed*1000);predicted.append(result[0])
                    np.testing.assert_array_equal(predicted,assignment['test_clusters'][positions])
                    # Check saved distances independently through the public transform/distance path.
                    matrix=np.load(distance_path(split['name'],method,width,seed),mmap_mode='r')
                    seqs=model.encode(data,ids[:2])
                    if len(seqs)==2:
                        value=local_cost(*seqs,model.metric)[0,0] if method=='histogram_medoids' else dtw(*seqs,model.metric)
                        distance_errors.append(abs(value-matrix[ids[0],ids[1]]))
                    np.testing.assert_array_equal(assignment['train_clusters'],matrix[np.ix_(tr,tr[model.clusterer.medoid_indices])].argmin(axis=1))
                    if not set(model.medoid_clip_ids)<=set(model.train_clip_ids):raise ValueError('Prototype leakage')
                checks.append({'split':split['name'],'method':key,'seed':seed,'persisted_predictions_match_api':True})
        print(f"Verified saved models and metrics: {split['name']}",flush=True)
    if max_metric_error>1e-10 or max(distance_errors,default=0)>1e-10:raise ValueError('Independent numerical discrepancy')
    # The training modules must not import the scorer or neural frameworks.
    imports=set()
    for file in ['study.py','core.py','common.py']:
        for node in ast.walk(ast.parse((c.ROOT/file).read_text(encoding='utf-8'))):
            if isinstance(node,ast.Import):imports.update(a.name.split('.')[0] for a in node.names)
            elif isinstance(node,ast.ImportFrom) and node.module:imports.add(node.module.split('.')[0])
    banned=imports & {'torch','tensorflow','keras','evaluate'}
    if banned:raise ValueError(f'Forbidden training import: {banned}')
    historical_path=c.ROOT/'historical_manifest.json'
    if historical_path.exists():
        for path,digest in c.read(historical_path).items():
            if c.sha(c.ROOT.parents[1]/path)!=digest:raise ValueError(f'Historical artifact changed: {path}')
    result={'passed':True,'models_verified':len(checks),'raw_qsr_reextractions':reextractions,
        'all_source_interval_cache_hashes_verified':len(meta),'all_label_file_hashes_verified':len(meta),
        'maximum_histogram_mass_error':max_mass,'maximum_independent_metric_error':max_metric_error,
        'maximum_distance_error':max(distance_errors,default=0),'activity_classes':len(set(y)),
        'no_neural_framework_or_scorer_import_in_training':not banned,'historical_manifest_unchanged':historical_path.exists(),
        'public_api_checks':checks,'prediction_latency_ms':{m:{'median':float(np.median(v)),'p95':float(np.quantile(v,.95)),'calls':len(v)} for m,v in times.items()},
        'latency_scope':'Fresh public predict calls on five deterministic spread-out clips per saved model; model/data already loaded; includes representation transform and DTW to medoids, excludes raw acquisition/QSR extraction. No robot FPS claim.',
        'wall_seconds':time.perf_counter()-start,'completed_utc':datetime.now(timezone.utc).isoformat()}
    c.save(c.OUT/'verification.json',result)
    print('Independent verification PASSED',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--skip-raw-reextract',action='store_true');args=parser.parse_args()
    with threadpool_limits(limits=1):verify(not args.skip_raw_reextract)
