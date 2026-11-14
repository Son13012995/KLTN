"""Record or verify the actual compatibility-port files against their provenance."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "qsrlib"
FIXES = [
    {"file": "src/qsrlib_qsrs/qsr_qtc_simplified_abstractclass.py",
     "changes": ["Remove Python 2 exceptions import; preserve built-in exceptions",
                 "Replace numpy.NaN with numpy.nan"]},
    {"file": "src/qsrlib_qstag/utils.py",
     "changes": ["Encode mixed dictionary/string labels for Python 3 sorting",
                 "Canonicalize dictionary key order in graph-label encoding",
                 "Use deterministic SHA256-derived signed 64-bit graphword identifiers",
                 "Localize unreachable-path warning suppression"]},
    {"files": "all converted Python files", "changes": ["Normalize line endings to LF"]},
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    path = VENDOR / "provenance.json"
    manifest = _layout_json.loads(path.read_text(encoding="utf-8"))
    mismatches = []
    for name, record in manifest["files"].items():
        current = hashlib.sha256((VENDOR / name).read_bytes()).hexdigest()
        if args.refresh:
            record["compatibility_port_sha256"] = current
        elif record.get("compatibility_port_sha256") != current:
            mismatches.append(name)
    if args.refresh:
        manifest["manual_compatibility_fixes"] = FIXES
        manifest["compatibility_changes_are_research_improvements"] = False
        manifest["source_feature_cardinality_equivalence_verified"] = False
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    if mismatches:
        raise ValueError(f"Vendor files changed: {mismatches}")
    print(f"{'Recorded' if args.refresh else 'Verified'} {len(manifest['files'])} vendor Python files")


if __name__ == "__main__":
    main()
