"""Review approximate public-author-code LDA reproduction, without waiving LSA failures."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extraction_signature
from duckworth.learning import score_clusters


def main():
    paths = {
        "cohort": ROOT / "outputs" / "leeds_cohort_verification.json",
        "acquisition": ROOT / "outputs" / "observation_acquisition.json",
        "lsa_audit": ROOT / "outputs" / "author_2017" / "reproduction_audit.json",
        "preprocessing": ROOT / "outputs" / "preprocessing_audit.json",
        "qsr_contract": ROOT / "outputs" / "qsr_contract_audit.json",
        "lda_contract": ROOT / "outputs" / "lda_control" / "contract_audit.json",
        "lda_results": ROOT / "outputs" / "lda_control" / "results.json",
    }
    evidence = {key: _layout_json.loads(path.read_text()) for key, path in paths.items()}
    manifest = _layout_json.loads((ROOT / "source_manifest.json").read_text())
    config = _layout_json.loads((ROOT / "configs" / "author_2017.json").read_text())
    lda_config = _layout_json.loads((ROOT / "configs" / "lda_control.json").read_text())
    objects = _layout_json.loads((ROOT / "raw" / "objects.json").read_text())["objects"]
    signature = extraction_signature(config, objects)
    original_feature_file = ROOT / "outputs" / "author_2017" / "features.npz"
    plan = evidence["lda_results"]["plan"]
    with np.load(original_feature_file) as source:
        clips, counts = source["clip_ids"].tolist(), source["counts"]
    inventory = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text())
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    with np.load(ROOT / "outputs" / "lda_control" / "seed_1.npz") as model:
        predictions = model["document_topics"].argmax(axis=1)
        accepted = model["document_topics"].max(axis=1) > lda_config["class_threshold"]
        score = score_clusters(labels, {"assignments": predictions, "accepted": accepted})
        model_valid = (model["document_topics"].shape == (493, 11)
                       and np.allclose(model["document_topics"].sum(axis=1), 1)
                       and np.array_equal(predictions, model["assignments"])
                       and np.array_equal(accepted, model["accepted"]))
    intervals = lda_config["diagnostic_acceptance"]
    numeric_checks = {key: low <= score[key] <= high for key, (low, high) in intervals.items()}
    cached_observations_match = True
    feature_summary = _layout_json.loads((original_feature_file.parent / "features_summary.json").read_text())
    source_cache = ROOT / "cache" / "author_2017" / feature_summary["extraction_signature"][:16]
    extension_cache = ROOT / "outputs" / "reliability_scale_consensus_v1" / "cache"
    for clip in clips:
        before = _layout_json.loads((source_cache / f"{clip}.json").read_text())
        after = _layout_json.loads((extension_cache / f"{clip}.json").read_text())
        cached_observations_match &= before["observation_files_sha256"] == after["observation_files_sha256"]
        cached_observations_match &= before["histogram"] == after["counts"]
    checks = {
        "only_three_human_allowed_documents": len(manifest["allowed_source_files"]) == 3,
        "selected_supplied_pdf_hash": hashlib.sha256((ROOT.parents[1] / manifest["selected_source"]["file"]).read_bytes()).hexdigest() == manifest["selected_source"]["sha256"],
        "all_original_clip_ids_dates_classes": evidence["cohort"]["clip_identifiers_dates_and_class_counts_match"],
        "all_original_observations_recovered": evidence["acquisition"]["all_493_clip_contents_acquired"],
        "all_493_original_docs_67486_frames_parsed": evidence["lsa_audit"]["full_original_pose_cohort_verified"] and clips == [f"vid{i}" for i in range(1, 494)],
        "all_source_preprocessing_within_1e_12": evidence["preprocessing"]["all_source_functions_match_within_1e_12"] and evidence["preprocessing"]["paired_frames"] == 67486,
        "effective_source_qsr_parameters": evidence["qsr_contract"]["source_parameter_contract_verified"],
        "original_lda_parameters_and_input_audit": all(evidence["lda_contract"]["checks"].values()),
        "model_probabilities_assignments_and_masks": bool(model_valid),
        "current_source_extraction_signature_matches": signature == feature_summary["extraction_signature"],
        "current_features_match_frozen_lda_input": hashlib.sha256(original_feature_file.read_bytes()).hexdigest() == plan["features_sha256"],
        "current_lda_runner_matches_executed_plan": hashlib.sha256((ROOT / "run_lda_control.py").read_bytes()).hexdigest() == plan["implementation_sha256"],
        "current_lda_config_matches_executed_plan": lda_config == plan["config"],
        "reextracted_observations_and_every_count_unchanged": bool(cached_observations_match),
        "recomputed_source_seed_metrics_in_predeclared_intervals": all(numeric_checks.values()),
    }
    review = {
        "condition": "Supplied Duckworth 2017 B1 autonomous objects, public-author-code QSR graphlets + Gibbs LDA",
        "checks": checks, "evidence_sha256": {key: hashlib.sha256(path.read_bytes()).hexdigest() for key, path in paths.items()},
        "approximately_reproduced_public_code_lda": all(checks.values()),
        "source_seed_1_recomputed_metrics": score, "numeric_checks": numeric_checks,
        "source_target": lda_config["source_target"],
        "raw_vocabulary_delta": int(counts.shape[1] - 20637),
        "filtered_vocabulary_delta": int((np.count_nonzero(counts, axis=0) >= 6).sum() - 2876),
        "exact_thesis_vocabulary_verified": False,
        "primary_lsa_reproduction_verified": False,
        "all_thesis_prose_settings_identical": False,
        "scope": "Near-source numerical reproduction with audited original data and source-code condition, not bitwise identity or verification of every thesis experiment",
        "residuals": ["Raw/filtered vocabulary cardinalities differ by +10/-1", "Prose and public code describe some settings differently", "Original Python 2 ROS dependency environment was not executed"],
        "improvement_verified": False, "goal_complete": False,
    }
    (ROOT / "outputs" / "lda_control" / "reproduction_review.json").write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(review, indent=2))


if __name__ == "__main__":
    main()
