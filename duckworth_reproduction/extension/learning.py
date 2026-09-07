"""Mass-preserving feature weighting and label-free topic consensus."""

import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score


def conserve_integer_mass(weights, target_totals):
    weights = np.asarray(weights, dtype=float)
    targets = np.asarray(target_totals)
    if (weights.ndim != 2 or targets.shape != (len(weights),)
            or not np.isfinite(weights).all() or (weights < 0).any()
            or (targets <= 0).any() or not np.array_equal(targets, np.floor(targets))):
        raise ValueError("Expected finite nonnegative weights and positive integer document masses")
    totals = weights.sum(axis=1)
    if (totals <= 0).any():
        raise ValueError("All reliability mass lost in a source document; do not silently drop it")
    scaled = weights * (targets / totals)[:, None]
    result = np.floor(scaled).astype(np.int32)
    for row in range(len(weights)):
        remainder = int(targets[row] - result[row].sum())
        order = np.argsort(-(scaled[row] - result[row]), kind="stable")
        result[row, order[:remainder]] += 1
    return result


def scale_factors(counts, channels, scales, exponent, cap):
    groups = list(zip(channels.tolist(), scales.tolist(), strict=True))
    unique = sorted(set(groups))
    sizes = np.asarray([counts[:, np.asarray([group == key for group in groups])].sum() for key in unique], dtype=float)
    if (sizes <= 0).any():
        raise ValueError("Empty channel/scale group")
    factors = np.clip((np.median(sizes) / sizes) ** exponent, 1 / cap, cap)
    by_group = dict(zip(unique, factors, strict=True))
    return np.asarray([by_group[key] for key in groups]), {f"{key[0]}:{key[1]}": float(value) for key, value in by_group.items()}


def consensus(document_topics, topic_words):
    theta = np.asarray(document_topics, dtype=float)
    beta = np.asarray(topic_words, dtype=float)
    if theta.ndim != 3 or beta.ndim != 3 or theta.shape[0] != beta.shape[0] or theta.shape[2] != beta.shape[1]:
        raise ValueError("Expected matching run/document/topic and run/topic/word tensors")
    if not np.isfinite(theta).all() or not np.isfinite(beta).all() or (theta < 0).any() or (beta < 0).any():
        raise ValueError("Invalid topic distributions")
    if not np.allclose(theta.sum(axis=2), 1) or not np.allclose(beta.sum(axis=2), 1):
        raise ValueError("Topic distributions must be normalized")
    predictions = theta.argmax(axis=2)
    agreement = np.eye(len(theta))
    for first in range(len(theta)):
        for second in range(first):
            agreement[first, second] = agreement[second, first] = adjusted_rand_score(predictions[first], predictions[second])
    centrality = (agreement.sum(axis=1) - 1) / max(1, len(theta) - 1)
    medoid = int(centrality.argmax())
    weights = np.maximum(centrality, .05)
    weights /= weights.sum()
    reference = beta[medoid] / np.maximum(np.linalg.norm(beta[medoid], axis=1, keepdims=True), 1e-15)
    aligned, permutations = [], []
    for run in range(len(theta)):
        normalized = beta[run] / np.maximum(np.linalg.norm(beta[run], axis=1, keepdims=True), 1e-15)
        reference_topics, run_topics = linear_sum_assignment(-(reference @ normalized.T))
        permutation = np.empty(theta.shape[2], dtype=int)
        permutation[reference_topics] = run_topics
        permutations.append(permutation.tolist())
        aligned.append(theta[run][:, permutation])
    probabilities = np.tensordot(weights, np.asarray(aligned), axes=1)
    return {"probabilities": probabilities, "assignments": probabilities.argmax(axis=1),
            "medoid_run": medoid, "weights": weights, "agreement": agreement,
            "topic_permutations": permutations}
