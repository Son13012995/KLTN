"""Actually rebuild a clip and refit source LDA from a relocated project folder."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import lda
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import duckworth.features as features
from duckworth.learning import score_clusters
from run_lda_control import fit_lda


def read(relative):
    return _layout_json.loads((ROOT / relative).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-root", required=True, type=Path)
    args = parser.parse_args()
    original = args.original_root.resolve()
    if ROOT == original or ROOT.is_relative_to(original):
        raise ValueError("Use a genuinely relocated folder, outside the original project")
    if features.ROOT != ROOT:
        raise ValueError("Feature extraction imported the original project instead of this copy")
    started = time.monotonic()
    config = read("configs/author_2017.json")
    objects = read("raw/objects.json")["objects"]
    summary = read("outputs/author_2017/features_summary.json")
    signature = features.extraction_signature(config, objects)
    if signature != summary["extraction_signature"]:
        raise ValueError("The copied implementation differs from the frozen source artifact")
    clip = ROOT / "raw" / "text" / "vid1"
    source_cache = read(f"cache/{config['name']}/{signature[:16]}/vid1.json")
    if features.observation_files_sha256(clip) != source_cache["observation_files_sha256"]:
        raise ValueError("Copied original clip bytes changed")
    rebuilt = features.extract_clip(clip, objects, config)
    if rebuilt["histogram"] != source_cache["histogram"]:
        raise ValueError("A fresh original-data graphlet extraction differs in the relocated folder")
    print("Fresh relocated vid1 extraction matches the complete source histogram", flush=True)
    source_config = read("configs/lda_control.json")
    matrix_file = ROOT / "outputs" / "author_2017" / "features.npz"
    plan = read("outputs/lda_control/plan.json")
    if hashlib.sha256(matrix_file.read_bytes()).hexdigest() != plan["features_sha256"]:
        raise ValueError("Copied full-cohort feature bytes changed")
    with np.load(matrix_file) as saved:
        counts, clips = saved["counts"], saved["clip_ids"].tolist()
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Require the complete original cohort")
    seed = source_config["source_primary_seed"]
    fitted = fit_lda(counts, source_config, seed)
    with np.load(ROOT / "outputs" / "lda_control" / f"seed_{seed}.npz") as expected:
        for key in ("assignments", "accepted", "document_topics", "topic_words"):
            np.testing.assert_array_equal(fitted[key], expected[key])
    # Only after the new fit, read the scoring labels from this copy.
    inventory = read("outputs/leeds_inventory.json")
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    score = score_clusters(labels, fitted)
    project_modules = {}
    for name, module in list(sys.modules.items()):
        if name == "run_lda_control" or name.startswith(("duckworth", "qsrlib")):
            if not getattr(module, "__file__", None):
                continue
            file = Path(module.__file__).resolve()
            if not file.is_relative_to(ROOT):
                raise ValueError(f"External project import: {name}: {file}")
            project_modules[name] = file.relative_to(ROOT).as_posix()
    if "rospy" in sys.modules or (ROOT.parents[1] / "references/notes/2026-09-18_part1" / "reference" / "thesis_repo").exists():
        raise ValueError("The relocated check must not have a nearby author checkout or ROS")
    result = {"relocated_root": str(ROOT), "original_root_for_separation_check_only": str(original),
              "fresh_clip_graphlet_histogram_exact": True, "fresh_clip_frames": rebuilt["frames"],
              "full_493_cached_feature_bytes_exact": True,
              "fresh_source_seed_1_fit_exact_saved_distributions_and_masks": True,
              "lda_version": lda.__version__, "source_seed_1_score": score,
              "local_project_module_paths": project_modules,
              "no_ros_or_sibling_author_checkout": True,
              "dependencies_reused_from_declared_original_environment": True,
              "all_493_graphlet_extractions_rebuilt_here": False,
              "fresh_network_acquisition_tested_here": False,
              "seconds": time.monotonic() - started, "research_goal_complete": False}
    output = ROOT / "outputs" / "portability_check.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
