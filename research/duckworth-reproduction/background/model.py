"""Unlabeled background priors and source-mass-preserving topic inference."""

import numpy as np
import tomotopy as tp


def validate_counts(counts):
    matrix = np.asarray(counts)
    if (matrix.ndim != 2 or min(matrix.shape) < 1 or not np.isfinite(matrix).all()
            or (matrix < 0).any() or not np.array_equal(matrix, np.floor(matrix))
            or (matrix.sum(axis=1) == 0).any() or (matrix.sum(axis=0) == 0).any()):
        raise ValueError("Require a nonempty finite integer matrix, with no empty documents or words")
    return matrix


def background_distribution(counts, power):
    matrix = validate_counts(counts)
    if not np.isfinite(power) or power < 0:
        raise ValueError("Document-prevalence power must be finite and nonnegative")
    prevalence = np.count_nonzero(matrix, axis=0) / len(matrix)
    weights = matrix.sum(axis=0).astype(float) * prevalence ** power
    return weights / weights.sum()


def word_priors(counts, topics, eta, strength, power, uniform=False):
    matrix = validate_counts(counts)
    if topics < 1 or eta <= 0 or strength < 0 or not np.isfinite([eta, strength]).all():
        raise ValueError("Invalid topic/prior parameters")
    words = matrix.shape[1]
    distribution = np.full(words, 1 / words) if uniform else background_distribution(matrix, power)
    priors = np.full((words, topics + 1), eta, dtype=float)
    priors[:, -1] += strength * words * eta * distribution
    return priors, distribution


def foreground_distribution(probabilities, topics):
    theta = np.asarray(probabilities, dtype=float)
    if (theta.ndim != 2 or not 1 <= topics <= theta.shape[1] or not np.isfinite(theta).all()
            or (theta < 0).any() or not np.allclose(theta.sum(axis=1), 1, atol=1e-6)):
        raise ValueError("Invalid complete topic distributions")
    foreground = theta[:, :topics]
    total = foreground.sum(axis=1, keepdims=True)
    if (total <= 0).any():
        raise ValueError("No foreground probability; do not silently drop a source document")
    return foreground / total


def fit_model(counts, config, seed, profile):
    matrix = validate_counts(counts)
    if profile not in ("engine_11", "background_uniform", "background_ubiquity"):
        raise ValueError("Unknown registered profile")
    topics = config["n_topics"]
    has_background = profile != "engine_11"
    model = tp.LDAModel(k=topics + int(has_background), alpha=config["alpha"],
                        eta=config["eta"], seed=seed, min_cf=0, min_df=0, rm_top=0,
                        tw=tp.TermWeight.ONE)
    model.optim_interval = 0
    model.burn_in = 0
    distribution = np.zeros(matrix.shape[1])
    if has_background:
        priors, distribution = word_priors(matrix, topics, config["eta"],
                                           config["background_strength"], config["prevalence_power"],
                                           uniform=profile == "background_uniform")
        for word, prior in enumerate(priors):
            model.set_word_prior(f"w{word}", prior.tolist())
            np.testing.assert_allclose(model.get_word_prior(f"w{word}"), prior, rtol=1e-6)
    # Each original occurrence remains one token; priors do not rewrite the data.
    vocabulary = np.asarray([f"w{word}" for word in range(matrix.shape[1])])
    for row in matrix:
        model.add_doc(np.repeat(vocabulary, row.astype(np.int64)).tolist())
    model.train(config["n_iter"], workers=1, parallel=tp.ParallelScheme.NONE)
    if model.global_step != config["n_iter"] or model.num_words != int(matrix.sum()):
        raise ValueError("The engine changed the registered iteration/token budget")
    np.testing.assert_allclose(model.alpha, config["alpha"], rtol=1e-6)
    theta = np.asarray([document.get_topic_dist() for document in model.docs], dtype=float)
    if theta.shape != (len(matrix), model.k):
        raise ValueError("The engine changed document coverage")
    word_indices = np.asarray([int(word[1:]) for word in model.used_vocabs])
    if sorted(word_indices.tolist()) != list(range(matrix.shape[1])):
        raise ValueError("The engine changed the frozen vocabulary")
    beta = np.empty((model.k, matrix.shape[1]), dtype=float)
    for topic in range(model.k):
        beta[topic, word_indices] = model.get_topic_word_dist(topic)
    foreground = foreground_distribution(theta, topics)
    return {"assignments": foreground.argmax(axis=1), "document_topics": foreground,
            "full_document_topics": theta, "topic_words": beta[:topics], "full_topic_words": beta,
            "background_mass": theta[:, -1] if has_background else np.zeros(len(matrix)),
            "background_prior_distribution": distribution,
            "token_count": np.asarray(model.num_words), "iterations": np.asarray(model.global_step),
            "log_likelihood_per_word": np.asarray(model.ll_per_word),
            "model_bytes": model.saves(full=True)}
