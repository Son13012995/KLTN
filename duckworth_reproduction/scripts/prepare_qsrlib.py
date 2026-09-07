"""Vendor the MIT-licensed author QSRLib version and port Python syntax only."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import warnings

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "146cc39356290498d232fde47ecf71fa919f20e6"
REPOSITORY = "https://github.com/PDuckworth/strands_qsr_lib"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    destination = ROOT / "vendor" / "qsrlib"
    if destination.exists():
        raise SystemExit("Vendor tree already exists; do not overwrite its recorded/manual compatibility fixes")
    source = args.reference or ROOT / "raw" / "qsrlib_checkout"
    if not source.exists():
        subprocess.run(["git", "clone", REPOSITORY, str(source)], check=True)
        subprocess.run(["git", "-C", str(source), "checkout", "--detach", COMMIT], check=True)
    actual = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    if actual != COMMIT:
        raise ValueError("QSRLib reference is not the pinned author commit")
    destination.mkdir(parents=True)
    shutil.copytree(source / "qsr_lib" / "src", destination / "src")
    shutil.copy2(source / "LICENSE", destination / "LICENSE")
    shutil.copytree(source / "qsr_lib" / "tests", destination / "original_tests")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        from lib2to3.refactor import RefactoringTool, get_fixers_from_package
    converter = RefactoringTool(get_fixers_from_package("lib2to3.fixes"))
    records = {}
    for path in sorted(destination.rglob("*.py")):
        original = path.read_bytes()
        text = original.decode("utf-8").replace("\r\n", "\n")
        converted = str(converter.refactor_string(text + "\n", str(path)))
        path.write_text(converted, encoding="utf-8", newline="\n")
        records[str(path.relative_to(destination)).replace("\\", "/")] = {
            "original_sha256": hashlib.sha256(original).hexdigest(),
            "syntax_port_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    result = {"repository": REPOSITORY, "commit": COMMIT, "license": "MIT",
              "transformation": "Python 3.12 lib2to3 mechanical syntax conversion",
              "manual_compatibility_fixes": [], "files": records}
    (destination / "provenance.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Vendored/converted {len(records)} Python files from {COMMIT}")


if __name__ == "__main__":
    main()
