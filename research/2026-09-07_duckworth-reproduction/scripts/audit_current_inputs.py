"""Rehash every original pose/robot byte and reparse all scoring labels now."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extraction_signature, observation_files_sha256
from audit_leeds import parse_label


def read(path):
    return _layout_json.loads((ROOT / path).read_text())


def main():
    started = time.monotonic()
    config, objects = read("configs/author_2017.json"), read("raw/objects.json")["objects"]
    summary, inventory = read("outputs/author_2017/features_summary.json"), read("outputs/leeds_inventory.json")
    signature = extraction_signature(config, objects)
    if signature != summary["extraction_signature"]:
        raise ValueError("Frozen source implementation, objects or configuration changed")
    cache = ROOT / "cache" / config["name"] / signature[:16]
    file = ROOT / "outputs" / "author_2017" / "features.npz"
    with np.load(file) as saved:
        clips, words, counts = saved["clip_ids"].tolist(), saved["words"].tolist(), saved["counts"]
    if clips != [f"vid{i}" for i in range(1, 494)]:
        raise ValueError("Different original cohort")
    def verify(clip):
        path = ROOT / "raw" / "text" / clip
        record = read(cache / f"{clip}.json")
        digest = observation_files_sha256(path)
        if digest != record["observation_files_sha256"]:
            raise ValueError(f"Original observation bytes changed: {clip}")
        label = parse_label((path / "label.txt").read_bytes())
        if label != inventory["clips"][clip]["ground_truth_for_scoring_only"]:
            raise ValueError(f"Original scoring label changed: {clip}")
        frames = [len(list((path / kind).glob("*.txt"))) for kind in ("skeleton", "robot")]
        if frames != [record["frames"], record["frames"]]:
            raise ValueError("Current frame count differs from the frozen source")
        row = counts[int(clip[3:]) - 1]
        if {word: int(value) for word, value in zip(words, row, strict=True) if value} != record["histogram"]:
            raise ValueError("Frozen matrix differs from per-clip source histogram")
        return {"clip": clip, "frames": frames[0], "observation_sha256": digest, "label_sha256": label["sha256"]}
    records = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for number, record in enumerate(pool.map(verify, clips), 1):
            records.append(record)
            if number % 100 == 0:
                print(f"Current original byte audit {number}/493", flush=True)
    frames = sum(record["frames"] for record in records)
    if frames != 67486:
        raise ValueError("Different complete original frame inventory")
    output = {"created_utc": datetime.now(timezone.utc).isoformat(),
              "all_493_original_observation_digests_recomputed_now": True,
              "all_493_original_scoring_labels_reparsed_now": True,
              "frozen_source_matrix_matches_every_original_histogram": True,
              "frozen_source_extraction_signature_matches": True,
              "clips": 493, "paired_frames": frames, "current_text_files": 2 * frames + 493,
              "source_features_sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
              "source_extraction_signature": signature, "records": records,
              "seconds": time.monotonic() - started}
    (ROOT / "outputs" / "current_inputs_audit.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items() if key != "records"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
