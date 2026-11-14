"""Independently reconstruct v5 features, posteriors, consensuses and scoring."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

from collections import Counter
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import t
from sklearn import metrics

from audit_leeds import parse_label
from audit_temporal_features import rounded

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rebuild_shuffle(record, words, source, bins, fraction, seed):
    index = {word: position for position, word in enumerate(words)}
    selected = [item for item in record["occurrences"] if item[0] in index]
    order = np.random.RandomState(seed).permutation(len(selected))
    phases = np.zeros((len(words), bins))
    width = record["frames"] / bins
    for number, (word, _, _) in enumerate(selected):
        _, start, end = selected[order[number]]
        if not 0 <= start <= end < record["frames"]:
            raise ValueError("Invalid original frame-clock interval")
        for slot in range(bins):
            overlap = max(0., min(end + 1, (slot + 1) * width) - max(start, slot * width))
            phases[index[word], slot] += overlap / (end + 1 - start)
    np.testing.assert_allclose(phases.sum(axis=1), source, atol=1e-8)
    return rounded(np.column_stack([source * fraction, phases * (1 - fraction)]), source)


def audit_posterior(model, matrix, alpha, eta):
    theta, beta = model["document_topics"], model["topic_words"]
    n, width = matrix.shape
    topics = theta.shape[1]
    if theta.shape != (n, 11) or beta.shape != (11, width):
        raise ValueError("Changed model dimensions")
    np.testing.assert_allclose(theta.sum(axis=1), 1, atol=1e-12)
    np.testing.assert_allclose(beta.sum(axis=1), 1, atol=1e-12)
    counts = theta * (matrix.sum(axis=1, keepdims=True) + topics * alpha) - alpha
    document = np.rint(counts).astype(np.int64)
    residual = float(np.max(np.abs(counts - document)))
    if residual > 1e-8 or (document < 0).any():
        raise ValueError("Declared document prior/token mass does not explain posterior")
    np.testing.assert_array_equal(document.sum(axis=1), matrix.sum(axis=1))
    topic_mass = document.sum(axis=0)
    counts = beta * (topic_mass[:, None] + width * eta) - eta
    word_topics = np.rint(counts).astype(np.int64)
    residual = max(residual, float(np.max(np.abs(counts - word_topics))))
    if residual > 1e-8 or (word_topics < 0).any():
        raise ValueError("Declared word prior/token mass does not explain posterior")
    np.testing.assert_array_equal(word_topics.sum(axis=0), matrix.sum(axis=0))
    np.testing.assert_array_equal(word_topics.sum(axis=1), topic_mass)
    np.testing.assert_array_equal(theta.argmax(axis=1), model["assignments"])
    np.testing.assert_array_equal(theta.max(axis=1) > .3, model["accepted"])
    np.testing.assert_allclose(model["eta_used"], eta, atol=1e-12)
    np.testing.assert_allclose(model["topic_word_prior_mass"], 86.25, atol=1e-12)
    if model["iterations"].item() != 1000 or model["token_count"].item() != 164069:
        raise ValueError("Changed stored model budget")
    return residual


def rebuild_consensus(theta, beta):
    # Reproduce the definition without importing the implementation under audit.
    theta, beta = np.asarray(theta), np.asarray(beta)
    predictions = theta.argmax(axis=2)
    agreement = np.asarray([[metrics.adjusted_rand_score(left, right) for right in predictions]
                            for left in predictions])
    centrality = (agreement.sum(axis=1) - 1) / (len(theta) - 1)
    medoid = int(np.argmax(centrality))
    weight = np.maximum(centrality, .05)
    weight /= weight.sum()
    reference = beta[medoid] / np.maximum(np.linalg.norm(beta[medoid], axis=1, keepdims=True), 1e-15)
    aligned, permutations = [], []
    for run in range(len(theta)):
        normalized = beta[run] / np.maximum(np.linalg.norm(beta[run], axis=1, keepdims=True), 1e-15)
        rows, columns = linear_sum_assignment(-np.dot(reference, normalized.T))
        permutation = np.empty(theta.shape[2], dtype=int)
        permutation[rows] = columns
        permutations.append(permutation)
        aligned.append(theta[run][:, permutation])
    probabilities = np.tensordot(weight, np.asarray(aligned), axes=1)
    return {"probabilities": probabilities, "assignments": probabilities.argmax(axis=1),
            "medoid_run": medoid, "weights": weight, "agreement": agreement,
            "topic_permutations": np.asarray(permutations)}


def bootstrap_interval(labels, controls, primary, repetitions, seed):
    groups = [np.flatnonzero(labels == name) for name in np.unique(labels)]
    rng = np.random.RandomState(seed)
    differences = []
    for _ in range(repetitions):
        sample = np.concatenate([rng.choice(group, len(group), replace=True) for group in groups])
        differences.append(np.mean([metrics.v_measure_score(labels[sample], right[sample])
                                    - metrics.v_measure_score(labels[sample], left[sample])
                                    for left, right in zip(controls, primary, strict=True)]))
    return np.quantile(differences, [.025, .975])


def main():
    started = time.monotonic()
    output = ROOT / "outputs" / "temporal_consensus_confirmation_v5"
    plan, results = read(output / "plan.json"), read(output / "results.json")
    plan.pop("created_utc")
    if results["plan"] != plan:
        raise ValueError("Scoring plan differs from the registered plan")
    for relative, expected in plan["implementation_sha256"].items():
        if digest(ROOT / relative) != expected:
            raise ValueError(f"Frozen implementation changed: {relative}")
    for path, key in (("configs/temporal_consensus_v5.json", "config"),
                      ("configs/temporal_v4.json", "temporal_config"),
                      ("configs/lda_control.json", "source_lda_config")):
        if read(path) != plan[key]:
            raise ValueError("Frozen configuration changed")
    config, temporal, source = plan["config"], plan["temporal_config"], plan["source_lda_config"]
    development = ROOT / "outputs" / temporal["name"]
    feature_file = development / "features.npz"
    if digest(feature_file) != plan["source_features_sha256"]:
        raise ValueError("Frozen v4 temporal input changed")
    if digest(development / "exploratory_consensus.json") != plan["exploratory_results_sha256"]:
        raise ValueError("Development evidence changed")
    if digest(feature_file) != read(development / "features_independent_audit.json")["features_sha256"]:
        raise ValueError("The independently audited v4 features changed")
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    with np.load(feature_file) as features:
        clips, words = features["clip_ids"].tolist(), features["words"].tolist()
        original, actual = features["source"], features["static_phase4"]
    if clips != [f"vid{i}" for i in range(1, 494)] or len(words) != 2875:
        raise ValueError("Changed original cohort/source word bank")
    records = [read(development / "cache" / f"{clip}.json") for clip in clips]
    predictions = {profile: [] for profile in config["profiles"]}
    maximum_residual, changed_clips = 0., []
    hashes = {}
    for batch_index, (seeds, shuffle_seed) in enumerate(zip(config["batches"], config["shuffle_seeds"], strict=True)):
        directory = output / f"batch_{batch_index}"
        file = directory / "features.npz"
        expected_digest = results["feature_sha256_per_batch"][batch_index]
        if digest(file) != expected_digest:
            raise ValueError("Batch feature bytes changed")
        hashes[file.relative_to(ROOT).as_posix()] = expected_digest
        with np.load(file) as features:
            if features["feature_signature"].item() != signature or features["shuffle_seed"].item() != shuffle_seed:
                raise ValueError("Changed batch shuffle provenance")
            matrices = {profile: features[profile] for profile in config["profiles"]}
        np.testing.assert_array_equal(matrices["source"], original)
        np.testing.assert_array_equal(matrices["static_phase4"], actual)
        for profile, matrix in matrices.items():
            np.testing.assert_array_equal(matrix.reshape(493, -1, len(words)).sum(axis=1), original)
        changed_clips.append(int(np.count_nonzero(np.any(matrices["static_phase4_shuffled"] != actual, axis=1))))
        for row, record in enumerate(records):
            independent = rebuild_shuffle(record, words, original[row], temporal["phase_bins"],
                                          temporal["static_fraction"], shuffle_seed + int(clips[row][3:]))
            np.testing.assert_array_equal(independent, matrices["static_phase4_shuffled"][row])
        fit_signature = hashlib.sha256((signature + expected_digest).encode()).hexdigest()
        for profile, matrix in matrices.items():
            theta, beta = [], []
            for seed in seeds:
                file = directory / profile / f"seed_{seed}.npz"
                hashes[file.relative_to(ROOT).as_posix()] = digest(file)
                with np.load(file) as model:
                    if model["fit_signature"].item() != fit_signature:
                        raise ValueError("Changed model input provenance")
                    residual = audit_posterior(model, matrix, source["alpha"], source["eta"] * len(words) / matrix.shape[1])
                    maximum_residual = max(maximum_residual, residual)
                    theta.append(model["document_topics"])
                    beta.append(model["topic_words"])
            ensemble = rebuild_consensus(theta, beta)
            file = directory / f"consensus_{profile}.npz"
            hashes[file.relative_to(ROOT).as_posix()] = digest(file)
            with np.load(file) as saved:
                for key, value in ensemble.items():
                    if key in ("probabilities", "weights", "agreement"):
                        np.testing.assert_allclose(value, saved[key], atol=1e-12, rtol=0)
                    else:
                        np.testing.assert_array_equal(value, saved[key])
            entry = results["batches"][batch_index][profile]
            if entry["medoid_seed"] != seeds[ensemble["medoid_run"]]:
                raise ValueError("Reported medoid seed changed")
            np.testing.assert_allclose(ensemble["weights"], entry["unlabelled_weights"], atol=1e-12)
            predictions[profile].append(ensemble["assignments"])
        print(f"Independent v5 reconstruction: batch {batch_index + 1}/4, all 30 fits and 3 consensuses match", flush=True)
    # Reparse the original label bytes only after all model/consensus checks.
    inventory = read("outputs/leeds_inventory.json")
    labels = []
    for clip in clips:
        parsed = parse_label((ROOT / "raw" / "text" / clip / "label.txt").read_bytes())
        if parsed != inventory["clips"][clip]["ground_truth_for_scoring_only"]:
            raise ValueError("Cached scoring metadata differs from original label bytes")
        labels.append(parsed["label"])
    labels = np.asarray(labels)
    functions = {"v_measure": metrics.v_measure_score, "homogeneity": metrics.homogeneity_score,
                 "completeness": metrics.completeness_score, "mutual_information": metrics.mutual_info_score}
    scores = {profile: [] for profile in predictions}
    for profile, assignments in predictions.items():
        for batch_index, prediction in enumerate(assignments):
            saved = results["batches"][batch_index][profile]["all_493"]
            if saved["classified"] != 493:
                raise ValueError("Model-specific document rejection in primary scoring")
            for name, function in functions.items():
                np.testing.assert_allclose(function(labels, prediction), saved[name], atol=1e-12)
            scores[profile].append(metrics.v_measure_score(labels, prediction))
    checks, primary = {}, config["primary_profile"]
    for control in config["gate_against"]:
        delta = np.asarray(scores[primary]) - scores[control]
        half = t.ppf(.975, len(delta) - 1) * delta.std(ddof=1) / np.sqrt(len(delta))
        saved = results["paired_batch_differences"][control]
        np.testing.assert_allclose([delta.mean(), delta.std(ddof=1), delta.mean() - half, delta.mean() + half],
                                   [saved["mean"], saved["std"], saved["lower"], saved["upper"]], atol=1e-12)
        interval = bootstrap_interval(labels, predictions[control], predictions[primary],
                                      config["bootstrap_repetitions"], config["bootstrap_seed"])
        saved = results["conditional_stratified_bootstraps"][control]
        np.testing.assert_allclose(interval, [saved["lower"], saved["upper"]], atol=1e-12)
        checks[f"mean_gain_vs_{control}"] = bool(delta.mean() >= config["minimum_mean_absolute_gain"])
        checks[f"paired_batch_interval_positive_vs_{control}"] = bool(delta.mean() - half > 0)
        checks[f"conditional_bootstrap_positive_vs_{control}"] = bool(interval[0] > 0)
    checks["same_493_clips_all_profiles"] = True
    if checks != results["confirmation_checks"] or all(checks.values()) != results["confirmation_gain_passed"]:
        raise ValueError("Reported confirmation decision differs from recomputed gates")
    audit = {"registered_code_configs_and_input_hashes_match": True,
             "four_new_shuffle_feature_matrices_independently_reconstructed_exact": True,
             "source_word_marginals_and_token_budgets_exact": True,
             "all_120_posteriors_match_integer_statistics_and_declared_priors": True,
             "maximum_integer_count_residual": maximum_residual,
             "all_12_consensuses_independently_reconstructed": True,
             "labels_reparsed_from_original_bytes_after_model_checks": True,
             "class_counts": dict(Counter(labels.tolist())),
             "same_493_metrics_intervals_bootstraps_and_decision_recomputed": True,
             "mean_v": {profile: float(np.mean(values)) for profile, values in scores.items()},
             "clips_changed_by_each_shuffle": changed_clips,
             "artifact_sha256": hashes, "confirmation_checks": checks,
             "confirmation_gain_passed": all(checks.values()),
             "scope": "Original transductive cohort; new seeds and shuffles, not unseen data",
             "seconds": time.monotonic() - started, "improvement_verified": False, "goal_complete": False}
    (output / "independent_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in audit.items() if key != "artifact_sha256"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
