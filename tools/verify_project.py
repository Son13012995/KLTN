"""Run retained research checks and save readable logs without refitting frozen models."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--group", choices=["duckworth", "lpmine", "demos"], required=True)
    parser.add_argument("--phase", default="after_cleanup")
    args = parser.parse_args()
    destination = ROOT / "_audit" / args.phase
    destination.mkdir(parents=True, exist_ok=True)
    duck = ROOT / "research/2026-09-07_duckworth-reproduction"
    lp = ROOT / "research/2026-09-18_lp-mine-reproduction"
    python = duck / ".venv" / "Scripts" / "python.exe"
    background = duck / ".venv-background" / "Scripts" / "python.exe"
    if args.group == "duckworth":
        commands = [(f"tests_{suite}", [str(background if suite == "tests_background" else python),
                                       "-m", "unittest", "discover", "-s", suite, "-v"], duck)
                    for suite in ["tests", "tests_background", "tests_temporal", "tests_manifold"]]
        commands += [("pipeline", [str(python), "run_pipeline.py", "--with-manifold", "--verify-only"], duck),
                     ("source_and_improvement_review", [str(python), "scripts/review_manifold_improvement.py"], duck)]
    elif args.group == "lpmine":
        lp_python = lp / ".venv" / "Scripts" / "python.exe"
        commands = [("tests", [str(lp_python), "-m", "unittest", "discover", "-s", "tests", "-v"], lp),
                    ("temporal_reference", [str(lp_python), "verify_reference.py"], lp),
                    ("coreset_sensitivity", [str(lp_python), "verify_coreset_sensitivity.py"], lp)]
    else:
        demo = ROOT / "src/demos" / "duckworth"
        commands = [("duckworth_demo", [str(python), "demo_thesis.py", "--section", "all"], demo),
                    ("duckworth_demo_tests", [str(python), "test_demo.py"], demo),
                    ("pattern_concepts", [str(python), str(ROOT / "src/demos" / "pattern_concepts.py")], ROOT)]
    results = []
    for name, command, cwd in commands:
        started = time.monotonic()
        result = subprocess.run(command, cwd=cwd, text=True, encoding="utf-8", errors="replace",
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log = destination / f"{args.group}_{name}.log"
        log.write_text(result.stdout, encoding="utf-8")
        counts = re.findall(r"Ran (\d+) tests?", result.stdout)
        record = {"name": name, "command": command, "cwd": str(cwd), "exit_code": result.returncode,
                  "seconds": time.monotonic() - started, "test_count": int(counts[-1]) if counts else None,
                  "log": log.relative_to(ROOT).as_posix()}
        results.append(record)
        (destination / f"{args.group}_verification.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(record), flush=True)
        if result.returncode:
            print(result.stdout[-5000:], flush=True)
            sys.exit(result.returncode)


if __name__ == "__main__":
    main()
