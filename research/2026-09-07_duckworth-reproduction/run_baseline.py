"""Build source graphlet features and run the supplied thesis's LSA condition."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from duckworth.features import extract_clip, extraction_signature, observation_files_sha256
from duckworth.learning import fit_lsa, score_clusters


def cached_clip(task):
    clip, objects, config, signature, cache = task
    path = ROOT / "raw" / "text" / clip
    content_hash = observation_files_sha256(path)
    file = cache / f"{clip}.json"
    item = _layout_json.loads(file.read_text(encoding="utf-8")) if file.exists() else None
    if item is None or item.get("observation_files_sha256") != content_hash:
        item = extract_clip(path, objects, config)
        item.update(clip_id=clip, extraction_signature=signature,
                    observation_files_sha256=content_hash)
        temporary = file.with_suffix(".tmp")
        temporary.write_text(json.dumps(item, indent=2) + "\n", encoding="utf-8")
        temporary.replace(file)
    if item["extraction_signature"] != signature:
        raise ValueError("Stale feature cache signature")
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "configs" / "author_2017.json")
    parser.add_argument("--limit", type=int, choices=range(1, 494), default=493, metavar="1..493")
    parser.add_argument("--features-only", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 17), default=1, metavar="1..16")
    args = parser.parse_args()
    config = _layout_json.loads(args.config.read_text(encoding="utf-8"))
    objects = _layout_json.loads((ROOT / "raw" / "objects.json").read_text(encoding="utf-8"))["objects"]
    signature = extraction_signature(config, objects)
    cache = ROOT / "cache" / config["name"] / signature[:16]
    cache.mkdir(parents=True, exist_ok=True)
    histograms, clip_ids, durations = [], [], []
    started = time.monotonic()
    tasks = [(f"vid{index}", objects, config, signature, cache) for index in range(1, args.limit + 1)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for index, item in enumerate(pool.map(cached_clip, tasks), 1):
            histograms.append(item["histogram"])
            clip_ids.append(item["clip_id"])
            durations.append(item["seconds"])
            if index % 10 == 0 or index == args.limit:
                print(f"Graphlets {index}/{args.limit}; {time.monotonic() - started:.1f}s", flush=True)
    words = sorted({word for histogram in histograms for word in histogram})
    columns = {word: index for index, word in enumerate(words)}
    counts = np.zeros((len(histograms), len(words)), dtype=np.int32)
    for row, histogram in enumerate(histograms):
        for word, frequency in histogram.items():
            counts[row, columns[word]] = frequency
    kept = np.count_nonzero(counts, axis=0) >= config["minimum_document_frequency"]
    output = ROOT / "outputs" / config["name"]
    if args.limit != 493:
        output = output / f"smoke_{args.limit}"
    output.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output / "features.npz", counts=counts, clip_ids=np.asarray(clip_ids), words=np.asarray(words))
    summary = {"config": config, "extraction_signature": signature, "clips": len(clip_ids),
               "raw_codebook_words": len(words), "filtered_codebook_words": int(kept.sum()),
               "source_target_raw_words": 20637, "source_target_filtered_words": 2876,
               "source_vocabulary_counts_match": len(words) == 20637 and int(kept.sum()) == 2876,
               "graphlet_occurrences": int(counts.sum()), "extraction_seconds_sum": sum(durations),
               "baseline_verified": False, "improvement_verified": False, "goal_complete": False}
    (output / "features_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)
    if args.features_only:
        return
    cohort = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text(encoding="utf-8"))
    labels = [cohort["clips"][clip]["ground_truth_for_scoring_only"]["label"] for clip in clip_ids]
    runs = []
    for seed in range(10):
        fitted = fit_lsa(counts, config, seed)
        score = score_clusters(labels, fitted)
        score["seed"] = seed
        runs.append(score)
        np.savez_compressed(output / f"lsa_seed_{seed}.npz", assignments=fitted["assignments"],
                            accepted=fitted["accepted"], singular_values=fitted["singular_values"])
        print(f"LSA seed {seed}: {score}", flush=True)
    means = {key: float(np.mean([run[key] for run in runs])) for key in runs[0] if key != "seed"}
    stds = {key: float(np.std([run[key] for run in runs])) for key in means}
    result = {"feature_summary": summary, "seeds": list(range(10)), "runs": runs,
              "mean": means, "std": stds, "baseline_verified": False,
              "verification_note": "Scoring does not resolve source/text configuration discrepancies",
              "improvement_verified": False, "goal_complete": False}
    (output / "lsa_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
