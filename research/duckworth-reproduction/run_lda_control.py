"""Run the supplied thesis's Gibbs LDA control on the existing original graphlets."""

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
import logging
from pathlib import Path
import sys

import lda
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.learning import score_clusters


def fit_lda(counts, config, seed):
    counts = np.asarray(counts)
    if counts.ndim != 2 or (counts < 0).any() or not np.isfinite(counts).all():
        raise ValueError("Expected finite nonnegative graphlet counts")
    if not np.array_equal(counts, np.floor(counts)):
        raise ValueError("Gibbs LDA needs integer event counts")
    kept = np.count_nonzero(counts, axis=0) >= config["minimum_document_frequency"]
    matrix = np.ascontiguousarray(counts[:, kept], dtype=np.intc)
    if not matrix.shape[1] or np.any(matrix.sum(axis=1) == 0):
        raise ValueError("Empty source documents/vocabulary after filtering")
    logging.getLogger("lda").setLevel(logging.WARNING)
    model = lda.LDA(n_topics=config["n_topics"], n_iter=config["n_iter"], alpha=config["alpha"],
                    eta=config["eta"], random_state=seed, refresh=100)
    model.fit(matrix)
    probabilities = model.doc_topic_
    return {"assignments": np.argmax(probabilities, axis=1),
            "accepted": np.max(probabilities, axis=1) > config["class_threshold"],
            "document_topics": probabilities, "topic_words": model.topic_word_,
            "kept_words": int(kept.sum()), "log_likelihood": model.loglikelihoods_}


def worker(task):
    counts, config, seed, output = task
    fitted = fit_lda(counts, config, seed)
    np.savez_compressed(output / f"seed_{seed}.npz", assignments=fitted["assignments"],
                        accepted=fitted["accepted"], document_topics=fitted["document_topics"],
                        topic_words=fitted["topic_words"], log_likelihood=fitted["log_likelihood"])
    return seed, fitted["assignments"], fitted["accepted"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    args = parser.parse_args()
    config = _layout_json.loads((ROOT / "configs" / "lda_control.json").read_text())
    features = ROOT / "outputs" / "author_2017" / "features.npz"
    output = ROOT / "outputs" / "lda_control"
    output.mkdir(parents=True, exist_ok=True)
    plan = {"config": config, "features_sha256": hashlib.sha256(features.read_bytes()).hexdigest(),
            "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "lda_version": lda.__version__, "labels_used_in_training": False,
            "source_primary_is_seed_1_not_best_run": True,
            "score_intervals_and_5_clip_tolerance_are_ours_not_author_confidence": True}
    plan_file = output / "plan.json"
    if plan_file.exists():
        old = _layout_json.loads(plan_file.read_text())
        old.pop("created_utc")
        if old != plan:
            raise ValueError("Control configuration changed; preserve the old experiment")
    else:
        plan_file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()),
                                       indent=2) + "\n", encoding="utf-8")
    with np.load(features) as data:
        counts, clips = data["counts"], data["clip_ids"].tolist()
    if len(clips) != 493:
        raise ValueError("The source control requires all 493 original clips")
    runs = []
    tasks = [(counts, config, seed, output) for seed in config["robustness_seeds"]]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        fitted_runs = list(pool.map(worker, tasks))
    # Keep ground truth outside every worker and load it only after fitting.
    inventory = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text())
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    for seed, assignments, accepted in fitted_runs:
        primary = score_clusters(labels, {"assignments": assignments, "accepted": accepted})
        full = score_clusters(labels, {"assignments": assignments, "accepted": np.ones(len(clips), dtype=bool)})
        runs.append({"seed": seed, "primary": primary, "all_clips_diagnostic": full})
        print(f"LDA seed {seed}: {primary}; all-clips V {full['v_measure']:.6f}", flush=True)
    primary = next(run for run in runs if run["seed"] == config["source_primary_seed"])
    intervals = config["diagnostic_acceptance"]
    passes = {key: low <= primary["primary"][key] <= high for key, (low, high) in intervals.items()}
    mean = {key: float(np.mean([run["primary"][key] for run in runs])) for key in primary["primary"]}
    result = {"plan": plan, "runs": runs, "source_seed_1": primary, "acceptance_checks": passes,
              "robustness_mean": mean, "baseline_verified": False, "improvement_verified": False,
              "verification_note": "Within-source control only; feature/source configuration gates remain",
              "goal_complete": False}
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"source_seed_1": primary, "acceptance_checks": passes, "robustness_mean": mean}, indent=2))


if __name__ == "__main__":
    main()
