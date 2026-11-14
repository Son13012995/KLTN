"""Install the pinned model archive without unpickling or overwriting existing files."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from project_layout import relocate


def digest(stream):
    value = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b''):
        value.update(block)
    return value.hexdigest()


def install(archive, root, check_only=False):
    root = root.resolve()
    spec = json.loads((ROOT / 'docs/LOCAL_ARTIFACT_BUNDLE.json').read_text(encoding='utf-8'))
    with archive.open('rb') as stream:
        archive_hash=digest(stream)
    if archive_hash != spec['sha256']:
        previous=spec.get('previous_bundle',{})
        if archive_hash != previous.get('sha256'):
            raise ValueError('Archive SHA-256 does not match the pinned manifest')
        spec=previous
    manifest_name=spec.get('artifact_manifest','docs/DATA_MANIFEST.csv')
    with (ROOT / manifest_name).open(encoding='utf-8-sig', newline='') as stream:
        expected = {r['path'].replace('\\', '/'): r for r in csv.DictReader(stream) if r['tracked'] == 'False'}
    installed = 0
    with ZipFile(archive) as z:
        entries = z.infolist()
        names = [item.filename for item in entries]
        if len(names) != len(set(names)) or set(names) != set(expected) | {manifest_name}:
            raise ValueError('Archive members differ from the pinned manifest')
        embedded=list(csv.DictReader(z.read(manifest_name).decode('utf-8-sig').splitlines()))
        original=list(csv.DictReader((ROOT/manifest_name).read_text(encoding='utf-8-sig').splitlines()))
        if embedded != original:
            raise ValueError('Embedded manifest differs from repository manifest')
        entries=[item for item in entries if item.filename != manifest_name]
        # Validate all members and conflicts before the first destination write.
        for item in entries:
            name = item.filename
            path = PurePosixPath(name)
            target = (root / relocate(name)).resolve()
            if path.is_absolute() or '..' in path.parts or '\\' in name or ':' in name or not target.is_relative_to(root):
                raise ValueError('Unsafe archive path')
            if (item.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError('Symlinks are not accepted')
            row = expected[name]
            if item.file_size != int(row['bytes']):
                raise ValueError('Member size mismatch: ' + name)
            with z.open(item) as stream:
                if digest(stream) != row['sha256']:
                    raise ValueError('Member hash mismatch: ' + name)
            if target.exists():
                if not target.is_file():
                    raise ValueError('Destination is not a file: ' + name)
                with target.open('rb') as stream:
                    if digest(stream) != row['sha256']:
                        raise ValueError('Refusing to overwrite a different file: ' + name)
        if not check_only:
            for item in entries:
                target = root / relocate(item.filename)
                if target.exists():
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                # Exclusive creation avoids silently replacing a concurrent file.
                try:
                    with target.open('xb') as out, z.open(item) as src:
                        shutil.copyfileobj(src, out)
                except FileExistsError:
                    raise ValueError('Destination changed during installation: ' + item.filename)
                installed += 1
    return dict(status='verified' if check_only else 'installed', files=len(expected), installed=installed,
                archive_sha256=spec['sha256'], destination=str(root), unpickled=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    try:
        print(json.dumps(install(args.archive, args.root, args.check_only), ensure_ascii=False))
    except (ValueError, OSError) as exc:
        parser.exit(1, str(exc) + '\n')


if __name__ == '__main__':
    main()
