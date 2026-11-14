"""Registered foreground/background extension, with engine and capacity controls."""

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
import tomotopy as tp

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from background.model import fit_model
from duckworth.learning import score_clusters
from run_consensus_confirmation import paired_interval, stratified_bootstrap
from run_lda_control import fit_lda


def read(relative):
    return _layout_json.loads((ROOT / relative).read_text())


def model_worker(task):
    profile, seed, counts, config, output, signature = task
    directory = output / profile
    directory.mkdir(parents=True, exist_ok=True)
    file = directory / f"seed_{seed}.npz"
    binary = directory / f"seed_{seed}.bin"
    if file.exists():
        with np.load(file) as saved:
            if saved["fit_signature"].item() != signature:
                raise ValueError("Stale fit cache; preserve the registered experiment")
            if profile != "source_lda":
                if hashlib.sha256(binary.read_bytes()).hexdigest() != saved["model_binary_sha256"].item():
                    raise ValueError("Saved native model changed")
        return profile, seed, 0., True
    started = time.monotonic()
    if profile == "source_lda":
        result = fit_lda(counts, dict(config, minimum_document_frequency=0), seed)
        result.update(full_document_topics=result["document_topics"], full_topic_words=result["topic_words"],
                      background_mass=np.zeros(len(counts)), token_count=np.asarray(counts.sum()),
                      iterations=np.asarray(config["n_iter"]), model_binary_sha256=np.asarray("not applicable"))
    else:
        result = fit_model(counts, config, seed, profile)
        native_bytes = result.pop("model_bytes")
        binary.write_bytes(native_bytes)
        result["model_binary_sha256"] = np.asarray(hashlib.sha256(native_bytes).hexdigest())
        result["accepted"] = result["document_topics"].max(axis=1) > config["class_threshold"]
        restored = tp.LDAModel.loads(native_bytes)
        restored_theta = np.asarray([document.get_topic_dist() for document in restored.docs])
        np.testing.assert_array_equal(restored_theta, result["full_document_topics"])
    temporary = directory / f"seed_{seed}.tmp.npz"
    np.savez_compressed(temporary, **result, fit_signature=np.asarray(signature))
    temporary.replace(file)
    return profile, seed, time.monotonic() - started, False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    config = read("configs/background_v3.json")
    source_config = read("configs/lda_control.json")
    feature_file = ROOT / "outputs" / "author_2017" / "features.npz"
    with np.load(feature_file) as data:
        clips = data["clip_ids"].tolist()
        counts = data["counts"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Require the complete original cohort")
    kept = np.count_nonzero(counts, axis=0) >= source_config["minimum_document_frequency"]
    matrix = np.ascontiguousarray(counts[:, kept], dtype=np.int32)
    fit_config = dict(source_config, background_strength=config["background_strength"],
                      prevalence_power=config["prevalence_power"])
    # The separate NumPy 1.x environment must not change the established source fit.
    checked_source = fit_lda(matrix, dict(source_config, minimum_document_frequency=0), 1)
    with np.load(ROOT / "outputs" / "lda_control" / "seed_1.npz") as saved:
        for key in ("assignments", "accepted", "document_topics", "topic_words"):
            np.testing.assert_array_equal(checked_source[key], saved[key])
    print("Separate-environment source seed 1 matches the frozen original fit exactly", flush=True)
    if len(set(config["seeds"])) != len(config["seeds"]) or set(config["seeds"]) & set(range(50)):
        raise ValueError("Use new registered seeds, not successful earlier runs")
    files = [Path(__file__), ROOT / "run_lda_control.py", ROOT / "run_consensus_confirmation.py",
             ROOT / "src" / "duckworth" / "learning.py", ROOT / "requirements-background.lock"]
    files += sorted((ROOT / "background").glob("*.py"))
    environment = {name: importlib.metadata.version(name) for name in
                   ("numpy", "scipy", "scikit-learn", "lda", "tomotopy")}
    plan = {"config": config, "source_lda_config": source_config, "environment": environment,
            "features_sha256": hashlib.sha256(feature_file.read_bytes()).hexdigest(),
            "implementation_sha256": {file.relative_to(ROOT).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest()
                                       for file in files},
            "source_extraction_signature": read("outputs/author_2017/features_summary.json")["extraction_signature"],
            "original_token_count": int(matrix.sum()), "retained_word_count": int(kept.sum()),
            "separate_environment_source_seed_1_exact": True,
            "labels_used_for_training_or_prior_or_profile_selection": False,
            "prior_parameters_declared_before_v3_scores": True,
            "all_methods_same_data_tokens_and_1000_iterations": True,
            "same_iteration_budget_is_not_equal_cpu_time": True,
            "background_capacity_and_prior_mass_control": "background_uniform"}
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    output = ROOT / "outputs" / config["name"]
    output.mkdir(parents=True, exist_ok=True)
    plan_file = output / "plan.json"
    if plan_file.exists():
        frozen = _layout_json.loads(plan_file.read_text())
        frozen.pop("created_utc")
        if plan != frozen:
            raise ValueError("Registered v3 changed; use a new version, not overwrite")
    else:
        plan_file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()),
                                       indent=2) + "\n", encoding="utf-8")
    started = time.monotonic()
    tasks = [(profile, seed, matrix, fit_config, output, signature)
             for profile in config["profiles"] for seed in config["seeds"]]
    timings = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for index, (profile, seed, seconds, cached) in enumerate(pool.map(model_worker, tasks), 1):
            timings.append({"profile": profile, "seed": seed, "seconds": seconds, "cached": cached})
            print(f"V3 fits {index}/{len(tasks)}: {profile} seed {seed}, {seconds:.1f}s", flush=True)
    fitted = {}
    for profile in config["profiles"]:
        fitted[profile] = []
        for seed in config["seeds"]:
            with np.load(output / profile / f"seed_{seed}.npz") as saved:
                if saved["fit_signature"].item() != signature:
                    raise ValueError("Unregistered fit")
                theta, beta = saved["document_topics"], saved["topic_words"]
                if theta.shape != (493, 11) or beta.shape != (11, int(kept.sum())):
                    raise ValueError("Changed cohort or foreground topic/vocabulary dimensions")
                np.testing.assert_allclose(theta.sum(axis=1), 1, atol=1e-6)
                np.testing.assert_allclose(beta.sum(axis=1), 1, atol=1e-6)
                if int(saved["token_count"]) != int(matrix.sum()) or int(saved["iterations"]) != 1000:
                    raise ValueError("Changed token or iteration budget")
                fitted[profile].append({key: saved[key].copy() for key in
                                        ("assignments", "accepted", "background_mass")})
    # Labels are first loaded after all models/priors/predictions have been frozen.
    inventory = read("outputs/leeds_inventory.json")
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    scores = {}
    for profile, runs in fitted.items():
        rows = []
        for seed, model in zip(config["seeds"], runs, strict=True):
            primary = score_clusters(labels, {"assignments": model["assignments"], "accepted": np.ones(493, dtype=bool)})
            diagnostic = score_clusters(labels, model)
            rows.append({"seed": seed, "all_493": primary, "threshold_diagnostic_only": diagnostic,
                         "background_mass_mean": float(model["background_mass"].mean())})
        scores[profile] = {"runs": rows, "mean_v": float(np.mean([row["all_493"]["v_measure"] for row in rows])),
                           "std_v": float(np.std([row["all_493"]["v_measure"] for row in rows]))}
    primary = config["primary_profile"]
    comparisons, checks = {}, {}
    for control in config["gate_against"]:
        differences = [right["all_493"]["v_measure"] - left["all_493"]["v_measure"]
                       for left, right in zip(scores[control]["runs"], scores[primary]["runs"], strict=True)]
        comparisons[control] = paired_interval(differences)
        minimum = 0. if control == "background_uniform" else config["minimum_mean_absolute_gain"]
        checks[f"mean_gain_vs_{control}"] = comparisons[control]["mean"] >= minimum
        checks[f"paired_interval_positive_vs_{control}"] = comparisons[control]["lower"] > 0
    bootstrap = stratified_bootstrap(labels, [model["assignments"] for model in fitted["engine_11"]],
                                    [model["assignments"] for model in fitted[primary]],
                                    config["bootstrap_repetitions"], config["bootstrap_seed"])
    checks["conditional_bootstrap_positive_vs_engine_11"] = bootstrap["lower"] > 0
    checks["same_493_scored_clips"] = all(row["all_493"]["classified"] == 493 for profile in scores.values() for row in profile["runs"])
    result = {"plan": plan, "scores": scores, "paired_seed_v_differences": comparisons,
              "conditional_stratified_bootstrap_vs_engine_11": bootstrap, "candidate_gain_checks": checks,
              "development_gain_passed": all(checks.values()), "model_timings": timings,
              "model_wall_seconds": time.monotonic() - started,
              "new_seed_confirmation_still_required_if_positive": True,
              "scope": "Same original transductive cohort, not held-out recognition or global novelty proof",
              "improvement_verified": False, "goal_complete": False}
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"mean_v": {name: value["mean_v"] for name, value in scores.items()},
                      "paired_differences": comparisons, "gain_checks": checks}, indent=2), flush=True)


if __name__ == "__main__":
    main()
