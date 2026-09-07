"""Capture original intervals and retain exact graphword marginals in time phases."""

from collections import Counter
from contextlib import contextmanager

import numpy as np
from qsrlib_qstag import qstag

from extension.capture import observer_function


def interval_phases(start, end, frames, bins):
    if (frames < 1 or bins < 1 or not np.isfinite([start, end]).all()
            or not 0 <= start <= end < frames):
        raise ValueError("Graphlet intervals must lie inside the original frame clock")
    boundaries = np.linspace(0, frames, bins + 1)
    overlap = np.maximum(0., np.minimum(end + 1, boundaries[1:]) - np.maximum(start, boundaries[:-1]))
    return overlap / (end + 1 - start)


@contextmanager
def capture_intervals(frames):
    original = qstag.get_graphlet_selections
    state = {"counts": Counter(), "occurrences": []}

    def observe(word, graph, episodes):
        start = min(episode[2][0] for episode in episodes)
        end = max(episode[2][1] for episode in episodes)
        interval_phases(start, end, frames, 4)
        word = str(word)
        state["counts"][word] += 1
        state["occurrences"].append((word, float(start), float(end)))

    qstag.get_graphlet_selections = observer_function(original, observe)
    try:
        yield state
    finally:
        qstag.get_graphlet_selections = original


def phase_counts(occurrences, words, frames, bins, shuffle_seed=None):
    index = {word: column for column, word in enumerate(words)}
    selected = [item for item in occurrences if item[0] in index]
    if not selected:
        raise ValueError("No occurrences from the fixed original word bank")
    intervals = [(item[1], item[2]) for item in selected]
    if shuffle_seed is not None:
        permutation = np.random.RandomState(shuffle_seed).permutation(len(intervals))
        intervals = [intervals[position] for position in permutation]
    counts = np.zeros((len(words), bins), dtype=float)
    for occurrence, interval in zip(selected, intervals, strict=True):
        counts[index[occurrence[0]]] += interval_phases(*interval, frames, bins)
    return counts


def integer_word_marginals(weights, original_counts):
    weights, target = np.asarray(weights, dtype=float), np.asarray(original_counts)
    if (weights.ndim != 2 or target.shape != (len(weights),) or not np.isfinite(weights).all()
            or (weights < 0).any() or (target < 0).any() or not np.array_equal(target, np.floor(target))
            or not np.allclose(weights.sum(axis=1), target, atol=1e-8)):
        raise ValueError("Every graphword must retain its original occurrence mass")
    result = np.floor(weights).astype(np.int32)
    remaining = target - result.sum(axis=1)
    if (remaining < 0).any() or (remaining > weights.shape[1]).any():
        raise ValueError("Invalid largest-remainder allocation")
    order = np.argsort(-(weights - result), axis=1, kind="stable")
    extra = np.arange(weights.shape[1])[None, :] < remaining[:, None]
    np.put_along_axis(result, order, np.take_along_axis(result, order, axis=1) + extra, axis=1)
    if not np.array_equal(result.sum(axis=1), target):
        raise ValueError("Integer conversion changed graphword marginals")
    return result


def encode_phases(phases, original_counts, static_fraction):
    phases = np.asarray(phases, dtype=float)
    original = np.asarray(original_counts)
    if not 0 <= static_fraction < 1:
        raise ValueError("Static fraction must be in [0, 1)")
    if not np.allclose(phases.sum(axis=1), original, atol=1e-8):
        raise ValueError("Temporal capture differs from the source histogram")
    weights = phases * (1 - static_fraction)
    if static_fraction:
        weights = np.column_stack([original * static_fraction, weights])
    allocated = integer_word_marginals(weights, original)
    # Store whole vocabulary blocks per phase, with static block first if present.
    return allocated.T.reshape(-1)
