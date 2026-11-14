"""Recover integer Gibbs sufficient statistics and recheck every v4 score."""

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

ROOT = Path(__file__).resolve().parents[1]


def main():
    output = ROOT / "outputs" / "global_temporal_graphlets_v4"
    plan = _layout_json.loads((output / "plan.json").read_text())
    results = _layout_json.loads((output / "results.json").read_text())
    for relative, expected in plan["implementation_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("Frozen implementation changed")
    feature_file = output / "features.npz"
    if hashlib.sha256(feature_file.read_bytes()).hexdigest() != results["features_sha256"]:
        raise ValueError("Frozen temporal features changed")
    frozen_plan = dict(plan)
    frozen_plan.pop("created_utc")
    if frozen_plan != results["plan"]:
        raise ValueError("Scored results differ from the registered plan")
    if frozen_plan["config"] != _layout_json.loads((ROOT / "configs" / "temporal_v4.json").read_text()):
        raise ValueError("Frozen configuration changed")
    feature_signature = hashlib.sha256(json.dumps(frozen_plan, sort_keys=True).encode()).hexdigest()
    fit_signature = hashlib.sha256((feature_signature + results["features_sha256"]).encode()).hexdigest()
    with np.load(feature_file) as features:
        clips, words = features["clip_ids"].tolist(), features["words"].tolist()
        matrices = {profile: features[profile] for profile in plan["config"]["profiles"]}
    source, config = plan["source_lda_config"], plan["config"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Different original cohort")
    predictions, masks, cluster_counts = {}, {}, {}
    maximum_integer_residual = 0.
    for profile, matrix in matrices.items():
        predictions[profile], masks[profile], cluster_counts[profile] = [], [], []
        doc_mass = matrix.sum(axis=1)
        eta = source["eta"] * len(words) / matrix.shape[1]
        for seed in config["seeds"]:
            with np.load(output / profile / f"seed_{seed}.npz") as model:
                if model["fit_signature"].item() != fit_signature:
                    raise ValueError("Changed model provenance")
                theta, beta = model["document_topics"], model["topic_words"]
                if theta.shape != (493, 11) or beta.shape != (11, matrix.shape[1]):
                    raise ValueError("Changed document/topic/vocabulary dimensions")
                np.testing.assert_allclose(theta.sum(axis=1), 1, atol=1e-12)
                np.testing.assert_allclose(beta.sum(axis=1), 1, atol=1e-12)
                np.testing.assert_array_equal(theta.argmax(axis=1), model["assignments"])
                np.testing.assert_array_equal(theta.max(axis=1) > source["class_threshold"], model["accepted"])
                # LDA posterior means expose the final integer topic allocations.
                document_topics = theta * (doc_mass[:, None] + 11 * source["alpha"]) - source["alpha"]
                rounded_document = np.rint(document_topics).astype(np.int64)
                residual = float(np.max(np.abs(document_topics - rounded_document)))
                maximum_integer_residual = max(maximum_integer_residual, residual)
                if residual > 1e-8 or (rounded_document < 0).any():
                    raise ValueError("Document posterior does not use the declared alpha/token counts")
                np.testing.assert_array_equal(rounded_document.sum(axis=1), doc_mass)
                topic_mass = rounded_document.sum(axis=0)
                topic_words = beta * (topic_mass[:, None] + eta * matrix.shape[1]) - eta
                rounded_words = np.rint(topic_words).astype(np.int64)
                residual = float(np.max(np.abs(topic_words - rounded_words)))
                maximum_integer_residual = max(maximum_integer_residual, residual)
                if residual > 1e-8 or (rounded_words < 0).any():
                    raise ValueError("Word posterior does not use the declared eta/token counts")
                np.testing.assert_array_equal(rounded_words.sum(axis=0), matrix.sum(axis=0))
                np.testing.assert_array_equal(rounded_words.sum(axis=1), topic_mass)
                np.testing.assert_allclose(model["eta_used"], eta, atol=1e-12)
                np.testing.assert_allclose(model["topic_word_prior_mass"], 86.25, atol=1e-12)
                if model["iterations"] != 1000 or model["token_count"] != 164069:
                    raise ValueError("Changed model budget")
                predictions[profile].append(model["assignments"].copy())
                masks[profile].append(model["accepted"].copy())
                cluster_counts[profile].append(len(np.unique(model["assignments"])))
    inventory = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text())
    labels = []
    for clip in clips:
        record = inventory["clips"][clip]["ground_truth_for_scoring_only"]
        if hashlib.sha256((ROOT / "raw" / "text" / clip / "label.txt").read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError("Original scoring label changed")
        labels.append(record["label"])
    labels = np.asarray(labels)
    functions = {"v_measure": metrics.v_measure_score, "homogeneity": metrics.homogeneity_score,
                 "completeness": metrics.completeness_score, "mutual_information": metrics.mutual_info_score}
    scores = {}
    for profile in predictions:
        scores[profile] = []
        for number, prediction in enumerate(predictions[profile]):
            saved = results["scores"][profile]["runs"][number]
            if saved["seed"] != config["seeds"][number] or saved["all_493"]["classified"] != 493:
                raise ValueError("Changed scoring cohort/seed order")
            for name, function in functions.items():
                measured = function(labels, prediction)
                np.testing.assert_allclose(measured, saved["all_493"][name], atol=1e-12)
                mask = masks[profile][number]
                np.testing.assert_allclose(function(labels[mask], prediction[mask]), saved["threshold_diagnostic_only"][name], atol=1e-12)
            scores[profile].append(metrics.v_measure_score(labels, prediction))
        np.testing.assert_allclose(np.mean(scores[profile]), results["scores"][profile]["mean_v"], atol=1e-12)
    for control in config["gate_against"]:
        difference = np.asarray(scores[config["primary_profile"]]) - scores[control]
        half = t.ppf(.975, len(difference) - 1) * difference.std(ddof=1) / np.sqrt(len(difference))
        interval = results["paired_seed_v_differences"][control]
        np.testing.assert_allclose([difference.mean(), difference.mean() - half, difference.mean() + half],
                                   [interval["mean"], interval["lower"], interval["upper"]], atol=1e-12)
    audit = {"all_40_fits_audited": True, "integer_document_and_word_topic_counts_recovered": True,
             "posterior_statistics_match_actual_feature_marginals_alpha_and_eta": True,
             "same_token_and_total_prior_budgets_all_profiles": True,
             "maximum_integer_count_residual": maximum_integer_residual,
             "all_primary_and_diagnostic_metrics_and_paired_intervals_recomputed": True,
             "active_cluster_counts": cluster_counts, "development_gain_passed": results["development_gain_passed"],
             "improvement_verified": False, "goal_complete": False}
    (output / "models_independent_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2), flush=True)


if __name__ == "__main__":
    main()
