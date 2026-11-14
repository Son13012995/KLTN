"""
run_sequence_study.py - QSR Sequence Models vs Histogram
"""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import json, os, time, random
from pathlib import Path
from collections import Counter

import numpy as np
from sklearn.cluster import SpectralClustering
from sklearn.preprocessing import normalize
from sklearn.metrics import v_measure_score, adjusted_rand_score
from sklearn.neighbors import NearestNeighbors
from sklearn.feature_extraction.text import TfidfVectorizer

CACHE_DIR   = Path("D:/KLTN/research/2026-09-07_duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache")
FEAT_NPZ    = Path("D:/KLTN/research/2026-09-07_duckworth-reproduction/outputs/author_2017/features.npz")
RAW_DIR     = Path("D:/KLTN/research/2026-09-07_duckworth-reproduction/raw/text")
OUT_DIR     = Path("D:/KLTN/research/2026-09-07_duckworth-reproduction/outputs/sequence_study_v1")

N_CLUSTERS  = 11
MIN_DF      = 6
SEEDS       = [101, 102, 103, 104, 105]
N_GRAM_MAX  = 2
K_NN        = 23

OUT_DIR.mkdir(parents=True, exist_ok=True)

feat = np.load(FEAT_NPZ, allow_pickle=True)
clip_ids   = list(feat["clip_ids"])
words_hist = list(feat["words"])

def load_labels(raw_dir, clip_ids):
    labels = []
    for cid in clip_ids:
        lf = raw_dir / cid / "label.txt"
        labels.append(lf.read_text().strip() if lf.exists() else "unknown")
    return np.array(labels)

y_true_str = load_labels(RAW_DIR, clip_ids)
unique_labels = sorted(set(y_true_str))
label2int = {l: i for i, l in enumerate(unique_labels)}
y_true = np.array([label2int[l] for l in y_true_str])
print(f"Clips: {len(clip_ids)} | Classes: {len(unique_labels)}")

print("[1] Trích sequences...")
t0 = time.time()
sequences_raw = []
for cid in clip_ids:
    cache_file = CACHE_DIR / f"{cid}.json"
    if not cache_file.exists():
        sequences_raw.append([])
        continue
    d = _layout_json.loads(cache_file.read_text())
    occ = d.get("occurrences", [])
    occ_sorted = sorted(occ, key=lambda x: (x[1] + x[2]) / 2.0)
    sequences_raw.append([str(o[0]) for o in occ_sorted])
print(f"  Done {time.time()-t0:.1f}s | mean len={np.mean([len(s) for s in sequences_raw]):.0f}")

print("[2] Phuong an A: n-gram TF-IDF...")
corpus_ngram = []
for seq in sequences_raw:
    tokens = list(seq)
    for i in range(len(seq)-1):
        tokens.append(seq[i] + "__" + seq[i+1])
    corpus_ngram.append(" ".join(tokens) if tokens else "_empty_")

vec = TfidfVectorizer(min_df=MIN_DF, sublinear_tf=True, use_idf=True,
                      smooth_idf=False, token_pattern=r"[^\s]+")
X_ng = normalize(vec.fit_transform(corpus_ngram).toarray(), norm="l2")
print(f"  n-gram vocab={X_ng.shape[1]}")

hist_raw = feat["counts"].astype(np.float64)
mask_df  = (hist_raw > 0).sum(axis=0) >= MIN_DF
X_h      = hist_raw[:, mask_df]
tf_h     = np.log1p(X_h)
idf_h    = np.log(len(clip_ids) / (X_h > 0).sum(axis=0).clip(1))
X_hn     = normalize(tf_h * idf_h, norm="l2")
print(f"  hist vocab={X_hn.shape[1]}")

def spectral_v7(X, k, seed, k_nn=23):
    nbrs = NearestNeighbors(n_neighbors=k_nn, metric="euclidean").fit(X)
    dists, indices = nbrs.kneighbors(X)
    N = X.shape[0]
    W = np.zeros((N, N))
    for i in range(N):
        si = dists[i, -1] + 1e-10
        for jp, j in enumerate(indices[i]):
            sj = dists[j, -1] + 1e-10
            w  = np.exp(-dists[i, jp]**2 / (si * sj))
            W[i, j] = max(W[i, j], w)
            W[j, i] = max(W[j, i], w)
    sc = SpectralClustering(n_clusters=k, affinity="precomputed",
                             assign_labels="kmeans", random_state=seed)
    return sc.fit_predict(W)

r_ng, r_h = [], []
for seed in SEEDS:
    lb = spectral_v7(X_ng, N_CLUSTERS, seed, K_NN)
    vm = v_measure_score(y_true, lb); ar = adjusted_rand_score(y_true, lb)
    r_ng.append({"seed": seed, "v_measure": float(vm), "ari": float(ar)})
    
    lb2 = spectral_v7(X_hn, N_CLUSTERS, seed, K_NN)
    vm2 = v_measure_score(y_true, lb2); ar2 = adjusted_rand_score(y_true, lb2)
    r_h.append({"seed": seed, "v_measure": float(vm2), "ari": float(ar2)})
    print(f"  seed={seed}: ngram V={vm:.5f}  hist V={vm2:.5f}  delta={vm-vm2:+.5f}")

mn_ng = float(np.mean([r["v_measure"] for r in r_ng]))
sd_ng = float(np.std([r["v_measure"] for r in r_ng]))
mn_h  = float(np.mean([r["v_measure"] for r in r_h]))
sd_h  = float(np.std([r["v_measure"] for r in r_h]))

print("[3] Phuong an B: GRU AE...")
try:
    import torch, torch.nn as nn
    from torch.nn.utils.rnn import pad_sequence as pad_seq

    gw_df = Counter()
    for seq in sequences_raw:
        gw_df.update(set(seq))
    vocab_set = {gw for gw, cnt in gw_df.items() if cnt >= MIN_DF}
    gw2idx = {gw: i+1 for i, gw in enumerate(sorted(vocab_set))}
    VS = len(gw2idx)
    print(f"  GRU vocab={VS}")

    seq_tensors = []
    for seq in sequences_raw:
        ids = [gw2idx[g] for g in seq if g in gw2idx]
        seq_tensors.append(torch.tensor(ids if ids else [0], dtype=torch.long))

    class GRUAE(nn.Module):
        def __init__(self, vs, ed=32, hd=64, ld=32):
            super().__init__()
            self.emb = nn.Embedding(vs+1, ed, padding_idx=0)
            self.enc = nn.GRU(ed, hd, batch_first=True, bidirectional=True)
            self.fc1 = nn.Linear(hd*2, ld)
            self.fc2 = nn.Linear(ld, hd)
            self.dec = nn.GRU(ed, hd, batch_first=True)
            self.out = nn.Linear(hd, vs+1)
        def encode(self, x):
            e = self.emb(x.clamp(0))
            _, h = self.enc(e)
            return torch.tanh(self.fc1(torch.cat([h[0],h[1]],-1)))
        def forward(self, x):
            z = self.encode(x)
            h0 = torch.tanh(self.fc2(z)).unsqueeze(0)
            e = self.emb(x.clamp(0))
            o, _ = self.dec(e, h0)
            return z, self.out(o)

    r_gru = []
    for seed in SEEDS:
        torch.manual_seed(seed); random.seed(seed)
        m = GRUAE(VS); opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
        ce = nn.CrossEntropyLoss(ignore_index=0)
        t_s = time.time()
        for ep in range(100):
            idx = torch.randperm(len(seq_tensors))
            for i in range(0, len(seq_tensors), 64):
                b = [seq_tensors[idx[j]] for j in range(i, min(i+64, len(seq_tensors)))]
                x = pad_seq(b, batch_first=True, padding_value=0)
                z, lo = m(x)
                loss = ce(lo[:,:-1].reshape(-1,VS+1), x[:,1:].reshape(-1)) if x.size(1)>1 else torch.tensor(0.)
                opt.zero_grad(); loss.backward()
                torch.nn.utils.clip_grad_norm_(m.parameters(),1.); opt.step()
        m.eval()
        with torch.no_grad():
            Z = np.stack([m.encode(s.unsqueeze(0)).squeeze(0).numpy() for s in seq_tensors])
        Zn = normalize(Z, norm="l2")
        lb = spectral_v7(Zn, N_CLUSTERS, seed, K_NN)
        vm = v_measure_score(y_true, lb); ar = adjusted_rand_score(y_true, lb)
        r_gru.append({"seed": seed, "v_measure": float(vm), "ari": float(ar)})
        print(f"  seed={seed}: GRU V={vm:.5f} ({time.time()-t_s:.1f}s)")
    mn_gru = float(np.mean([r["v_measure"] for r in r_gru]))
    sd_gru = float(np.std([r["v_measure"] for r in r_gru]))
    TORCH_OK = True
except Exception as ex:
    print(f"  GRU error: {ex}")
    r_gru=[]; mn_gru=None; sd_gru=None; TORCH_OK=False

summary = {
    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
    "config": {"n_clips": len(clip_ids),"n_clusters":N_CLUSTERS,"min_df":MIN_DF,"seeds":SEEDS,"k_nn":K_NN},
    "vocabulary": {"histogram_filtered": int(mask_df.sum()), "ngram_vocab": int(X_ng.shape[1]),
                   "gru_vocab": VS if TORCH_OK else None},
    "results": {
        "histogram_spectral":    {"v_mean":mn_h,"v_std":sd_h,"per_seed":r_h},
        "ngram_tfidf_spectral":  {"v_mean":mn_ng,"v_std":sd_ng,"delta_vs_hist":mn_ng-mn_h,"per_seed":r_ng},
        "gru_ae_spectral":       {"v_mean":mn_gru,"v_std":sd_gru,
                                   "delta_vs_hist":mn_gru-mn_h if mn_gru else None,"per_seed":r_gru},
    }
}
(OUT_DIR/"results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))

print("\n===== KET QUA =====")
print(f"Histogram + Spectral: V = {mn_h:.5f} +- {sd_h:.5f}")
print(f"N-gram     + Spectral: V = {mn_ng:.5f} +- {sd_ng:.5f}  delta={mn_ng-mn_h:+.5f}")
if mn_gru: print(f"GRU AE     + Spectral: V = {mn_gru:.5f} +- {sd_gru:.5f}  delta={mn_gru-mn_h:+.5f}")
print(f"Saved: {OUT_DIR/'results.json'}")
