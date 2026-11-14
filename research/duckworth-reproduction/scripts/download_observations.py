"""Recover all original pose/robot text, using a cached seekable HTTP file."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
import zipfile
import zlib

import aiohttp
from fsspec.implementations.http import HTTPFileSystem
from fsspec.caching import BlockCache

from audit_leeds import ARCHIVE_BYTES, ETAG, ROOT, URL, inventory


async def check_range(session, context, params):
    response = params.response
    if response.status != 206 or response.headers.get("ETag", "").strip('"') != ETAG:
        response.close()
        raise ValueError(f"Archive response mismatch: status={response.status}, "
                         f"etag={response.headers.get('ETag')}, range={response.headers.get('Content-Range')}")
    if not response.headers.get("Content-Range", "").endswith(f"/{ARCHIVE_BYTES}"):
        response.close()
        raise ValueError("Archive length changed")


def recover(archive, limit):
    infos = archive.infolist()
    clips, _, fingerprint = inventory(infos)
    recorded = _layout_json.loads((ROOT / "outputs" / "leeds_inventory.json").read_text(encoding="utf-8"))
    if fingerprint != recorded["archive_index_sha256"]:
        raise ValueError("Archive directory differs from previously audited original data")
    info_map = {item.filename: item for item in infos}
    ordered = sorted(clips, key=lambda clip: int(clip[3:]))[:limit]
    counters = Counter()
    details = {}
    started = time.monotonic()
    for index, clip in enumerate(ordered):
        item = clips[clip]
        members = [("label.txt", item["label"][0])]
        for kind in ("robot", "skeleton"):
            members.extend((f"{kind}/{Path(name).name}", name) for name in item[kind].values())
        members.sort(key=lambda pair: info_map[pair[1]].header_offset)
        digest = hashlib.sha256()
        for relative, name in members:
            destination = ROOT / "raw" / "text" / clip / relative
            info = info_map[name]
            data = destination.read_bytes() if destination.exists() else None
            if data is None or len(data) != info.file_size or zlib.crc32(data) != info.CRC:
                for attempt in range(4):
                    try:
                        data = archive.read(name)
                        break
                    except (aiohttp.ClientError, TimeoutError):
                        if attempt == 3:
                            raise
                        time.sleep(2**attempt)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
                counters["downloaded_files"] += 1
            else:
                counters["reused_files"] += 1
            digest.update(relative.encode("ascii") + b"\0" + hashlib.sha256(data).digest())
            counters["verified_files"] += 1
            counters["uncompressed_text_bytes"] += len(data)
        details[clip] = {"files_verified": len(members), "skeleton_frames": len(item["skeleton"]),
                         "robot_frames": len(item["robot"]), "contents_sha256": digest.hexdigest()}
        if (index + 1) % 10 == 0 or index + 1 == len(ordered):
            print(f"Recovered {index + 1}/{len(ordered)} clips; {counters['verified_files']} files; "
                  f"{time.monotonic() - started:.1f}s", flush=True)
            result = {"archive_index_sha256": fingerprint, "source_url": URL, "etag": ETAG,
                      "updated_utc": datetime.now(timezone.utc).isoformat(), "clips": details,
                      "counters": dict(counters), "all_493_clip_contents_acquired": len(details) == 493,
                      "baseline_verified": False, "goal_complete": False}
            (ROOT / "outputs" / "observation_acquisition.json").write_text(
                json.dumps(result, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, choices=range(1, 494), default=493, metavar="1..493")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if args.archive:
        with zipfile.ZipFile(args.archive) as archive:
            recover(archive, args.limit)
    else:
        trace = aiohttp.TraceConfig()
        trace.on_request_end.append(check_range)
        fs = HTTPFileSystem(client_kwargs={"trace_configs": [trace],
                            "timeout": aiohttp.ClientTimeout(total=None, connect=15, sock_read=60)})
        with fs.open(URL, size=ARCHIVE_BYTES, block_size=1024**2, cache_type="blockcache",
                     cache_options={"maxblocks": 32}) as remote:
            # This repository rejects an upper byte bound beyond EOF instead of
            # truncating the final cache block. Keep fsspec's cache, clamp its fetch.
            remote.cache = BlockCache(1024**2, lambda start, end: remote._fetch_range(
                                     start, min(end, ARCHIVE_BYTES)), ARCHIVE_BYTES, maxblocks=32)
            with zipfile.ZipFile(remote) as archive:
                recover(archive, args.limit)


if __name__ == "__main__":
    main()
