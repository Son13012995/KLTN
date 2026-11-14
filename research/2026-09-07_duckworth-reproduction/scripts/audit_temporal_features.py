"""Reconstruct temporal features independently from saved source occurrence intervals."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    return _layout_json.loads((ROOT / relative).read_text())


def rounded(weights, counts):
    integer = np.floor(weights).astype(np.int32)
    for word in range(len(counts)):
        missing = int(counts[word] - integer[word].sum())
        order = sorted(range(weights.shape[1]), key=lambda phase: (-(weights[word, phase] - integer[word, phase]), phase))
        integer[word, order[:missing]] += 1
    return integer.T.reshape(-1)


def main():
    output = ROOT / "outputs" / "global_temporal_graphlets_v4"
    plan = read(output / "plan.json")
    for relative, expected in plan["implementation_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Frozen temporal implementation changed: {relative}")
    if read("configs/temporal_v4.json") != plan["config"]:
        raise ValueError("Frozen temporal config changed")
    source_file = ROOT / "outputs" / "author_2017" / "features.npz"
    if hashlib.sha256(source_file.read_bytes()).hexdigest() != plan["source_features_sha256"]:
        raise ValueError("Original source input changed")
    with np.load(source_file) as source:
        clips, source_words, raw_counts = source["clip_ids"].tolist(), source["words"].tolist(), source["counts"]
    kept = np.count_nonzero(raw_counts, axis=0) >= plan["source_lda_config"]["minimum_document_frequency"]
    words = np.asarray(source_words)[kept].tolist()
    counts = raw_counts[:, kept]
    index = {word: position for position, word in enumerate(words)}
    config, bins = plan["config"], plan["config"]["phase_bins"]
    frames, occurrences, changed_temporal_clips = 0, 0, 0
    original_cache = ROOT / "cache" / plan["source_config"]["name"] / plan["source_extraction_signature"][:16]
    feature_file = output / "features.npz"
    with np.load(feature_file) as features:
        if features["clip_ids"].tolist() != clips or features["words"].tolist() != words or len(clips) != 493:
            raise ValueError("Changed cohort/word bank")
        np.testing.assert_array_equal(features["source"], counts)
        for row, clip in enumerate(clips):
            record, original = read(output / "cache" / f"{clip}.json"), read(original_cache / f"{clip}.json")
            if record["frames"] != original["frames"] or record["observation_files_sha256"] != original["observation_files_sha256"]:
                raise ValueError("Captured clock or input digest differs from the original")
            observed = Counter(word for word, start, end in record["occurrences"])
            if observed != original["histogram"] or dict(observed) != record["counts"]:
                raise ValueError("Changed original occurrences")
            frames += record["frames"]
            occurrences += len(record["occurrences"])
            selected = [item for item in record["occurrences"] if item[0] in index]
            permutation = np.random.RandomState(config["shuffle_seed"] + int(clip[3:])).permutation(len(selected))
            phase_arrays = []
            for shuffle in (False, True):
                phase = np.zeros((len(words), bins))
                for number, (word, start, end) in enumerate(selected):
                    if shuffle:
                        _, start, end = selected[permutation[number]]
                    if not 0 <= start <= end < record["frames"]:
                        raise ValueError("An interval was clipped or lies outside the original clock")
                    width = record["frames"] / bins
                    for slot in range(bins):
                        overlap = max(0., min(end + 1, (slot + 1) * width) - max(start, slot * width))
                        phase[index[word], slot] += overlap / (end + 1 - start)
                np.testing.assert_allclose(phase.sum(axis=1), counts[row], atol=1e-8)
                phase_arrays.append(phase)
            true, shuffled = phase_arrays
            np.testing.assert_allclose(true.sum(axis=0), shuffled.sum(axis=0), atol=1e-8)
            np.testing.assert_array_equal(rounded(true, counts[row]), features["phase4_only"][row])
            for profile, phase in (("static_phase4", true), ("static_phase4_shuffled", shuffled)):
                weights = np.column_stack([counts[row] * config["static_fraction"], phase * (1 - config["static_fraction"])])
                np.testing.assert_array_equal(rounded(weights, counts[row]), features[profile][row])
                np.testing.assert_array_equal(features[profile][row].reshape(bins + 1, -1).sum(axis=0), counts[row])
            changed_temporal_clips += int(not np.array_equal(features["static_phase4"][row], features["static_phase4_shuffled"][row]))
            if (row + 1) % 100 == 0:
                print(f"Independent temporal reconstruction {row + 1}/493", flush=True)
    result = {"all_493_source_histograms_and_clock_digests_match": True,
              "independent_interval_overlap_and_rounding_reconstruction_exact": True,
              "source_word_marginals_exact_all_profiles": True,
              "shuffle_word_and_fractional_phase_marginals_preserved": True,
              "clips_changed_by_time_shuffle_after_rounding": changed_temporal_clips,
              "frames": frames, "raw_graphlet_occurrences": occurrences,
              "features_sha256": hashlib.sha256(feature_file.read_bytes()).hexdigest(),
              "labels_read": False, "improvement_verified": False, "goal_complete": False}
    (output / "features_independent_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
