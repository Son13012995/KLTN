"""Second pass: parse first-party source/structured text after byte-read audit."""
from pathlib import Path
from collections import Counter
import ast, csv, json, os, re

ROOT = Path('D:/KLTN')
OUT = Path(__file__).resolve().parent / 'takeover_structured_audit.json'
PRUNE = {'node_modules', '__pycache__', '_runtime', 'vendor', 'reference', 'python_deps', 'dist', '.git', 'cad120_investigation_20261012'}
TEXT = {'.py', '.md', '.rst', '.js', '.mjs', '.jsx', '.ts', '.tsx', '.ps1', '.sh', '.html', '.css', '.toml', '.yaml', '.yml', '.ini', '.cfg', '.log', '.xml', '.tex', '.json', '.jsonl', '.csv', '.tsv'}
counts = Counter()
issues = []
missing = []

for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in PRUNE and not d.startswith('.venv') and not d.startswith('.chart-data-')]
    for name in files:
        p = Path(base) / name
        ext = p.suffix.lower()
        if ext not in TEXT:
            continue
        rel = str(p.relative_to(ROOT))
        try:
            data = p.read_bytes()
            try:
                value = data.decode('utf-8-sig')
            except UnicodeDecodeError:
                value = data.decode('cp1252')
                counts['non_utf8'] += 1
            counts['text_read'] += 1
            counts['text_bytes'] += len(data)
            if ext == '.py':
                try:
                    ast.parse(value, filename=rel)
                    counts['python_parsed'] += 1
                except SyntaxError as exc:
                    issues.append({'path': rel, 'kind': 'python_syntax', 'detail': f'{exc.lineno}: {exc.msg}'})
            elif ext == '.json':
                json.loads(value)
                counts['json_parsed'] += 1
            elif ext == '.jsonl':
                for i, line in enumerate(value.splitlines(), 1):
                    if line.strip():
                        json.loads(line)
                        counts['jsonl_rows'] += 1
            elif ext in {'.csv', '.tsv'}:
                rows = csv.reader(value.splitlines(), delimiter=',' if ext == '.csv' else '\t', strict=True)
                counts['delimited_rows'] += sum(1 for _ in rows)
            elif ext == '.md':
                counts['markdown_read'] += 1
                for target in re.findall(r'\]\(([^)]+)\)', value):
                    target = target.split('#', 1)[0].strip('<>')
                    if not target or '://' in target or target.startswith(('mailto:', 'data:')):
                        continue
                    target = target.split('?', 1)[0]
                    if not (p.parent / target).exists():
                        missing.append({'doc': rel, 'target': target})
        except Exception as exc:
            issues.append({'path': rel, 'kind': type(exc).__name__, 'detail': str(exc)[:300]})

report = {'scope': 'Second pass for source, markdown, JSON/JSONL, CSV/TSV and other structured text. Raw .txt/.plt and binary files were byte-read or archive-checked in takeover_file_audit.json; the false utf8-sig errors there are entirely due to a checker typo.',
          'counts': dict(counts), 'issue_count': len(issues), 'issues': issues,
          'missing_markdown_links_count': len(missing), 'missing_markdown_links': missing}
OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'counts': report['counts'], 'issue_count': len(issues), 'issues': issues[:25], 'missing_link_count': len(missing), 'missing_links': missing[:25]}, ensure_ascii=False, indent=2))
