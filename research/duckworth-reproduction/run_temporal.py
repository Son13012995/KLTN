"""Registered source-marginal-preserving global temporal graphlet experiment."""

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

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extract_clip, extraction_signature, observation_files_sha256
from duckworth.learning import score_clusters
from extension.capture import selection_source_sha256
from run_consensus_confirmation import paired_interval, stratified_bootstrap
from run_lda_control import fit_lda
from temporal.encoding import capture_intervals, encode_phases, phase_counts


def read(relative):
    return _layout_json.loads((ROOT / relative).read_text())


def feature_worker(task):
    clip, objects, source_config, expected, output, signature = task
    path = ROOT / "raw" / "text" / clip
    digest = observation_files_sha256(path)
    if digest != expected["observation_files_sha256"]:
        raise ValueError(f"Original observation bytes changed: {clip}")
    file = output / "cache" / f"{clip}.json"
    if file.exists():
        saved = _layout_json.loads(file.read_text())
        if (saved["observation_files_sha256"] == digest and saved["feature_signature"] == signature
                and saved["counts"] == expected["histogram"]):
            return saved
    started = time.monotonic()
    with capture_intervals(expected["frames"]) as observed:
        source = extract_clip(path, objects, source_config)
    if (dict(observed["counts"]) != source["histogram"] or source["histogram"] != expected["histogram"]
            or source["frames"] != expected["frames"]):
        raise ValueError("Temporal instrumentation changed the source graphlets or frame clock")
    result = {"clip": clip, "frames": source["frames"], "counts": dict(observed["counts"]),
              "occurrences": observed["occurrences"], "observation_files_sha256": digest,
              "feature_signature": signature, "seconds": time.monotonic() - started}
    file.parent.mkdir(parents=True, exist_ok=True)
    temporary = file.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    temporary.replace(file)
    return result


def model_worker(task):
    profile, seed, counts, config, output, signature = task
    directory = output / profile
    directory.mkdir(parents=True, exist_ok=True)
    file = directory / f"seed_{seed}.npz"
    if file.exists():
        with np.load(file) as saved:
            if saved["fit_signature"].item() != signature:
                raise ValueError("Changed registered model; preserve its original outputs")
        return profile, seed, 0., True
    started = time.monotonic()
    fitted = fit_lda(counts, config, seed)
    temporary = directory / f"seed_{seed}.tmp.npz"
    np.savez_compressed(temporary, **fitted, fit_signature=np.asarray(signature),
                        eta_used=np.asarray(config["eta"]), topic_word_prior_mass=np.asarray(config["eta"] * counts.shape[1]),
                        token_count=np.asarray(counts.sum()), iterations=np.asarray(config["n_iter"]))
    temporary.replace(file)
    return profile, seed, time.monotonic() - started, False


def build_features(clips, words, source, records, config):
    matrices = {"source": source}
    bins = config["phase_bins"]
    matrices["phase4_only"] = np.zeros((len(clips), len(words) * bins), dtype=np.int32)
    for profile in ("static_phase4_shuffled", "static_phase4"):
        matrices[profile] = np.zeros((len(clips), len(words) * (bins + 1)), dtype=np.int32)
    max_shuffle_phase_error = 0.
    for row, record in enumerate(records):
        phases = phase_counts(record["occurrences"], words, record["frames"], bins)
        shuffled = phase_counts(record["occurrences"], words, record["frames"], bins,
                                config["shuffle_seed"] + int(clips[row][3:]))
        np.testing.assert_allclose(phases.sum(axis=0), shuffled.sum(axis=0), atol=1e-8)
        max_shuffle_phase_error = max(max_shuffle_phase_error, float(np.max(np.abs(phases.sum(axis=0) - shuffled.sum(axis=0)))))
        matrices["phase4_only"][row] = encode_phases(phases, source[row], 0.)
        matrices["static_phase4"][row] = encode_phases(phases, source[row], config["static_fraction"])
        matrices["static_phase4_shuffled"][row] = encode_phases(shuffled, source[row], config["static_fraction"])
    for profile, matrix in matrices.items():
        if not np.array_equal(matrix.reshape(len(clips), -1, len(words)).sum(axis=1), source):
            raise ValueError(f"Changed source graphword marginals: {profile}")
    return matrices, max_shuffle_phase_error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 17), default=8)
    parser.add_argument("--model-workers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--features-only", action="store_true")
    args = parser.parse_args()
    config, source_config, lda_config = read("configs/temporal_v4.json"), read("configs/author_2017.json"), read("configs/lda_control.json")
    objects = read("raw/objects.json")["objects"]
    source_signature = extraction_signature(source_config, objects)
    if source_signature != read("outputs/author_2017/features_summary.json")["extraction_signature"]:
        raise ValueError("The original source implementation changed")
    feature_file = ROOT / "outputs" / "author_2017" / "features.npz"
    if hashlib.sha256(feature_file.read_bytes()).hexdigest() != read("outputs/lda_control/plan.json")["features_sha256"]:
        raise ValueError("The original source input changed")
    files = [Path(__file__), ROOT / "run_lda_control.py", ROOT / "run_consensus_confirmation.py",
             ROOT / "extension" / "capture.py", ROOT / "src" / "duckworth" / "learning.py"]
    files += sorted((ROOT / "temporal").glob("*.py"))
    plan = {"config": config, "source_config": source_config, "source_lda_config": lda_config,
            "source_features_sha256": hashlib.sha256(feature_file.read_bytes()).hexdigest(),
            "source_extraction_signature": source_signature, "source_selection_sha256": selection_source_sha256(),
            "implementation_sha256": {file.relative_to(ROOT).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest() for file in files},
            "environment": {name: importlib.metadata.version(name) for name in ("numpy", "scipy", "scikit-learn", "lda")},
            "labels_used_for_features_or_training": False,
            "source_graphlet_timepoints_cumulative_metadata_used": False,
            "new_seed_initializations_not_unseen_test_data": True}
    signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    output = ROOT / "outputs" / config["name"]
    output.mkdir(parents=True, exist_ok=True)
    plan_file = output / "plan.json"
    if plan_file.exists():
        old = _layout_json.loads(plan_file.read_text())
        old.pop("created_utc")
        if old != plan:
            raise ValueError("Frozen v4 changed; use a new named experiment")
    else:
        plan_file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()), indent=2) + "\n", encoding="utf-8")
    if len(set(config["seeds"])) != len(config["seeds"]) or set(config["seeds"]) & set(range(60)):
        raise ValueError("Do not reuse favorable development seeds")
    with np.load(feature_file) as data:
        clips, counts, words = data["clip_ids"].tolist(), data["counts"], data["words"].tolist()
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Require the full original cohort")
    kept = np.count_nonzero(counts, axis=0) >= lda_config["minimum_document_frequency"]
    source = counts[:, kept]
    words = np.asarray(words)[kept].tolist()
    feature_path = output / "features.npz"
    if not feature_path.exists():
        cache = ROOT / "cache" / source_config["name"] / source_signature[:16]
        tasks = [(clip, objects, source_config, read(cache / f"{clip}.json"), output, signature) for clip in clips]
        started = time.monotonic()
        records = []
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for index, item in enumerate(pool.map(feature_worker, tasks), 1):
                records.append(item)
                if index % 25 == 0:
                    print(f"Original temporal observations {index}/493, {time.monotonic() - started:.1f}s", flush=True)
        matrices, shuffle_error = build_features(clips, words, source, records, config)
        np.savez_compressed(feature_path, **matrices, words=np.asarray(words), clip_ids=np.asarray(clips), feature_signature=np.asarray(signature))
        summary = {"source_counts_exact_all_493_before_encoding": True,
                   "source_graphword_marginals_exact_after_encoding_all_profiles": True,
                   "original_token_mass_all_profiles": int(source.sum()), "fixed_source_words": len(words),
                   "clips": len(clips), "paired_frames": sum(record["frames"] for record in records),
                   "raw_occurrences_observed": sum(len(record["occurrences"]) for record in records),
                   "maximum_shuffle_phase_marginal_error_before_integer_allocation": shuffle_error,
                   "word_marginals_preserved_but_phase_marginals_can_shift_under_integer_rounding": True,
                   "profile_dimensions": {name: matrix.shape[1] for name, matrix in matrices.items()},
                   "realized_static_mass_fraction_primary": float(matrices["static_phase4"][:, :len(words)].sum() / source.sum()),
                   "feature_wall_seconds": time.monotonic() - started,
                   "source_observation_digests_rechecked_all_493": True, "labels_read": False}
        (output / "features_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    else:
        with np.load(feature_path) as saved:
            if saved["feature_signature"].item() != signature:
                raise ValueError("Changed temporal feature cache")
            matrices = {profile: saved[profile] for profile in config["profiles"]}
        summary = read(output / "features_summary.json")
    for profile, matrix in matrices.items():
        if not np.array_equal(matrix.reshape(493, -1, len(words)).sum(axis=1), source):
            raise ValueError(f"Changed original graphword marginals: {profile}")
    print(json.dumps(summary, indent=2), flush=True)
    if args.features_only:
        return
    fit_signature = hashlib.sha256((signature + hashlib.sha256(feature_path.read_bytes()).hexdigest()).encode()).hexdigest()
    tasks = []
    for profile, matrix in matrices.items():
        fit_config = dict(lda_config, minimum_document_frequency=0,
                          eta=lda_config["eta"] * len(words) / matrix.shape[1])
        for seed in config["seeds"]:
            tasks.append((profile, seed, matrix, fit_config, output, fit_signature))
    started = time.monotonic()
    timings = []
    with ProcessPoolExecutor(max_workers=args.model_workers) as pool:
        for index, (profile, seed, seconds, cached) in enumerate(pool.map(model_worker, tasks), 1):
            timings.append({"profile": profile, "seed": seed, "seconds": seconds, "cached": cached})
            print(f"V4 fits {index}/{len(tasks)}: {profile}, seed {seed}, {seconds:.1f}s", flush=True)
    predictions, saved_runs = {}, {}
    for profile in config["profiles"]:
        predictions[profile], saved_runs[profile] = [], []
        for seed in config["seeds"]:
            with np.load(output / profile / f"seed_{seed}.npz") as saved:
                if saved["fit_signature"].item() != fit_signature or saved["document_topics"].shape != (493, 11):
                    raise ValueError("Invalid saved fit provenance or coverage")
                np.testing.assert_allclose(saved["topic_word_prior_mass"], lda_config["eta"] * len(words), atol=1e-12)
                predictions[profile].append(saved["assignments"].copy())
                saved_runs[profile].append({key: saved[key].copy() for key in ("assignments", "accepted")})
    # Activity labels first enter here, after every representation and model is frozen.
    inventory = read("outputs/leeds_inventory.json")
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    scores = {}
    for profile in config["profiles"]:
        rows = []
        for seed, fitted in zip(config["seeds"], saved_runs[profile], strict=True):
            full = score_clusters(labels, dict(fitted, accepted=np.ones(493, dtype=bool)))
            rows.append({"seed": seed, "all_493": full, "threshold_diagnostic_only": score_clusters(labels, fitted)})
        scores[profile] = {"runs": rows, "mean_v": float(np.mean([row["all_493"]["v_measure"] for row in rows])),
                           "std_v": float(np.std([row["all_493"]["v_measure"] for row in rows]))}
    primary = config["primary_profile"]
    comparisons, checks = {}, {}
    for control in config["gate_against"]:
        delta = [right["all_493"]["v_measure"] - left["all_493"]["v_measure"]
                 for left, right in zip(scores[control]["runs"], scores[primary]["runs"], strict=True)]
        comparisons[control] = paired_interval(delta)
        checks[f"mean_gain_vs_{control}"] = comparisons[control]["mean"] >= config["minimum_mean_absolute_gain"]
        checks[f"paired_interval_positive_vs_{control}"] = comparisons[control]["lower"] > 0
    bootstrap = stratified_bootstrap(labels, predictions["source"], predictions[primary],
                                    config["bootstrap_repetitions"], config["bootstrap_seed"])
    checks["conditional_bootstrap_positive_vs_source"] = bootstrap["lower"] > 0
    checks["same_493_scored_clips"] = all(row["all_493"]["classified"] == 493 for item in scores.values() for row in item["runs"])
    result = {"plan": plan, "features": summary, "features_sha256": hashlib.sha256(feature_path.read_bytes()).hexdigest(),
              "scores": scores, "paired_seed_v_differences": comparisons,
              "conditional_stratified_bootstrap_vs_source": bootstrap, "development_gain_checks": checks,
              "development_gain_passed": all(checks.values()), "model_timings": timings,
              "model_and_scoring_wall_seconds": time.monotonic() - started,
              "positive_development_requires_new_seed_and_shuffle_confirmation": True,
              "improvement_verified": False, "goal_complete": False}
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"mean_v": {name: item["mean_v"] for name, item in scores.items()},
                      "comparisons": comparisons, "checks": checks}, indent=2), flush=True)


if __name__ == "__main__":
    main()
