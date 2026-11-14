"""Real QSR representation benchmark. Labels never enter encoder fitting."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import time
import warnings
import joblib
import numpy as np
import sklearn
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import normalize, StandardScaler
from sklearn import metrics
from threadpoolctl import threadpool_limits
import torch
from torch import nn
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / "research/2026-09-07_duckworth-reproduction"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")

def fit_weighting(counts, min_df):
    df = np.count_nonzero(counts, axis=0)
    keep = df >= min_df
    return keep, np.log(len(counts) / df[keep])

def transform_counts(counts, keep, idf):
    return normalize(np.log1p(counts[:, keep]) * idf).astype(np.float32)

class Encoder(nn.Module):
    def __init__(self, d, config):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d, config["hidden_dim"]), nn.ReLU(),
                                 nn.Linear(config["hidden_dim"], config["embedding_dim"]))
    def forward(self, x):
        return self.net(x)

def contrastive_loss(a, b, temperature):
    z = F.normalize(torch.cat([a,b]), dim=1)
    n = len(a)
    logits = z @ z.T / temperature
    logits.fill_diagonal_(-1e9)
    targets = (torch.arange(2*n) + n) % (2*n)
    return F.cross_entropy(logits, targets)

def augment(x, probability):
    return F.normalize(x * (torch.rand_like(x) >= probability), dim=1) * math.sqrt(x.shape[1])

def fit_neural(train_x, eval_x, config, seed, mode, folder):
    torch.manual_seed(seed)
    encoder = Encoder(train_x.shape[1], config)
    if mode == "ae32":
        head = nn.Sequential(nn.Linear(config["embedding_dim"], config["hidden_dim"]), nn.ReLU(),
                             nn.Linear(config["hidden_dim"], train_x.shape[1]))
    else:
        head = nn.Sequential(nn.Linear(config["embedding_dim"], config["embedding_dim"]), nn.ReLU(),
                             nn.Linear(config["embedding_dim"], config["embedding_dim"]))
    optimizer = torch.optim.AdamW(list(encoder.parameters())+list(head.parameters()),
                                 lr=config["learning_rate"], weight_decay=config["weight_decay"])
    x = torch.from_numpy(train_x) * math.sqrt(train_x.shape[1])
    losses = []
    for epoch in range(config["epochs"]):
        total, observations = 0., 0
        for ids in torch.randperm(len(x)).split(config["batch_size"]):
            batch = x[ids]
            if len(batch) < 2:
                continue
            optimizer.zero_grad(set_to_none=True)
            if mode == "ae32":
                loss = F.mse_loss(head(encoder(batch)), batch)
            else:
                probability = 0. if mode == "contrastive_noaug32" else config["feature_mask_probability"]
                a, b = augment(batch, probability), augment(batch, probability)
                loss = contrastive_loss(head(encoder(a)), head(encoder(b)), config["temperature"])
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite loss")
            loss.backward()
            optimizer.step()
            total += loss.item()*len(batch)
            observations += len(batch)
        losses.append(total/observations)
    encoder.eval()
    with torch.no_grad():
        a = encoder(x).numpy()
        b = encoder(torch.from_numpy(eval_x)*math.sqrt(train_x.shape[1])).numpy()
    torch.save({"encoder":encoder.state_dict(), "head":head.state_dict(), "config":config,
                "input_dim":train_x.shape[1], "seed":seed, "mode":mode}, folder / "model.pt")
    save_json(folder / "losses.json", losses)
    return normalize(a), normalize(b)

def cluster_metrics(y, pred):
    return {"v_measure": float(metrics.v_measure_score(y,pred)),
            "ari":float(metrics.adjusted_rand_score(y,pred)),
            "homogeneity":float(metrics.homogeneity_score(y,pred)),
            "completeness":float(metrics.completeness_score(y,pred))}

def classification_metrics(y, pred):
    return {"accuracy": float(metrics.accuracy_score(y,pred)),
            "macro_f1":float(metrics.f1_score(y,pred,labels=np.unique(y),average="macro",zero_division=0)),
            "balanced_accuracy":float(metrics.balanced_accuracy_score(y,pred))}

def read_labels(clips):
    # Called only after an unsupervised model and assignments have been saved.
    return np.asarray([(SOURCE / "raw/text" / str(c) / "label.txt").read_text().splitlines() for c in clips],dtype=object)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="outputs/benchmark_v1")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    config = _layout_json.loads((ROOT / "protocol.json").read_text())
    if args.smoke:
        config.update(epochs=2,seeds=[101])
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    plan = {"config": config,"code_sha256":sha(__file__),"protocol_sha256":sha(ROOT/"protocol.json"),
            "features_sha256":sha(SOURCE / "outputs/author_2017/features.npz"),
            "created_utc":datetime.now(timezone.utc).isoformat(),
            "environment":{"python":platform.python_version(),"platform":platform.platform(),
                           "torch":torch.__version__,"numpy":np.__version__,"sklearn":sklearn.__version__,
                           "device":"CPU","torch_threads":2,"blas_threads":1}}
    if (output / "plan.json").exists():
        previous=_layout_json.loads((output/"plan.json").read_text())
        for key in ["config","code_sha256","protocol_sha256","features_sha256"]:
            assert previous[key] == plan[key], f"Changed {key}; choose a new output"
    else:
        save_json(output/"plan.json",plan)
    data=np.load(SOURCE/"outputs/author_2017/features.npz")
    counts,clips=data["counts"],data["clip_ids"]
    # Date and original recording ID are metadata from label.txt; activity labels are not loaded here.
    dates=[]; recordings=[]
    for c in clips:
        lines=(SOURCE/"raw/text"/str(c)/"label.txt").read_text().splitlines()
        # Original layout inspected and tested; first line is recording path, second is semantic label.
        recordings.append(lines[0]); dates.append(lines[0].split("/")[0])
    dates=np.asarray(dates); recordings=np.asarray(recordings)
    assert len(np.unique(dates))==5
    splits=[("full",np.arange(len(clips)),np.arange(len(clips)))]
    if not args.smoke:
        splits += [(str(day),np.flatnonzero(dates!=day),np.flatnonzero(dates==day)) for day in sorted(set(dates))]
    save_json(output/"splits.json",[{"name":name,"train_clips":clips[tr].tolist(),"test_clips":clips[te].tolist(),
              "train_dates":sorted(set(dates[tr])),"test_dates":sorted(set(dates[te])),
              "recording_overlap":len(set(recordings[tr]) & set(recordings[te]))} for name,tr,te in splits])
    started=time.perf_counter(); rows=[]
    for name,tr,te in splits:
        if name!="full":
            assert not set(recordings[tr]) & set(recordings[te])
        keep,idf=fit_weighting(counts[tr],config["minimum_document_frequency"])
        x=transform_counts(counts[tr],keep,idf); t=transform_counts(counts[te],keep,idf)
        split_dir=output/name; split_dir.mkdir(exist_ok=True)
        np.savez_compressed(split_dir/"preprocessing.npz",keep=keep,idf=idf,train_indices=tr,test_indices=te)
        for seed in config["seeds"]:
            methods=config["representations"]+([config["full_cohort_ablation"]] if name=="full" else [])
            for method in methods:
                folder=split_dir/f"{method}_seed{seed}"; folder.mkdir(exist_ok=True)
                if (folder/"metrics.json").exists():
                    rows.append(_layout_json.loads((folder/"metrics.json").read_text())); continue
                tick=time.perf_counter()
                with threadpool_limits(limits=1):
                    if method=="tfidf": a,b=x,t
                    elif method=="pca32":
                        pca=PCA(n_components=config["embedding_dim"],svd_solver="randomized",random_state=seed)
                        a,b=normalize(pca.fit_transform(x)),normalize(pca.transform(t))
                        joblib.dump(pca,folder/"pca.joblib")
                    else:
                        a,b=fit_neural(x,t,config,seed,method,folder)
                    fit_seconds=time.perf_counter()-tick
                    km=KMeans(n_clusters=config["n_clusters"],n_init=config["kmeans_n_init"],random_state=seed)
                    tick=time.perf_counter(); train_cluster=km.fit_predict(a); test_cluster=km.predict(b)
                    cluster_seconds=time.perf_counter()-tick
                    joblib.dump(km,folder/"kmeans.joblib")
                    np.savez_compressed(folder/"unsupervised.npz",train_embedding=a,test_embedding=b,
                                        train_cluster=train_cluster,test_cluster=test_cluster)
                    # Labels are first constructed only after unsupervised fitting and disk persistence.
                    labels=np.asarray([(SOURCE/"raw/text"/str(c)/"label.txt").read_text().splitlines()[1] for c in clips])
                    y,yt=labels[tr],labels[te]
                    row={"split":name,"seed":seed,"method":method,"train_n":len(tr),"test_n":len(te),
                         "features":int(keep.sum()),"fit_seconds":fit_seconds,"cluster_seconds":cluster_seconds,
                         "test_zero_vectors":int((np.linalg.norm(t,axis=1)==0).sum()),
                         "clustering":cluster_metrics(yt,test_cluster)}
                    if name=="full":
                        row["silhouette_embedding"]=float(metrics.silhouette_score(a,train_cluster))
                    else:
                        scaler=StandardScaler().fit(a); pa,pb=scaler.transform(a),scaler.transform(b)
                        rng=np.random.default_rng(seed)
                        low=np.sort(np.concatenate([rng.choice(np.flatnonzero(y==label),
                                    max(1,int(np.ceil(config["low_label_fraction_per_class"]*sum(y==label)))),replace=False)
                                                   for label in sorted(set(y))]))
                        predictions={}
                        tick=time.perf_counter()
                        for probe,indices in [("linear",np.arange(len(y))),("linear_10pct",low)]:
                            model=LogisticRegression(C=config["linear_probe_C"],max_iter=3000,class_weight="balanced",random_state=seed)
                            model.fit(pa[indices],y[indices]); pred=model.predict(pb)
                            predictions[probe]=pred; row[probe]=classification_metrics(yt,pred)
                            joblib.dump(model,folder/f"{probe}.joblib")
                        nn_model=KNeighborsClassifier(n_neighbors=config["knn_neighbors"],metric="cosine")
                        nn_model.fit(a,y); pred=nn_model.predict(b)
                        predictions["knn"]=pred; row["knn"]=classification_metrics(yt,pred)
                        joblib.dump(scaler,folder/"probe_scaler.joblib")
                        joblib.dump(nn_model,folder/"knn.joblib")
                        row["probe_seconds"]=time.perf_counter()-tick
                        row["low_label_n"]=len(low)
                        row["test_classes_unseen_in_train"]=sorted(set(yt)-set(y))
                        np.savez_compressed(folder/"predictions.npz",test_indices=te,y_true=yt,
                                            low_label_train_indices=tr[low],**predictions)
                    save_json(folder/"metrics.json",row); rows.append(row)
                    print(f"{name} seed {seed} {method}: V={row['clustering']['v_measure']:.5f}"+
                          (f" linear-F1={row['linear']['macro_f1']:.5f}" if name!='full' else '')+
                          f" encoder={fit_seconds:.2f}s",flush=True)
    save_json(output/"results.json",{"rows":rows,"wall_seconds":time.perf_counter()-started,
              "completed_utc":datetime.now(timezone.utc).isoformat(),"smoke":args.smoke})

if __name__=="__main__":
    main()
