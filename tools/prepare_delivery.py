"""Prepare evidence and LaTeX fragments without modifying frozen studies.

Run with Python 3.12. LaTeX conversion requires pandoc on PATH or --pandoc.
This generates working material, not an approved submission PDF.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'report/content/markdown'
METADATA = ROOT / 'report/source/2026-10-29_pre-final'
RUNS = ['replay_20261113_193336_050429', 'replay_20261113_202230_817479',
        'fresh_20261113_202230_954667', 'fresh_20261113_202230_767931']


def write(relative, text):
    path = ROOT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for part in iter(lambda: stream.read(1024*1024), b''):
            h.update(part)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pandoc', default='pandoc')
    args = parser.parse_args()
    tracked = set(subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0'))
    required = set()
    summary = []
    for run_name in RUNS:
        run = ROOT / 'thesis_protocol/results' / run_name
        manifest = json.loads((run / 'run_manifest.json').read_text(encoding='utf-8-sig'))
        if manifest['status'] != 'passed':
            raise ValueError(run_name)
        evidence = ROOT / 'docs/evidence' / run_name
        evidence.mkdir(parents=True, exist_ok=True)
        for name in ['run_manifest.json','scores_initial.csv','scores_confirmation.csv',
                     'core_tests.log','fresh_runs.csv','fresh_summary.csv']:
            if (run/name).exists():
                shutil.copy2(run/name, evidence/name)
        summary.append(dict(run=run_name, status=manifest['status'],
                            new_fits=manifest['new_benchmark_fits'], seconds=manifest['seconds']))
        required.update(manifest.get('sources', {}))
    required.update(['thesis_protocol/requirements.txt','CHAY_THUC_NGHIEM.py'])
    manifest_rows = []
    for rel in sorted(required):
        rel = rel.replace('\\','/')
        p = ROOT / rel
        if not p.is_file():
            continue
        role = 'code' if p.suffix in ['.py','.txt'] else 'data_or_artifact'
        manifest_rows.append(dict(path=rel, role=role, bytes=p.stat().st_size,
                                  sha256=digest(p), tracked=rel in tracked,
                                  source='existing local frozen study',
                                  distribution='Git' if rel in tracked else 'local only; supply via approved artifact source'))
    out = ROOT / 'docs/DATA_MANIFEST.csv'
    with out.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(manifest_rows[0]));writer.writeheader();writer.writerows(manifest_rows)
    write('docs/evidence/verification_summary.json',json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    references = {}
    for filename in ['bibliography_review.json','bibliography_additions.json']:
        data = json.loads((METADATA/filename).read_text(encoding='utf-8-sig'))
        if isinstance(data,dict):
            references.update({k:v for k,v in data.items() if isinstance(v,dict) and 'text' in v})
    write('references/catalogue.json',json.dumps(references,ensure_ascii=False,indent=2)+'\n')
    bib=[]
    for key, value in references.items():
        original=value['text'].replace('&',r'\&').replace('%',r'\%')
        match = re.match(r'^(.*?)[‘“](.*?)[’”](.*)$', original)
        if not match:
            raise ValueError('Cannot parse reviewed citation: '+key)
        authors,title,note=match.groups()
        authors=authors.rstrip(' ,').replace(', and ', ', ').replace(' and ', ', ')
        authors=' and '.join(authors.split(', '))
        year = re.search(r'(?:19|20)\d{2}', note)
        if not year:
            raise ValueError('Missing year: '+key)
        title=title.rstrip(',.')
        bib.append('@misc{'+key+',\n  author = {'+authors+'},\n  title = {{'+title+'}},\n  year = {'+year.group()+'},\n  note = {'+note.strip(' ,.')+'},\n  url = {'+value['url']+'}\n}')
    write('report/content/references.bib','% Metadata transcribed from the reviewed local bibliography; verify against originals before submission.\n'+'\n\n'.join(bib)+'\n')
    used=set(); converted=[]; provenance=[]
    for i in range(1,6):
        source=BASE/f'chuong{i}.md'; text=source.read_text(encoding='utf-8-sig')
        text=re.sub(r'^(#{1,6})\s+(?:Chương\s+\d+\s+|\d+(?:\.\d+)*\s+)',r'\1 ',text,flags=re.M)
        text='\n'.join(line.rstrip() for line in text.splitlines())+'\n'
        used.update(re.findall(r'@([A-Za-z0-9_-]+)',text))
        # Convert existing figure markers to actual assets, retaining original captions.
        def figure(match):
            key=match.group(1);caption=match.group(2)
            image=ROOT/'report/content/figures'/f'{key}.png'
            if not image.exists():
                raise FileNotFoundError(image)
            target=ROOT/'report/content/figures'/image.name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(image,target) if image.resolve()!=target.resolve() else None
            return f'![{caption}](figures/{image.name}){{#fig:{key}}}'
        text=re.sub(r'\[FIG:([\w-]+)\]\s*\n\s*(Hình[^\n]+)',figure,text)
        md=ROOT/'report/content/markdown'/source.name;md.parent.mkdir(parents=True,exist_ok=True);md.write_text(text,encoding='utf-8')
        target=ROOT/'report/content/chapters'/f'chuong{i}.tex';target.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run([args.pandoc,str(md),'-f','markdown+tex_math_dollars','-t','latex',
                        '--natbib','--syntax-highlighting=idiomatic','--top-level-division=chapter','-o',str(target)],check=True)
        converted.append(target.name)
        provenance.append(dict(source=str(source.relative_to(ROOT)),sha256=digest(source),output=str(target.relative_to(ROOT))))
    write('report/content/conversion_manifest.json',json.dumps(dict(chapters=provenance,
         missing_citation_keys=sorted(used-references.keys()), status='uncompiled_fragments'),ensure_ascii=False,indent=2)+'\n')
    missing=sorted(used-references.keys())
    print(json.dumps(dict(converted=converted, references=len(references),missing_citation_keys=missing,
                         manifest_files=len(manifest_rows),local_only=sum(not r['tracked'] for r in manifest_rows)),ensure_ascii=False))


if __name__=='__main__':
    main()
