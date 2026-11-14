"""Compare historical/current SVD execution while preserving source parameters."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
from sklearn.utils.extmath import randomized_svd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.learning import source_tfidf, score_clusters


def main():
    vendor = ROOT / "vendor" / "sklearn_0171"
    manifest = _layout_json.loads((vendor / "provenance.json").read_text())
    port = vendor / "legacy_extmath.py"
    if hashlib.sha256(port.read_bytes()).hexdigest() != manifest["port_sha256"]:
        raise ValueError("Changed legacy SVD port")
    spec = importlib.util.spec_from_file_location("legacy_extmath", port)
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    features = ROOT / "outputs" / "author_2017" / "features.npz"
    config = _layout_json.loads((ROOT / "configs" / "author_2017.json").read_text())
    output = ROOT / "outputs" / "svd_version_audit"
    output.mkdir(parents=True, exist_ok=True)
    plan = {"features_sha256": hashlib.sha256(features.read_bytes()).hexdigest(),
            "versions": ["sklearn_0.17.1_function_port", "installed_sklearn"],
            "seeds": list(range(10)), "components": 11, "n_iter": 5, "threshold": .01,
            "minimum_document_frequency": 6, "assignment": "argmax signed U",
            "author_actual_dependency_version_unknown": True,
            "scoring_masks": ["source threshold", "all-clips diagnostic"],
            "change_baseline_after_observing_scores": False, "improvement_claim": False}
    plan_file = output / "plan.json"
    if plan_file.exists():
        old = _layout_json.loads(plan_file.read_text())
        old.pop("created_utc")
        if old != plan:
            raise ValueError("Audit plan changed; preserve old run")
    else:
        plan_file.write_text(json.dumps(dict(plan, created_utc=datetime.now(timezone.utc).isoformat()),
                                       indent=2) + "\n", encoding="utf-8")
    with np.load(features) as data:
        counts, clips = data["counts"], data["clip_ids"].tolist()
    keep = np.count_nonzero(counts, axis=0) >= plan["minimum_document_frequency"]
    weighted = source_tfidf(counts[:, keep])
    inventory = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text())
    labels = [inventory["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clips]
    results = {}
    for name, svd in ((plan["versions"][0], legacy.randomized_svd), (plan["versions"][1], randomized_svd)):
        runs = []
        for seed in plan["seeds"]:
            u, singular, vt = svd(weighted, n_components=11, n_iter=5, random_state=seed)
            accepted = np.max(np.abs(u), axis=1) > .01
            predicted = np.argmax(u, axis=1)
            primary = score_clusters(labels, {"accepted": accepted, "assignments": predicted})
            all_clips = score_clusters(labels, {"accepted": np.ones(len(clips), dtype=bool), "assignments": predicted})
            runs.append({"seed": seed, "primary": primary, "all_clips_diagnostic": all_clips})
            np.savez_compressed(output / f"{name}_seed_{seed}.npz", u=u, singular_values=singular,
                                components=vt, accepted=accepted, assignments=predicted)
            print(f"{name} seed {seed}: primary {primary['classified']} / {primary['v_measure']:.6f}; "
                  f"all {all_clips['v_measure']:.6f}", flush=True)
        mean = {condition: {key: float(np.mean([run[condition][key] for run in runs]))
                            for key in runs[0][condition]}
                for condition in ("primary", "all_clips_diagnostic")}
        results[name] = {"runs": runs, "mean": mean}
    comparisons = []
    for seed in plan["seeds"]:
        with np.load(output / f"{plan['versions'][0]}_seed_{seed}.npz") as old, \
                np.load(output / f"{plan['versions'][1]}_seed_{seed}.npz") as current:
            comparisons.append({"seed": seed,
                                "identical_assignments": bool(np.array_equal(old["assignments"], current["assignments"])),
                                "identical_acceptance_mask": bool(np.array_equal(old["accepted"], current["accepted"])),
                                "max_absolute_u_difference": float(np.max(np.abs(old["u"] - current["u"])) )})
    report = {"plan": plan, "dependency_provenance": manifest, "results": results,
              "paired_dependency_checks": comparisons,
              "baseline_verified": False, "improvement_verified": False, "goal_complete": False}
    (output / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({name: result["mean"] for name, result in results.items()}, indent=2))


if __name__ == "__main__":
    main()
