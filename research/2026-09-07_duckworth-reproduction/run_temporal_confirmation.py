"""Confirm the temporal consensus signal at fixed new seeds and shuffle realizations."""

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

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.learning import score_clusters
from extension.learning import consensus
from run_consensus_confirmation import paired_interval, stratified_bootstrap
from run_temporal import model_worker
from temporal.encoding import encode_phases, phase_counts


def read(relative):
    return _layout_json.loads((ROOT / relative).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    config, temporal = read("configs/temporal_consensus_v5.json"), read("configs/temporal_v4.json")
    source = read("configs/lda_control.json")
    development = ROOT / "outputs" / temporal["name"]
    features_file = development / "features.npz"
    v4_plan = read(development / "plan.json")
    for relative, expected in v4_plan["implementation_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("The frozen temporal representation changed")
    if hashlib.sha256(features_file.read_bytes()).hexdigest() != read(development / "results.json")["features_sha256"]:
        raise ValueError("Original temporal input changed")
    files = [Path(__file__), ROOT / "run_temporal.py", ROOT / "run_lda_control.py", ROOT / "run_consensus_confirmation.py",
             ROOT / "extension" / "learning.py", ROOT / "temporal" / "encoding.py"]
    plan = {"config": config, "temporal_config": temporal, "source_lda_config": source,
            "source_features_sha256": hashlib.sha256(features_file.read_bytes()).hexdigest(),
            "exploratory_results_sha256": hashlib.sha256((development / "exploratory_consensus.json").read_bytes()).hexdigest(),
            "implementation_sha256": {file.relative_to(ROOT).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest() for file in files},
            "labels_used_in_fits_or_consensus": False, "development_feedback_disclosed": True}
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    output = ROOT / "outputs" / config["name"]
    output.mkdir(parents=True, exist_ok=True)
    file = output / "plan.json"
    if file.exists():
        old = _layout_json.loads(file.read_text())
        old.pop("created_utc")
        if old != plan:
            raise ValueError("Registered confirmation changed; preserve earlier evidence")
    else:
        file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()), indent=2) + "\n", encoding="utf-8")
    seeds = [seed for batch in config["batches"] for seed in batch]
    if len(set(seeds)) != len(seeds) or set(seeds) & set(range(70)):
        raise ValueError("Require disjoint new seed batches")
    if len(config["shuffle_seeds"]) != len(config["batches"]) or len(set(config["shuffle_seeds"])) != len(config["batches"]):
        raise ValueError("Each batch needs an independent registered shuffle")
    with np.load(features_file) as features:
        clips, words = features["clip_ids"].tolist(), features["words"].tolist()
        actual, original = features["static_phase4"], features["source"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Require the complete original cohort")
    records = [read(development / "cache" / f"{clip}.json") for clip in clips]
    tasks, feature_hashes = [], []
    started = time.monotonic()
    for batch_index, (batch, shuffle_seed) in enumerate(zip(config["batches"], config["shuffle_seeds"], strict=True)):
        directory = output / f"batch_{batch_index}"
        directory.mkdir(parents=True, exist_ok=True)
        file = directory / "features.npz"
        if not file.exists():
            shuffled = np.empty_like(actual)
            for row, record in enumerate(records):
                phases = phase_counts(record["occurrences"], words, record["frames"], temporal["phase_bins"],
                                      shuffle_seed + int(clips[row][3:]))
                shuffled[row] = encode_phases(phases, original[row], temporal["static_fraction"])
            np.savez_compressed(file, source=original, static_phase4=actual, static_phase4_shuffled=shuffled,
                                feature_signature=np.asarray(signature), shuffle_seed=np.asarray(shuffle_seed))
        with np.load(file) as saved:
            if saved["feature_signature"].item() != signature or int(saved["shuffle_seed"]) != shuffle_seed:
                raise ValueError("Stale shuffle realization")
            matrices = {profile: saved[profile] for profile in config["profiles"]}
        np.testing.assert_array_equal(matrices["source"], original)
        np.testing.assert_array_equal(matrices["static_phase4"], actual)
        for profile, matrix in matrices.items():
            np.testing.assert_array_equal(matrix.reshape(493, -1, len(words)).sum(axis=1), original)
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        feature_hashes.append(digest)
        fit_signature = hashlib.sha256((signature + digest).encode()).hexdigest()
        for profile, matrix in matrices.items():
            fit_config = dict(source, minimum_document_frequency=0, eta=source["eta"] * len(words) / matrix.shape[1])
            tasks.extend((profile, seed, matrix, fit_config, directory, fit_signature) for seed in batch)
        print(f"Registered shuffle {batch_index + 1}/4 built; source word marginals unchanged", flush=True)
    timings = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for index, (profile, seed, seconds, cached) in enumerate(pool.map(model_worker, tasks), 1):
            timings.append({"profile": profile, "seed": seed, "seconds": seconds, "cached": cached})
            print(f"V5 fits {index}/{len(tasks)}: {profile}, seed {seed}, {seconds:.1f}s", flush=True)
    ensembles = {profile: [] for profile in config["profiles"]}
    for batch_index, batch in enumerate(config["batches"]):
        directory = output / f"batch_{batch_index}"
        fit_signature = hashlib.sha256((signature + feature_hashes[batch_index]).encode()).hexdigest()
        for profile in config["profiles"]:
            theta, beta = [], []
            for seed in batch:
                with np.load(directory / profile / f"seed_{seed}.npz") as model:
                    if model["fit_signature"].item() != fit_signature or model["document_topics"].shape != (493, 11):
                        raise ValueError("Invalid registered model")
                    np.testing.assert_allclose(model["topic_word_prior_mass"], 86.25, atol=1e-12)
                    theta.append(model["document_topics"])
                    beta.append(model["topic_words"])
            ensemble = consensus(theta, beta)
            ensembles[profile].append(ensemble)
            np.savez_compressed(directory / f"consensus_{profile}.npz", **ensemble)
    # Only now load activity labels, after every fit and label-free consensus is saved.
    inventory = read("outputs/leeds_inventory.json")
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    batches = []
    for batch_index, batch in enumerate(config["batches"]):
        row = {"batch": batch_index, "seeds": batch, "shuffle_seed": config["shuffle_seeds"][batch_index]}
        for profile in config["profiles"]:
            model = ensembles[profile][batch_index]
            row[profile] = {"all_493": score_clusters(labels, {"assignments": model["assignments"], "accepted": np.ones(493, dtype=bool)}),
                            "medoid_seed": batch[model["medoid_run"]], "unlabelled_weights": model["weights"].tolist()}
        batches.append(row)
    primary = config["primary_profile"]
    intervals, bootstraps, checks = {}, {}, {}
    for control in config["gate_against"]:
        differences = [row[primary]["all_493"]["v_measure"] - row[control]["all_493"]["v_measure"] for row in batches]
        intervals[control] = paired_interval(differences)
        bootstraps[control] = stratified_bootstrap(labels, [model["assignments"] for model in ensembles[control]],
                                                 [model["assignments"] for model in ensembles[primary]],
                                                 config["bootstrap_repetitions"], config["bootstrap_seed"])
        checks[f"mean_gain_vs_{control}"] = intervals[control]["mean"] >= config["minimum_mean_absolute_gain"]
        checks[f"paired_batch_interval_positive_vs_{control}"] = intervals[control]["lower"] > 0
        checks[f"conditional_bootstrap_positive_vs_{control}"] = bootstraps[control]["lower"] > 0
    checks["same_493_clips_all_profiles"] = all(row[profile]["all_493"]["classified"] == 493 for row in batches for profile in config["profiles"])
    result = {"plan": plan, "batches": batches, "feature_sha256_per_batch": feature_hashes,
              "paired_batch_differences": intervals, "conditional_stratified_bootstraps": bootstraps,
              "confirmation_checks": checks, "confirmation_gain_passed": all(checks.values()),
              "model_timings": timings, "wall_seconds": time.monotonic() - started,
              "scope": "New seeds/shuffles on original transductive cohort, not unseen-data generalization",
              "improvement_verified": False, "goal_complete": False}
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"batch_v": [{"seeds": row["seeds"], **{profile: row[profile]["all_493"]["v_measure"] for profile in config["profiles"]}} for row in batches],
                      "intervals": intervals, "checks": checks}, indent=2), flush=True)


if __name__ == "__main__":
    main()
