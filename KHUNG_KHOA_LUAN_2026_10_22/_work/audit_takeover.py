"""Read existing evidence; write this takeover audit only. Never fit or rescore outputs."""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
import csv
import hashlib
import json
import re

BASE = Path(__file__).resolve().parents[1]
WORK = BASE.parent
STUDY = WORK / 'graph_topic_duration_study'
OUT = STUDY / 'outputs/v1'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(2**20), b''):
            h.update(block)
    return h.hexdigest()

def check(path, expected):
    item = {'path': str(path.relative_to(WORK)), 'exists': path.is_file(), 'expected': expected}
    if item['exists']:
        item['actual'] = sha(path)
        item['matches'] = item['actual'] == expected
        if not item['matches'] and path.suffix in {'.py', '.md', '.json', '.csv'}:
            raw = path.read_bytes()
            item['matches_after_lf_normalization'] = hashlib.sha256(raw.replace(b'\r\n', b'\n')).hexdigest() == expected
            item['matches_after_crlf_normalization'] = hashlib.sha256(raw.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')).hexdigest() == expected
    return item

audit = {'date_local': '2026-10-25', 'scope': 'Read-only audit of existing evidence, not a fresh model reproduction.'}
reg = read(OUT / 'registration.json')
audit['registration'] = [check(WORK / name, digest) for name, digest in reg['files'].items()]
audit['historical_environment'] = reg['environment']
prep = read(OUT / 'preparation.json')
audit['prepared'] = check(OUT / 'prepared.joblib', prep['sha256'])
audit['interval_caches'] = [check(WORK / 'duckworth_reproduction/outputs/global_temporal_graphlets_v4/cache' / (clip + '.json'), digest) for clip, digest in prep['cache_hashes'].items()]

export = read(STUDY / 'outputs/export/manifest.json')
audit['export_models'] = [check(STUDY / model['path'], model['sha256']) for model in export['models']]
groups = []
group_files = []
for name in ['training_complete.json', 'robustness_complete.json']:
    complete = read(OUT / name)
    for rel, digest in complete['fit_hashes'].items():
        path = OUT / rel
        groups.append(check(path, digest))
        if path.is_file():
            fit = read(path)
            for relfile, expected in fit['files'].items():
                group_files.append(check(path.parent / relfile, expected))
audit['fit_groups'] = groups
audit['fit_artifacts'] = group_files

delivery = read(STUDY / 'outputs/delivery_verification.json')
delivery_checks = []
for name, digest in delivery['sources'].items():
    if name.startswith(('export/', 'convergence/')):
        path = STUDY / 'outputs' / name
    elif name.startswith('topic_results.'):
        path = STUDY / 'assets' / name
    elif name == 'gt_report.py':
        path = STUDY / name
    else:
        path = OUT / name
    delivery_checks.append(check(path, digest))
audit['delivery_sources'] = delivery_checks
audit['delivery_documents'] = [check(WORK / name, digest) for name, digest in delivery['documents'].items()]

meta = read(WORK / 'v7_pre2018_validation/outputs/v1/metadata.json')
labels = []
for item in meta:
    lines = (WORK / 'duckworth_reproduction/raw/text' / item['clip_id'] / 'label.txt').read_text(encoding='utf-8-sig').splitlines()
    assert lines[0].strip() == item['recording']
    labels.append(lines[1].strip())
audit['dataset'] = {'clips': len(meta), 'recordings': len({m['recording'] for m in meta}),
                    'days': dict(sorted(Counter(m['day'] for m in meta).items())),
                    'classes': dict(sorted(Counter(labels).items()))}
splits = read(OUT / 'splits.json')
split_checks = []
for split in splits:
    if split['name'] == 'full':
        continue
    train, test = split['train'], split['test']
    split_checks.append({'name': split['name'], 'train': len(train), 'test': len(test),
                         'clip_intersection': len(set(train) & set(test)),
                         'recording_intersection': len({meta[i]['recording'] for i in train} & {meta[i]['recording'] for i in test}),
                         'train_days': sorted({meta[i]['day'] for i in train}),
                         'test_days': sorted({meta[i]['day'] for i in test})})
audit['splits'] = split_checks

audit['scores'] = {}
max_error = 0.
for block in ['initial', 'confirmation']:
    with (OUT / (block + '_runs.csv')).open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    result = read(OUT / (block + '_evaluation.json'))['summary']
    recomputed = {}
    for method, expected in result.items():
        mr = [r for r in rows if r['method'] == method]
        stats = {}
        for cohort in ['full', 'day']:
            if cohort not in expected:
                continue
            cr = [r for r in mr if (r['split'] == 'full') == (cohort == 'full')]
            per_day = defaultdict(list)
            for row in cr:
                per_day[row['split']].append(float(row['v']))
            value = mean(mean(values) for values in per_day.values())
            max_error = max(max_error, abs(value - expected[cohort]['v']))
            seeds = sorted({int(r['seed']) for r in cr})
            assert len(seeds) == expected[cohort]['seed_count']
            stats[cohort] = {'v': value, 'seeds': seeds, 'day_counts': {k: len(v) for k, v in per_day.items()}}
        recomputed[method] = stats
    audit['scores'][block] = recomputed
audit['max_score_mean_error'] = max_error

from pypdf import PdfReader
pdfs = []
for path in (WORK / 'Part 3').glob('*.pdf'):
    reader = PdfReader(path)
    size = [float(v) for v in reader.pages[0].mediabox[2:]]
    body_start = bibliography_start = None
    chapter_starts = []
    for index, page in enumerate(reader.pages):
        text = page.extract_text() or ''
        if re.match(r'\s*Chương\s+[1-5][.\s]', text):
            chapter_starts.append({'pdf_page': index + 1, 'heading': text.splitlines()[:2]})
            if body_start is None:
                body_start = index + 1
        if re.match(r'\s*Tài liệu tham khảo\s', text):
            bibliography_start = index + 1
            break
    pdfs.append({'file': path.name, 'total_pages': len(reader.pages), 'size_points': size,
                 'body_pdf_first_page': body_start, 'references_pdf_first_page': bibliography_start,
                 'body_pages': bibliography_start - body_start, 'chapter_starts': chapter_starts})
audit['reference_pdfs'] = pdfs

html = (BASE / 'BAN_DOC_DE_CUONG.html').read_text(encoding='utf-8')
match = re.search(r'const DOCS=(.*?);\s*\n', html)
docs = json.loads(match.group(1))
audit['html_viewer'] = {'embedded_documents': [{'id': d['id'], 'file': d['file']} for d in docs],
                        'notes_file_embedded': any(d['file'] == 'GHI_CHU_DUYET_TRIG_LDA.md' for d in docs),
                        'notes_use_local_storage': 'localStorage.getItem' in html}

sections = ['registration', 'interval_caches', 'export_models', 'fit_groups', 'fit_artifacts', 'delivery_sources', 'delivery_documents']
audit['check_summary'] = {key: {'checked': len(audit[key]), 'matched': sum(x.get('matches', False) for x in audit[key]),
                               'missing': sum(not x['exists'] for x in audit[key])} for key in sections}
audit['unmatched'] = [x for key in sections for x in audit[key] if not x.get('matches')]
target = BASE / '_work/takeover_audit_2026_10_25.json'
target.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'summary': audit['check_summary'], 'prepared': audit['prepared'],
                  'score_mean_max_error': max_error, 'dataset': audit['dataset'],
                  'pdfs': pdfs, 'unmatched': audit['unmatched'][:18], 'unmatched_total': len(audit['unmatched'])}, ensure_ascii=False, indent=2))
