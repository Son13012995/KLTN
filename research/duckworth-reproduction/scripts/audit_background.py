"""Independently inspect saved native priors, predictions and full-cohort metrics."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import t
from sklearn import metrics
import tomotopy as tp

ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    return _layout_json.loads((ROOT / relative).read_text())


def main():
    output = ROOT / "outputs" / "foreground_background_v3"
    plan, results = read(output / "plan.json"), read(output / "results.json")
    config, source = plan["config"], plan["source_lda_config"]
    if config != read("configs/background_v3.json") or source != read("configs/lda_control.json"):
        raise ValueError("Frozen configuration changed")
    for relative, expected in plan["implementation_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Frozen implementation changed: {relative}")
    feature_file = ROOT / "outputs" / "author_2017" / "features.npz"
    if hashlib.sha256(feature_file.read_bytes()).hexdigest() != plan["features_sha256"]:
        raise ValueError("Original input feature bytes changed")
    with np.load(feature_file) as data:
        clips, counts = data["clip_ids"].tolist(), data["counts"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Different cohort")
    counts = counts[:, np.count_nonzero(counts, axis=0) >= source["minimum_document_frequency"]]
    weight = counts.sum(axis=0) * (np.count_nonzero(counts, axis=0) / 493) ** config["prevalence_power"]
    probability = weight / weight.sum()
    observed = {}
    for profile in config["profiles"]:
        observed[profile] = []
        for seed in config["seeds"]:
            with np.load(output / profile / f"seed_{seed}.npz") as saved:
                if int(saved["token_count"]) != int(counts.sum()) or int(saved["iterations"]) != 1000:
                    raise ValueError("Changed token/iteration budget")
                theta = saved["document_topics"]
                np.testing.assert_allclose(theta.sum(axis=1), 1, atol=1e-6)
                np.testing.assert_array_equal(theta.argmax(axis=1), saved["assignments"])
                np.testing.assert_array_equal(theta.max(axis=1) > source["class_threshold"], saved["accepted"])
                if profile != "source_lda":
                    native = (output / profile / f"seed_{seed}.bin").read_bytes()
                    if hashlib.sha256(native).hexdigest() != saved["model_binary_sha256"].item():
                        raise ValueError("Native model changed")
                    model = tp.LDAModel.loads(native)
                    expected_topics = 11 if profile == "engine_11" else 12
                    if (model.k != expected_topics or len(model.docs) != 493 or model.num_vocabs != counts.shape[1]
                            or model.num_words != counts.sum() or model.global_step != 1000 or model.optim_interval != 0):
                        raise ValueError("Saved model differs from the registered inference contract")
                    np.testing.assert_allclose(model.alpha, .5, rtol=1e-6)
                    native_theta = np.asarray([document.get_topic_dist() for document in model.docs])
                    np.testing.assert_array_equal(native_theta, saved["full_document_topics"])
                    foreground = native_theta[:, :11].astype(float)
                    foreground /= foreground.sum(axis=1, keepdims=True)
                    np.testing.assert_allclose(foreground, theta, atol=1e-12)
                    if profile != "engine_11":
                        shape = probability if profile == "background_ubiquity" else np.full(counts.shape[1], 1 / counts.shape[1])
                        for word in range(counts.shape[1]):
                            expected = np.full(12, .03)
                            expected[-1] += config["background_strength"] * counts.shape[1] * .03 * shape[word]
                            np.testing.assert_allclose(model.get_word_prior(f"w{word}"), expected, rtol=1e-6)
                    columns = [int(word[1:]) for word in model.used_vocabs]
                    for topic in range(model.k):
                        np.testing.assert_array_equal(model.get_topic_word_dist(topic), saved["full_topic_words"][topic, columns])
                observed[profile].append(saved["assignments"].copy())
    inventory = read("outputs/leeds_inventory.json")
    labels = []
    for clip in clips:
        record = inventory["clips"][clip]["ground_truth_for_scoring_only"]
        if hashlib.sha256((ROOT / "raw" / "text" / clip / "label.txt").read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError("Original scoring label changed")
        labels.append(record["label"])
    functions = {"v_measure": metrics.v_measure_score, "homogeneity": metrics.homogeneity_score,
                 "completeness": metrics.completeness_score, "mutual_information": metrics.mutual_info_score}
    all_scores = {}
    for profile, predictions in observed.items():
        scores = []
        for index, prediction in enumerate(predictions):
            row = results["scores"][profile]["runs"][index]
            if row["seed"] != config["seeds"][index] or row["all_493"]["classified"] != 493:
                raise ValueError("Different scored cohort or seed order")
            measured = {name: function(labels, prediction) for name, function in functions.items()}
            for name, value in measured.items():
                np.testing.assert_allclose(value, row["all_493"][name], atol=1e-12)
            scores.append(measured["v_measure"])
        all_scores[profile] = np.asarray(scores)
        np.testing.assert_allclose(np.mean(scores), results["scores"][profile]["mean_v"], atol=1e-12)
    for control in config["gate_against"]:
        delta = all_scores[config["primary_profile"]] - all_scores[control]
        interval = results["paired_seed_v_differences"][control]
        half = t.ppf(.975, len(delta) - 1) * delta.std(ddof=1) / np.sqrt(len(delta))
        np.testing.assert_allclose([delta.mean(), delta.mean() - half, delta.mean() + half],
                                   [interval["mean"], interval["lower"], interval["upper"]], atol=1e-12)
    review = {"all_40_fits_audited": True, "frozen_code_configs_original_feature_bytes_unchanged": True,
              "saved_native_background_priors_match_registered_formula": True,
              "saved_native_theta_beta_match_saved_arrays": True,
              "unchanged_tokens_iterations_and_full_493_scoring": True,
              "recomputed_metrics_and_paired_intervals_match": True,
              "active_cluster_counts": {profile: [len(np.unique(prediction)) for prediction in predictions]
                                        for profile, predictions in observed.items()},
              "development_gain_passed": results["development_gain_passed"],
              "improvement_verified": False, "goal_complete": False}
    (output / "independent_audit.json").write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(review, indent=2), flush=True)


if __name__ == "__main__":
    main()
