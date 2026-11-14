"""Inspect effective source settings after its shared graphlet dictionary override."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import warnings

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "1269d134fdf398f0755265e06aedf67bbcd9148d"
FILE = "ch6_2/scripts/qsr_ecai.py"


def source_profile(source, objects):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        from lib2to3.refactor import RefactoringTool, get_fixers_from_package
    converted = str(RefactoringTool(get_fixers_from_package("lib2to3.fixes")).refactor_string(source + "\n", FILE))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(converted)
    main = next(node for node in tree.body if isinstance(node, ast.If)
                and isinstance(node.test, ast.Compare) and isinstance(node.test.left, ast.Name)
                and node.test.left.id == "__name__")
    region = []
    started = False
    for statement in main.body:
        if (isinstance(statement, ast.Assign) and isinstance(statement.targets[0], ast.Name)
                and statement.targets[0].id == "data_subset"):
            started = True
        if started:
            region.append(statement)
        if started and isinstance(statement, ast.If) and isinstance(statement.test, ast.Name) and statement.test.id == "tpcc":
            break
    else:
        raise ValueError("Missing effective source QSR configuration region")

    class NoFileOutput(ast.NodeTransformer):
        def visit_With(self, node):
            return None

    module = ast.fix_missing_locations(NoFileOutput().visit(ast.Module(body=region, type_ignores=[])))
    environment = {"static_objects": objects}
    exec(compile(module, "<pinned_source_qsr_config>", "exec"), environment)
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "get_point_cloud_objects")
    allowed = next(node.value for node in ast.walk(function) if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == "allowed_objects" for target in node.targets))
    return {"selected_object_ids": ast.literal_eval(allowed),
            "data_subset": environment["data_subset"], "frame_rate_reduce": environment["frame_rate_reduce"],
            "pose_median_window": environment["mean_window"], "qsr_median_window": environment["qsr_median_window"],
            "map_joints": environment["objects_used"], "tpcc_joints": environment["objects_used_tpcc"],
            "which_map_qsr": environment["which_qsr"], "dynamic_args": environment["dynamic_args"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author-code", type=Path, default=ROOT.parents[1] / "references/notes/2026-09-18_part1" / "reference" / "thesis_repo")
    args = parser.parse_args()
    original = subprocess.check_output(["git", "-C", str(args.author_code), "show", f"{COMMIT}:{FILE}"])
    config = _layout_json.loads((ROOT / "configs" / "author_2017.json").read_text())
    objects = _layout_json.loads((ROOT / "raw" / "objects.json").read_text())["objects"]
    profile = source_profile(original.decode(), objects)
    dynamic = profile["dynamic_args"]
    checks = {key: profile[key] == config[key] for key in
              ("selected_object_ids", "pose_median_window", "qsr_median_window", "map_joints", "tpcc_joints")}
    checks.update({"original_all_frames_condition": profile["data_subset"] is False and profile["frame_rate_reduce"] == 1,
                   "both_requests_use_effective_overridden_graphlet_params": dynamic["qstag"]["params"] == config["map_graphlet_params"] == config["camera_graphlet_params"],
                   "qdc_thresholds": dynamic["argd"]["qsr_relations_and_values"] == config["qdc_thresholds"],
                   "qtc_quantisation": dynamic["qtcbs"]["quantisation_factor"] == config["qtc_quantisation_factor"],
                   "qtc_no_collapse_no_validate": dynamic["qtcbs"]["no_collapse"] is True and dynamic["qtcbs"]["validate"] is False,
                   "map_relations": profile["which_map_qsr"] == ["argd", "qtcbs"],
                   "tpcc_object_type": dynamic["qstag"]["object_types"]["head-torso"] == "tpcc-plane"})
    audit = {"author_commit": COMMIT, "source_file": FILE, "source_sha256": hashlib.sha256(original).hexdigest(),
             "source_effective_profile": profile, "checks": checks,
             "source_parameter_contract_verified": all(checks.values()),
             "thesis_prose_condition_identical": False, "exact_original_vocabulary_verified": False,
             "note": "The public-code condition is explicitly reproduced; discrepancies with prose are retained, not optimized on labels",
             "goal_complete": False}
    (ROOT / "outputs" / "qsr_contract_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in audit.items() if key != "source_effective_profile"}, indent=2))


if __name__ == "__main__":
    main()
