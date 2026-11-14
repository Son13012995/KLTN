"""Fresh all-493 extraction from original bytes; never writes frozen source outputs."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import concurrent.futures as cf
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / "research/2026-09-07_duckworth-reproduction"
sys.path[:0] = [str(SOURCE / "src"), str(SOURCE / "scripts")]
from duckworth.features import extract_clip, extraction_signature, observation_files_sha256
from audit_leeds import parse_label

def one(task):
    clip, objects, config, cache = task
    path = SOURCE / "raw" / "text" / clip
    old = _layout_json.loads((cache / f"{clip}.json").read_text())
    digest = observation_files_sha256(path)
    assert digest == old["observation_files_sha256"], clip
    fresh = extract_clip(path, objects, config)
    assert fresh["histogram"] == old["histogram"], clip
    assert fresh["frames"] == old["frames"], clip
    return clip, fresh, digest, parse_label((path / "label.txt").read_bytes())

def main():
    out = ROOT / "outputs" / "original_rebuild"
    if (out / "audit.json").exists():
        raise RuntimeError("Preserve completed rebuild; choose a versioned study for another run")
    out.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    config = _layout_json.loads((SOURCE / "configs/author_2017.json").read_text())
    objects = _layout_json.loads((SOURCE / "raw/objects.json").read_text())["objects"]
    signature = extraction_signature(config, objects)
    summary = _layout_json.loads((SOURCE / "outputs/author_2017/features_summary.json").read_text())
    assert signature == summary["extraction_signature"]
    cache = SOURCE / "cache" / config["name"] / signature[:16]
    original = np.load(SOURCE / "outputs/author_2017/features.npz")
    clips, words, matrix = original["clip_ids"], original["words"], original["counts"]
    inventory = _layout_json.loads((SOURCE / "outputs/leeds_inventory.json").read_text())
    rebuilt = np.zeros_like(matrix)
    columns = {str(word): i for i, word in enumerate(words)}
    records = []
    with cf.ProcessPoolExecutor(max_workers=4) as pool:
        for i, (clip, item, digest, label) in enumerate(pool.map(one, [(str(c), objects, config, cache) for c in clips])):
            assert clip == clips[i]
            assert label == inventory["clips"][clip]["ground_truth_for_scoring_only"]
            for word, count in item["histogram"].items():
                rebuilt[i, columns[word]] = count
            records.append({"clip": clip, "frames": item["frames"], "observation_sha256": digest,
                            "label_sha256": label["sha256"], "seconds": item["seconds"]})
            if (i + 1) % 50 == 0:
                print(f"Fresh original extraction {i+1}/493 in {time.perf_counter()-start:.1f}s", flush=True)
    np.testing.assert_array_equal(rebuilt, matrix)
    np.savez_compressed(out / "features.npz", counts=rebuilt, words=words, clip_ids=clips)
    report = {"created_utc": datetime.now(timezone.utc).isoformat(), "clips": len(clips),
              "paired_frames": sum(r["frames"] for r in records), "all_original_bytes_rehashed": True,
              "all_graphlets_reextracted_without_feature_cache": True, "all_counts_exact": True,
              "all_labels_reparsed_and_exact": True, "extraction_signature": signature,
              "source_file_sha256": hashlib.sha256((SOURCE / "outputs/author_2017/features.npz").read_bytes()).hexdigest(),
              "fresh_file_sha256": hashlib.sha256((out / "features.npz").read_bytes()).hexdigest(),
              "workers": 4, "wall_seconds": time.perf_counter()-start, "records": records,
              "limit": "Exact match to local reimplementation cache, not proof of identity to unpublished author histograms"}
    (out / "audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k != "records"}), flush=True)

if __name__ == "__main__":
    main()
