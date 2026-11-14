"""Robust relative reliability scores, not calibrated pose probabilities."""

import numpy as np

BONES = [("head", "neck"), ("neck", "left_shoulder"), ("neck", "right_shoulder"),
         ("left_shoulder", "left_elbow"), ("left_elbow", "left_hand"),
         ("right_shoulder", "right_elbow"), ("right_elbow", "right_hand"),
         ("torso", "left_hip"), ("torso", "right_hip"),
         ("left_hip", "left_knee"), ("right_hip", "right_knee"),
         ("left_knee", "left_foot"), ("right_knee", "right_foot")]


def robust_outlier_score(values, valid, floor, cutoff):
    sample = values[valid]
    if not len(sample):
        return np.zeros(len(values))
    center = np.median(sample)
    scale = max(floor, 1.4826 * np.median(np.abs(sample - center)))
    excess = np.maximum(np.abs(values - center) / scale - cutoff, 0)
    return np.where(valid, np.exp(-0.5 * excess ** 2), 0)


def pose_reliability(raw, filtered, config):
    reliability, valid = {}, {}
    for joint, values in raw.items():
        valid[joint] = np.isfinite(values).all(axis=1) & (values[:, 2] > 0)
        residual = np.linalg.norm(values - filtered[joint], axis=1)
        reliability[joint] = robust_outlier_score(residual, valid[joint],
                                                 config["noise_floor_metres"], config["outlier_mad_cutoff"])
    for first, second in BONES:
        if first not in raw or second not in raw:
            continue
        length = np.linalg.norm(raw[first] - raw[second], axis=1)
        score = robust_outlier_score(length, valid[first] & valid[second],
                                    config["noise_floor_metres"], config["outlier_mad_cutoff"])
        reliability[first] = np.minimum(reliability[first], score)
        reliability[second] = np.minimum(reliability[second], score)
    return reliability


def episode_reliability(episode, reliability):
    objects, _, (start, end) = episode
    joints = []
    for name in objects:
        if name == "head-torso":
            joints.extend(("head", "torso"))
        elif name in reliability:
            joints.append(name)
    if not joints:
        raise ValueError("Expected at least one observed body joint in every source episode")
    start, end = int(start), int(end)
    if start < 0 or end < start or any(end >= len(reliability[joint]) for joint in joints):
        raise ValueError("Episode frame coverage does not match observations")
    quality = np.stack([reliability[joint][start:end + 1] for joint in set(joints)])
    return float(np.mean(np.min(quality, axis=0)))


def graphlet_reliability(episodes, reliability):
    scores = np.asarray([episode_reliability(episode, reliability) for episode in episodes])
    # A longer graphlet is trusted only as much as its weakest selected episode.
    return float(np.min(scores))
