"""Compare recovered clip IDs/dates/counts with the allowed thesis and author code."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUTHOR_SHA256 = "a550ce621e194fb5ef1ff57ee29ca9752b424d404443ec7dd5053caceb7c4902"
TABLE_6_4_COUNTS = {
    "washing_up": 82, "take_from_fridge": 81, "use_kettle": 70, "throw_trash": 65,
    "take_paper_towel": 45, "take_tea_bag": 35, "printing_interface": 35,
    "use_water_cooler": 26, "printing_take_printout": 24, "microwaving_food": 19,
    "openning_double_doors": 11,
}


def author_cohort(path):
    source = path.read_bytes()
    if hashlib.sha256(source).hexdigest() != AUTHOR_SHA256:
        raise ValueError("Author cohort source differs from the pinned reference")
    # The later helpers contain Python 2 print syntax. Parse the first function's
    # literal only, without importing or executing any downloaded author code.
    prefix, separator, _ = source.decode("utf-8").partition("\ndef random_segmented_videos_")
    if not separator:
        raise ValueError("Pinned source layout changed")
    function = next(node for node in ast.parse(prefix).body
                    if isinstance(node, ast.FunctionDef) and node.name == "segmented_videos")
    assignment = next(node for node in function.body if isinstance(node, ast.Assign)
                      and any(isinstance(target, ast.Name) and target.id == "d"
                              for target in node.targets))
    dates = ast.literal_eval(assignment.value)
    expected = {}
    for day, members in dates.items():
        for recorded_day, clip in members:
            if day != recorded_day or clip in expected:
                raise ValueError("Invalid/duplicate author cohort entry")
            expected[clip] = day
    if len(expected) != 493:
        raise ValueError("Author reference does not contain 493 unique clips")
    return expected


def verify(report, expected):
    clips = report["clips"]
    missing = sorted(set(expected) - set(clips))
    extra = sorted(set(clips) - set(expected))
    labels = {clip: item["ground_truth_for_scoring_only"] for clip, item in clips.items()
              if "ground_truth_for_scoring_only" in item}
    date_mismatches = {clip: {"expected": expected[clip], "actual": item["date"]}
                       for clip, item in labels.items() if clip in expected and item["date"] != expected[clip]}
    counts = dict(Counter(item["label"] for item in labels.values()))
    valid = not missing and not extra and not date_mismatches and len(labels) == 493 \
        and counts == TABLE_6_4_COUNTS and report["structurally_complete_clips"] == 493
    return {"clip_identifiers_dates_and_class_counts_match": valid,
            "source_class_counts": TABLE_6_4_COUNTS, "observed_class_counts": counts,
            "missing_clip_ids": missing, "extra_clip_ids": extra, "date_mismatches": date_mismatches,
            "labels_checked": len(labels), "author_cohort": expected,
            "all_pose_contents_verified": False, "source_feature_matrix_reproduced": False,
            "baseline_verified": False, "improvement_verified": False, "goal_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author-code", type=Path, default=ROOT.parents[1] / "references/notes/2026-09-18_part1" / "reference"
                        / "thesis_repo" / "ch6_2" / "src" / "ch6_2" / "ECAI_videos_segmented_by_day.py")
    args = parser.parse_args()
    inventory_path = ROOT / "outputs" / "leeds_inventory.json"
    inventory = _layout_json.loads(inventory_path.read_text(encoding="utf-8"))
    result = verify(inventory, author_cohort(args.author_code))
    result["inventory_index_sha256"] = inventory["archive_index_sha256"]
    result["author_source_sha256"] = AUTHOR_SHA256
    result["source_table"] = "Supplied Duckworth thesis, Table 6.4, PDF page 145 / printed page 121"
    output = ROOT / "outputs" / "leeds_cohort_verification.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "author_cohort"}, indent=2))
    if not result["clip_identifiers_dates_and_class_counts_match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
