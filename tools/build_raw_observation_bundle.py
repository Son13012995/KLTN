"""Build a byte-preserving supplementary raw-observation ZIP; never replace it."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = 'RAW_OBSERVATIONS_MANIFEST.csv'
ATTRIBUTION = 'RAW_OBSERVATIONS_ATTRIBUTION.txt'
ATTRIBUTION_BYTES = ('''Data attribution
Duckworth, Paul; Alomari, Muhannad; Cohn, Anthony G.
Mobile robot observing kitchen activities - University of Leeds
DOI: https://doi.org/10.5518/86
Record: https://archive.researchdata.leeds.ac.uk/235/
License: Creative Commons Attribution 4.0 International (CC BY 4.0)
https://creativecommons.org/licenses/by/4.0/

This package selects skeleton, robot and label text from the dataset.
The existing text bytes in the project are preserved without transformation.
objects.json contains the project's existing derived representation of 14
automatically learned object centroids; its source archive hash is recorded
inside that file. No raw video, credentials or author code are included.
Keep this attribution when redistributing the data.
Repository provenance: research/duckworth-reproduction/source_manifest.json
''').encode('utf-8')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build(root, archive, metadata):
    root, archive, metadata = Path(root), Path(archive), Path(metadata)
    if archive.exists() or metadata.exists():
        raise FileExistsError('Preserve the pinned ZIP/metadata; use a new output path to rebuild')
    raw = root / 'research/duckworth-reproduction/raw'
    records = []
    counts = {'robot': 0, 'skeleton': 0, 'label': 0, 'objects': 0}
    clips = set()
    for path in sorted((raw / 'text').rglob('*.txt')):
        relative = path.relative_to(raw / 'text')
        if not re.fullmatch(r'vid[1-9][0-9]*', relative.parts[0]):
            raise ValueError('Unexpected clip path: ' + str(path))
        role = 'label' if len(relative.parts) == 2 and relative.name == 'label.txt' else relative.parts[1]
        if role not in ('label', 'robot', 'skeleton'):
            raise ValueError('Unexpected observation path: ' + str(path))
        clips.add(relative.parts[0])
        counts[role] += 1
        records.append(dict(path=path.relative_to(root).as_posix(), role=role))
    path = raw / 'objects.json'
    counts['objects'] = 1
    records.append(dict(path=path.relative_to(root).as_posix(), role='objects'))
    if counts != {'robot': 67486, 'skeleton': 67486, 'label': 493, 'objects': 1} or len(clips) != 493:
        raise ValueError('Unexpected raw observation cohort: ' + str(counts))
    records.sort(key=lambda row: row['path'])
    # Fixed timestamps and ordering avoid dependence on local filesystem mtimes.
    created = False
    try:
        with ZipFile(archive, 'x', compression=ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zipped:
            created = True
            for index, row in enumerate(records, 1):
                info = ZipInfo(row['path'], date_time=(2026, 11, 15, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                # Observation files are small; hash exactly the bytes given to ZIP.
                data = (root / row['path']).read_bytes()
                row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
                zipped.writestr(info, data)
                if index % 10000 == 0:
                    print(json.dumps(dict(packaged=index, total=len(records))), flush=True)
            output = io.StringIO(newline='')
            writer = csv.DictWriter(output, fieldnames=['path', 'bytes', 'sha256', 'role'], lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
            manifest_bytes = output.getvalue().encode('utf-8')
            info = ZipInfo(MANIFEST, date_time=(2026, 11, 15, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            zipped.writestr(info, manifest_bytes)
            info = ZipInfo(ATTRIBUTION, date_time=(2026, 11, 15, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            zipped.writestr(info, ATTRIBUTION_BYTES)
    except BaseException:
        # Only this invocation's incomplete new archive may be removed.
        if created and archive.exists():
            archive.unlink()
        raise
    spec = dict(schema_version=1, archive=archive.name, sha256=sha(archive),
                bytes=archive.stat().st_size, files=len(records), clips=len(clips), counts=counts,
                uncompressed_bytes=sum(row['bytes'] for row in records),
                manifest=dict(path=MANIFEST, bytes=len(manifest_bytes),
                              sha256=hashlib.sha256(manifest_bytes).hexdigest()),
                attribution=dict(path=ATTRIBUTION, bytes=len(ATTRIBUTION_BYTES),
                                 sha256=hashlib.sha256(ATTRIBUTION_BYTES).hexdigest()),
                scope='Original skeleton/robot text, labels and derived 14 automatic object centroids; no video, credentials or author code',
                observation_text_bytes_modified=False,
                source=dict(title='Mobile robot observing kitchen activities – University of Leeds',
                            creators=['Duckworth, Paul', 'Alomari, Muhannad', 'Cohn, Anthony G.'],
                            doi='10.5518/86', record='https://archive.researchdata.leeds.ac.uk/235/',
                            archive='https://archive.researchdata.leeds.ac.uk/235/27/segmented_dataset.zip',
                            license='CC-BY-4.0', license_url='https://creativecommons.org/licenses/by/4.0/',
                            provenance='research/duckworth-reproduction/source_manifest.json',
                            changes='Subset of dataset: existing text bytes preserved; objects.json is the existing derived 14-centroid representation with source archive hash recorded inside it'),
                distribution='Local supplementary data bundle; publication handled separately')
    metadata.parent.mkdir(parents=True, exist_ok=True)
    with metadata.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
    return spec


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--archive', type=Path, default=ROOT.parent / 'KLTN_RAW_OBSERVATIONS_2026_11_15.zip')
    parser.add_argument('--metadata', type=Path, default=ROOT / 'docs/RAW_OBSERVATION_BUNDLE.json')
    args = parser.parse_args()
    print(json.dumps(build(args.root, args.archive, args.metadata), ensure_ascii=False))


if __name__ == '__main__':
    main()
