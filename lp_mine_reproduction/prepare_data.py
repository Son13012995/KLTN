from __future__ import annotations

import hashlib
import shutil
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "Geolife Trajectories 1.3.zip"
RAW_DIR = ROOT / "raw"
DATA_DIR = RAW_DIR / "Geolife Trajectories 1.3" / "Data"
URL = (
    "https://download.microsoft.com/download/f/4/8/"
    "f4894aa5-fdbc-481e-9285-d5f8c4c4f039/Geolife%20Trajectories%201.3.zip"
)
EXPECTED_SHA256 = "1107c5ac064d0a23c8d021a8736a77e53abc75b227062e6260342c6a8d86bdb6"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if not ARCHIVE.exists():
        print(f"Downloading official GeoLife archive to {ARCHIVE}")
        with urllib.request.urlopen(URL) as response, ARCHIVE.open("wb") as output:
            shutil.copyfileobj(response, output)

    actual = sha256(ARCHIVE)
    if actual != EXPECTED_SHA256:
        raise SystemExit(f"SHA256 mismatch: expected {EXPECTED_SHA256}, got {actual}")
    print(f"SHA256 verified: {actual}")

    if DATA_DIR.exists():
        with zipfile.ZipFile(ARCHIVE) as archive:
            for entry in archive.infolist():
                if entry.is_dir():
                    continue
                target = RAW_DIR / entry.filename
                if not target.is_file() or target.stat().st_size != entry.file_size:
                    raise SystemExit(f"Extracted dataset is incomplete: {target}")
        print(f"Archive verified; extracted member inventory complete: {DATA_DIR}")
        return 0

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Extracting to {RAW_DIR}")
    with zipfile.ZipFile(ARCHIVE) as archive:
        for entry in archive.infolist():
            target = (RAW_DIR / entry.filename).resolve()
            if not target.is_relative_to(RAW_DIR.resolve()):
                raise SystemExit(f"Archive member escapes raw directory: {entry.filename}")
        archive.extractall(RAW_DIR)

    if not DATA_DIR.exists():
        raise SystemExit(f"Extraction completed but expected data directory is missing: {DATA_DIR}")
    print(f"Dataset ready: {DATA_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

