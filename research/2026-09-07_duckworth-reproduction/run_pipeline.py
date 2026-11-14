"""Run the independent original-data workflow, preserving completed frozen artifacts."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extraction_signature, observation_files_sha256


def run(script, *arguments):
    print(f"Running {script}", flush=True)
    subprocess.run([sys.executable, str(ROOT / script), *arguments], cwd=ROOT, check=True)


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def data_ready():
    acquisition = ROOT / "outputs" / "observation_acquisition.json"
    return acquisition.exists() and read(acquisition)["all_493_clip_contents_acquired"]


def source_completed():
    return all((ROOT / "outputs" / "author_2017" / name).exists()
               for name in ("features.npz", "features_summary.json", "lsa_results.json"))


def verify_source_inputs():
    config = read("configs/author_2017.json")
    objects = read("raw/objects.json")["objects"]
    summary = read("outputs/author_2017/features_summary.json")
    signature = extraction_signature(config, objects)
    if summary["extraction_signature"] != signature:
        raise ValueError("Source feature implementation/configuration differs from the frozen artifact")
    inventory = read("outputs/leeds_inventory.json")
    with np.load(ROOT / "outputs" / "author_2017" / "features.npz") as features:
        clips, counts = features["clip_ids"].tolist(), features["counts"]
    if clips != [f"vid{i}" for i in range(1, 494)] or counts.shape[0] != 493:
        raise ValueError("The original complete cohort is required")
    if inventory["file_counts"]["skeleton"] != 67486 or inventory["file_counts"]["robot"] != 67486:
        raise ValueError("Original source frame inventory changed")
    cache = ROOT / "cache" / config["name"] / signature[:16]
    def verify_clip(clip):
        observed = observation_files_sha256(ROOT / "raw" / "text" / clip)
        cached = _layout_json.loads((cache / f"{clip}.json").read_text())
        if observed != cached["observation_files_sha256"]:
            raise ValueError(f"Original observation bytes changed: {clip}")
        label = (ROOT / "raw" / "text" / clip / "label.txt").read_bytes()
        if hashlib.sha256(label).hexdigest() != inventory["clips"][clip]["ground_truth_for_scoring_only"]["sha256"]:
            raise ValueError(f"Scoring-only label bytes changed: {clip}")
        return clip
    with ThreadPoolExecutor(max_workers=8) as pool:
        for index, _ in enumerate(pool.map(verify_clip, clips), 1):
            if index % 100 == 0:
                print(f"Verified original input digests {index}/493", flush=True)
    return {"clips": 493, "paired_frames": 67486, "source_signature": signature,
            "source_observation_bytes_match": True, "scoring_label_bytes_match": True,
            "no_sibling_author_repository_used": True, "no_ros_required": True}


def verify_frozen_model_inputs():
    control = read("outputs/lda_control/plan.json")
    features = ROOT / "outputs" / "author_2017" / "features.npz"
    if hashlib.sha256(features.read_bytes()).hexdigest() != control["features_sha256"]:
        raise ValueError("The frozen LDA graphword input changed")
    if hashlib.sha256((ROOT / "run_lda_control.py").read_bytes()).hexdigest() != control["implementation_sha256"]:
        raise ValueError("The source LDA code changed after execution")
    if read("configs/lda_control.json") != control["config"]:
        raise ValueError("Source LDA configuration changed")
    development = read("outputs/reliability_scale_consensus_v1/plan.json")
    for seed, expected in development["source_model_sha256"].items():
        path = ROOT / "outputs" / "lda_control" / f"seed_{seed}.npz"
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("A frozen source model changed; do not overwrite its dependent experiment")
    confirmation = read("outputs/reliability_consensus_confirmation_v2/plan.json")
    matrix_file = ROOT / "outputs" / "reliability_scale_consensus_v1" / "features.npz"
    if hashlib.sha256(matrix_file.read_bytes()).hexdigest() != confirmation["features_sha256"]:
        raise ValueError("The frozen confirmation matrices changed")
    for relative, expected in confirmation["implementation_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("Confirmation implementation changed after registration")
    return {"frozen_source_models_and_candidate_inputs_unchanged": True}


def verify_manifold_outputs():
    output = ROOT / "outputs" / "graphlet_manifold_confirmation_v7"
    plan, results, audit = read(output / "plan.json"), read(output / "results.json"), read(output / "independent_audit.json")
    frozen = dict(plan)
    frozen.pop("created_utc")
    if frozen != results["plan"]:
        raise ValueError("Confirmation results differ from the registered plan")
    for path, key in (("configs/manifold_confirmation_v7.json", "config"),
                      ("configs/manifold_v6.json", "v6_config"),
                      ("configs/lda_control.json", "source_lda_config")):
        if read(path) != plan[key]:
            raise ValueError("Frozen manifold configuration changed")
    for group in ("implementation_sha256", "existing_source_lsa_diagnostics_sha256"):
        for relative, expected in plan[group].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Frozen manifold artifact changed: {relative}")
    for relative, expected in audit["artifact_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Independently audited manifold output changed: {relative}")
    if hashlib.sha256((ROOT / "outputs" / "author_2017" / "features.npz").read_bytes()).hexdigest() != plan["original_features_sha256"]:
        raise ValueError("Original manifold source features changed")
    if audit["mean_v"] != results["mean_v"] or audit["confirmation_checks"] != results["confirmation_checks"]:
        raise ValueError("Confirmation scores/gates differ from independent reconstruction")
    if audit["confirmation_gain_passed"] != results["confirmation_gain_passed"]:
        raise ValueError("Confirmation decision differs from its audit")
    return {"v7_frozen_artifacts_match_independent_audit": True,
            "v7_gain_confirmation_passed": results["confirmation_gain_passed"],
            "v7_mean_v": results["mean_v"],
            "v7_scope": "Original transductive cohort; not unseen people/days or online robot validation"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 17), default=8)
    parser.add_argument("--model-workers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--with-manifold", action="store_true", help="Include the v6 development and v7 confirmation workflow")
    args = parser.parse_args()
    started = time.monotonic()
    if not args.verify_only:
        if not (ROOT / "outputs" / "leeds_inventory.json").exists():
            run("scripts/audit_leeds.py", "--read-labels")
        if not data_ready():
            run("scripts/download_observations.py")
        if not (ROOT / "raw" / "objects.json").exists():
            run("scripts/download_objects.py")
        run("scripts/record_vendor.py")
        if not source_completed():
            run("run_baseline.py", "--workers", str(args.workers))
        if not (ROOT / "outputs" / "lda_control" / "results.json").exists():
            run("run_lda_control.py", "--workers", str(args.model_workers))
        if not (ROOT / "outputs" / "reliability_scale_consensus_v1" / "results.json").exists():
            run("run_extension.py", "--workers", str(args.workers), "--model-workers", str(args.model_workers))
        if not (ROOT / "outputs" / "reliability_consensus_confirmation_v2" / "results.json").exists():
            run("run_consensus_confirmation.py", "--workers", str(args.model_workers))
        if args.with_manifold:
            if not (ROOT / "outputs" / "word_topic_manifold_v6" / "results.json").exists():
                run("run_manifold.py", "--workers", str(args.model_workers))
            if not (ROOT / "outputs" / "word_topic_manifold_v6" / "independent_audit.json").exists():
                run("scripts/audit_manifold.py")
            if not (ROOT / "outputs" / "graphlet_manifold_confirmation_v7" / "results.json").exists():
                run("run_manifold_confirmation.py", "--workers", str(args.model_workers))
            if not (ROOT / "outputs" / "graphlet_manifold_confirmation_v7" / "independent_audit.json").exists():
                run("scripts/audit_manifold_confirmation.py")
    evidence = verify_source_inputs()
    evidence.update(verify_frozen_model_inputs())
    if args.with_manifold:
        evidence.update(verify_manifold_outputs())
    development = read("outputs/reliability_scale_consensus_v1/results.json")
    confirmation = read("outputs/reliability_consensus_confirmation_v2/results.json")
    if not development["features"]["source_graphword_counts_exactly_preserved_all_clips"]:
        raise ValueError("Candidate representation did not preserve the source graphwords")
    for batch in confirmation["batches"]:
        for profile in ("source", "reliability"):
            if batch[profile]["consensus"]["classified"] != 493:
                raise ValueError("A compared method was scored on a different cohort")
    evidence.update({"all_experiments_present": True,
                     "experiment_scope": "source, v1, v2, and v6/v7 when --with-manifold is set; v3/v4/v5 use their documented optional runners",
                     "v1_primary_candidate_passed": development["primary_candidate_seed_mean_gain_supported"],
                     "v2_gain_confirmation_passed": confirmation["gain_confirmation_passed"],
                     "pipeline_seconds": time.monotonic() - started,
                     "experiment_success_not_automatically_research_goal_completion": True,
                     "goal_complete": False})
    (ROOT / "outputs" / "pipeline_verification.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
