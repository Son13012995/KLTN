"""Rebuild temporal graphlets and refit v4 from an actually relocated folder."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import duckworth.features as features
from run_lda_control import fit_lda
from temporal.encoding import capture_intervals, encode_phases, phase_counts


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-root", required=True, type=Path)
    args = parser.parse_args()
    original = args.original_root.resolve()
    if ROOT == original or ROOT.is_relative_to(original) or features.ROOT != ROOT:
        raise ValueError("Require a genuinely relocated local project")
    started = time.monotonic()
    temporal, config, lda = read("configs/temporal_v4.json"), read("configs/author_2017.json"), read("configs/lda_control.json")
    output = ROOT / "outputs" / temporal["name"]
    plan = read(output / "plan.json")
    for relative, expected in plan["implementation_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("The relocated frozen implementation changed")
    file = output / "features.npz"
    if hashlib.sha256(file.read_bytes()).hexdigest() != read(output / "results.json")["features_sha256"]:
        raise ValueError("The relocated temporal matrix changed")
    with np.load(file) as saved:
        words, clips, original_counts, matrix = saved["words"].tolist(), saved["clip_ids"].tolist(), saved["source"], saved["static_phase4"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Changed original full cohort")
    record = read(output / "cache" / "vid1.json")
    clip = ROOT / "raw" / "text" / "vid1"
    if features.observation_files_sha256(clip) != record["observation_files_sha256"]:
        raise ValueError("Copied original observations changed")
    with capture_intervals(record["frames"]) as observed:
        rebuilt = features.extract_clip(clip, read("raw/objects.json")["objects"], config)
    if rebuilt["frames"] != record["frames"] or rebuilt["histogram"] != record["counts"]:
        raise ValueError("Fresh graphlet extraction changed after relocation")
    if dict(observed["counts"]) != record["counts"]:
        raise ValueError("Interval capture altered original graphwords")
    if Counter(tuple(item) for item in observed["occurrences"]) != Counter(tuple(item) for item in record["occurrences"]):
        raise ValueError("Fresh captured occurrence intervals changed after relocation")
    encoded = encode_phases(phase_counts(observed["occurrences"], words, record["frames"], temporal["phase_bins"]),
                            original_counts[0], temporal["static_fraction"])
    np.testing.assert_array_equal(encoded, matrix[0])
    print("Fresh relocated temporal vid1 intervals and integer encoding match", flush=True)
    seed = temporal["seeds"][0]
    fit_config = dict(lda, minimum_document_frequency=0, eta=lda["eta"] * len(words) / matrix.shape[1])
    fitted = fit_lda(matrix, fit_config, seed)
    with np.load(output / "static_phase4" / f"seed_{seed}.npz") as expected:
        for key in ("assignments", "accepted", "document_topics", "topic_words"):
            np.testing.assert_array_equal(fitted[key], expected[key])
    project_modules = {}
    for name, module in list(sys.modules.items()):
        if name == "run_lda_control" or name.startswith(("duckworth", "qsrlib", "temporal", "extension")):
            if not getattr(module, "__file__", None):
                continue
            file = Path(module.__file__).resolve()
            if not file.is_relative_to(ROOT):
                raise ValueError(f"Imported external project module: {name}")
            project_modules[name] = file.relative_to(ROOT).as_posix()
    if "rospy" in sys.modules or (ROOT.parents[1] / "references/notes/2026-09-18_part1" / "reference").exists():
        raise ValueError("Do not depend on ROS or an adjacent author checkout")
    result = {"relocated_root": str(ROOT), "original_root_for_separation_check_only": str(original),
              "fresh_vid1_graphlets_intervals_and_temporal_encoding_exact": True,
              "fresh_all_493_primary_seed_60_fit_exact": True,
              "local_project_module_paths": project_modules, "labels_read": False,
              "no_ros_or_sibling_author_checkout": True,
              "dependencies_reused_from_declared_original_environment": True,
              "all_493_raw_features_rebuilt_here": False, "fresh_network_acquisition_tested_here": False,
              "seconds": time.monotonic() - started, "improvement_verified": False, "goal_complete": False}
    (output / "portability_fit_check.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
