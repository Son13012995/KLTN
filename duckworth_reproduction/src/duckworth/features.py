"""Source QSRLib graphlet histograms from unlabeled robot pose observations."""

from collections import Counter
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "vendor" / "qsrlib" / "src"))
from qsrlib.qsrlib import QSRlib, QSRlib_Request_Message
from qsrlib_io.world_trace import Object_State, World_Trace

from .observations import camera_to_map, filter_camera, load_clip


def world_trace(entities):
    world = World_Trace()
    for name, positions in entities.items():
        world.add_object_state_series([Object_State(name=name, timestamp=index, x=float(x),
                                                    y=float(y), z=float(z))
                                       for index, (x, y, z) in enumerate(positions)])
    return world


def observation_files_sha256(path):
    digest = hashlib.sha256()
    path = Path(path)
    for kind in ("skeleton", "robot"):
        for file in sorted((path / kind).glob("*.txt")):
            digest.update(f"{kind}/{file.name}".encode("ascii") + b"\0")
            digest.update(hashlib.sha256(file.read_bytes()).digest())
    return digest.hexdigest()


def extract_clip(path, objects, config):
    started = time.monotonic()
    timestamps, camera, positions, yaws = load_clip(path)
    input_digest = hashlib.sha256()
    for array in [timestamps, positions, yaws, *(camera[name] for name in sorted(camera))]:
        input_digest.update(np.asarray(array, dtype="<f8").tobytes())
    camera = filter_camera(camera, config["pose_median_window"])
    mapped = camera_to_map(camera, positions, yaws)
    count = len(timestamps)
    for name, coordinates in objects.items():
        mapped[name] = np.tile(coordinates, (count, 1))
    mapped["robot"] = positions
    types = {"head": "head", "torso": "torso", "left_knee": "knee", "right_knee": "knee",
             "left_shoulder": "shoulder", "right_shoulder": "shoulder",
             "left_hand": "hand", "right_hand": "hand", "head-torso": "tpcc-plane"}
    types.update({name: name.rsplit("_", 1)[0] for name in objects})
    pairs = [(name, joint) for joint in config["map_joints"] for name in objects]
    map_args = {
        "qtcbs": {"qsrs_for": pairs, "no_collapse": True, "validate": False,
                  "quantisation_factor": config["qtc_quantisation_factor"]},
        "argd": {"qsrs_for": pairs, "qsr_relations_and_values": config["qdc_thresholds"]},
        "qstag": {"params": config["map_graphlet_params"], "object_types": types},
        "filters": {"median_filter": {"window": config["qsr_median_window"]}},
    }
    camera_args = {
        "tpcc": {"qsrs_for": [("head", "torso", joint) for joint in config["tpcc_joints"]]},
        "qstag": {"params": config["camera_graphlet_params"], "object_types": types},
        "filters": map_args["filters"],
    }
    qsrlib = QSRlib()
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        map_result = qsrlib.request_qsrs(QSRlib_Request_Message(["argd", "qtcbs"],
                                        world_trace(mapped), map_args))
        camera_result = qsrlib.request_qsrs(QSRlib_Request_Message("tpcc", world_trace(camera), camera_args))
    histogram = Counter()
    for response in (map_result, camera_result):
        graphlets = response.qstag.graphlets
        histogram.update({str(word): int(frequency) for word, frequency in
                          zip(graphlets.code_book, graphlets.histogram, strict=True)})
    return {"histogram": dict(histogram), "frames": count,
            "observation_arrays_sha256": input_digest.hexdigest(),
            "map_episodes": len(map_result.qstag.episodes),
            "camera_episodes": len(camera_result.qstag.episodes),
            "map_codewords": len(map_result.qstag.graphlets.code_book),
            "camera_codewords": len(camera_result.qstag.graphlets.code_book),
            "total_graphlet_occurrences": sum(histogram.values()),
            "seconds": time.monotonic() - started, "source_log": log.getvalue()}


def extraction_signature(config, objects):
    digest = hashlib.sha256(json.dumps({"config": config, "objects": objects},
                                      sort_keys=True).encode())
    files = list((ROOT / "src" / "duckworth").glob("*.py"))
    files += list((ROOT / "vendor" / "qsrlib" / "src").rglob("*.py"))
    for path in sorted(files):
        digest.update(str(path.relative_to(ROOT)).replace("\\", "/").encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()
