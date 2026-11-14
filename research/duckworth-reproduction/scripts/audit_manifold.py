"""Independently reconstruct v6 graphs and source consensus, then recheck decisions."""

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
from scipy.linalg import eigh
from scipy.sparse.csgraph import connected_components, laplacian
from scipy.spatial.distance import cdist
from sklearn.cluster import SpectralClustering
from sklearn import metrics
from threadpoolctl import threadpool_limits

from audit_leeds import parse_label
from audit_temporal_confirmation import audit_posterior, bootstrap_interval, rebuild_consensus

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_graph(vectors, neighbors):
    distance = cdist(vectors, vectors, metric="euclidean")
    np.fill_diagonal(distance, np.inf)
    order = np.argsort(distance, axis=1, kind="stable")[:, :neighbors]
    sigma = np.asarray([distance[row, order[row, -1]] for row in range(len(vectors))])
    positive = sigma[sigma > 1e-12]
    replacement = float(np.median(positive)) if len(positive) else 1.
    sigma[sigma <= 1e-12] = replacement
    affinity = np.zeros_like(distance)
    for row in range(len(vectors)):
        for column in order[row]:
            affinity[row, column] = affinity[column, row] = np.exp(-distance[row, column] ** 2 / (sigma[row] * sigma[column]))
    affinity *= len(vectors) / affinity.sum()
    return affinity, order, sigma


def main():
    started = time.monotonic()
    output = ROOT / "outputs" / "word_topic_manifold_v6"
    plan, results = read(output / "plan.json"), read(output / "results.json")
    plan.pop("created_utc")
    if plan != results["plan"] or read("configs/manifold_v6.json") != plan["config"]:
        raise ValueError("Frozen v6 plan/configuration changed")
    if read("configs/lda_control.json") != plan["source_lda_config"]:
        raise ValueError("Source LDA configuration changed")
    for relative, expected in plan["implementation_sha256"].items():
        if digest(ROOT / relative) != expected:
            raise ValueError(f"Frozen code changed: {relative}")
    config, source = plan["config"], plan["source_lda_config"]
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    file = ROOT / "outputs" / "author_2017" / "features.npz"
    if digest(file) != plan["original_features_sha256"]:
        raise ValueError("Original source features changed")
    with np.load(file) as features:
        clips, raw, words = features["clip_ids"].tolist(), features["counts"], features["words"]
    kept = np.count_nonzero(raw, axis=0) >= source["minimum_document_frequency"]
    counts, words = raw[:, kept], words[kept]
    if clips != [f"vid{i}" for i in range(1, 494)] or counts.shape != (493, 2875) or counts.sum() != 164069:
        raise ValueError("Changed original cohort/word/token budget")
    theta, beta, hashes, maximum_integer_residual = [], [], {}, 0.
    for seed in config["seeds"]:
        file = output / "source" / f"seed_{seed}.npz"
        hashes[file.relative_to(ROOT).as_posix()] = digest(file)
        with np.load(file) as model:
            if model["fit_signature"].item() != signature:
                raise ValueError("Changed source-model provenance")
            maximum_integer_residual = max(maximum_integer_residual, audit_posterior(model, counts, source["alpha"], source["eta"]))
            theta.append(model["document_topics"])
            beta.append(model["topic_words"])
    ensemble = rebuild_consensus(theta, beta)
    file = output / "source_consensus.npz"
    hashes[file.relative_to(ROOT).as_posix()] = digest(file)
    with np.load(file) as saved:
        for key, value in ensemble.items():
            np.testing.assert_allclose(value, saved[key], atol=1e-12, rtol=0)
    neighbors = int(np.ceil(np.sqrt(len(clips))))
    graph_started = time.monotonic()
    df = np.count_nonzero(counts, axis=0)
    weighted = np.log1p(counts) * np.log(len(clips) / df)
    weighted /= np.linalg.norm(weighted, axis=1, keepdims=True)
    word, order, sigma = independent_graph(weighted, neighbors)
    graph_errors = {}
    file = output / "word_geometry.npz"
    hashes[file.relative_to(ROOT).as_posix()] = digest(file)
    with np.load(file) as saved:
        np.testing.assert_array_equal(saved["words"], words)
        if saved["clip_ids"].tolist() != clips or saved["signature"].item() != signature:
            raise ValueError("Changed graph-word identity/provenance")
        np.testing.assert_allclose(word, saved["affinity"], atol=1e-8, rtol=0)
        np.testing.assert_array_equal(order, saved["neighbors"])
        np.testing.assert_allclose(sigma, saved["bandwidth"], atol=1e-8, rtol=0)
        graph_errors["word"] = float(np.max(np.abs(word - saved["affinity"])))
        # Use the saved floating-point graph for exact engine reexecution below.
        word = saved["affinity"]
    topic, order, sigma = independent_graph(np.sqrt(ensemble["probabilities"] / 2), neighbors)
    permutation = np.random.RandomState(config["shuffle_seed"]).permutation(len(clips))
    file = output / "topic_geometry.npz"
    hashes[file.relative_to(ROOT).as_posix()] = digest(file)
    with np.load(file) as saved:
        if saved["signature"].item() != signature:
            raise ValueError("Changed topic-graph provenance")
        np.testing.assert_allclose(topic, saved["affinity"], atol=1e-8, rtol=0)
        np.testing.assert_array_equal(order, saved["neighbors"])
        np.testing.assert_array_equal(permutation, saved["permutation"])
        np.testing.assert_allclose(sigma, saved["bandwidth"], atol=1e-8, rtol=0)
        graph_errors["topic"] = float(np.max(np.abs(topic - saved["affinity"])))
        topic = saved["affinity"]
    shuffled = word[np.ix_(permutation, permutation)]
    np.testing.assert_allclose(np.sort(word.sum(axis=1)), np.sort(shuffled.sum(axis=1)), atol=1e-12)
    np.testing.assert_array_equal(np.sort(word.ravel()), np.sort(shuffled.ravel()))
    weight = config["word_graph_weight"]
    graphs = {"word_graph": word, "topic_graph": topic, "fused": weight * word + (1 - weight) * topic,
              "shuffled_fusion": weight * shuffled + (1 - weight) * topic}
    graph_seconds = time.monotonic() - graph_started
    predictions = {"source_consensus": ensemble["assignments"]}
    spectra, partition_seconds = {}, {}
    for profile, graph in graphs.items():
        partition_started = time.monotonic()
        with threadpool_limits(limits=1):
            prediction = SpectralClustering(n_clusters=11, n_components=11, affinity="precomputed",
                                           eigen_solver="arpack", eigen_tol=0., assign_labels="cluster_qr",
                                           random_state=config["spectral_seed"]).fit_predict(graph)
            spectrum = eigh(laplacian(graph, normed=True), eigvals_only=True, subset_by_index=(0, 11))
        partition_seconds[profile] = time.monotonic() - partition_started
        spectra[profile] = {"components": int(connected_components(graph, directed=False)[0]),
                            "first_12_normalized_laplacian_eigenvalues": spectrum.tolist(),
                            "gap_after_known_11_clusters": float(spectrum[11] - spectrum[10])}
        predictions[profile] = prediction
    for profile, prediction in predictions.items():
        file = output / f"partition_{profile}.npz"
        hashes[file.relative_to(ROOT).as_posix()] = digest(file)
        with np.load(file) as saved:
            if saved["signature"].item() != signature or saved["accepted"].shape != (493,) or not saved["accepted"].all():
                raise ValueError("Changed partition cohort/provenance")
            np.testing.assert_array_equal(prediction, saved["assignments"])
    inventory = read("outputs/leeds_inventory.json")
    labels = []
    for clip in clips:
        parsed = parse_label((ROOT / "raw" / "text" / clip / "label.txt").read_bytes())
        if parsed != inventory["clips"][clip]["ground_truth_for_scoring_only"]:
            raise ValueError("Original scoring label metadata changed")
        labels.append(parsed["label"])
    labels = np.asarray(labels)
    functions = {"v_measure": metrics.v_measure_score, "homogeneity": metrics.homogeneity_score,
                 "completeness": metrics.completeness_score, "mutual_information": metrics.mutual_info_score}
    scores = {}
    for profile, prediction in predictions.items():
        scores[profile] = metrics.v_measure_score(labels, prediction)
        if results["scores"][profile]["classified"] != 493:
            raise ValueError("Scored cohort differs between methods")
        for name, function in functions.items():
            np.testing.assert_allclose(function(labels, prediction), results["scores"][profile][name], atol=1e-12)
    individual = [metrics.v_measure_score(labels, probability.argmax(axis=1)) for probability in theta]
    np.testing.assert_allclose(individual, [score["v_measure"] for score in results["source_single_fit_scores"]], atol=1e-12)
    np.testing.assert_allclose(np.mean(individual), results["source_single_fit_mean_v"], atol=1e-12)
    checks = {}
    primary = config["primary_profile"]
    for control in config["gate_against"]:
        difference = scores[primary] - scores[control]
        np.testing.assert_allclose(difference, results["v_differences"][control], atol=1e-12)
        interval = bootstrap_interval(labels, [predictions[control]], [predictions[primary]],
                                      config["bootstrap_repetitions"], config["bootstrap_seed"])
        saved = results["conditional_bootstraps"][control]
        np.testing.assert_allclose(interval, [saved["lower"], saved["upper"]], atol=1e-12)
        checks[f"absolute_gain_vs_{control}"] = bool(difference >= config["minimum_absolute_gain"])
        checks[f"conditional_bootstrap_positive_vs_{control}"] = bool(interval[0] > 0)
    checks["same_493_scored_clips_all_profiles"] = True
    if checks != results["development_checks"] or all(checks.values()) != results["development_gain_passed"]:
        raise ValueError("Saved development decision differs from recomputed gates")
    audit = {"frozen_code_plan_configuration_and_source_features_match": True,
             "all_10_source_posteriors_and_integer_margins_audited": True,
             "maximum_integer_count_residual": maximum_integer_residual,
             "source_consensus_independently_reconstructed": True,
             "word_and_topic_graphs_independently_reconstructed": True,
             "maximum_affinity_errors": graph_errors,
             "shuffle_preserves_edge_weight_and_degree_multisets": True,
             "all_partitions_freshly_refit_and_exact": True,
             "original_labels_reparsed_and_all_493_metrics_and_bootstraps_recomputed": True,
             "development_checks": checks, "development_gain_passed": all(checks.values()),
             "spectra": spectra, "independent_graph_reconstruction_seconds": graph_seconds,
             "fresh_partition_and_spectrum_seconds": partition_seconds, "artifact_sha256": hashes,
             "seconds": time.monotonic() - started, "improvement_verified": False, "goal_complete": False}
    (output / "independent_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in audit.items() if key not in ("artifact_sha256", "spectra")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
