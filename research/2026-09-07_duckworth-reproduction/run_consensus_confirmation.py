"""Confirm the revised hypothesis on new seeds, retaining v1's failed experiment."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy.stats import t
from sklearn.metrics import v_measure_score

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.learning import score_clusters
from extension.learning import consensus
from run_lda_control import fit_lda


def paired_interval(differences):
    delta = np.asarray(differences, dtype=float)
    if delta.ndim != 1 or len(delta) < 2 or not np.isfinite(delta).all():
        raise ValueError("Need at least two finite independent-batch differences")
    half = float(t.ppf(.975, len(delta) - 1) * delta.std(ddof=1) / np.sqrt(len(delta)))
    mean = float(delta.mean())
    return {"mean": mean, "std": float(delta.std(ddof=1)), "lower": mean - half,
            "upper": mean + half, "differences": delta.tolist()}


def stratified_bootstrap(labels, source_predictions, improved_predictions, repetitions, seed):
    labels = np.asarray(labels)
    source, improved = np.asarray(source_predictions), np.asarray(improved_predictions)
    if source.shape != improved.shape or source.shape[1] != len(labels):
        raise ValueError("Require paired batches on exactly the same scored clips")
    groups = [np.flatnonzero(labels == name) for name in np.unique(labels)]
    rng = np.random.RandomState(seed)
    deltas = []
    for _ in range(repetitions):
        sample = np.concatenate([rng.choice(group, len(group), replace=True) for group in groups])
        delta = np.mean([v_measure_score(labels[sample], right[sample]) - v_measure_score(labels[sample], left[sample])
                         for left, right in zip(source, improved, strict=True)])
        deltas.append(delta)
    low, high = np.quantile(deltas, [.025, .975])
    return {"lower": float(low), "upper": float(high), "repetitions": repetitions,
            "seed": seed, "conditional_on_fitted_models_and_this_cohort": True,
            "out_of_sample_generalization_interval": False}


def model_worker(task):
    profile, seed, counts, config, output, signature = task
    destination = output / profile
    destination.mkdir(parents=True, exist_ok=True)
    file = destination / f"seed_{seed}.npz"
    if file.exists():
        with np.load(file) as old:
            if old["fit_signature"].item() != signature:
                raise ValueError("Refusing a stale fitted-model cache")
            if old["document_topics"].shape != (len(counts), config["n_topics"]):
                raise ValueError("Invalid cached document coverage")
        return profile, seed, 0.0, True
    started = time.monotonic()
    fitted = fit_lda(counts, config, seed)
    temporary = destination / f"seed_{seed}.tmp.npz"
    np.savez_compressed(temporary, **fitted, fit_signature=np.asarray(signature))
    temporary.replace(file)
    return profile, seed, time.monotonic() - started, False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    config = _layout_json.loads((ROOT / "configs" / "consensus_confirmation_v2.json").read_text())
    source_config = _layout_json.loads((ROOT / "configs" / "lda_control.json").read_text())
    feature_file = ROOT / "outputs" / "reliability_scale_consensus_v1" / "features.npz"
    output = ROOT / "outputs" / config["name"]
    output.mkdir(parents=True, exist_ok=True)
    code = [Path(__file__), ROOT / "extension" / "learning.py", ROOT / "run_lda_control.py"]
    plan = {"config": config, "source_lda_config": source_config,
            "features_sha256": hashlib.sha256(feature_file.read_bytes()).hexdigest(),
            "implementation_sha256": {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in code},
            "development_results_sha256": hashlib.sha256((feature_file.parent / "results.json").read_bytes()).hexdigest(),
            "labels_used_in_training": False, "v1_primary_failure_preserved": True}
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    plan_file = output / "plan.json"
    if plan_file.exists():
        frozen = _layout_json.loads(plan_file.read_text())
        frozen.pop("created_utc")
        if frozen != plan:
            raise ValueError("Registered follow-up changed; do not overwrite its evidence")
    else:
        plan_file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()), indent=2) + "\n", encoding="utf-8")
    seeds = [seed for batch in config["batches"] for seed in batch]
    if len(set(seeds)) != len(seeds) or set(seeds) & set(range(10)):
        raise ValueError("Confirmation batches must be independent and disjoint from development seeds")
    with np.load(feature_file) as data:
        clips = data["clip_ids"].tolist()
        matrices = {profile: data[profile] for profile in config["profiles"]}
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Require the same original 493-clip cohort")
    if not np.array_equal(matrices["source"].sum(axis=1), matrices["reliability"].sum(axis=1)):
        raise ValueError("Each profile must have exactly the same original document event masses")
    fit_config = dict(source_config, minimum_document_frequency=0)
    tasks = [(profile, seed, matrices[profile], fit_config, output, signature)
             for profile in config["profiles"] for seed in seeds]
    started = time.monotonic()
    timings = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for index, (profile, seed, seconds, cached) in enumerate(pool.map(model_worker, tasks), 1):
            timings.append({"profile": profile, "seed": seed, "seconds": seconds, "cached": cached})
            print(f"Confirmation fits {index}/{len(tasks)}: {profile} seed {seed}; {seconds:.1f}s", flush=True)
    fitted, ensembles = {}, {}
    for profile in config["profiles"]:
        fitted[profile], ensembles[profile] = [], []
        for batch_index, batch in enumerate(config["batches"]):
            theta, beta, assignments = [], [], []
            for seed in batch:
                with np.load(output / profile / f"seed_{seed}.npz") as model:
                    theta.append(model["document_topics"])
                    beta.append(model["topic_words"])
                    assignments.append(model["assignments"])
            ensemble = consensus(theta, beta)
            ensembles[profile].append(ensemble)
            fitted[profile].append(assignments)
            np.savez_compressed(output / f"consensus_{profile}_batch_{batch_index}.npz", **ensemble)
    # New hypothesis validation still uses this original transductive cohort.
    # Labels are not available to any fit or to the consensus construction.
    inventory = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text())
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    batches = []
    for batch_index, batch in enumerate(config["batches"]):
        record = {"batch": batch_index, "seeds": batch}
        for profile in config["profiles"]:
            model = ensembles[profile][batch_index]
            score = score_clusters(labels, {"assignments": model["assignments"], "accepted": np.ones(493, dtype=bool)})
            individual = [v_measure_score(labels, prediction) for prediction in fitted[profile][batch_index]]
            record[profile] = {"consensus": score, "individual_mean_v": float(np.mean(individual)),
                               "individual_std_v": float(np.std(individual)), "medoid_seed": batch[model["medoid_run"]],
                               "unlabelled_run_weights": model["weights"].tolist()}
        record["delta_v"] = record["reliability"]["consensus"]["v_measure"] - record["source"]["consensus"]["v_measure"]
        batches.append(record)
    interval = paired_interval([record["delta_v"] for record in batches])
    bootstrap = stratified_bootstrap(labels, [item["assignments"] for item in ensembles["source"]],
                                    [item["assignments"] for item in ensembles["reliability"]],
                                    config["bootstrap_repetitions"], config["bootstrap_seed"])
    checks = {"minimum_mean_gain": interval["mean"] >= config["minimum_mean_absolute_gain"],
              "paired_seed_batch_interval_positive": interval["lower"] > 0,
              "conditional_paired_bootstrap_positive": bootstrap["lower"] > 0,
              "same_493_clips_all_variants": all(record[profile]["consensus"]["classified"] == 493 for record in batches for profile in config["profiles"])}
    result = {"plan": plan, "batches": batches, "paired_batch_v_difference": interval,
              "conditional_stratified_bootstrap": bootstrap, "confirmation_checks": checks,
              "gain_confirmation_passed": all(checks.values()), "model_timings": timings,
              "wall_seconds": time.monotonic() - started,
              "scope": "Independent seed confirmation on original Leeds data, not an unseen held-out cohort or global novelty proof",
              "improvement_verified": False, "goal_complete": False}
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"batches": [{"batch": item["batch"], "source_v": item["source"]["consensus"]["v_measure"],
                                   "reliability_v": item["reliability"]["consensus"]["v_measure"], "delta": item["delta_v"]} for item in batches],
                      "paired_difference": interval, "bootstrap": bootstrap, "checks": checks}, indent=2), flush=True)


if __name__ == "__main__":
    main()
