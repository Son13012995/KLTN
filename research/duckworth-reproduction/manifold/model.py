"""Construct locally scaled document graphs and fuse source topic/word views."""

import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.cluster import SpectralClustering
from sklearn.metrics import pairwise_distances
from threadpoolctl import threadpool_limits


def local_graph(vectors, neighbors):
    vectors = np.asarray(vectors, dtype=float)
    if (vectors.ndim != 2 or len(vectors) < 3 or not np.isfinite(vectors).all()
            or not isinstance(neighbors, int) or not 1 <= neighbors < len(vectors)):
        raise ValueError("Require finite document vectors and a valid neighbor count")
    distances = pairwise_distances(vectors, metric="euclidean")
    np.fill_diagonal(distances, np.inf)
    order = np.argsort(distances, axis=1, kind="stable")[:, :neighbors]
    sigma = np.take_along_axis(distances, order[:, -1:], axis=1).ravel()
    positive = sigma[sigma > 1e-12]
    fallback = float(np.median(positive)) if len(positive) else 1.
    sigma = np.where(sigma > 1e-12, sigma, fallback)
    selected = np.zeros_like(distances, dtype=bool)
    np.put_along_axis(selected, order, True, axis=1)
    selected |= selected.T
    affinity = np.zeros_like(distances)
    scale = sigma[:, None] * sigma[None, :]
    affinity[selected] = np.exp(-np.square(distances[selected]) / scale[selected])
    # Match total edge mass between views, without replacing local node degrees.
    affinity /= affinity.sum() / len(vectors)
    if not np.isfinite(affinity).all() or np.any(affinity.sum(axis=1) <= 0):
        raise ValueError("Invalid locally scaled graph")
    return {"affinity": affinity, "neighbors": order, "bandwidth": sigma,
            "connected_components": int(connected_components(affinity, directed=False)[0])}


def word_graph(weighted_counts, neighbors):
    weighted = np.asarray(weighted_counts, dtype=float)
    norm = np.linalg.norm(weighted, axis=1, keepdims=True)
    if (weighted < 0).any() or np.any(norm <= 0):
        raise ValueError("Require nonempty nonnegative weighted documents")
    return local_graph(weighted / norm, neighbors)


def topic_graph(probabilities, neighbors):
    probabilities = np.asarray(probabilities, dtype=float)
    if (probabilities.ndim != 2 or (probabilities < 0).any()
            or not np.allclose(probabilities.sum(axis=1), 1)):
        raise ValueError("Require normalized nonnegative source topic distributions")
    # Euclidean distances between square-root probabilities give Hellinger geometry.
    return local_graph(np.sqrt(probabilities / 2), neighbors)


def fuse_graphs(word_affinity, topic_affinity, word_weight):
    word, topic = np.asarray(word_affinity, dtype=float), np.asarray(topic_affinity, dtype=float)
    if (word.ndim != 2 or word.shape != topic.shape or word.shape[0] != word.shape[1]
            or not 0 <= word_weight <= 1 or not np.isfinite(word).all() or not np.isfinite(topic).all()
            or (word < 0).any() or (topic < 0).any()
            or not np.allclose(word, word.T) or not np.allclose(topic, topic.T)):
        raise ValueError("Require matching symmetric nonnegative graphs and a convex weight")
    return word_weight * word + (1 - word_weight) * topic


def cluster_graph(affinity, topics, seed):
    affinity = np.asarray(affinity, dtype=float)
    if (affinity.ndim != 2 or affinity.shape[0] != affinity.shape[1]
            or not np.isfinite(affinity).all() or (affinity < 0).any()
            or not np.allclose(affinity, affinity.T) or not 1 < topics < len(affinity)):
        raise ValueError("Invalid spectral affinity or cluster count")
    with threadpool_limits(limits=1):
        model = SpectralClustering(n_clusters=topics, n_components=topics, affinity="precomputed",
                                   eigen_solver="arpack", eigen_tol=0., assign_labels="cluster_qr",
                                   random_state=seed)
        assignments = model.fit_predict(affinity)
    return {"assignments": assignments, "accepted": np.ones(len(affinity), dtype=bool)}
