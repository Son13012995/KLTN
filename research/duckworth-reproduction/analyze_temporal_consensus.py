"""Exploratory equal-budget consensuses; never replace the failed v4 primary."""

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

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.learning import score_clusters
from extension.learning import consensus


def main():
    output = ROOT / "outputs" / "global_temporal_graphlets_v4"
    results = _layout_json.loads((output / "results.json").read_text())
    if results["development_gain_passed"]:
        raise ValueError("This analysis explicitly follows an unconfirmed individual-fit hypothesis")
    config = results["plan"]["config"]
    models, hashes = {}, {}
    for profile in config["profiles"]:
        theta, beta = [], []
        for seed in config["seeds"]:
            file = output / profile / f"seed_{seed}.npz"
            hashes[file.relative_to(ROOT).as_posix()] = hashlib.sha256(file.read_bytes()).hexdigest()
            with np.load(file) as saved:
                theta.append(saved["document_topics"])
                beta.append(saved["topic_words"])
        models[profile] = consensus(theta, beta)
        np.savez_compressed(output / f"exploratory_consensus_{profile}.npz", **models[profile])
    # This post-hoc analysis discloses development feedback, but fits no new labels.
    inventory = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text())
    labels = [inventory["clips"][f"vid{number}"]["ground_truth_for_scoring_only"]["label"] for number in range(1, 494)]
    scores = {}
    for profile, model in models.items():
        scores[profile] = {"all_493": score_clusters(labels, {"assignments": model["assignments"], "accepted": np.ones(493, dtype=bool)}),
                           "medoid_seed": config["seeds"][model["medoid_run"]],
                           "unlabelled_weights": model["weights"].tolist()}
    primary = config["primary_profile"]
    report = {"analysis_post_hoc_after_v4_individual_scores": True,
              "failed_v4_primary_unchanged": True, "all_profiles_equal_ten_fit_budget": True,
              "primary_representation_not_changed_to_best_ablation": primary,
              "models_sha256": hashes, "scores": scores,
              "primary_delta_vs_source": scores[primary]["all_493"]["v_measure"] - scores["source"]["all_493"]["v_measure"],
              "primary_delta_vs_time_shuffled": scores[primary]["all_493"]["v_measure"] - scores["static_phase4_shuffled"]["all_493"]["v_measure"],
              "a_signal_requires_new_seeds_and_new_shuffles": True,
              "improvement_verified": False, "goal_complete": False}
    (output / "exploratory_consensus.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"consensus_v": {name: item["all_493"]["v_measure"] for name, item in scores.items()},
                      "primary_delta_source": report["primary_delta_vs_source"],
                      "primary_delta_time_shuffled": report["primary_delta_vs_time_shuffled"],
                      "exploratory_only": True}, indent=2), flush=True)


if __name__ == "__main__":
    main()
