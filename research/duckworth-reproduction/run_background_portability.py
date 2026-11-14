"""Refit the entire registered v3 candidate in a genuinely relocated folder."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from background.model import fit_model

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-root", required=True, type=Path)
    args = parser.parse_args()
    original = args.original_root.resolve()
    if ROOT == original or ROOT.is_relative_to(original):
        raise ValueError("Run a copied project outside the original root")
    for name in ("background", "background.model"):
        if not Path(sys.modules[name].__file__).resolve().is_relative_to(ROOT):
            raise ValueError("Imported the original code rather than this copy")
    output = ROOT / "outputs" / "foreground_background_v3"
    plan = _layout_json.loads((output / "plan.json").read_text())
    feature_file = ROOT / "outputs" / "author_2017" / "features.npz"
    if hashlib.sha256(feature_file.read_bytes()).hexdigest() != plan["features_sha256"]:
        raise ValueError("Copied original feature bytes changed")
    with np.load(feature_file) as data:
        clips, counts = data["clip_ids"].tolist(), data["counts"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Changed original cohort")
    source, config = plan["source_lda_config"], plan["config"]
    counts = counts[:, np.count_nonzero(counts, axis=0) >= source["minimum_document_frequency"]]
    fit_config = dict(source, background_strength=config["background_strength"],
                      prevalence_power=config["prevalence_power"])
    fitted = fit_model(counts, fit_config, 50, config["primary_profile"])
    with np.load(output / config["primary_profile"] / "seed_50.npz") as saved:
        for key in ("assignments", "document_topics", "full_document_topics", "topic_words",
                    "full_topic_words", "background_mass", "background_prior_distribution"):
            np.testing.assert_array_equal(fitted[key], saved[key])
    result = {"relocated_root": str(ROOT), "fresh_all_493_candidate_fit_exact_saved_distributions": True,
              "original_cached_feature_bytes_unchanged": True, "iterations": int(fitted["iterations"]),
              "token_count": int(fitted["token_count"]), "labels_read": False,
              "external_project_modules_used": False, "installed_declared_dependencies_reused": True,
              "candidate_gain_confirmed_by_portability": False, "goal_complete": False}
    (output / "portability_fit_check.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
