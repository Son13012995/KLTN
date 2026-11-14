"""Freshly fit the selected source baseline and improvement without overwriting frozen evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np


WORKSPACE = Path(__file__).resolve().parents[1]
PROJECT = WORKSPACE / "research/2026-09-07_duckworth-reproduction"
sys.path[:0] = [str(PROJECT), str(PROJECT / "src")]
from duckworth.learning import score_clusters, source_tfidf
from manifold.model import cluster_graph, word_graph
from run_lda_control import fit_lda
from run_pipeline import verify_frozen_model_inputs, verify_manifold_outputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=WORKSPACE / "_audit" / "fresh_replay")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    frozen = PROJECT / "outputs"
    if output == frozen or output.is_relative_to(frozen):
        raise ValueError("Use an output directory outside frozen experiment outputs")
    if (output / "results.json").exists():
        raise ValueError("Replay already exists; choose another output directory")
    verify_frozen_model_inputs()
    verify_manifold_outputs()
    config = json.loads((PROJECT / "configs" / "lda_control.json").read_text())
    improved_config = json.loads((PROJECT / "configs" / "manifold_confirmation_v7.json").read_text())
    features = PROJECT / "outputs" / "author_2017" / "features.npz"
    with np.load(features) as saved:
        counts, clips = saved["counts"], saved["clip_ids"].tolist()
    started = time.monotonic()
    baseline = fit_lda(counts, config, config["source_primary_seed"])
    with np.load(PROJECT / "outputs" / "lda_control" / "seed_1.npz") as expected:
        for key in ["assignments", "accepted", "document_topics", "topic_words"]:
            np.testing.assert_array_equal(baseline[key], expected[key])
    baseline_seconds = time.monotonic() - started
    started = time.monotonic()
    kept = np.count_nonzero(counts, axis=0) >= config["minimum_document_frequency"]
    graph = word_graph(source_tfidf(counts[:, kept]), int(np.ceil(np.sqrt(len(clips)))))
    improved = cluster_graph(graph["affinity"], config["n_topics"], improved_config["spectral_seeds"][0])
    with np.load(PROJECT / "outputs" / improved_config["name"] / "batch_0" / "partition_local_word_graph.npz") as expected:
        np.testing.assert_array_equal(improved["assignments"], expected["assignments"])
    improved_seconds = time.monotonic() - started
    # Labels are loaded only after both fresh fits have completed.
    inventory = json.loads((PROJECT / "outputs" / "leeds_inventory.json").read_text())
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    all_baseline = dict(baseline, accepted=np.ones(len(clips), dtype=bool))
    result = {
        "scope": "Fresh baseline and improved fitting on the same cached original features; no full raw-feature rebuild or new-data evaluation.",
        "source_features_sha256": hashlib.sha256(features.read_bytes()).hexdigest(),
        "baseline_source_threshold": score_clusters(labels, baseline),
        "baseline_all_493": score_clusters(labels, all_baseline),
        "improved_all_493": score_clusters(labels, improved),
        "baseline_distributions_and_improved_partition_exact_saved_evidence": True,
        "baseline_fit_seconds": baseline_seconds, "improved_fit_seconds": improved_seconds,
        "timing_is_single_run_diagnostic_not_general_speed_claim": True,
        "frozen_research_outputs_overwritten": False,
    }
    output.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output / "new_fits.npz", baseline_topics=baseline["document_topics"],
                        baseline_assignments=baseline["assignments"], improved_assignments=improved["assignments"])
    (output / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
