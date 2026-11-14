"""Inspect historical author LSA defaults without executing thesis/ROS code."""

import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import warnings

ROOT = Path(__file__).resolve().parents[1]
FILE = "ch6_2/src/ch6_2/LSA.py"


def inspect_default(source):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        from lib2to3.refactor import RefactoringTool, get_fixers_from_package
    converter = RefactoringTool(get_fixers_from_package("lib2to3.fixes"))
    converted = str(converter.refactor_string(source + "\n", FILE))
    tree = ast.parse(converted)
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                    and node.name == "svd_clusters")
    defaults = dict(zip([arg.arg for arg in function.args.args][-len(function.args.defaults):],
                        [ast.literal_eval(node) for node in function.args.defaults], strict=True))
    gates = [ast.get_source_segment(converted, node.test) for node in ast.walk(function)
             if isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
             and any(isinstance(item, ast.Name) and item.id == "threshold" for item in ast.walk(node.test))]
    return {"defaults": defaults, "assignment_gates": gates,
            "all_gates_use_strict_greater_than_threshold": all(
                isinstance(node.test.ops[0], ast.Gt) for node in ast.walk(function)
                if isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
                and any(isinstance(item, ast.Name) and item.id == "threshold" for item in ast.walk(node.test)))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author-code", type=Path, default=ROOT.parents[1] / "references/notes/2026-09-18_part1" / "reference" / "thesis_repo")
    args = parser.parse_args()
    git = ["git", "-C", str(args.author_code)]
    revisions = subprocess.check_output(git + ["log", "--format=%H", "--", FILE], text=True).splitlines()
    if not revisions:
        raise ValueError("Missing author revision history")
    records = []
    for revision in revisions:
        source = subprocess.check_output(git + ["show", f"{revision}:{FILE}"])
        inspected = inspect_default(source.decode("utf-8"))
        records.append({"commit": revision, "source_sha256": hashlib.sha256(source).hexdigest(), **inspected})
    result = {"author_repository": "https://github.com/PDuckworth/thesis_repo", "source_file": FILE,
              "history_is_shallow": subprocess.check_output(git + ["rev-parse", "--is-shallow-repository"], text=True).strip() == "true",
              "versions": records,
              "threshold_001_in_all_recorded_versions": all(item["defaults"].get("threshold") == .01 for item in records),
              "historical_threshold_change_explains_493_coverage": False,
              "author_runtime_not_executed": True, "baseline_verified": False, "goal_complete": False}
    output = ROOT / "outputs" / "author_history_audit.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
