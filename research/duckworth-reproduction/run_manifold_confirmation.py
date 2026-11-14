"""Confirm the disclosed word-only manifold refinement without score-based tuning."""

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
from sklearn.metrics import pairwise_distances

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.learning import score_clusters, source_tfidf
from extension.learning import consensus
from manifold.model import cluster_graph, word_graph
from run_consensus_confirmation import paired_interval, stratified_bootstrap
from run_temporal import model_worker


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    config, development = read("configs/manifold_confirmation_v7.json"), read("configs/manifold_v6.json")
    v6_output = ROOT / "outputs" / development["name"]
    v6_plan = read(v6_output / "plan.json")
    for relative, expected in v6_plan["implementation_sha256"].items():
        if digest(ROOT / relative) != expected:
            raise ValueError("Frozen v6 implementation changed")
    source, original_file = read("configs/lda_control.json"), ROOT / "outputs" / "author_2017" / "features.npz"
    if digest(original_file) != v6_plan["original_features_sha256"]:
        raise ValueError("Original features changed")
    files = [Path(__file__), ROOT / "run_temporal.py", ROOT / "run_lda_control.py", ROOT / "run_consensus_confirmation.py",
             ROOT / "extension" / "learning.py", ROOT / "src" / "duckworth" / "learning.py"]
    files += sorted((ROOT / "manifold").glob("*.py"))
    lsa_files = [ROOT / "outputs" / "author_2017" / f"lsa_seed_{seed}.npz" for seed in range(10)]
    plan = {"config": config, "v6_config": development, "source_lda_config": source,
            "original_features_sha256": digest(original_file), "development_results_sha256": digest(v6_output / "results.json"),
            "development_independent_audit_sha256": digest(v6_output / "independent_audit.json"),
            "implementation_sha256": {file.relative_to(ROOT).as_posix(): digest(file) for file in files},
            "existing_source_lsa_diagnostics_sha256": {file.relative_to(ROOT).as_posix(): digest(file) for file in lsa_files},
            "environment": {name: importlib.metadata.version(name) for name in ("numpy", "scipy", "scikit-learn", "lda")},
            "labels_used_in_graphs_fits_partition_or_parameters": False,
            "v6_fusion_failure_preserved": True, "development_based_selection_disclosed": True,
            "a_new_baseline_paper": False}
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    output = ROOT / "outputs" / config["name"]
    output.mkdir(parents=True, exist_ok=True)
    file = output / "plan.json"
    if file.exists():
        old = _layout_json.loads(file.read_text())
        old.pop("created_utc")
        if old != plan:
            raise ValueError("Registered v7 changed; preserve the experiment")
    else:
        file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()), indent=2) + "\n", encoding="utf-8")
    seeds = [seed for batch in config["batches"] for seed in batch]
    if len(seeds) != len(set(seeds)) or set(seeds) & set(range(120)):
        raise ValueError("Confirmation seeds must be new and disjoint")
    if config["batches"] != development["confirmation_batches_if_positive"]:
        raise ValueError("Use the already reserved new seed batches")
    with np.load(original_file) as features:
        clips, counts, words = features["clip_ids"].tolist(), features["counts"], features["words"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Require all original clips")
    kept = np.count_nonzero(counts, axis=0) >= source["minimum_document_frequency"]
    counts, words = counts[:, kept], words[kept]
    started = time.monotonic()
    weighted = source_tfidf(counts)
    word = word_graph(weighted, int(np.ceil(np.sqrt(len(clips)))))
    with np.load(v6_output / "word_geometry.npz") as old:
        np.testing.assert_array_equal(word["affinity"], old["affinity"])
    normalized = weighted / np.linalg.norm(weighted, axis=1, keepdims=True)
    distances = pairwise_distances(normalized, metric="euclidean")
    global_graph = np.zeros_like(distances)
    support = word["affinity"] > 0
    global_graph[support] = np.exp(-np.square(distances[support]) / np.median(word["bandwidth"]) ** 2)
    global_graph /= global_graph.sum() / len(clips)
    np.savez_compressed(output / "geometry.npz", **word, global_affinity=global_graph, words=words,
                        clip_ids=np.asarray(clips), signature=np.asarray(signature))
    fit_config = dict(source, minimum_document_frequency=0)
    tasks = []
    for number, batch in enumerate(config["batches"]):
        directory = output / f"batch_{number}"
        directory.mkdir(parents=True, exist_ok=True)
        tasks.extend(("source", seed, counts, fit_config, directory, signature) for seed in batch)
    timings = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for number, (_, seed, seconds, cached) in enumerate(pool.map(model_worker, tasks), 1):
            timings.append({"seed": seed, "seconds": seconds, "cached": cached})
            print(f"V7 fit {number}/40, seed {seed}, {seconds:.1f}s", flush=True)
    profiles = ("source_consensus", "local_word_graph", "global_bandwidth", "shuffled_word_graph")
    predictions = {profile: [] for profile in profiles}
    individuals, metadata = [], []
    for number, (batch, spectral_seed, shuffle_seed) in enumerate(zip(config["batches"], config["spectral_seeds"], config["shuffle_seeds"], strict=True)):
        directory = output / f"batch_{number}"
        theta, beta, single = [], [], []
        for seed in batch:
            with np.load(directory / "source" / f"seed_{seed}.npz") as model:
                if model["fit_signature"].item() != signature:
                    raise ValueError("Stale source fit")
                theta.append(model["document_topics"])
                beta.append(model["topic_words"])
                single.append(model["assignments"])
        ensemble = consensus(theta, beta)
        np.savez_compressed(directory / "consensus_source.npz", **ensemble, signature=np.asarray(signature))
        permutation = np.random.RandomState(shuffle_seed).permutation(len(clips))
        graphs = {"local_word_graph": word["affinity"], "global_bandwidth": global_graph,
                  "shuffled_word_graph": word["affinity"][np.ix_(permutation, permutation)]}
        predictions["source_consensus"].append(ensemble["assignments"])
        for profile, affinity in graphs.items():
            predictions[profile].append(cluster_graph(affinity, source["n_topics"], spectral_seed)["assignments"])
        for profile in profiles:
            np.savez_compressed(directory / f"partition_{profile}.npz", assignments=predictions[profile][-1],
                                accepted=np.ones(493, dtype=bool), signature=np.asarray(signature))
        individuals.append(single)
        metadata.append({"batch": number, "seeds": batch, "spectral_seed": spectral_seed, "shuffle_seed": shuffle_seed,
                         "source_medoid_seed": batch[ensemble["medoid_run"]], "unlabelled_weights": ensemble["weights"].tolist()})
    # No activity labels before all models, controls and partitions have been saved.
    inventory = read("outputs/leeds_inventory.json")
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    batches = []
    for number, row in enumerate(metadata):
        for profile in profiles:
            row[profile] = score_clusters(labels, {"assignments": predictions[profile][number], "accepted": np.ones(493, dtype=bool)})
        row["source_single_mean_v"] = float(np.mean([score_clusters(labels, {"assignments": prediction, "accepted": np.ones(493, dtype=bool)})["v_measure"] for prediction in individuals[number]]))
        batches.append(row)
    lsa_scores = []
    for seed, file in enumerate(lsa_files):
        with np.load(file) as fitted:
            lsa_scores.append({"seed": seed, "all_493_diagnostic": score_clusters(labels, {"assignments": fitted["assignments"], "accepted": np.ones(493, dtype=bool)})})
    checks, intervals, bootstraps = {}, {}, {}
    primary = config["primary_profile"]
    for control in config["gate_against"]:
        intervals[control] = paired_interval([row[primary]["v_measure"] - row[control]["v_measure"] for row in batches])
        bootstraps[control] = stratified_bootstrap(labels, predictions[control], predictions[primary],
                                                 config["bootstrap_repetitions"], config["bootstrap_seed"])
        checks[f"mean_gain_vs_{control}"] = intervals[control]["mean"] >= config["minimum_mean_absolute_gain"]
        checks[f"paired_batch_interval_positive_vs_{control}"] = intervals[control]["lower"] > 0
        checks[f"conditional_bootstrap_positive_vs_{control}"] = bootstraps[control]["lower"] > 0
    checks["same_493_clips_all_profiles"] = all(row[profile]["classified"] == 493 for row in batches for profile in profiles)
    result = {"plan": plan, "batches": batches,
              "mean_v": {profile: float(np.mean([row[profile]["v_measure"] for row in batches])) for profile in profiles},
              "paired_batch_differences": intervals, "conditional_bootstraps": bootstraps,
              "existing_lsa_all_493_diagnostic_scores": lsa_scores,
              "lsa_all_493_diagnostic_mean_v": float(np.mean([row["all_493_diagnostic"]["v_measure"] for row in lsa_scores])),
              "initial_lsa_reproduction_still_unverified": True,
              "confirmation_checks": checks, "confirmation_gain_passed": all(checks.values()),
              "model_timings": timings, "wall_seconds": time.monotonic() - started,
              "scope": "Selected after disclosed v6 feedback; unchanged original transductive cohort, not unseen-data validation",
              "global_bandwidth_is_ablation_not_a_best_score_replacement": True,
              "improvement_verified": False, "goal_complete": False}
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("mean_v", "paired_batch_differences", "confirmation_checks", "confirmation_gain_passed")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
