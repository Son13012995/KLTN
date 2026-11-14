"""Vendor a pinned historical ROS quaternion dependency for compatibility auditing."""

import argparse
import ast
import hashlib
import json
from pathlib import Path
import warnings

import requests

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "30a726c28a61fcb52f2ba35914d5f13940c75531"
URL = f"https://raw.githubusercontent.com/ros/geometry/{COMMIT}/tf/src/tf/transformations.py"
EXPECTED = "6b3c87db8b2714ddb0a227193093e68111ad8297031ef05fe74a8f2def48ee0e"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-excerpts", action="store_true")
    args = parser.parse_args()
    destination = ROOT / "vendor" / "ros_transformations"
    if destination.exists() and not args.refresh_excerpts:
        raise ValueError("Preserve the existing dependency and provenance")
    if args.refresh_excerpts:
        original = (destination / "original_transformations.py").read_bytes()
    else:
        response = requests.get(URL, timeout=60)
        response.raise_for_status()
        original = response.content
    if hashlib.sha256(original).hexdigest() != EXPECTED:
        raise ValueError("Pinned upstream dependency hash mismatch")
    source = original.decode("utf-8")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(source)
    functions = {"quaternion_matrix", "euler_from_matrix", "euler_from_quaternion"}
    constants = {"_EPS", "_NEXT_AXIS", "_AXES2TUPLE", "_TUPLE2AXES"}
    selected = [node for node in tree.body
                if (isinstance(node, ast.FunctionDef) and node.name in functions)
                or (isinstance(node, ast.Assign) and any(isinstance(target, ast.Name)
                    and target.id in constants for target in node.targets))]
    lines = source.splitlines(keepends=True)
    excerpts = "\n\n".join("".join(lines[node.lineno - 1:node.end_lineno]) for node in selected)
    license_text = "".join(lines[:tree.body[0].lineno - 1])
    generated = license_text + "\nimport math\nimport numpy\n\n" + excerpts
    compile(generated, "quaternion_helpers.py", "exec")
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "original_transformations.py").write_bytes(original)
    (destination / "quaternion_helpers.py").write_text(generated, encoding="utf-8", newline="\n")
    (destination / "LICENSE").write_text(license_text, encoding="utf-8", newline="\n")
    provenance = {"repository": "https://github.com/ros/geometry", "commit": COMMIT,
                  "source_url": URL, "source_sha256": EXPECTED,
                  "helper_sha256": hashlib.sha256((destination / "quaternion_helpers.py").read_bytes()).hexdigest(),
                  "license": "BSD-3-Clause", "functions": sorted(functions),
                  "mechanical_changes": ["Extract named functions and required constants only", "Add math/numpy imports"],
                  "author_actual_ros_version_confirmed": False,
                  "role": "Dependency compatibility audit, not a new research source or improvement"}
    (destination / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(provenance, indent=2))


if __name__ == "__main__":
    main()
