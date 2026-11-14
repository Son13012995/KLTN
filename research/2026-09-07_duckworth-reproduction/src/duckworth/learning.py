"""Source LSA weighting/assignment; labels enter only the scoring function."""

import numpy as np
from sklearn import metrics
from sklearn.utils.extmath import randomized_svd


def source_tfidf(counts):
    counts = np.asarray(counts)
    if counts.ndim != 2 or not np.isfinite(counts).all() or (counts < 0).any():
        raise ValueError("Expected a finite nonnegative term-frequency matrix")
    frequencies = np.count_nonzero(counts, axis=0)
    inverse = np.zeros(counts.shape[1])
    positive = frequencies > 0
    inverse[positive] = np.log(len(counts) / frequencies[positive])
    return np.log1p(counts) * inverse


def fit_lsa(counts, config, seed):
    keep = np.count_nonzero(counts, axis=0) >= config["minimum_document_frequency"]
    weighted = source_tfidf(counts[:, keep])
    components = config["lsa_components"]
    if min(weighted.shape) < components:
        raise ValueError("Not enough observations/features for source LSA component count")
    u, singular, vt = randomized_svd(weighted, n_components=components, n_iter=5, random_state=seed)
    accepted = np.max(np.abs(u), axis=1) > config["lsa_assignment_threshold"]
    return {"assignments": np.argmax(u, axis=1), "accepted": accepted, "singular_values": singular,
            "document_vectors": u, "components": vt, "features_kept": int(keep.sum())}


def score_clusters(labels, fitted):
    accepted = fitted["accepted"]
    true = np.asarray(labels)[accepted]
    predicted = fitted["assignments"][accepted]
    if not len(true):
        raise ValueError("No observations were assigned by the source threshold")
    return {"classified": int(accepted.sum()), "v_measure": metrics.v_measure_score(true, predicted),
            "homogeneity": metrics.homogeneity_score(true, predicted),
            "completeness": metrics.completeness_score(true, predicted),
            "mutual_information": metrics.mutual_info_score(true, predicted),
            "nmi_geometric": metrics.normalized_mutual_info_score(true, predicted, average_method="geometric"),
            "nmi_arithmetic": metrics.normalized_mutual_info_score(true, predicted, average_method="arithmetic")}
