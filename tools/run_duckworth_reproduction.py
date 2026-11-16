"""Re-extract graphlets from raw observations and fit the source-condition Gibbs control.

This invokes the project's Python 3 reproduction, not the original Python 2/ROS
program. Frozen features are opened only after extraction, for verification.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / 'research/duckworth-reproduction'
for key in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
    os.environ[key] = '1'
sys.path[:0] = [str(ROOT), str(STUDY), str(STUDY / 'src')]


def extract_one(task):
    from duckworth.features import extract_clip, observation_files_sha256
    clip, config, objects, output = task
    folder = STUDY / 'raw/text' / clip
    item = extract_clip(folder, objects, config)
    item.update(clip_id=clip, raw_observations_sha256=observation_files_sha256(folder))
    (Path(output) / 'clips' / (clip + '.json')).write_text(json.dumps(item, indent=2) + '\n', encoding='utf-8')
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clips', default='all', help='all or comma-separated clip IDs such as vid1,vid2')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--seed', type=int, default=1)
    parser.add_argument('--output', type=Path, help='New directory; refuses to overwrite')
    parser.add_argument('--extract-only', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.workers <= 32 or not 0 <= args.seed < 2**32:
        parser.error('workers must be 1..32 and seed must be 0..2**32-1')
    ids = [f'vid{i}' for i in range(1, 494)] if args.clips == 'all' else args.clips.split(',')
    valid = {f'vid{i}' for i in range(1, 494)}
    if len(set(ids)) != len(ids) or set(ids) - valid:
        parser.error('Clip IDs must be unique members of vid1..vid493')
    if args.clips != 'all' and not args.extract_only:
        parser.error('A subset is only a feature demo; use --extract-only or --clips all')
    missing = [str(STUDY / 'raw/text' / clip / kind) for clip in ids
               for kind in ('skeleton', 'robot') if not (STUDY / 'raw/text' / clip / kind).is_dir()]
    if missing:
        parser.error('Missing raw observations. Install the raw ZIP with tools/install_raw_observations.py. First missing: ' + missing[0])
    output = args.output or ROOT / 'thesis_protocol/results' / ('duckworth_raw_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / 'clips').mkdir()
    started = time.monotonic()
    result = dict(status='running', output=str(output), clips_requested=ids, workers=args.workers,
                  seed=args.seed, implementation='Python 3 reproduction of Duckworth source conditions',
                  cached_feature_reuse=False, original_frozen_outputs_overwritten=False,
                  new_benchmark_fits=0, source_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    result['environment'] = dict(python=sys.version, packages={name: version(name) for name in
                                ['numpy', 'scipy', 'scikit-learn', 'lda', 'igraph']})
    result['source_hashes'] = {name: hashlib.sha256((STUDY / name).read_bytes()).hexdigest() for name in
                              ['run_lda_control.py', 'src/duckworth/features.py', 'src/duckworth/learning.py',
                               'configs/author_2017.json', 'configs/lda_control.json', 'raw/objects.json']}

    def save():
        result['seconds'] = time.monotonic() - started
        (output / 'run_manifest.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    save()
    try:
        import numpy as np
        from duckworth.features import extraction_signature
        from duckworth.learning import score_clusters
        from run_lda_control import fit_lda
        config = json.loads((STUDY / 'configs/author_2017.json').read_text())
        result['extraction_config'] = config
        objects = json.loads((STUDY / 'raw/objects.json').read_text())['objects']
        result['extraction_signature'] = extraction_signature(config, objects)
        tasks = [(clip, config, objects, str(output)) for clip in ids]
        items = []
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for item in pool.map(extract_one, tasks):
                items.append(item)
                if len(items) % 10 == 0 or len(items) == len(ids):
                    result['fresh_clips'] = len(items)
                    save()
                    print(f'Fresh extraction {len(items)}/{len(ids)}', flush=True)
        words = sorted({word for item in items for word in item['histogram']})
        columns = {word: i for i, word in enumerate(words)}
        counts = np.zeros((len(ids), len(words)), dtype=np.int32)
        for row, item in enumerate(items):
            for word, frequency in item['histogram'].items():
                counts[row, columns[word]] = frequency
        # Frozen data is comparison evidence only, never the extractor's input.
        with np.load(STUDY / 'outputs/author_2017/features.npz') as frozen:
            lookup = {str(clip): i for i, clip in enumerate(frozen['clip_ids'])}
            for item in items:
                expected = {str(word): int(count) for word, count in zip(frozen['words'], frozen['counts'][lookup[item['clip_id']]]) if count}
                if item['histogram'] != expected:
                    raise ValueError('Fresh histogram differs from registered features: ' + item['clip_id'])
        np.savez_compressed(output / 'fresh_features.npz', counts=counts, clip_ids=np.asarray(ids), words=np.asarray(words))
        result.update(frames=sum(item['frames'] for item in items), matrix_shape=list(counts.shape),
                      fresh_histograms_exact_registered=True, extraction_seconds=time.monotonic() - started)
        if not args.extract_only:
            config = json.loads((STUDY / 'configs/lda_control.json').read_text())
            result['gibbs_config'] = config
            fit = fit_lda(counts, config, args.seed)
            kept = np.count_nonzero(counts, axis=0) >= config['minimum_document_frequency']
            assert int(kept.sum()) == fit['kept_words'] == fit['topic_words'].shape[1]
            np.savez_compressed(output / 'gibbs_model.npz',
                                **{key: fit[key] for key in ['assignments', 'accepted', 'document_topics', 'topic_words', 'log_likelihood']},
                                clip_ids=np.asarray(ids), kept_word_mask=kept, words=np.asarray(words)[kept])
            result['kept_words'] = int(kept.sum())
            inventory = json.loads((STUDY / 'outputs/leeds_inventory.json').read_text())
            labels = [inventory['clips'][clip]['ground_truth_for_scoring_only']['label'] for clip in ids]
            result.update(new_benchmark_fits=1, source_threshold_score=score_clusters(labels, fit),
                          all_clip_diagnostic=score_clusters(labels, dict(fit, accepted=np.ones(len(ids), dtype=bool))))
        result['status'] = 'passed'
        save()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        result.update(status='failed', error=repr(exc))
        save()
        raise


if __name__ == '__main__':
    raise SystemExit(main())
