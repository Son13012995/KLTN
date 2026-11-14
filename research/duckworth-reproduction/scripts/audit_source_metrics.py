"""Check whether two rounded thesis metrics can share the claimed fixed cohort."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def label_entropy(counts):
    counts = list(counts)
    if not counts or any(type(count) is not int or count < 0 for count in counts):
        raise ValueError("Class counts must be nonnegative integers")
    total = sum(counts)
    if not total:
        raise ValueError("An empty cohort has no applicable entropy")
    return -math.fsum((count / total) * math.log(count / total)
                      for count in counts if count)


def rounding_envelope(value, digits=2):
    value = Decimal(str(value))
    if not value.is_finite() or type(digits) is not int or digits < 0:
        raise ValueError("Expected a finite metric and nonnegative precision")
    half_unit = Decimal(10) ** -digits / 2
    # Closed endpoints conservatively permit either tie-breaking convention.
    return float(value - half_unit), float(value + half_unit)


def check_homogeneity_mi(counts, homogeneity, mutual_information, digits=2):
    entropy = label_entropy(counts)
    if entropy <= 0:
        raise ValueError("The MI / entropy identity requires a nonconstant label cohort")
    if not 0 <= homogeneity <= 1 or mutual_information < 0:
        raise ValueError("Metrics outside their applicable range")
    h_interval = rounding_envelope(homogeneity, digits)
    mi_interval = rounding_envelope(mutual_information, digits)
    implied_mi = [entropy * bound for bound in h_interval]
    overlap_low = max(implied_mi[0], mi_interval[0])
    overlap_high = min(implied_mi[1], mi_interval[1])
    gap = max(0.0, overlap_low - overlap_high)
    return {
        "ground_truth_entropy_nats": entropy,
        "homogeneity_rounding_envelope": list(h_interval),
        "mi_rounding_envelope": list(mi_interval),
        "mi_implied_by_homogeneity_envelope": implied_mi,
        "disjoint_interval_gap_nats": gap,
        "compatible_under_stated_assumptions": gap <= 1e-12,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort-audit", type=Path,
                        default=ROOT / "outputs" / "leeds_cohort_verification.json")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "outputs" / "source_metric_consistency.json")
    args = parser.parse_args()
    cohort_bytes = args.cohort_audit.read_bytes()
    cohort = _layout_json.loads(cohort_bytes)
    counts = cohort["source_class_counts"]
    if counts != cohort["observed_class_counts"] or sum(counts.values()) != 493:
        raise ValueError("This audit requires the original Table 6.4 class distribution")
    manifest = _layout_json.loads((ROOT / "source_manifest.json").read_text())
    audit = {
        "source": manifest["selected_source"]["file"],
        "source_pdf_sha256": manifest["selected_source"]["sha256"],
        "cohort_audit_sha256": hashlib.sha256(cohort_bytes).hexdigest(),
        "class_counts": counts,
        "table_6_4_clips_excluding_na": 493,
        "figure_6_13a_lsa_claim": {"classified": 493, "homogeneity": 0.66,
                                  "mutual_information": 1.46},
        "identity": "homogeneity = mutual_information / entropy(true_labels)",
        "metric_definition_source": "https://raw.githubusercontent.com/scikit-learn/scikit-learn/0.17.1/sklearn/metrics/cluster/supervised.py",
        "author_metric_call_site": "ch6_2/src/ch6_2/visualisations.py, print_results",
        "author_commit": "1269d134fdf398f0755265e06aedf67bbcd9148d",
        "assumptions": [
            "Table 6.4's fixed 493 labelled clips, excluding the 77 NA clips",
            "Standard sklearn homogeneity and mutual_info_score with natural logarithms",
            "Both reported metrics round to two decimals on this same fixed cohort",
            "Averages, if any, use this same cohort for every run",
        ],
        "check": check_homogeneity_mi(counts.values(), 0.66, 1.46),
        "interpretation": (
            "The reported LSA homogeneity and MI cannot jointly describe this fixed "
            "493-clip class distribution under the stated assumptions. At least one "
            "table entry, scoring cohort or metric protocol differs. This does not "
            "identify which entry is wrong, prove that the public-code rejection "
            "mask generated the table, or establish our reproduction as correct."
        ),
        "applies_to_lda_subset": False,
        "changes_predeclared_lsa_gates": False,
        "baseline_verified": False,
        "improvement_verified": False,
        "goal_complete": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
