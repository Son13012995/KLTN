"""Review current source reproduction, verified gain and actual execution evidence."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from sklearn import metrics

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_pipeline import verify_frozen_model_inputs, verify_manifold_outputs
from audit_leeds import parse_label


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    manifest = read("source_manifest.json")
    allowed = ["references/notes/2026-09-18_part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf",
               "references/notes/2026-09-18_part2/p_rashidi_120707.pdf", "references/notes/2026-09-18_part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf"]
    if manifest["allowed_source_files"] != allowed or manifest["selected_source"]["file"] != allowed[0]:
        raise ValueError("The selected source is outside the exact human scope")
    if digest(ROOT.parents[1] / allowed[0]) != manifest["selected_source"]["sha256"]:
        raise ValueError("The actual supplied PDF changed")
    reproduction = read("outputs/lda_control/reproduction_review.json")
    evidence_paths = {"cohort": "outputs/leeds_cohort_verification.json", "acquisition": "outputs/observation_acquisition.json",
                      "lsa_audit": "outputs/author_2017/reproduction_audit.json", "preprocessing": "outputs/preprocessing_audit.json",
                      "qsr_contract": "outputs/qsr_contract_audit.json", "lda_contract": "outputs/lda_control/contract_audit.json",
                      "lda_results": "outputs/lda_control/results.json"}
    for key, relative in evidence_paths.items():
        if digest(ROOT / relative) != reproduction["evidence_sha256"][key]:
            raise ValueError("Source reproduction evidence changed")
    if not reproduction["approximately_reproduced_public_code_lda"] or not all(reproduction["checks"].values()):
        raise ValueError("Selected near-source reproduction is not verified")
    verify_frozen_model_inputs()
    verified = verify_manifold_outputs()
    output = ROOT / "outputs" / "graphlet_manifold_confirmation_v7"
    audit, results = read(output / "independent_audit.json"), read(output / "results.json")
    if not verified["v7_gain_confirmation_passed"] or not all(audit["confirmation_checks"].values()):
        raise ValueError("The registered gain is not verified")
    inputs = read("outputs/current_inputs_audit.json")
    if not all(inputs[key] for key in ("all_493_original_observation_digests_recomputed_now", "all_493_original_scoring_labels_reparsed_now",
                                      "frozen_source_matrix_matches_every_original_histogram", "frozen_source_extraction_signature_matches")):
        raise ValueError("Current original inputs are not fully checked")
    if inputs["source_features_sha256"] != digest(ROOT / "outputs" / "author_2017" / "features.npz"):
        raise ValueError("Current source feature bytes changed")
    config = read("configs/lda_control.json")
    clips = [f"vid{i}" for i in range(1, 494)]
    labels = [parse_label((ROOT / "raw" / "text" / clip / "label.txt").read_bytes())["label"] for clip in clips]
    with np.load(ROOT / "outputs" / "lda_control" / "seed_1.npz") as model:
        prediction = model["document_topics"].argmax(axis=1)
        accepted = model["document_topics"].max(axis=1) > config["class_threshold"]
        np.testing.assert_array_equal(prediction, model["assignments"])
        np.testing.assert_array_equal(accepted, model["accepted"])
    truth = np.asarray(labels)
    source_score = {"classified": int(accepted.sum()), "v_measure": metrics.v_measure_score(truth[accepted], prediction[accepted]),
                    "homogeneity": metrics.homogeneity_score(truth[accepted], prediction[accepted]),
                    "completeness": metrics.completeness_score(truth[accepted], prediction[accepted])}
    for name, value in source_score.items():
        low, high = config["diagnostic_acceptance"][name]
        if not low <= value <= high:
            raise ValueError("Current source seed-1 score fails its original declared interval")
        np.testing.assert_allclose(value, reproduction["source_seed_1_recomputed_metrics"][name], atol=1e-12)
    source_copy = read("outputs/portability_check.json")
    improved_copy = read(output / "portability_fit_check.json")
    pipeline_copy = read("outputs/relocated_pipeline_verification.json")
    if not source_copy["fresh_source_seed_1_fit_exact_saved_distributions_and_masks"]:
        raise ValueError("Original method has not actually refit after relocation")
    if not improved_copy["fresh_full_493_improved_graph_and_partition_exact"] or improved_copy["labels_read"]:
        raise ValueError("Improved method has not actually refit without labels after relocation")
    if not pipeline_copy["v7_frozen_artifacts_match_independent_audit"] or not pipeline_copy["source_observation_bytes_match"]:
        raise ValueError("Relocated complete pipeline has not verified current artifacts")
    tests = (ROOT / "outputs" / "manifold_suite_95.log").read_text(encoding="utf-8-sig")
    if "Ran 95 tests" not in tests or tests.splitlines()[-1].strip() != "OK":
        raise ValueError("Full relocated 95-test suite did not finish successfully")
    patterns = read(output / "inspectable_patterns.json")
    if patterns["labels_used"] or not patterns["all_original_clip_assignments_covered"] or len(patterns["clusters"]) != 11:
        raise ValueError("Inspectable unlabeled cluster prototypes are incomplete")
    for graph in patterns["graphs"].values():
        if not graph["hash_verified"]:
            raise ValueError("A prototype graph is not source-hash verified")
    documents = ["METHOD_COMPARISON.md", "METHOD_SELECTION_UPDATE.md", "BENCHMARK_PROTOCOL.md", "RESEARCH_SCOPE.md",
                 "README.md", "RESULTS.md", "MANIFOLD_EXTENSION.md", "TOM_TAT_CHO_CO.md", "COMPLETION_AUDIT.md"]
    if any(not (ROOT / document).is_file() or (ROOT / document).stat().st_size < 100 for document in documents):
        raise ValueError("A required comparison/protocol/summary artifact is missing")
    paths = list(evidence_paths.values()) + documents + ["requirements.lock", "vendor/qsrlib/provenance.json",
            "outputs/lda_control/reproduction_review.json", "outputs/current_inputs_audit.json", "outputs/manifold_suite_95.log",
            "outputs/portability_check.json", "outputs/relocated_pipeline_verification.json", "run_pipeline.py",
            "outputs/graphlet_manifold_confirmation_v7/plan.json", "outputs/graphlet_manifold_confirmation_v7/results.json",
            "outputs/graphlet_manifold_confirmation_v7/independent_audit.json", "outputs/graphlet_manifold_confirmation_v7/portability_fit_check.json",
            "outputs/graphlet_manifold_confirmation_v7/inspectable_patterns.json"]
    review = {"created_utc": datetime.now(timezone.utc).isoformat(),
              "only_three_supplied_sources_selected": True,
              "comparison_and_requirement_review": "COMPLETION_AUDIT.md",
              "baseline_verified": True, "baseline_scope": reproduction["scope"], "current_source_seed_1_scores": source_score,
              "same_original_493_cohort_for_improvement": True, "improvement_verified": True,
              "improvement_scope": "Graphlet final-learner replacement improves original-cohort clustering, not global novelty or unseen-data performance",
              "primary_v": results["mean_v"]["local_word_graph"], "source_consensus_mean_v": results["mean_v"]["source_consensus"],
              "source_difference": results["paired_batch_differences"]["source_consensus"],
              "local_scaling_necessity_or_optimality_verified": False,
              "standalone_original_and_improved_execution_verified": True,
              "all_95_tests_passed": True, "inspectable_original_prototype_graphs": len(patterns["graphs"]),
              "artifact_sha256": {relative: digest(ROOT / relative) for relative in paths},
              "limits": ["Exact vocabulary and initial LSA reproduction remain unverified",
                         "Source public-code condition, not full original Python 2 ROS runtime",
                         "Manually segmented clips and known source K=11",
                         "Transductive original cohort; no unseen people/days or online robot claim",
                         "Established spectral logic reused; global bandwidth ablation performs better",
                         "Relocation reuses installed declared dependencies and full-cohort feature cache"],
              "goal_complete": True}
    (ROOT / "outputs" / "goal_completion_review.json").write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in review.items() if key != "artifact_sha256"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
