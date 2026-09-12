"""Run preparation, distances, unlabeled models and predictions. No scoring imports."""
from __future__ import annotations
import common as c
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
import threading
import joblib
import numpy as np
from scipy import sparse
from scipy.spatial.distance import cdist
import psutil
from threadpoolctl import threadpool_limits
from core import (window_counts, skeleton_frames, SequenceLearner, dtw_cost,
                  GraphletWeighting, shuffle_windows, KMedoids)

class MemoryMonitor:
    """Sample process working set, including loaded data/library overhead."""
    def __enter__(self):
        self.stop = threading.Event()
        self.process = psutil.Process()
        self.start_rss = self.peak = self.process.memory_info().rss
        def watch():
            while not self.stop.wait(.05):
                self.peak = max(self.peak, self.process.memory_info().rss)
        self.thread = threading.Thread(target=watch, daemon=True); self.thread.start()
        return self
    def __exit__(self, *_):
        self.peak = max(self.peak, self.process.memory_info().rss)
        self.stop.set(); self.thread.join()

def prepare_one(clip):
    from duckworth.observations import load_clip
    from duckworth.features import observation_files_sha256
    cache = c.CACHE / f'{clip}.json'
    record = c.read(cache)
    raw = c.SOURCE / 'raw/text' / clip
    digest = observation_files_sha256(raw)
    if digest != record['observation_files_sha256']:
        raise ValueError(f'Original raw bytes do not match interval cache: {clip}')
    observations = load_clip(raw)
    if len(observations[0]) != record['frames']:
        raise ValueError(f'Frame count mismatch: {clip}')
    objects = c.read(c.SOURCE / 'raw/objects.json')['objects']
    skel = skeleton_frames(observations[1], observations[2], observations[3], objects)
    with (raw / 'label.txt').open(encoding='utf-8') as f:
        recording = f.readline().strip()  # metadata only, never the activity line
    return {'record': record, 'skeleton': skel,
            'metadata': {'clip_id': clip, 'recording': recording, 'day': recording.split('/')[0]},
            'provenance': {'raw_sha256': digest, 'interval_cache_sha256': c.sha(cache),
                           'label_file_sha256': c.sha(raw / 'label.txt')}}

def make_splits(meta):
    days = np.asarray([m['day'] for m in meta])
    recordings = np.asarray([m['recording'] for m in meta])
    result = [{'name': 'full', 'train': list(range(len(meta))), 'test': list(range(len(meta)))}]
    for day in sorted(set(days)):
        train, test = np.flatnonzero(days != day), np.flatnonzero(days == day)
        if set(recordings[train]) & set(recordings[test]):
            raise ValueError('Recording leakage across day split')
        result.append({'name': day, 'train': train.tolist(), 'test': test.tolist()})
    return result

def prepare(workers):
    c.register()
    path = c.OUT / 'prepared.joblib'
    if path.exists():
        manifest = c.read(c.OUT / 'preparation.json')
        if c.sha(path) != manifest['prepared_sha256']:
            raise ValueError('Prepared observations modified')
        print('Verified existing prepared observations', flush=True); return
    started = time.perf_counter()
    source = np.load(c.SOURCE / 'outputs/author_2017/features.npz')
    clips, words, counts = source['clip_ids'].tolist(), source['words'].tolist(), source['counts']
    rows = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(prepare_one, clip): clip for clip in clips}
        for j, future in enumerate(as_completed(futures), 1):
            rows[futures[future]] = future.result()
            if j % 40 == 0 or j == len(clips): print(f'Raw/source integrity + skeleton {j}/{len(clips)}', flush=True)
    data = {'counts': counts, 'words': words, 'metadata': [], 'skeleton': [], 'windows': {w: [] for w in [4,8,16]}}
    provenance = {}; max_error = 0.; tied = 0; adjacent = 0; overlap = 0; occurrences = 0
    index = {word: j for j, word in enumerate(words)}
    for i, clip in enumerate(clips):
        item = rows[clip]; r = item['record']; actual = Counter(str(o[0]) for o in r['occurrences'])
        if actual != Counter(r['counts']): raise ValueError('Occurrence counts differ from source cache')
        expected = np.zeros(len(words), dtype=int)
        for word, number in actual.items(): expected[index[word]] = number
        np.testing.assert_array_equal(expected, counts[i])
        for width in [4,8,16]:
            wc = window_counts(r['occurrences'], r['frames'], words, width)
            err = float(np.max(np.abs(np.asarray(wc.sum(axis=0)).ravel() - counts[i])))
            if err > 1e-8: raise ValueError('Window mass failed to reconstruct source histogram')
            max_error = max(max_error, err); data['windows'][width].append(wc)
        seq = sorted(r['occurrences'], key=lambda a: a[1] + a[2])
        occurrences += len(seq); adjacent += max(0, len(seq)-1)
        for a,b in zip(seq, seq[1:]):
            tied += int(a[1]+a[2] == b[1]+b[2]); overlap += int(max(a[1],b[1]) <= min(a[2],b[2]))
        data['metadata'].append(item['metadata']); data['skeleton'].append(item['skeleton'])
        provenance[clip] = item['provenance']
    c.OUT.mkdir(parents=True, exist_ok=True)
    joblib.dump(data, path, compress=3)
    c.save(c.OUT / 'splits.json', make_splits(data['metadata']))
    c.save(c.OUT / 'source_manifest.json', provenance)
    c.save(c.OUT / 'preparation.json', {'clips': len(clips), 'frames': sum(len(a) for a in data['skeleton']),
        'recordings': len(set(m['recording'] for m in data['metadata'])), 'days': sorted(set(m['day'] for m in data['metadata'])),
        'original_words': len(words), 'occurrences': occurrences, 'adjacent_midpoint_pairs': adjacent,
        'tied_midpoint_pairs': tied, 'overlapping_midpoint_pairs': overlap,
        'max_histogram_reconstruction_error': max_error, 'prepared_sha256': c.sha(path),
        'source_manifest_sha256': c.sha(c.OUT / 'source_manifest.json'), 'wall_seconds': time.perf_counter()-started,
        'skeleton_missing_values': int(sum(np.isnan(a).sum() for a in data['skeleton'])),
        'cache_status': 'Reused source interval extraction; all raw pose/robot byte digests verified; every occurrence/histogram reconciled; skeleton reparsed',
        'labels_parsed': False})
    print('Preparation complete; no activity labels parsed', flush=True)

def distance_groups():
    return [('histogram_medoids',8), ('graphlet_dtw',8), ('graphlet_dtw',4), ('graphlet_dtw',16),
            ('skeleton_dtw',8), ('skeleton_object_dtw',8)]

def distance_path(split, method, window, seed=None):
    suffix = f'_{seed}' if method == 'graphlet_shuffled' else ''
    return c.OUT / 'distances' / split / (c.method_key(method, window) + suffix + '.npy')

def distance_task(task):
    split, method, window = task
    path = distance_path(split['name'], method, window)
    summary_path = path.with_suffix('.json')
    if summary_path.exists():
        old = c.read(summary_path)
        for file, digest in old['distance_files'].items():
            if c.sha(c.OUT / file) != digest: raise ValueError('Distance cache modified')
        return f"{split['name']}/{c.method_key(method,window)} cached"
    started = time.perf_counter()
    with MemoryMonitor() as memory, threadpool_limits(limits=1):
        data = joblib.load(c.OUT / 'prepared.joblib')
        learner = SequenceLearner(method, 501, window)
        seqs = learner.encode_fit(data, split['train'])
        size = len(seqs); matrices = {'true': np.zeros((size,size))}
        offsets = np.r_[0, np.cumsum([s.shape[0] for s in seqs])]
        if method == 'graphlet_dtw' and window == 8:
            permutations = {}
            for seed in c.config()['seeds']:
                matrices[str(seed)] = np.zeros((size,size))
                permutations[str(seed)] = [np.asarray(shuffle_windows(np.arange(s.shape[0]).reshape(-1,1),data['metadata'][i]['clip_id'],seed)).ravel()
                                           for i,s in enumerate(seqs)]
        else: permutations = {}
        if learner.metric == 'cosine':
            stacked = sparse.vstack(seqs,format='csr')
            zero = np.asarray(stacked.multiply(stacked).sum(axis=1)).ravel() == 0
        else: stacked = np.vstack(seqs)
        dtw_cost(np.zeros((2,2)))  # compilation belongs to measured distance stage
        for i,a in enumerate(seqs):
            if learner.metric == 'cosine':
                costs = np.clip(1. - (a @ stacked.T).toarray(), 0., 2.)
                costs[zero[offsets[i]:offsets[i+1]], :] = 1.
                costs[np.ix_(zero[offsets[i]:offsets[i+1]], zero)] = 0.
            else: costs = cdist(a,stacked) / np.sqrt(a.shape[1])
            for j in range(i):
                block = costs[:,offsets[j]:offsets[j+1]]
                value = float(block[0,0]) if method == 'histogram_medoids' else float(dtw_cost(np.ascontiguousarray(block)))
                matrices['true'][i,j] = matrices['true'][j,i] = value
                for key, perms in permutations.items():
                    value = float(dtw_cost(np.ascontiguousarray(block[np.ix_(perms[i],perms[j])])))
                    matrices[key][i,j] = matrices[key][j,i] = value
        path.parent.mkdir(parents=True,exist_ok=True)
        files = {}
        for key, matrix in matrices.items():
            if not np.isfinite(matrix).all() or not np.allclose(matrix,matrix.T): raise ValueError('Invalid distance matrix')
            target = path if key == 'true' else distance_path(split['name'],'graphlet_shuffled',8,int(key))
            np.save(target, matrix)
            files[str(target.relative_to(c.OUT)).replace('\\','/')] = c.sha(target)
        empty = (sum(int(np.count_nonzero(np.asarray(s.multiply(s).sum(axis=1)).ravel()==0)) for s in seqs)
                 if learner.metric == 'cosine' else 0)
    c.save(summary_path, {'split': split['name'],'method':method,'window':window,'wall_seconds':time.perf_counter()-started,
        'distance_files':files,'process_peak_rss_bytes_sampled':memory.peak,'process_start_rss_bytes':memory.start_rss,
        'rss_includes_data_and_libraries':True,'train_n':len(split['train']),'total_windows':int(offsets[-1]),'empty_windows':empty,
        'graphlet_features':int(learner.weighting.keep.sum()) if hasattr(learner.weighting,'keep') else None,
        'shuffle_count':len(permutations),'no_test_test_information_used_for_fitting':True})
    return f"{split['name']}/{c.method_key(method,window)} {time.perf_counter()-started:.1f}s"

def distances(workers):
    c.register()
    tasks = [(s,m,w) for s in c.read(c.OUT/'splits.json') for m,w in distance_groups()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for j,f in enumerate(as_completed([pool.submit(distance_task,t) for t in tasks]),1):
            print(f'Distances {j}/{len(tasks)}: {f.result()}',flush=True)

def fit_task(task):
    split,method,window,seed = task
    directory = c.model_path(split['name'],method,window,seed)
    summary = directory/'fit.json'
    if summary.exists():
        old=c.read(summary)
        for name,digest in old['files'].items():
            if c.sha(directory/name)!=digest: raise ValueError('Saved model changed')
        return f"{directory.name} cached"
    with MemoryMonitor() as memory, threadpool_limits(limits=1):
        data=joblib.load(c.OUT/'prepared.joblib'); tr=np.asarray(split['train']); te=np.asarray(split['test'])
        started=time.perf_counter()
        if method in ['lda','v7_2017']:
            old=c.legacy()
            model=old.train_model(data['counts'][tr],[data['metadata'][i]['clip_id'] for i in tr],method,seed,c.config()['baseline'])
            train_labels=model['assignments']; fit_seconds=time.perf_counter()-started
            started=time.perf_counter()
            if split['name']=='full': pred=train_labels.copy(); fallback=~model['valid']
            else:
                prediction=old.predict(model,data['counts'][te]);pred=prediction['assignments'];fallback=prediction['fallback']
            representatives=[]
            # Representatives are selected without class labels.
            for label in sorted(set(train_labels)):
                ids=np.flatnonzero(train_labels==label)
                x=model['train_x'][ids]; centre=x.mean(axis=0)
                pos=ids[np.argmin(np.square(x-centre).sum(axis=1))]
                representatives.append({'cluster':int(label),'clip_id':model['train_clip_ids'][pos]})
            objective=None;rest=[]
        else:
            distance=np.load(distance_path(split['name'],method,window,seed),mmap_mode='r')
            model=SequenceLearner(method,seed,window).fit(data,tr,_distance=distance[np.ix_(tr,tr)])
            train_labels=model.assignments;fit_seconds=time.perf_counter()-started
            started=time.perf_counter()
            pred=(train_labels.copy() if split['name']=='full'
                  else distance[np.ix_(te,tr[model.clusterer.medoid_indices])].argmin(axis=1))
            fallback=np.zeros(len(te),dtype=bool)
            representatives=[{'cluster':i,'clip_id':clip} for i,clip in enumerate(model.medoid_clip_ids)]
            objective=model.clusterer.objective;rest=model.clusterer.restarts
        predict_seconds=time.perf_counter()-started
        directory.mkdir(parents=True,exist_ok=True)
        joblib.dump(model,directory/'model.joblib',compress=3)
        np.savez_compressed(directory/'assignments.npz',train_indices=tr,train_clusters=train_labels,
                            test_indices=te,test_clusters=pred,fallback=fallback)
    c.save(summary, {'split':split['name'],'method':method,'window':window,'seed':seed,
        'train_n':len(tr),'test_n':len(te),'fit_seconds_excluding_shared_distances':fit_seconds,
        'assignment_seconds_using_cached_distances':predict_seconds,
        'process_peak_rss_bytes_sampled':memory.peak,'rss_includes_data_libraries_and_reused_worker_memory':True,
        'model_bytes':(directory/'model.joblib').stat().st_size,'representatives':representatives,
        'actual_clusters':len(set(train_labels)),'objective':objective,'restarts':rest,
        'files':{p:c.sha(directory/p) for p in ['model.joblib','assignments.npz']},
        'completed_utc':datetime.now(timezone.utc).isoformat(),'activity_labels_parsed':False})
    return f"{split['name']}/{directory.name} fit={fit_seconds:.2f}s"

def train(workers):
    c.register()
    tasks=[(s,m,w,seed) for s in c.read(c.OUT/'splits.json') for m,w in c.experiment_specs() for seed in c.config()['seeds']]
    started=time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for j,f in enumerate(as_completed([pool.submit(fit_task,t) for t in tasks]),1):
            print(f'Unlabeled model {j}/{len(tasks)}: {f.result()}',flush=True)
    c.save(c.OUT/'training_complete.json',{'models':len(tasks),'completed_utc':datetime.now(timezone.utc).isoformat(),
           'wall_seconds_this_invocation':time.perf_counter()-started,'activity_labels_parsed':False,
           'fit_file_hashes':{str(c.model_path(s['name'],m,w,seed).relative_to(c.OUT)).replace('\\','/')+'/fit.json':
                             c.sha(c.model_path(s['name'],m,w,seed)/'fit.json') for s,m,w,seed in tasks}})

def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['register','prepare','distances','train','all'])
    parser.add_argument('--workers',type=int,default=2);args=parser.parse_args()
    if args.stage=='register':c.register()
    if args.stage in ['prepare','all']:prepare(args.workers)
    if args.stage in ['distances','all']:distances(args.workers)
    if args.stage in ['train','all']:train(args.workers)

if __name__=='__main__':main()
