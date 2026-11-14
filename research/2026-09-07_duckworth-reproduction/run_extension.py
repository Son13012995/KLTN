"""Evaluate reliability/scale weighting and consensus on the original fixed cohort."""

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

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extract_clip, extraction_signature, observation_files_sha256
from duckworth.observations import filter_camera, load_clip
from duckworth.learning import score_clusters
from extension.capture import capture_graphlets, selection_source_sha256
from extension.reliability import pose_reliability
from extension.learning import conserve_integer_mass, consensus, scale_factors
from run_lda_control import fit_lda


def implementation_sha256():
    digest = hashlib.sha256()
    paths = [Path(__file__), ROOT / "run_lda_control.py", *sorted((ROOT / "extension").glob("*.py"))]
    for path in paths:
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def feature_worker(task):
    clip, objects, source_config, extension_config, source_signature, output, expected = task
    path = ROOT / "raw" / "text" / clip
    file = output / "cache" / f"{clip}.json"
    file_digest = observation_files_sha256(path)
    if file.exists():
        record = _layout_json.loads(file.read_text())
        if record["observation_files_sha256"] == file_digest:
            if record["counts"] != expected:
                raise ValueError("Cached observed graphwords do not match original baseline")
            return record
    started = time.monotonic()
    _, raw_camera, _, _ = load_clip(path)
    filtered = filter_camera(raw_camera, source_config["pose_median_window"])
    quality = pose_reliability(raw_camera, filtered, extension_config)
    with capture_graphlets(quality) as observed:
        ordinary = extract_clip(path, objects, source_config)
    if dict(observed["counts"]) != ordinary["histogram"] or ordinary["histogram"] != expected:
        raise ValueError("Instrumentation must exactly preserve every original per-clip graphword count")
    values = np.concatenate(list(quality.values()))
    record = {"clip": clip, "observation_files_sha256": file_digest,
              "source_signature": source_signature, "counts": dict(observed["counts"]),
              "weighted": dict(observed["weighted"]), "metadata": observed["metadata"],
              "mean_joint_frame_reliability": float(values.mean()),
              "joint_frames_below_half_reliability": int((values < .5).sum()),
              "joint_frames": len(values), "frames": ordinary["frames"],
              "seconds": time.monotonic() - started}
    file.parent.mkdir(parents=True, exist_ok=True)
    temporary = file.with_suffix(".tmp")
    temporary.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    temporary.replace(file)
    return record


def model_worker(task):
    profile, seed, counts, config, output = task
    started = time.monotonic()
    fitted = fit_lda(counts, config, seed)
    destination = output / profile
    destination.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(destination / f"seed_{seed}.npz", **fitted)
    return profile, seed, time.monotonic() - started


def paired_difference(values, reference):
    delta = np.asarray(values) - np.asarray(reference)
    mean = float(delta.mean())
    half_width = float(t.ppf(.975, len(delta) - 1) * delta.std(ddof=1) / np.sqrt(len(delta)))
    return {"mean_delta_v": mean, "conditional_seed_95pct_t_interval": [mean - half_width, mean + half_width],
            "seed_deltas": delta.tolist(), "out_of_sample_generalization_interval": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 17), default=8)
    parser.add_argument("--model-workers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--features-only", action="store_true")
    args = parser.parse_args()
    config = _layout_json.loads((ROOT / "configs" / "extension_v1.json").read_text())
    source_config = _layout_json.loads((ROOT / "configs" / "author_2017.json").read_text())
    lda_config = _layout_json.loads((ROOT / "configs" / "lda_control.json").read_text())
    objects = _layout_json.loads((ROOT / "raw" / "objects.json").read_text())["objects"]
    feature_file = ROOT / "outputs" / "author_2017" / "features.npz"
    source_signature = extraction_signature(source_config, objects)
    source_summary = _layout_json.loads((ROOT / "outputs" / "author_2017" / "features_summary.json").read_text())
    if source_summary["extraction_signature"] != source_signature:
        raise ValueError("Source feature implementation changed; preserve and re-audit the original run")
    control_plan = _layout_json.loads((ROOT / "outputs" / "lda_control" / "plan.json").read_text())
    source_feature_hash = hashlib.sha256(feature_file.read_bytes()).hexdigest()
    if source_feature_hash != control_plan["features_sha256"]:
        raise ValueError("Source LDA control and original graphword artifact differ")
    output = ROOT / "outputs" / config["name"]
    output.mkdir(parents=True, exist_ok=True)
    plan = {"config": config, "source_feature_sha256": source_feature_hash,
            "source_extraction_signature": source_signature, "source_lda_config": lda_config,
            "implementation_sha256": implementation_sha256(),
            "source_selection_function_sha256": selection_source_sha256(),
            "source_model_sha256": {str(seed): hashlib.sha256((ROOT / "outputs" / "lda_control" / f"seed_{seed}.npz").read_bytes()).hexdigest()
                                     for seed in config["seeds"]},
            "labels_used_in_training": False, "original_source_method_is_not_the_improvement": True,
            "primary_lsa_verification_remains_separate": True}
    plan_file = output / "plan.json"
    if plan_file.exists():
        frozen = _layout_json.loads(plan_file.read_text())
        frozen.pop("created_utc")
        if frozen != plan:
            raise ValueError("The registered experiment changed; preserve old evidence and use a new named version")
    else:
        plan_file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()), indent=2) + "\n", encoding="utf-8")
    with np.load(feature_file) as source:
        counts, clips, words = source["counts"], source["clip_ids"].tolist(), source["words"].tolist()
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Require all original 493 clips in audited order")
    tasks = [(clip, objects, source_config, config, source_signature, output,
              {words[column]: int(counts[row, column]) for column in np.flatnonzero(counts[row])})
             for row, clip in enumerate(clips)]
    started = time.monotonic()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        records = []
        for index, item in enumerate(pool.map(feature_worker, tasks), 1):
            records.append(item)
            if index % 25 == 0:
                print(f"Reliability observations: {index}/493; {time.monotonic() - started:.1f}s", flush=True)
    columns = {word: index for index, word in enumerate(words)}
    weighted = np.zeros(counts.shape, dtype=float)
    meta = {}
    for row, record in enumerate(records):
        for word, value in record["weighted"].items():
            weighted[row, columns[word]] = value
        for word, item in record["metadata"].items():
            if word in meta and meta[word] != item:
                raise ValueError("Inconsistent graphword metadata across clips")
            meta[word] = item
    kept = np.count_nonzero(counts, axis=0) >= lda_config["minimum_document_frequency"]
    source_counts, reliable = counts[:, kept], weighted[:, kept]
    kept_words = np.asarray(words)[kept].tolist()
    channels = np.asarray([meta[word]["channel"] for word in kept_words])
    scales = np.asarray([meta[word]["episodes"] for word in kept_words])
    factors, group_weights = scale_factors(source_counts, channels, scales,
                                          config["scale_balance_exponent"], config["scale_balance_cap"])
    target_totals = source_counts.sum(axis=1)
    matrices = {"source": source_counts,
                "reliability": conserve_integer_mass(reliable, target_totals),
                "scale": conserve_integer_mass(source_counts * factors, target_totals),
                "reliability_scale": conserve_integer_mass(reliable * factors, target_totals)}
    summary = {"clips": len(clips), "paired_frames": sum(item["frames"] for item in records),
               "source_graphword_counts_exactly_preserved_all_clips": True,
               "original_raw_words": len(words), "fixed_filtered_words": len(kept_words),
               "graphlet_scale_group_weights": group_weights,
               "mean_joint_frame_reliability": sum(item["mean_joint_frame_reliability"] * item["joint_frames"] for item in records) / sum(item["joint_frames"] for item in records),
               "joint_frames_below_half_reliability": sum(item["joint_frames_below_half_reliability"] for item in records),
               "joint_frames": sum(item["joint_frames"] for item in records),
               "weighted_occurrence_fraction": float(weighted.sum() / counts.sum()),
               "exact_source_document_mass_preserved_all_profiles": all(np.array_equal(matrix.sum(axis=1), target_totals) for matrix in matrices.values()),
               "feature_seconds_wall": time.monotonic() - started,
               "feature_seconds_sum": sum(item["seconds"] for item in records),
               "labels_used_in_features": False, "improvement_verified": False, "goal_complete": False}
    np.savez_compressed(output / "features.npz", **matrices, words=np.asarray(kept_words), clip_ids=np.asarray(clips),
                        channels=channels, episode_scales=scales, reliability_mass=reliable)
    (output / "features_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    if args.features_only:
        return
    # Freeze the original word bank, including any newly zero-weight columns.
    fit_config = dict(lda_config, minimum_document_frequency=0)
    model_started = time.monotonic()
    model_tasks = [(profile, seed, matrices[profile], fit_config, output)
                   for profile in config["profiles"] if profile != "source" for seed in config["seeds"]]
    with ProcessPoolExecutor(max_workers=args.model_workers) as pool:
        timings = []
        for profile, seed, seconds in pool.map(model_worker, model_tasks):
            timings.append({"profile": profile, "seed": seed, "seconds": seconds})
            print(f"Fitted {profile}, seed {seed}, {seconds:.1f}s", flush=True)
    fitted = {}
    ensembles = {}
    for profile in config["profiles"]:
        fitted[profile] = []
        for seed in config["seeds"]:
            file = (ROOT / "outputs" / "lda_control" if profile == "source" else output / profile) / f"seed_{seed}.npz"
            with np.load(file) as model:
                fitted[profile].append({key: model[key] for key in ("assignments", "document_topics", "topic_words")})
        ensembles[profile] = consensus([item["document_topics"] for item in fitted[profile]], [item["topic_words"] for item in fitted[profile]])
        np.savez_compressed(output / f"consensus_{profile}.npz", **ensembles[profile])
    # The training and unsupervised consensus above never receive ground truth.
    inventory = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text())
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    scores = {}
    for profile in config["profiles"]:
        runs = []
        for seed, model in zip(config["seeds"], fitted[profile], strict=True):
            all_clips = score_clusters(labels, {"assignments": model["assignments"], "accepted": np.ones(493, dtype=bool)})
            rejected = score_clusters(labels, {"assignments": model["assignments"], "accepted": model["document_topics"].max(axis=1) > .3})
            runs.append({"seed": seed, "all_493": all_clips, "source_rejection_diagnostic": rejected})
        ensemble = ensembles[profile]
        ensemble_score = score_clusters(labels, {"assignments": ensemble["assignments"], "accepted": np.ones(493, dtype=bool)})
        scores[profile] = {"runs": runs, "mean_v": float(np.mean([run["all_493"]["v_measure"] for run in runs])),
                           "std_v": float(np.std([run["all_493"]["v_measure"] for run in runs])),
                           "consensus_all_493": ensemble_score, "unsupervised_medoid_seed": config["seeds"][ensemble["medoid_run"]],
                           "unsupervised_consensus_weights": ensemble["weights"].tolist()}
    reference = [run["all_493"]["v_measure"] for run in scores["source"]["runs"]]
    differences = {profile: paired_difference([run["all_493"]["v_measure"] for run in item["runs"]], reference)
                   for profile, item in scores.items() if profile != "source"}
    result = {"plan": plan, "features": summary, "scores": scores, "paired_differences": differences,
              "consensus_gain_vs_equal_budget_source_consensus": scores["reliability_scale"]["consensus_all_493"]["v_measure"] - scores["source"]["consensus_all_493"]["v_measure"],
              "model_seconds_wall": time.monotonic() - model_started, "model_timings": timings,
              "primary_candidate_seed_mean_gain_supported": differences["reliability_scale"]["conditional_seed_95pct_t_interval"][0] > 0,
              "baseline_verification_is_a_separate_requirement": True,
              "improvement_verified": False, "goal_complete": False}
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"means": {name: item["mean_v"] for name, item in scores.items()},
                      "consensus": {name: item["consensus_all_493"]["v_measure"] for name, item in scores.items()},
                      "paired_differences": differences}, indent=2), flush=True)


if __name__ == "__main__":
    main()
