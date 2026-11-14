"""Registered dual-neighborhood extension of the supplied source's Gibbs LDA."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys
import time

import numpy as np
from sklearn.metrics import adjusted_rand_score

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.learning import score_clusters, source_tfidf
from extension.learning import consensus
from manifold.model import cluster_graph, fuse_graphs, topic_graph, word_graph
from run_consensus_confirmation import stratified_bootstrap
from run_temporal import model_worker


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def frozen_plan(config):
    source = read("configs/lda_control.json")
    features = ROOT / "outputs" / "author_2017" / "features.npz"
    source_plan = read("outputs/lda_control/plan.json")
    digest = hashlib.sha256(features.read_bytes()).hexdigest()
    if digest != source_plan["features_sha256"]:
        raise ValueError("Frozen original feature matrix changed")
    if hashlib.sha256((ROOT / "run_lda_control.py").read_bytes()).hexdigest() != source_plan["implementation_sha256"]:
        raise ValueError("Frozen source LDA changed")
    files = [Path(__file__), ROOT / "run_temporal.py", ROOT / "run_lda_control.py", ROOT / "run_consensus_confirmation.py",
             ROOT / "extension" / "learning.py", ROOT / "src" / "duckworth" / "learning.py"]
    files += sorted((ROOT / "manifold").glob("*.py"))
    return {"config": config, "source_lda_config": source, "original_features_sha256": digest,
            "source_qualified_reproduction_review_sha256": hashlib.sha256((ROOT / "outputs" / "lda_control" / "reproduction_review.json").read_bytes()).hexdigest(),
            "implementation_sha256": {file.relative_to(ROOT).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest() for file in files},
            "environment": {name: importlib.metadata.version(name) for name in ("numpy", "scipy", "scikit-learn", "lda")},
            "labels_used_in_features_fits_graphs_and_partitioning": False,
            "earlier_v1_to_v5_outcomes_known_and_preserved": True,
            "a_new_baseline_paper": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--geometry-only", action="store_true")
    args = parser.parse_args()
    config = read("configs/manifold_v6.json")
    plan = frozen_plan(config)
    source = plan["source_lda_config"]
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    output = ROOT / "outputs" / config["name"]
    output.mkdir(parents=True, exist_ok=True)
    file = output / "plan.json"
    if file.exists():
        old = _layout_json.loads(file.read_text())
        old.pop("created_utc")
        if old != plan:
            raise ValueError("Registered v6 changed; use a new named experiment")
    else:
        file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()), indent=2) + "\n", encoding="utf-8")
    if len(config["seeds"]) != len(set(config["seeds"])) or set(config["seeds"]) & set(range(110)):
        raise ValueError("Require a disjoint new initialization batch")
    with np.load(ROOT / "outputs" / "author_2017" / "features.npz") as features:
        clips, counts, words = features["clip_ids"].tolist(), features["counts"], features["words"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Require the complete original benchmark")
    kept = np.count_nonzero(counts, axis=0) >= source["minimum_document_frequency"]
    counts, words = counts[:, kept], words[kept]
    neighbors = int(np.ceil(np.sqrt(len(clips))))
    started = time.monotonic()
    word = word_graph(source_tfidf(counts), neighbors)
    geometry = {"clips": len(clips), "source_words": len(words), "source_tokens": int(counts.sum()),
                "neighbors": neighbors, "word_graph_components": word["connected_components"],
                "word_graph_edges": int(np.count_nonzero(word["affinity"]) // 2),
                "word_graph_degree_range": [float(word["affinity"].sum(axis=1).min()), float(word["affinity"].sum(axis=1).max())],
                "word_bandwidth_range": [float(word["bandwidth"].min()), float(word["bandwidth"].max())],
                "labels_read": False}
    np.savez_compressed(output / "word_geometry.npz", **word, words=words, clip_ids=np.asarray(clips), signature=np.asarray(signature))
    (output / "geometry_review.json").write_text(json.dumps(geometry, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(geometry, indent=2), flush=True)
    if args.geometry_only:
        return
    fit_config = dict(source, minimum_document_frequency=0)
    tasks = [("source", seed, counts, fit_config, output, signature) for seed in config["seeds"]]
    timings = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for number, (profile, seed, seconds, cached) in enumerate(pool.map(model_worker, tasks), 1):
            timings.append({"seed": seed, "seconds": seconds, "cached": cached})
            print(f"V6 source fit {number}/10, seed {seed}, {seconds:.1f}s", flush=True)
    theta, beta, single = [], [], []
    for seed in config["seeds"]:
        with np.load(output / "source" / f"seed_{seed}.npz") as saved:
            if saved["fit_signature"].item() != signature or saved["document_topics"].shape != (493, 11):
                raise ValueError("Stale original-model fit")
            theta.append(saved["document_topics"])
            beta.append(saved["topic_words"])
            single.append(saved["assignments"])
    ensemble = consensus(theta, beta)
    topic = topic_graph(ensemble["probabilities"], neighbors)
    permutation = np.random.RandomState(config["shuffle_seed"]).permutation(len(clips))
    shuffled_word = word["affinity"][np.ix_(permutation, permutation)]
    graphs = {"topic_graph": topic["affinity"], "word_graph": word["affinity"],
              "shuffled_fusion": fuse_graphs(shuffled_word, topic["affinity"], config["word_graph_weight"]),
              "fused": fuse_graphs(word["affinity"], topic["affinity"], config["word_graph_weight"])}
    fitted = {"source_consensus": {"assignments": ensemble["assignments"], "accepted": np.ones(493, dtype=bool)}}
    for profile, graph in graphs.items():
        fitted[profile] = cluster_graph(graph, source["n_topics"], config["spectral_seed"])
    np.savez_compressed(output / "source_consensus.npz", **ensemble, signature=np.asarray(signature))
    np.savez_compressed(output / "topic_geometry.npz", **topic, permutation=permutation, signature=np.asarray(signature))
    for profile, model in fitted.items():
        np.savez_compressed(output / f"partition_{profile}.npz", **model, signature=np.asarray(signature))
    geometry.update({"topic_graph_components": topic["connected_components"],
                     "source_argmax_agreement_along_word_neighbors": float(np.mean(ensemble["assignments"][:, None] == ensemble["assignments"][word["neighbors"]])),
                     "word_and_topic_neighbor_set_jaccard_mean": float(np.mean([len(set(left) & set(right)) / len(set(left) | set(right))
                                                                               for left, right in zip(word["neighbors"], topic["neighbors"], strict=True)])),
                     "source_consensus_normalized_entropy_mean": float(np.mean(-np.sum(ensemble["probabilities"] * np.log(np.maximum(ensemble["probabilities"], 1e-15)), axis=1) / np.log(source["n_topics"]))),
                     "partition_pairwise_ari_without_gt": {profile: float(adjusted_rand_score(ensemble["assignments"], model["assignments"])) for profile, model in fitted.items()},
                     "all_partitions_saved_before_labels": True})
    (output / "geometry_review.json").write_text(json.dumps(geometry, indent=2) + "\n", encoding="utf-8")
    # First activity-label access, after the complete unsupervised workflow is saved.
    inventory = read("outputs/leeds_inventory.json")
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    scores = {profile: score_clusters(labels, model) for profile, model in fitted.items()}
    individual = [score_clusters(labels, {"assignments": prediction, "accepted": np.ones(493, dtype=bool)}) for prediction in single]
    checks, differences, bootstraps = {}, {}, {}
    primary = config["primary_profile"]
    for control in config["gate_against"]:
        differences[control] = scores[primary]["v_measure"] - scores[control]["v_measure"]
        bootstraps[control] = stratified_bootstrap(labels, [fitted[control]["assignments"]], [fitted[primary]["assignments"]],
                                                 config["bootstrap_repetitions"], config["bootstrap_seed"])
        checks[f"absolute_gain_vs_{control}"] = differences[control] >= config["minimum_absolute_gain"]
        checks[f"conditional_bootstrap_positive_vs_{control}"] = bootstraps[control]["lower"] > 0
    checks["same_493_scored_clips_all_profiles"] = all(score["classified"] == 493 for score in scores.values())
    result = {"plan": plan, "geometry": geometry, "scores": scores, "source_single_fit_scores": individual,
              "source_single_fit_mean_v": float(np.mean([score["v_measure"] for score in individual])),
              "v_differences": differences, "conditional_bootstraps": bootstraps, "development_checks": checks,
              "development_gain_passed": all(checks.values()), "model_timings": timings,
              "source_fits_per_primary_and_consensus_control": len(config["seeds"]),
              "extra_graph_and_spectral_compute_not_equal_runtime": True,
              "wall_seconds": time.monotonic() - started, "requires_new_batch_confirmation": True,
              "improvement_verified": False, "goal_complete": False}
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"v": {profile: score["v_measure"] for profile, score in scores.items()},
                      "differences": differences, "checks": checks}, indent=2), flush=True)


if __name__ == "__main__":
    main()
