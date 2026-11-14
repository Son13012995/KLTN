"""Compare all original observations against dynamically extracted author functions."""

import argparse
import ast
from concurrent.futures import ProcessPoolExecutor
import contextlib
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import warnings

import numpy as np
import scipy as sp
import scipy.signal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import Object_State, World_Trace
from duckworth.observations import camera_to_map, filter_camera, load_clip

COMMIT = "1269d134fdf398f0755265e06aedf67bbcd9148d"
SOURCE_FILE = "ch6_2/scripts/qsr_ecai.py"


def author_functions(source):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        from lib2to3.refactor import RefactoringTool, get_fixers_from_package
    converted = str(RefactoringTool(get_fixers_from_package("lib2to3.fixes")).refactor_string(source + "\n", SOURCE_FILE))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(converted)
    names = {"get_sk_info", "get_rob_info", "apply_median_filter"}
    definitions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in definitions} != names:
        raise ValueError("Missing original preprocessing functions")
    loops = [node for node in ast.walk(tree) if isinstance(node, ast.For)
             and isinstance(node.target, ast.Tuple) and ast.unparse(node.target) == "(cnt, (frame, sk_data))"]
    if len(loops) != 1:
        raise ValueError("Expected exactly one original map-transform loop")
    prefix = ast.parse("ob_states = {}\nmap_world = World_Trace()\nmap_skeleton_data = {}").body
    suffix = ast.parse("return map_skeleton_data").body
    wrapper = ast.parse("def map_from_author(skeleton_data, f_skeleton_data, robot_data, static_objects):\n    pass").body[0]
    wrapper.body = prefix + loops + suffix
    module = ast.fix_missing_locations(ast.Module(body=definitions + [wrapper], type_ignores=[]))
    dependency = ROOT / "vendor" / "ros_transformations" / "quaternion_helpers.py"
    spec = importlib.util.spec_from_file_location("historical_ros_quaternion", dependency)
    ros = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ros)
    namespace = {"np": np, "sp": sp, "math": math, "World_Trace": World_Trace,
                 "Object_State": Object_State, "euler_from_quaternion": ros.euler_from_quaternion}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        exec(compile(module, SOURCE_FILE, "exec"), namespace)
    return namespace


def worker(task):
    clip, source = task
    functions = author_functions(source)
    path = ROOT / "raw" / "text" / clip
    skeleton, robot = {}, {}
    frames = sorted((path / "skeleton").glob("*.txt"))
    for file in frames:
        frame = int(file.stem)
        with file.open() as stream:
            skeleton[frame] = functions["get_sk_info"](stream)
        with (path / "robot" / file.name).open() as stream:
            robot[frame] = functions["get_rob_info"](stream)
    with contextlib.redirect_stdout(io.StringIO()):
        filtered, _ = functions["apply_median_filter"](skeleton, 11)
    mapped = functions["map_from_author"](skeleton, filtered, robot, {})
    _, camera, positions, yaws = load_clip(path)
    actual_camera = filter_camera(camera, 11)
    actual_map = camera_to_map(actual_camera, positions, yaws)
    frame_ids = sorted(skeleton)
    expected_camera = {joint: np.asarray([filtered[frame][joint][:3] for frame in frame_ids]) for joint in camera}
    expected_map = {joint: np.asarray([mapped[frame][joint] for frame in frame_ids]) for joint in camera}
    camera_error = max(float(np.max(np.abs(actual_camera[joint] - expected_camera[joint]))) for joint in camera)
    map_error = max(float(np.max(np.abs(actual_map[joint] - expected_map[joint]))) for joint in camera)
    expected_yaw = np.asarray([robot[frame][1][2] for frame in frame_ids])
    yaw_error = float(np.max(np.abs(np.arctan2(np.sin(yaws - expected_yaw), np.cos(yaws - expected_yaw)))))
    return {"clip": clip, "frames": len(frames), "camera_max_absolute_error": camera_error,
            "map_max_absolute_error": map_error, "yaw_max_absolute_error_radians": yaw_error,
            "frame_indices_contiguous_from_one": frame_ids == list(range(1, len(frame_ids) + 1)),
            "within_1e_12": max(camera_error, map_error, yaw_error) <= 1e-12}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=range(1, 17), default=8)
    parser.add_argument("--author-code", type=Path, default=ROOT.parents[1] / "references/notes/2026-09-18_part1" / "reference" / "thesis_repo")
    args = parser.parse_args()
    original = subprocess.check_output(["git", "-C", str(args.author_code), "show", f"{COMMIT}:{SOURCE_FILE}"])
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        records = []
        for index, record in enumerate(pool.map(worker, [(f"vid{i}", original.decode()) for i in range(1, 494)]), 1):
            records.append(record)
            if index % 25 == 0:
                print(f"Original preprocessing checked: {index}/493", flush=True)
    audit = {"author_commit": COMMIT, "source_file": SOURCE_FILE,
             "source_sha256": hashlib.sha256(original).hexdigest(), "clips": len(records),
             "paired_frames": sum(item["frames"] for item in records),
             "all_source_functions_match_within_1e_12": all(item["within_1e_12"] for item in records),
             "all_frame_indices_contiguous_from_one": all(item["frame_indices_contiguous_from_one"] for item in records),
             "camera_max_absolute_error": max(item["camera_max_absolute_error"] for item in records),
             "map_max_absolute_error": max(item["map_max_absolute_error"] for item in records),
             "yaw_max_absolute_error_radians": max(item["yaw_max_absolute_error_radians"] for item in records),
             "records": records, "original_python2_runtime_executed": False,
             "author_source_redistributed": False,
             "limits": ["Dynamic AST extraction converts syntax, not a full Python 2 ROS environment", "This checks preprocessing, not original graphword IDs or the source scoring table"],
             "baseline_verified": False, "goal_complete": False}
    (ROOT / "outputs" / "preprocessing_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in audit.items() if key != "records"}, indent=2))


if __name__ == "__main__":
    main()
