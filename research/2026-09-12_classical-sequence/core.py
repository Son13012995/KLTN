"""Classical unlabeled representations, exact DTW and PAM k-medoids."""
from __future__ import annotations
import common
import hashlib
import warnings
import numpy as np
from scipy import sparse
from scipy.spatial.distance import cdist
from sklearn.preprocessing import normalize
from numba import njit

def window_counts(occurrences, frames, words, window):
    if frames < 1 or window < 1:
        raise ValueError('Positive frame/window length required')
    index = {str(w): j for j, w in enumerate(words)}
    rows, cols, mass = [], [], []
    # Canonical enumeration gives tie/order invariance including floating summation.
    for word, start, end in sorted(occurrences, key=lambda z: (str(z[0]), z[1], z[2])):
        if not np.isfinite([start, end]).all() or not 0 <= start <= end < frames:
            raise ValueError('Graphlet interval outside clip')
        if str(word) not in index:
            continue
        for row in range(int(start // window), int(end // window) + 1):
            overlap = max(0., min(end + 1., (row + 1) * window, frames) - max(start, row * window))
            rows.append(row); cols.append(index[str(word)]); mass.append(overlap / (end - start + 1.))
    result = sparse.coo_matrix((mass, (rows, cols)), shape=((frames + window - 1) // window, len(words))).tocsr()
    result.sum_duplicates()
    return result

class GraphletWeighting:
    def fit(self, counts, min_df=6):
        counts = np.asarray(counts)
        df = (counts > 0).sum(axis=0)
        self.keep = df >= min_df
        if not self.keep.any():
            raise ValueError('No train words meet minimum df')
        self.idf = np.log(len(counts) / df[self.keep])
        self.n_train = len(counts)
        return self

    def transform(self, counts):
        x = sparse.csr_matrix(counts)[:, self.keep].copy().astype(np.float64)
        x.data = np.log1p(x.data)
        return normalize(x.multiply(self.idf).tocsr(), norm='l2').tocsr()

def skeleton_frames(camera, positions, yaws, objects):
    from duckworth.observations import camera_to_map
    cfg = common.config()
    valid = {k: np.isfinite(v).all(axis=1) & (v[:, 2] > 0) for k, v in camera.items()}
    scale = np.maximum(np.linalg.norm(camera['left_shoulder'] - camera['right_shoulder'], axis=1), .1)
    base_valid = valid['torso'] & valid['left_shoulder'] & valid['right_shoulder']
    blocks = []
    for joint in cfg['skeleton_joints']:
        a = (camera[joint] - camera['torso']) / scale[:, None]
        a[~(base_valid & valid[joint])] = np.nan
        blocks.append(a)
    pose = np.column_stack(blocks)
    velocity = np.vstack([np.zeros((1, pose.shape[1])), np.diff(pose, axis=0)])
    velocity[0, ~np.isfinite(pose[0])] = np.nan
    pose = np.column_stack([pose, velocity])
    mapped = camera_to_map({h: camera[h] for h in ['left_hand', 'right_hand']}, positions, yaws)
    centers = np.asarray([objects[k] for k in sorted(objects)])
    distance = []
    for hand in ['left_hand', 'right_hand']:
        a = np.linalg.norm(mapped[hand][:, None, :] - centers[None, :, :], axis=2)
        a[~valid[hand]] = np.nan
        distance.append(a)
    return np.column_stack([pose, *distance])

class SkeletonScaling:
    def fit(self, arrays, include_objects=False):
        self.width = 64 if include_objects else 36
        data = np.vstack([a[:, :self.width] for a in arrays])
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            self.median = np.nanmedian(data, axis=0)
        self.median = np.nan_to_num(self.median, nan=0.)
        filled = np.where(np.isfinite(data), data, self.median)
        self.mean = filled.mean(axis=0)
        self.scale = filled.std(axis=0)
        self.scale[self.scale < 1e-12] = 1.
        return self

    def transform(self, array, window=8):
        a = np.asarray(array[:, :self.width], dtype=float)
        missing = ~np.isfinite(a)
        z = (np.where(missing, self.median, a) - self.mean) / self.scale
        z = np.column_stack([z, missing.astype(float)])
        return np.stack([z[i:i + window].mean(axis=0) for i in range(0, len(z), window)])

def shuffle_windows(x, clip_id, seed):
    salt = int.from_bytes(hashlib.sha256(str(clip_id).encode()).digest()[:4], 'little')
    rng = np.random.RandomState((int(seed) + salt + common.config()['shuffle_seed_offset']) % 2**32)
    return x[rng.permutation(x.shape[0])]

def local_cost(a, b, metric):
    if metric == 'cosine':
        a = sparse.csr_matrix(a); b = sparse.csr_matrix(b)
        an = np.sqrt(np.asarray(a.multiply(a).sum(axis=1)).ravel())
        bn = np.sqrt(np.asarray(b.multiply(b).sum(axis=1)).ravel())
        den = an[:, None] * bn[None, :]
        sim = np.divide((a @ b.T).toarray(), den, out=np.zeros(den.shape), where=den > 0)
        cost = np.clip(1. - sim, 0., 2.)
        cost[(an == 0)[:, None] & (bn == 0)[None, :]] = 0.
        return np.ascontiguousarray(cost)
    if metric == 'euclidean':
        return np.ascontiguousarray(cdist(a, b) / np.sqrt(a.shape[1]))
    raise ValueError(metric)

@njit(cache=True, nogil=True)
def dtw_cost(cost):
    n, m = cost.shape
    previous = np.full(m + 1, np.inf)
    previous[0] = 0.
    for i in range(n):
        current = np.full(m + 1, np.inf)
        for j in range(m):
            current[j + 1] = cost[i, j] + min(previous[j], previous[j + 1], current[j])
        previous = current
    return previous[m] / (n + m)

def dtw(a, b, metric='cosine'):
    if a.shape[0] == 0 or b.shape[0] == 0:
        raise ValueError('Empty sequence, not an empty window')
    return float(dtw_cost(local_cost(a, b, metric)))

@njit(cache=True, nogil=True)
def pam_optimize(distance, medoids, max_iter, tolerance):
    n = len(distance); k = len(medoids)
    medoids = medoids.copy()
    iterations = 0
    for iteration in range(max_iter):
        nearest = np.zeros(n, dtype=np.int64)
        first = np.full(n, np.inf); second = np.full(n, np.inf)
        for i in range(n):
            for j in range(k):
                d = distance[i, medoids[j]]
                if d < first[i]:
                    second[i] = first[i]; first[i] = d; nearest[i] = j
                elif d < second[i]:
                    second[i] = d
        best = -tolerance; best_h = -1; best_j = -1
        for h in range(n):
            if h in medoids:
                continue
            changes = np.zeros(k)
            base = 0.
            for i in range(n):
                alt = min(distance[i, h], first[i])
                base += alt - first[i]
                changes[nearest[i]] += min(distance[i, h], second[i]) - alt
            for j in range(k):
                delta = base + changes[j]
                if delta < best:
                    best = delta; best_h = h; best_j = j
        if best_h < 0:
            break
        medoids[best_j] = best_h
        iterations += 1
    return medoids, iterations

class KMedoids:
    def __init__(self, k=11, seed=501, n_init=10, max_iter=100, tolerance=1e-10):
        self.k, self.seed, self.n_init = k, seed, n_init
        self.max_iter, self.tolerance = max_iter, tolerance

    def fit(self, distance):
        d = np.asarray(distance, dtype=float)
        if d.ndim != 2 or d.shape[0] != d.shape[1] or not np.isfinite(d).all() or (d < -1e-12).any():
            raise ValueError('Finite nonnegative square dissimilarities required')
        if not np.allclose(d, d.T, atol=1e-10) or not np.allclose(d.diagonal(), 0., atol=1e-10):
            raise ValueError('Symmetric zero-diagonal dissimilarities required')
        if not 1 < self.k <= len(d):
            raise ValueError('Invalid cluster count')
        rng = np.random.RandomState(self.seed)
        self.objective = np.inf
        self.restarts = []
        for _ in range(self.n_init):
            chosen = [int(rng.randint(len(d)))]
            while len(chosen) < self.k:
                probs = np.square(d[:, chosen].min(axis=1)); probs[chosen] = 0.
                remaining = np.setdiff1d(np.arange(len(d)), chosen)
                chosen.append(int(rng.choice(len(d), p=probs / probs.sum())) if probs.sum() > 0 else int(rng.choice(remaining)))
            medoids, iterations = pam_optimize(d, np.asarray(chosen), self.max_iter, self.tolerance)
            medoids = np.sort(medoids)
            labels = d[:, medoids].argmin(axis=1)
            objective = float(d[np.arange(len(d)), medoids[labels]].sum())
            self.restarts.append({'objective': objective, 'iterations': int(iterations)})
            if objective < self.objective:
                self.objective, self.medoid_indices, self.labels = objective, medoids, labels
        return self

    def predict(self, distances_to_training):
        return np.asarray(distances_to_training)[:, self.medoid_indices].argmin(axis=1)

class SequenceLearner:
    """Public fit/predict interface accepts observations only; never activity names."""
    def __init__(self, method='graphlet_dtw', seed=501, window=8):
        self.method, self.seed, self.window = method, seed, window

    def encode_fit(self, data, train):
        self.train_indices = np.asarray(train, dtype=int)
        self.train_clip_ids = [data['metadata'][i]['clip_id'] for i in train]
        if self.method.startswith('skeleton'):
            self.weighting = SkeletonScaling().fit([data['skeleton'][i] for i in train], self.method == 'skeleton_object_dtw')
            self.metric = 'euclidean'
        else:
            self.weighting = GraphletWeighting().fit(data['counts'][train], common.config()['minimum_document_frequency'])
            self.metric = 'cosine'
        return self.encode(data, range(len(data['metadata'])))

    def encode(self, data, indices):
        result = []
        for i in indices:
            if self.method.startswith('skeleton'):
                x = self.weighting.transform(data['skeleton'][i], self.window)
            elif self.method == 'histogram_medoids':
                x = self.weighting.transform(data['counts'][i:i+1])
            else:
                x = self.weighting.transform(data['windows'][self.window][i])
                if self.method == 'graphlet_shuffled':
                    x = shuffle_windows(x, data['metadata'][i]['clip_id'], self.seed)
            result.append(x)
        return result

    def fit(self, data, train, _distance=None):
        sequences = self.encode_fit(data, train)
        tr = np.asarray(train)
        if _distance is None:
            _distance = np.zeros((len(tr), len(tr)))
            for i in range(len(tr)):
                for j in range(i):
                    value = (local_cost(sequences[tr[i]], sequences[tr[j]], self.metric)[0, 0]
                             if self.method == 'histogram_medoids' else dtw(sequences[tr[i]], sequences[tr[j]], self.metric))
                    _distance[i, j] = _distance[j, i] = value
        self.clusterer = KMedoids(k=common.config()['n_clusters'], seed=self.seed, **common.config()['kmedoids']).fit(_distance)
        self.assignments = self.clusterer.labels
        self.prototypes = [sequences[tr[i]] for i in self.clusterer.medoid_indices]
        self.medoid_clip_ids = [self.train_clip_ids[i] for i in self.clusterer.medoid_indices]
        return self

    def predict(self, data, indices):
        encoded = self.encode(data, indices)
        d = np.empty((len(encoded), len(self.prototypes)))
        for i, seq in enumerate(encoded):
            for j, proto in enumerate(self.prototypes):
                d[i, j] = (local_cost(seq, proto, self.metric)[0, 0]
                           if self.method == 'histogram_medoids' else dtw(seq, proto, self.metric))
        return d.argmin(axis=1)
