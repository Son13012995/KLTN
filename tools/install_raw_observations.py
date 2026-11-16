"""Install pinned Leeds observation text using only Python's standard library."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'docs/RAW_OBSERVATION_BUNDLE.json'
MANIFEST = 'RAW_OBSERVATIONS_MANIFEST.csv'
OBSERVATION = re.compile(r'research/duckworth-reproduction/raw/(?:objects\.json|text/vid[1-9][0-9]*/(?:label\.txt|(?:robot|skeleton)/[0-9]+\.txt))\Z')


def digest(stream):
    value = hashlib.sha256()
    for block in iter(lambda: stream.read(64 * 1024), b''):
        value.update(block)
    return value.hexdigest()


def safe_target(root, name):
    path = PurePosixPath(name)
    if (not OBSERVATION.fullmatch(name) or path.is_absolute()
            or '..' in path.parts or '\\' in name or ':' in name):
        raise ValueError('Unsafe observation path: ' + name)
    target = root.joinpath(*path.parts)
    # Reject even in-tree symlinks so installation never traverses a link.
    current = target
    while current != root:
        try:
            info = current.lstat()
        except FileNotFoundError:
            info = None
        if info is not None and (stat.S_ISLNK(info.st_mode)
                or getattr(info, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0)):
            raise ValueError('Destination contains a symlink or junction: ' + name)
        current = current.parent
    # The root is resolved once by install(); the strict path grammar excludes
    # dot/drive components and the walk above excludes every reparse point.
    if not target.is_relative_to(root):
        raise ValueError('Destination escapes root: ' + name)
    return target


def install(archive, root, check_only=False, spec_path=SPEC):
    """Verify everything first; install absent files exclusively, never overwrite."""
    archive, root = Path(archive), Path(root).resolve()
    spec = json.loads(Path(spec_path).read_text(encoding='utf-8'))
    with archive.open('rb') as stream:
        archive_hash = digest(stream)
    if archive_hash != spec['sha256'] or archive.stat().st_size != spec['bytes']:
        raise ValueError('Archive SHA-256 or size differs from the repository pin')
    installed = 0
    with ZipFile(archive) as zipped:
        entries = zipped.infolist()
        names = [item.filename for item in entries]
        if len(names) != len(set(names)) or len(names) != len(set(n.casefold() for n in names)):
            raise ValueError('Duplicate or case-colliding archive members')
        if MANIFEST not in names:
            raise ValueError('Missing embedded observation manifest')
        manifest_info = zipped.getinfo(MANIFEST)
        if manifest_info.file_size != spec['manifest']['bytes']:
            raise ValueError('Embedded manifest size mismatch')
        manifest_bytes = zipped.read(MANIFEST)
        if hashlib.sha256(manifest_bytes).hexdigest() != spec['manifest']['sha256']:
            raise ValueError('Embedded manifest SHA-256 mismatch')
        rows = list(csv.DictReader(io.StringIO(manifest_bytes.decode('utf-8'))))
        expected = {row['path']: row for row in rows}
        if len(expected) != len(rows) or len(rows) != spec['files']:
            raise ValueError('Duplicate manifest rows or unexpected file count')
        metadata_names = {MANIFEST}
        attribution = spec.get('attribution')
        if attribution:
            if attribution['path'] != 'RAW_OBSERVATIONS_ATTRIBUTION.txt':
                raise ValueError('Unexpected attribution document path')
            metadata_names.add(attribution['path'])
        if set(names) != set(expected) | metadata_names:
            raise ValueError('Archive members differ from the pinned manifest')
        if attribution:
            item = zipped.getinfo(attribution['path'])
            if item.file_size != attribution['bytes']:
                raise ValueError('Attribution document size mismatch')
            if hashlib.sha256(zipped.read(item)).hexdigest() != attribution['sha256']:
                raise ValueError('Attribution document SHA-256 mismatch')
        if sum(int(row['bytes']) for row in rows) != spec['uncompressed_bytes']:
            raise ValueError('Manifest total size mismatch')
        for item in entries:
            if stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG):
                raise ValueError('Only regular files are accepted: ' + item.filename)
            if item.flag_bits & 1:
                raise ValueError('Encrypted files are not accepted')
            if item.filename in metadata_names:
                continue
            target = safe_target(root, item.filename)
            row = expected[item.filename]
            if item.file_size != int(row['bytes']):
                raise ValueError('Member size mismatch: ' + item.filename)
            with zipped.open(item) as stream:
                if digest(stream) != row['sha256']:
                    raise ValueError('Member SHA-256 mismatch: ' + item.filename)
            if target.exists():
                if not target.is_file():
                    raise ValueError('Destination is not a file: ' + item.filename)
                with target.open('rb') as stream:
                    if digest(stream) != row['sha256']:
                        raise ValueError('Refusing to overwrite a different file: ' + item.filename)
        if not check_only:
            for row in rows:
                target = safe_target(root, row['path'])
                if target.exists():
                    with target.open('rb') as stream:
                        if digest(stream) != row['sha256']:
                            raise ValueError('Destination changed during installation: ' + row['path'])
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                safe_target(root, row['path'])
                # Exclusive creation also protects against concurrent file creation.
                with target.open('xb') as out, zipped.open(row['path']) as src:
                    shutil.copyfileobj(src, out)
                installed += 1
    return dict(status='verified' if check_only else 'installed', files=len(rows),
                installed=installed, archive_sha256=archive_hash, destination=str(root))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    try:
        print(json.dumps(install(args.archive, args.root, args.check_only), ensure_ascii=False))
    except (ValueError, OSError, BadZipFile, KeyError) as exc:
        parser.exit(1, str(exc) + '\n')


if __name__ == '__main__':
    main()
