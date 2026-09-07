"""Original observation parsing and the author's camera-to-map preprocessing."""

from pathlib import Path
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import medfilt
from scipy.spatial.transform import Rotation


def vector(lines, names):
    result = []
    for line, name in zip(lines, names, strict=True):
        key, value = line.split(":", 1)
        if key != name:
            raise ValueError(f"Expected coordinate {name}, got {key}")
        result.append(float(value))
    array = np.asarray(result, dtype=float)
    if not np.isfinite(array).all():
        raise ValueError("Nonfinite observation coordinates")
    return array


def parse_skeleton(text):
    lines = text.splitlines()
    if not lines or not lines[0].startswith("time:") or (len(lines) - 1) % 10:
        raise ValueError("Invalid original skeleton record layout")
    timestamp = float(lines[0].split(":", 1)[1])
    joints = {}
    for start in range(1, len(lines), 10):
        name = lines[start]
        if name in joints or lines[start + 1] != "position" or lines[start + 5] != "orientation":
            raise ValueError("Duplicate/malformed skeleton joint")
        joints[name] = vector(lines[start + 2:start + 5], ("x", "y", "z"))
        vector(lines[start + 6:start + 10], ("x", "y", "z", "w"))
    if len(joints) != 15 or not np.isfinite(timestamp):
        raise ValueError("Expected 15 original joints and a finite timestamp")
    return timestamp, joints


def parse_robot(text):
    lines = text.splitlines()
    if len(lines) != 9 or lines[0] != "position" or lines[4] != "orientation":
        raise ValueError("Invalid original robot record layout")
    position = vector(lines[1:4], ("x", "y", "z"))
    quaternion = vector(lines[5:9], ("x", "y", "z", "w"))
    yaw = Rotation.from_quat(quaternion).as_euler("xyz")[2]
    return position, yaw


def load_clip(path):
    path = Path(path)
    skeleton = {int(file.stem): file for file in (path / "skeleton").glob("*.txt")}
    robot = {int(file.stem): file for file in (path / "robot").glob("*.txt")}
    if not skeleton or set(skeleton) != set(robot):
        raise ValueError(f"Incomplete pose/robot pair coverage in {path}")
    timestamps, joint_frames, positions, yaws = [], [], [], []
    for frame in sorted(skeleton):
        timestamp, joints = parse_skeleton(skeleton[frame].read_text(encoding="utf-8"))
        position, yaw = parse_robot(robot[frame].read_text(encoding="utf-8"))
        timestamps.append(timestamp)
        joint_frames.append(joints)
        positions.append(position)
        yaws.append(yaw)
    names = sorted(joint_frames[0])
    if any(sorted(joints) != names for joints in joint_frames):
        raise ValueError("Joint identity changes within original clip")
    camera = {name: np.asarray([joints[name] for joints in joint_frames]) for name in names}
    return np.asarray(timestamps), camera, np.asarray(positions), np.asarray(yaws)


def filter_camera(camera, window):
    filtered = {}
    for name, array in camera.items():
        if window % 2:
            result = np.column_stack([medfilt(array[:, axis], window) for axis in range(3)])
        else:
            result = np.column_stack([median_filter(array[:, axis], size=window, mode="constant")
                                      for axis in range(3)])
        result[result[:, 2] == 0, 2] = 0.5
        filtered[name] = result
    return filtered


def camera_to_map(camera, positions, yaws):
    pitch = np.deg2rad(10.0)
    rotation_y = np.array([[np.cos(pitch), 0, np.sin(pitch)], [0, 1, 0],
                           [-np.sin(pitch), 0, np.cos(pitch)]])
    translations = positions.copy()
    translations[:, 2] += 1.66
    result = {}
    for name, array in camera.items():
        transformed = np.column_stack((array[:, 2], -array[:, 0], array[:, 1])) @ rotation_y.T
        x, y = transformed[:, 0].copy(), transformed[:, 1].copy()
        transformed[:, 0] = np.cos(yaws) * x - np.sin(yaws) * y
        transformed[:, 1] = np.sin(yaws) * x + np.cos(yaws) * y
        result[name] = transformed + translations
    return result
