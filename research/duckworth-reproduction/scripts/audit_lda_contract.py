"""Check the executed LDA control against the author's actual call-site literals."""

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
AUTHOR_COMMIT = "1269d134fdf398f0755265e06aedf67bbcd9148d"
FILE = "ch6_2/scripts/learn_topics.py"


def source_contract(source):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        from lib2to3.refactor import RefactoringTool, get_fixers_from_package
    converted = str(RefactoringTool(get_fixers_from_package("lib2to3.fixes")).refactor_string(source + "\n", FILE))
    tree = ast.parse(converted)
    main = next(node for node in tree.body if isinstance(node, ast.If)
                and isinstance(node.test, ast.Compare)
                and isinstance(node.test.left, ast.Name) and node.test.left.id == "__name__")
    environment = {}
    for statement in main.body:
        if isinstance(statement, ast.Assign):
            try:
                value = ast.literal_eval(statement.value)
            except (ValueError, TypeError):
                continue
            target = statement.targets[0]
            if isinstance(target, ast.Name):
                environment[target.id] = value
            elif isinstance(target, ast.Tuple):
                for name, element in zip(target.elts, value, strict=True):
                    environment[name.id] = element
        if (isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call)
                and isinstance(statement.value.func, ast.Name) and statement.value.func.id == "run_topic_model"):
            break
    else:
        raise ValueError("Missing source LDA call site")
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "run_topic_model")
    model_call = next(node for node in ast.walk(function) if isinstance(node, ast.Call)
                      and isinstance(node.func, ast.Attribute) and node.func.attr == "LDA")
    keywords = {item.arg: item.value for item in model_call.keywords}
    seed = ast.literal_eval(keywords["random_state"])
    return {"n_topics": environment["n_topics"], "n_iter": environment["n_iters"],
            "alpha": environment["alpha"], "eta": environment["eta"],
            "class_threshold": environment["class_thresh"], "source_primary_seed": seed,
            "low_pass_instance": environment["low_pass_instance"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author-code", type=Path, default=ROOT.parents[1] / "references/notes/2026-09-18_part1" / "reference" / "thesis_repo")
    args = parser.parse_args()
    source = subprocess.check_output(["git", "-C", str(args.author_code), "show", f"{AUTHOR_COMMIT}:{FILE}"])
    contract = source_contract(source.decode("utf-8"))
    output = ROOT / "outputs" / "lda_control"
    results = _layout_json.loads((output / "results.json").read_text())
    plan = results["plan"]
    config = plan["config"]
    parameter_checks = {name: config[name] == value for name, value in contract.items() if name != "low_pass_instance"}
    parameter_checks["document_frequency_cutoff"] = config["minimum_document_frequency"] == contract["low_pass_instance"] + 1
    features = ROOT / "outputs" / "author_2017" / "features.npz"
    checks = {"original_493_clip_pose_cohort": _layout_json.loads((ROOT / "outputs" / "author_2017" / "reproduction_audit.json").read_text())["full_original_pose_cohort_verified"],
              "fitted_features_match_plan": hashlib.sha256(features.read_bytes()).hexdigest() == plan["features_sha256"],
              "executed_code_matches_plan": hashlib.sha256((ROOT / "run_lda_control.py").read_bytes()).hexdigest() == plan["implementation_sha256"],
              "parameters_match_author_call_site": all(parameter_checks.values()),
              "numeric_targets_pass_predeclared_checks": all(results["acceptance_checks"].values())}
    audit = {"author_commit": AUTHOR_COMMIT, "source_file": FILE,
             "source_file_sha256": hashlib.sha256(source).hexdigest(), "source_contract": contract,
             "parameter_checks": parameter_checks, "checks": checks,
             "source_seed_1": results["source_seed_1"],
             "within_source_lda_numerical_reproduction_verified": all(checks.values()),
             "exact_thesis_feature_vocabulary_verified": False,
             "primary_lsa_reproduction_verified": False,
             "residuals": ["Source raw/filtered vocabularies differ by +10/-1", "Public code vs thesis prose settings differ"],
             "baseline_verified": False, "improvement_verified": False, "goal_complete": False}
    (output / "contract_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
