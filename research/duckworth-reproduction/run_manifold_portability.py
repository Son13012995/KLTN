"""Execute original QSR extraction and the all-493 improved partition after relocation."""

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

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import duckworth.features as features
from duckworth.learning import source_tfidf
from manifold.model import cluster_graph, word_graph


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-root", required=True, type=Path)
    args = parser.parse_args()
    original = args.original_root.resolve()
    if ROOT == original or ROOT.is_relative_to(original) or features.ROOT != ROOT:
        raise ValueError("Require a genuinely relocated project")
    started = time.monotonic()
    config, source = read("configs/manifold_confirmation_v7.json"), read("configs/author_2017.json")
    objects = read("raw/objects.json")["objects"]
    signature = features.extraction_signature(source, objects)
    original_cache = read(f"cache/{source['name']}/{signature[:16]}/vid1.json")
    clip = ROOT / "raw" / "text" / "vid1"
    if features.observation_files_sha256(clip) != original_cache["observation_files_sha256"]:
        raise ValueError("Copied original observations changed")
    rebuilt = features.extract_clip(clip, objects, source)
    if rebuilt["histogram"] != original_cache["histogram"] or rebuilt["frames"] != original_cache["frames"]:
        raise ValueError("Fresh original graphlets differ after relocation")
    output = ROOT / "outputs" / config["name"]
    plan = read(output / "plan.json")
    for relative, expected in plan["implementation_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("Copied frozen implementation changed")
    file = ROOT / "outputs" / "author_2017" / "features.npz"
    if hashlib.sha256(file.read_bytes()).hexdigest() != plan["original_features_sha256"]:
        raise ValueError("Copied full-cohort feature bytes changed")
    with np.load(file) as saved:
        counts, clips = saved["counts"], saved["clip_ids"].tolist()
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Changed original cohort")
    counts = counts[:, np.count_nonzero(counts, axis=0) >= source["minimum_document_frequency"]]
    graph = word_graph(source_tfidf(counts), int(np.ceil(np.sqrt(len(clips)))))
    with np.load(output / "geometry.npz") as saved:
        np.testing.assert_array_equal(graph["affinity"], saved["affinity"])
    partition = cluster_graph(graph["affinity"], 11, config["spectral_seeds"][0])
    with np.load(output / "batch_0" / "partition_local_word_graph.npz") as saved:
        np.testing.assert_array_equal(partition["assignments"], saved["assignments"])
    modules = {}
    for name, module in list(sys.modules.items()):
        if name.startswith(("duckworth", "qsrlib", "manifold")) and getattr(module, "__file__", None):
            file = Path(module.__file__).resolve()
            if not file.is_relative_to(ROOT):
                raise ValueError(f"External project import: {name}")
            modules[name] = file.relative_to(ROOT).as_posix()
    if "rospy" in sys.modules or (ROOT.parents[1] / "references/notes/2026-09-18_part1" / "reference").exists():
        raise ValueError("Do not depend on ROS or a neighboring author checkout")
    result = {"relocated_root": str(ROOT), "original_root_for_separation_check_only": str(original),
              "fresh_vid1_original_graphlets_exact": True,
              "fresh_full_493_improved_graph_and_partition_exact": True,
              "local_project_module_paths": modules, "labels_read": False,
              "no_ros_or_sibling_author_checkout": True,
              "declared_installed_dependencies_and_full_cohort_cached_features_reused": True,
              "all_493_raw_features_rebuilt_here": False, "fresh_network_acquisition_tested_here": False,
              "seconds": time.monotonic() - started, "research_goal_complete": False}
    (output / "portability_fit_check.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
