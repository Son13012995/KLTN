"""Bundle registered local models, including the exports required by query."""
from pathlib import Path
import csv
import hashlib
import json
import sys
from zipfile import ZipFile, ZIP_STORED

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from project_layout import relocate


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def main():
    archive=ROOT.parent/'KLTN_ARTIFACTS_2026_11_15.zip'
    if archive.exists():
        raise FileExistsError('Pinned archive already exists; preserve its manifest and use the installer for the refactored layout')
    with (ROOT/'docs/DATA_MANIFEST.csv').open(encoding='utf-8-sig',newline='') as stream:
        rows=[r for r in csv.DictReader(stream) if r['tracked']=='False']
    records={r['path'].replace('\\','/'):dict(path=r['path'].replace('\\','/'),bytes=int(r['bytes']),sha256=r['sha256'],tracked='False',role='registered model') for r in rows}
    exported=json.loads((ROOT/'research/2026-10-05_trig-lda/outputs/export/manifest.json').read_text(encoding='utf-8-sig'))
    for item in exported['models']:
        name='research/2026-10-05_trig-lda/'+item['path'].replace('\\','/')
        records[name]=dict(path=name,bytes=(ROOT/name).stat().st_size,sha256=item['sha256'],tracked='False',role='registered exported query model')
    for name,item in records.items():
        if sha(ROOT/relocate(name))!=item['sha256']:
            raise ValueError('Registered model hash mismatch: '+name)
    manifest=ROOT/'docs/ARTIFACT_MANIFEST.csv'
    with manifest.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=['path','bytes','sha256','tracked','role']);writer.writeheader()
        writer.writerows(records[name] for name in sorted(records))
    archive=ROOT.parent/'KLTN_ARTIFACTS_2026_11_15.zip'
    if archive.exists():
        raise FileExistsError('Archive already exists; no overwrite: '+str(archive))
    with ZipFile(archive,'w',compression=ZIP_STORED) as z:
        for name in sorted(records):z.write(ROOT/relocate(name),name)
        z.write(manifest,'docs/ARTIFACT_MANIFEST.csv')
    old=json.loads((ROOT/'docs/LOCAL_ARTIFACT_BUNDLE.json').read_text(encoding='utf-8'))
    spec=dict(path=str(archive),sha256=sha(archive),bytes=archive.stat().st_size,files=len(records),
              artifact_manifest='docs/ARTIFACT_MANIFEST.csv',original_registered_models=len(rows),
              additional_exported_models=len(records)-len(rows),distribution='local only; remote publication pending approval',
              previous_bundle=old)
    (ROOT/'docs/LOCAL_ARTIFACT_BUNDLE.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(spec,ensure_ascii=False))


if __name__=='__main__':main()
