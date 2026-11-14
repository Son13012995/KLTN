"""Audit completed source-code runs without silently changing their scoring cohort."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.learning import score_clusters


def main():
    output = ROOT / "outputs" / "author_2017"
    result = _layout_json.loads((output / "lsa_results.json").read_text())
    summary = result["feature_summary"]
    with np.load(output / "features.npz") as data:
        clips = data["clip_ids"].tolist()
    inventory = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text())
    acquisition = _layout_json.loads((ROOT / "outputs" / "observation_acquisition.json").read_text())
    cohort = _layout_json.loads((ROOT / "outputs" / "leeds_cohort_verification.json").read_text())
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    cache = ROOT / "cache" / "author_2017" / summary["extraction_signature"][:16]
    frames = 0
    for clip in clips:
        item = _layout_json.loads((cache / f"{clip}.json").read_text())
        expected = acquisition["clips"][clip]
        if item["frames"] != expected["skeleton_frames"] or item["frames"] != expected["robot_frames"]:
            raise ValueError(f"Pose/robot frame count differs: {clip}")
        frames += item["frames"]
    full_runs, excluded = [], []
    for seed in result["seeds"]:
        with np.load(output / f"lsa_seed_{seed}.npz") as run:
            full = {"assignments": run["assignments"], "accepted": np.ones(len(clips), dtype=bool)}
            score = score_clusters(labels, full)
            score["seed"] = seed
            full_runs.append(score)
            excluded.append({"seed": seed, "clip_ids": np.asarray(clips)[~run["accepted"]].tolist(),
                             "class_counts": dict(Counter(np.asarray(labels)[~run["accepted"]]))})
    full_mean = {key: float(np.mean([run[key] for run in full_runs]))
                 for key in full_runs[0] if key != "seed"}
    acceptance = summary["config"]["acceptance"]
    metrics_pass = all(acceptance[key][0] <= result["mean"][key] <= acceptance[key][1]
                       for key in ("v_measure", "homogeneity", "completeness"))
    coverage_pass = all(run["classified"] == 493 for run in result["runs"])
    verified_observations = (len(clips) == 493 and frames == 67486
                             and acquisition["all_493_clip_contents_acquired"]
                             and cohort["clip_identifiers_dates_and_class_counts_match"])
    audit = {
        "selected_source": "Supplied Duckworth 2017 thesis, Chapter 6.2 / B1",
        "extraction_signature": summary["extraction_signature"],
        "clips_parsed": len(clips), "paired_frames_parsed": frames,
        "full_original_pose_cohort_verified": verified_observations,
        "raw_words_actual": summary["raw_codebook_words"], "raw_words_reported": 20637,
        "filtered_words_actual": summary["filtered_codebook_words"], "filtered_words_reported": 2876,
        "primary_public_code_scoring": {"mean": result["mean"], "std": result["std"],
                                        "metrics_in_predeclared_intervals": metrics_pass,
                                        "all_493_classified": coverage_pass},
        "full_cohort_diagnostic": {"label": "Same fitted assignments, rejection mask removed for diagnosis only",
                                   "runs": full_runs, "mean": full_mean,
                                   "not_a_reproduction_or_improvement_claim": True},
        "excluded_clips_per_primary_run": excluded,
        "unresolved": ["Public code threshold 0.01 excludes observations whereas source table reports 493",
                       "Raw/filtered vocabulary cardinalities differ by +10/-1",
                       "Source text and public code preprocessing/graphlet settings differ"],
        "baseline_verified": False, "improvement_verified": False, "goal_complete": False,
    }
    (output / "reproduction_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in audit.items()
                      if key not in ("full_cohort_diagnostic", "excluded_clips_per_primary_run")}, indent=2))
    print("Full-cohort diagnostic mean:", full_mean)


if __name__ == "__main__":
    main()
