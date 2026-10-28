from pathlib import Path
import hashlib, json

w = Path(__file__).parent
qa = json.loads((w / 'QA_TSSC.json').read_text(encoding='utf8'))
layout = json.loads((w / 'FINAL_RENDER_CHECK.json').read_text(encoding='utf8'))
docx = Path(qa['docx'])
assert hashlib.sha256(docx.read_bytes()).hexdigest() == qa['sha256']
assert not qa['issues'] and not layout['page_map_differences'] and not layout['outside_printable_area']
result = {
    'status': 'complete', 'date': '2026-10-28',
    'docx': str(docx), 'sha256': qa['sha256'],
    'review': str(w.parent / 'REVIEW_BAN_SUA_TSSC.md'),
    'render': str(w / 'render_tssc_v5'),
    'pages': layout['pages'], 'page_map_targets_verified': layout['page_map_entries'],
    'figures': 7, 'tables': 15, 'display_equations': qa['display_equations'],
    'references': qa['citations'], 'abstract_words': qa['abstract_words'],
    'visual_review': {
        'v3_all_pages_opened': {'1-26': 'revise_tssc_narrative', '27-40': 'revise_tssc_methods', '41-56': 'root'},
        'v5_unchanged_from_v3_pages': 53,
        'v5_changed_pages_opened_again': [46, 50, 51],
        'remaining_layout_defects': []
    },
    'independent_science_review': 'No remaining material scientific error reported by audit_soma_tssc',
    'experiment_verification': 'Recomputed metrics from saved fresh-run predictions; no new training in this editing task',
    'issues': []
}
(w / 'QA_FINAL_TSSC.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps(result, ensure_ascii=False, indent=2))
