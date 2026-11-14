"""Audit the original Leeds release without fetching its RGB frames."""

import argparse
from collections import Counter
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
URL = "https://archive.researchdata.leeds.ac.uk/235/27/segmented_dataset.zip"
ETAG = "8d1fa50f0300e2046eb7f9be8b1d4049"
ARCHIVE_BYTES = 6085295848


def validate_partial_response(response, *args, **kwargs):
    match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", response.headers.get("Content-Range", ""))
    etag = response.headers.get("ETag", "").strip('"')
    if response.status_code != 206 or not match:
        response.close()
        raise ValueError("Archive server did not return an HTTP byte range")
    start, end, total = map(int, match.groups())
    if total != ARCHIVE_BYTES or etag != ETAG or end < start or end - start + 1 > 64 * 1024**2:
        response.close()
        raise ValueError("Archive identity or requested range budget changed")
    return response


def clip_member(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError(f"Unsafe archive member: {name}")
    matches = [i for i, part in enumerate(path.parts) if re.fullmatch(r"vid[1-9]\d*", part)]
    if len(matches) != 1:
        return None
    i = matches[0]
    remainder = path.parts[i + 1:]
    if remainder == ("label.txt",):
        return path.parts[i], "label", str(path.parent), None
    if len(remainder) == 2 and remainder[0] in ("robot", "skeleton"):
        frame = re.fullmatch(r"(\d+)\.txt", remainder[1])
        if frame:
            return path.parts[i], remainder[0], str(PurePosixPath(*path.parts[:i + 1])), int(frame[1])
    return None


def inventory(infos):
    clips, kinds = {}, Counter()
    digest = hashlib.sha256()
    for info in infos:
        digest.update(json.dumps([info.filename, info.file_size, info.compress_size, info.CRC],
                                 ensure_ascii=True, separators=(",", ":")).encode() + b"\n")
        if info.is_dir():
            continue
        member = clip_member(info.filename)
        if member is None:
            kinds["other_or_image_files"] += 1
            continue
        clip, kind, prefix, frame = member
        record = clips.setdefault(clip, {"prefix": prefix, "label": [], "skeleton": {}, "robot": {}})
        if record["prefix"] != prefix:
            raise ValueError(f"Duplicate clip ID under different roots: {clip}")
        kinds[kind] += 1
        if kind == "label":
            record[kind].append(info.filename)
        elif frame in record[kind]:
            raise ValueError(f"Duplicate frame: {clip} {kind} {frame}")
        else:
            record[kind][frame] = info.filename
    return clips, dict(kinds), digest.hexdigest()


def parse_label(data):
    lines = data.decode("utf-8-sig").splitlines()
    if len(lines) != 2 or not lines[0].strip() or not lines[1].strip():
        raise ValueError("Expected original observation ID and activity label on two lines")
    observation = PurePosixPath(lines[0].strip())
    if len(observation.parts) != 2:
        raise ValueError("Expected date/observation identifier")
    day = date.fromisoformat(observation.parts[0]).isoformat()
    return {"date": day, "observation": str(observation), "label": lines[1].strip(),
            "sha256": hashlib.sha256(data).hexdigest()}


def cached_read(archive, member, destination):
    info = archive.getinfo(member)
    if info.file_size > 1024**2:
        raise ValueError(f"Not a bounded text observation: {member}")
    if destination.exists():
        data = destination.read_bytes()
        if len(data) == info.file_size and zlib.crc32(data) == info.CRC:
            return data
    data = archive.read(member)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    return data


def audit(archive, source, read_labels=False, sample_clips=0, sample_frames=1):
    clips, kinds, fingerprint = inventory(archive.infolist())
    ordered = sorted(clips, key=lambda clip: int(clip[3:]))
    report = {"created_utc": datetime.now(timezone.utc).isoformat(), "source": source,
              "archive_index_sha256": fingerprint, "clip_count": len(clips), "file_counts": kinds,
              "clip_ids": ordered, "labels_read": 0, "label_counts": {}, "clips": {},
              "baseline_verified": False, "improvement_verified": False,
              "full_pose_download_verified": False, "goal_complete": False}
    for index, clip in enumerate(ordered):
        item = clips[clip]
        skeleton, robot = set(item["skeleton"]), set(item["robot"])
        entry = {"label_members": item["label"], "skeleton_frames": len(skeleton),
                 "robot_frames": len(robot), "missing_robot_frames": sorted(skeleton - robot),
                 "missing_skeleton_frames": sorted(robot - skeleton)}
        if (read_labels or index < sample_clips) and len(item["label"]) == 1:
            member = item["label"][0]
            entry["ground_truth_for_scoring_only"] = parse_label(
                cached_read(archive, member, ROOT / "raw" / "text" / clip / "label.txt"))
            report["labels_read"] += 1
        if index < sample_clips:
            entry["sample_files"] = []
            for frame in sorted(skeleton & robot)[:sample_frames]:
                for kind in ("skeleton", "robot"):
                    member = item[kind][frame]
                    destination = ROOT / "raw" / "text" / clip / kind / PurePosixPath(member).name
                    data = cached_read(archive, member, destination)
                    entry["sample_files"].append({"archive_member": member, "bytes": len(data),
                                                  "sha256": hashlib.sha256(data).hexdigest()})
        report["clips"][clip] = entry
        if read_labels and (index + 1) % 50 == 0:
            print(f"Read {index + 1}/{len(clips)} label files", flush=True)
    labels = [item["ground_truth_for_scoring_only"]["label"] for item in report["clips"].values()
              if "ground_truth_for_scoring_only" in item]
    report["label_counts"] = dict(sorted(Counter(labels).items()))
    report["structurally_complete_clips"] = sum(
        len(item["label_members"]) == 1 and item["skeleton_frames"] > 0 and item["robot_frames"] > 0
        and not item["missing_robot_frames"] and not item["missing_skeleton_frames"]
        for item in report["clips"].values())
    report["readiness_gaps"] = ["Full pose and robot contents have not been downloaded/validated",
                                "Source QSR graphlets and learning have not been reproduced"]
    if report["labels_read"] != len(clips):
        report["readiness_gaps"].append("Complete class labels/cohort have not been checked")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Local original ZIP for offline auditing")
    parser.add_argument("--read-labels", action="store_true")
    parser.add_argument("--sample-clips", type=int, choices=range(494), default=0, metavar="0..493")
    parser.add_argument("--sample-frames", type=int, choices=range(1, 11), default=1, metavar="1..10")
    args = parser.parse_args()
    if args.archive:
        with zipfile.ZipFile(args.archive) as archive:
            result = audit(archive, str(args.archive.resolve()), args.read_labels,
                           args.sample_clips, args.sample_frames)
    else:
        import requests
        from remotezip import RemoteZip
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry

        with requests.Session() as session:
            session.hooks["response"].append(validate_partial_response)
            session.mount("https://", HTTPAdapter(max_retries=Retry(total=3, backoff_factor=1,
                          status_forcelist=(429, 500, 502, 503, 504))))
            with RemoteZip(URL, session=session, timeout=(15, 60), initial_buffer_size=1024**2) as archive:
                result = audit(archive, {"url": URL, "etag": ETAG, "archive_bytes": ARCHIVE_BYTES},
                               args.read_labels, args.sample_clips, args.sample_frames)
    output = ROOT / "outputs" / "leeds_inventory.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("clip_count", "file_counts", "labels_read",
                     "label_counts", "structurally_complete_clips", "baseline_verified")}, indent=2))


if __name__ == "__main__":
    main()
