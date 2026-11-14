"""Reconstruct v7 geometry, all source posteriors and confirmation decisions."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import hashlib
import json
from pathlib import Path
import time

import numpy as np
from scipy.stats import t
from sklearn.cluster import SpectralClustering
from sklearn import metrics
from threadpoolctl import threadpool_limits

from audit_leeds import parse_label
from audit_manifold import independent_graph
from audit_temporal_confirmation import audit_posterior, bootstrap_interval, rebuild_consensus

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    started = time.monotonic()
    output = ROOT / "outputs" / "graphlet_manifold_confirmation_v7"
    plan, results = read(output / "plan.json"), read(output / "results.json")
    plan.pop("created_utc")
    if results["plan"] != plan or plan["config"] != read("configs/manifold_confirmation_v7.json"):
        raise ValueError("Frozen confirmation plan/configuration changed")
    if plan["v6_config"] != read("configs/manifold_v6.json") or plan["source_lda_config"] != read("configs/lda_control.json"):
        raise ValueError("Frozen development/source configuration changed")
    for group in ("implementation_sha256", "existing_source_lsa_diagnostics_sha256"):
        for relative, expected in plan[group].items():
            if digest(ROOT / relative) != expected:
                raise ValueError(f"Frozen artifact changed: {relative}")
    development = ROOT / "outputs" / plan["v6_config"]["name"]
    if digest(development / "results.json") != plan["development_results_sha256"] or digest(development / "independent_audit.json") != plan["development_independent_audit_sha256"]:
        raise ValueError("Disclosed development evidence changed")
    file = ROOT / "outputs" / "author_2017" / "features.npz"
    if digest(file) != plan["original_features_sha256"]:
        raise ValueError("Original source features changed")
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    config, source = plan["config"], plan["source_lda_config"]
    with np.load(file) as saved:
        raw, words, clips = saved["counts"], saved["words"], saved["clip_ids"].tolist()
    keep = np.count_nonzero(raw, axis=0) >= source["minimum_document_frequency"]
    counts, words = raw[:, keep], words[keep]
    if clips != [f"vid{i}" for i in range(1, 494)] or counts.shape != (493, 2875) or counts.sum() != 164069:
        raise ValueError("Changed original cohort or feature bank")
    weighted = np.log1p(counts) * np.log(len(clips) / np.count_nonzero(counts, axis=0))
    weighted /= np.linalg.norm(weighted, axis=1, keepdims=True)
    affinity, neighbors, bandwidth = independent_graph(weighted, int(np.ceil(np.sqrt(len(clips)))))
    global_affinity = np.zeros_like(affinity)
    support = affinity > 0
    rows, columns = np.where(support)
    distance_squared = np.sum(np.square(weighted[rows] - weighted[columns]), axis=1)
    global_affinity[support] = np.exp(-distance_squared / np.median(bandwidth) ** 2)
    global_affinity *= len(clips) / global_affinity.sum()
    hashes = {}
    file = output / "geometry.npz"
    hashes[file.relative_to(ROOT).as_posix()] = digest(file)
    with np.load(file) as saved:
        if saved["signature"].item() != signature or saved["clip_ids"].tolist() != clips:
            raise ValueError("Changed geometry provenance")
        np.testing.assert_array_equal(saved["words"], words)
        np.testing.assert_allclose(affinity, saved["affinity"], atol=1e-8, rtol=0)
        np.testing.assert_allclose(global_affinity, saved["global_affinity"], atol=1e-8, rtol=0)
        np.testing.assert_array_equal(neighbors, saved["neighbors"])
        np.testing.assert_allclose(bandwidth, saved["bandwidth"], atol=1e-8, rtol=0)
        affinity, global_affinity = saved["affinity"], saved["global_affinity"]
    profiles = ("source_consensus", "local_word_graph", "global_bandwidth", "shuffled_word_graph")
    predictions = {profile: [] for profile in profiles}
    individuals, maximum_integer_residual = [], 0.
    for number, (seeds, spectral_seed, shuffle_seed) in enumerate(zip(config["batches"], config["spectral_seeds"], config["shuffle_seeds"], strict=True)):
        directory = output / f"batch_{number}"
        theta, beta, single = [], [], []
        for seed in seeds:
            file = directory / "source" / f"seed_{seed}.npz"
            hashes[file.relative_to(ROOT).as_posix()] = digest(file)
            with np.load(file) as model:
                if model["fit_signature"].item() != signature:
                    raise ValueError("Changed source-model provenance")
                maximum_integer_residual = max(maximum_integer_residual, audit_posterior(model, counts, source["alpha"], source["eta"]))
                theta.append(model["document_topics"])
                beta.append(model["topic_words"])
                single.append(model["assignments"])
        ensemble = rebuild_consensus(theta, beta)
        file = directory / "consensus_source.npz"
        hashes[file.relative_to(ROOT).as_posix()] = digest(file)
        with np.load(file) as saved:
            for key, value in ensemble.items():
                np.testing.assert_allclose(value, saved[key], atol=1e-12, rtol=0)
        if results["batches"][number]["source_medoid_seed"] != seeds[ensemble["medoid_run"]]:
            raise ValueError("Reported medoid seed changed")
        np.testing.assert_allclose(results["batches"][number]["unlabelled_weights"], ensemble["weights"], atol=1e-12)
        permutation = np.random.RandomState(shuffle_seed).permutation(len(clips))
        shuffled = affinity[np.ix_(permutation, permutation)]
        np.testing.assert_array_equal(np.sort(affinity.ravel()), np.sort(shuffled.ravel()))
        np.testing.assert_allclose(np.sort(affinity.sum(axis=1)), np.sort(shuffled.sum(axis=1)), atol=1e-12)
        predictions["source_consensus"].append(ensemble["assignments"])
        for profile, graph in (("local_word_graph", affinity), ("global_bandwidth", global_affinity), ("shuffled_word_graph", shuffled)):
            with threadpool_limits(limits=1):
                prediction = SpectralClustering(n_clusters=11, n_components=11, affinity="precomputed", eigen_solver="arpack",
                                               eigen_tol=0., assign_labels="cluster_qr", random_state=spectral_seed).fit_predict(graph)
            predictions[profile].append(prediction)
        for profile in profiles:
            file = directory / f"partition_{profile}.npz"
            hashes[file.relative_to(ROOT).as_posix()] = digest(file)
            with np.load(file) as model:
                if model["signature"].item() != signature or model["accepted"].shape != (493,) or not model["accepted"].all():
                    raise ValueError("Changed partition provenance/cohort")
                np.testing.assert_array_equal(model["assignments"], predictions[profile][-1])
        individuals.append(single)
        print(f"Independent v7 audit {number + 1}/4: all source fits, consensus and partitions match", flush=True)
    inventory = read("outputs/leeds_inventory.json")
    labels = []
    for clip in clips:
        parsed = parse_label((ROOT / "raw" / "text" / clip / "label.txt").read_bytes())
        if parsed != inventory["clips"][clip]["ground_truth_for_scoring_only"]:
            raise ValueError("Original scoring label changed")
        labels.append(parsed["label"])
    labels = np.asarray(labels)
    functions = {"v_measure": metrics.v_measure_score, "homogeneity": metrics.homogeneity_score,
                 "completeness": metrics.completeness_score, "mutual_information": metrics.mutual_info_score}
    scores = {profile: [] for profile in profiles}
    for profile in profiles:
        for number, prediction in enumerate(predictions[profile]):
            if results["batches"][number][profile]["classified"] != 493:
                raise ValueError("Different scoring cohorts")
            for name, function in functions.items():
                np.testing.assert_allclose(function(labels, prediction), results["batches"][number][profile][name], atol=1e-12)
            scores[profile].append(metrics.v_measure_score(labels, prediction))
        np.testing.assert_allclose(np.mean(scores[profile]), results["mean_v"][profile], atol=1e-12)
    for number, single in enumerate(individuals):
        np.testing.assert_allclose(np.mean([metrics.v_measure_score(labels, prediction) for prediction in single]),
                                   results["batches"][number]["source_single_mean_v"], atol=1e-12)
    for row in results["existing_lsa_all_493_diagnostic_scores"]:
        with np.load(ROOT / "outputs" / "author_2017" / f"lsa_seed_{row['seed']}.npz") as model:
            for name, function in functions.items():
                np.testing.assert_allclose(function(labels, model["assignments"]), row["all_493_diagnostic"][name], atol=1e-12)
    checks = {}
    primary = config["primary_profile"]
    for control in config["gate_against"]:
        delta = np.asarray(scores[primary]) - scores[control]
        half = t.ppf(.975, len(delta) - 1) * delta.std(ddof=1) / np.sqrt(len(delta))
        saved = results["paired_batch_differences"][control]
        np.testing.assert_allclose([delta.mean(), delta.mean() - half, delta.mean() + half],
                                   [saved["mean"], saved["lower"], saved["upper"]], atol=1e-12)
        interval = bootstrap_interval(labels, predictions[control], predictions[primary], config["bootstrap_repetitions"], config["bootstrap_seed"])
        saved = results["conditional_bootstraps"][control]
        np.testing.assert_allclose(interval, [saved["lower"], saved["upper"]], atol=1e-12)
        checks[f"mean_gain_vs_{control}"] = bool(delta.mean() >= config["minimum_mean_absolute_gain"])
        checks[f"paired_batch_interval_positive_vs_{control}"] = bool(delta.mean() - half > 0)
        checks[f"conditional_bootstrap_positive_vs_{control}"] = bool(interval[0] > 0)
    checks["same_493_clips_all_profiles"] = True
    if checks != results["confirmation_checks"] or all(checks.values()) != results["confirmation_gain_passed"]:
        raise ValueError("Confirmation decision differs from independent recomputation")
    audit = {"frozen_source_features_code_configs_and_development_evidence_match": True,
             "source_word_geometry_independently_reconstructed": True,
             "all_40_source_posteriors_integer_margins_audited": True,
             "maximum_integer_count_residual": maximum_integer_residual,
             "all_4_consensuses_independently_reconstructed": True,
             "all_12_spectral_partitions_freshly_refit_exact": True,
             "original_label_bytes_and_all_493_scores_intervals_bootstraps_rechecked": True,
             "existing_lsa_diagnostics_not_relabelled_as_verified_source_reproduction": True,
             "mean_v": {profile: float(np.mean(values)) for profile, values in scores.items()},
             "confirmation_checks": checks, "confirmation_gain_passed": all(checks.values()),
             "artifact_sha256": hashes, "seconds": time.monotonic() - started,
             "scope": "Unchanged original transductive cohort; no unseen-data claim",
             "improvement_verified": False, "goal_complete": False}
    (output / "independent_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in audit.items() if key != "artifact_sha256"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
