"""Recover original object centroids selected by the author's Chapter 6.2 code."""

import hashlib
import io
import json
from pathlib import Path
import zipfile
import requests

ROOT = Path(__file__).resolve().parents[1]
URL = "https://archive.researchdata.leeds.ac.uk/235/29/point_cloud_object_clusters.zip"


def main():
    config = json.loads((ROOT / "configs" / "author_2017.json").read_text(encoding="utf-8"))
    archive_path = ROOT / "raw" / "point_cloud_object_clusters.zip"
    if not archive_path.exists():
        response = requests.get(URL, timeout=(15, 60))
        response.raise_for_status()
        if len(response.content) > 2 * 1024**2:
            raise ValueError("Object coordinate archive exceeds its expected small size")
        archive_path.write_bytes(response.content)
    data = archive_path.read_bytes()
    objects = {}
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        text_members = [name for name in archive.namelist() if Path(name).name.startswith("cluster_")
                        and name.endswith(".txt")]
        for member in sorted(text_members):
            number = Path(member).stem.removeprefix("cluster_")
            if number not in config["selected_object_ids"]:
                continue
            line = archive.read(member).decode("utf-8").splitlines()[1]
            coordinates = [float(value) for value in line.split(":", 1)[1].split(",")]
            if len(coordinates) != 3:
                raise ValueError(f"Invalid original centroid: {member}")
            objects[f"object_{number}_{number}"] = coordinates
    if len(objects) != 14:
        raise ValueError("Not all 14 author-selected original object centroids were recovered")
    result = {"source_url": URL, "archive_sha256": hashlib.sha256(data).hexdigest(),
              "available_cluster_texts": len(text_members), "selected_object_ids": config["selected_object_ids"],
              "objects": objects, "selection_origin": "Pinned author code, not our activity labels"}
    (ROOT / "raw" / "objects.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
