"""Small source-reading examples; not FPAM/HAM/AAM or LP-Mine reproduction."""

import json
from pathlib import Path


def contains(pattern, sequence):
    cursor = iter(sequence)
    return all(any(item == target for item in cursor) for target in pattern)


def main():
    days = [["Home", "Work", "Shop"], ["Home", "Work"],
            ["Home", "Park", "Work", "Shop"], ["Home", "Work"]]
    starts = [8.0, 32.1, 55.9, 80.0]
    gaps = [round(later - earlier, 8) for earlier, later in zip(starts, starts[1:])]
    result = {
        "scope": "Synthetic concept examples only. No complete source algorithm or original benchmark is executed.",
        "rashidi_period": {"start_times_hours": starts, "recurrence_gaps_hours": gaps,
                            "candidate_period_hours": 24, "tolerance_hours": 1,
                            "within_tolerance": all(abs(gap - 24) <= 1 for gap in gaps),
                            "not_implemented": ["FPAM window expansion", "frequency selection", "period consolidation", "HAM", "AAM"]},
        "lp_support": {"days": days, "home_work": sum(contains(["Home", "Work"], day) for day in days) / len(days),
                       "work_shop": sum(contains(["Work", "Shop"], day) for day in days) / len(days),
                       "support_unit": "A day contributes once, regardless of repeated embeddings."},
        "source_pages": {"rashidi_pdf": [29, 30, 35, 36, 37, 38], "lp_mine_pdf": [4, 6]},
        "migration": "The Rashidi start times and tolerance reproduce the earlier references/notes/2026-09-18_part2/outputs/paper_examples.json concept. Unrelated MG/GMM examples were removed during cleanup."
    }
    assert result["lp_support"]["home_work"] == 1
    assert result["lp_support"]["work_shop"] == .5
    assert gaps == [24.1, 23.8, 24.1]
    assert not contains(["Work", "Home"], days[0])
    output = Path(__file__).resolve().parent / "outputs"
    output.mkdir(exist_ok=True)
    (output / "pattern_concepts.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
