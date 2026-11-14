import inspect
import unittest

import numpy as np

from background.model import background_distribution, fit_model, foreground_distribution, word_priors


class BackgroundTests(unittest.TestCase):
    def setUp(self):
        self.counts = np.array([[10, 10, 0, 0], [10, 8, 1, 0], [10, 0, 10, 7], [10, 0, 6, 12]])
        self.config = {"n_topics": 2, "alpha": .5, "eta": .03, "n_iter": 40,
                       "background_strength": 10., "prevalence_power": 2.}

    def test_background_uses_prevalence_not_only_frequency(self):
        counts = np.array([[2, 4], [2, 0]])
        np.testing.assert_allclose(background_distribution(counts, 2), [.8, .2])

    def test_permutation_equivariance(self):
        permutation = [3, 0, 2, 1]
        np.testing.assert_allclose(background_distribution(self.counts[:, permutation], 2),
                                   background_distribution(self.counts, 2)[permutation])

    def test_prior_mass_and_foreground_unchanged(self):
        for uniform in (False, True):
            priors, distribution = word_priors(self.counts, 2, .03, 10, 2, uniform)
            np.testing.assert_allclose(priors[:, :2], .03)
            np.testing.assert_allclose(priors.sum(axis=0), [.12, .12, 1.32])
            self.assertAlmostEqual(distribution.sum(), 1)

    def test_uniform_control_has_matching_capacity_and_concentration(self):
        original, _ = word_priors(self.counts, 2, .03, 10, 2)
        control, _ = word_priors(self.counts, 2, .03, 10, 2, True)
        self.assertEqual(original.shape, control.shape)
        np.testing.assert_allclose(original.sum(axis=0), control.sum(axis=0))
        np.testing.assert_allclose(control[:, -1], control[0, -1])

    def test_background_is_not_an_activity_output(self):
        np.testing.assert_allclose(foreground_distribution([[.01, .09, .9]], 2), [[.1, .9]])

    def test_zero_foreground_does_not_drop_documents(self):
        with self.assertRaises(ValueError):
            foreground_distribution([[0, 0, 1]], 2)

    def test_invalid_input_fails(self):
        for counts in (np.array([[-1, 2]]), np.array([[.2, 3]]), np.zeros((2, 2)),
                       np.array([[1, np.nan]]), np.array([[1, 0]])):
            with self.subTest(counts=counts), self.assertRaises(ValueError):
                background_distribution(counts, 2)

    def test_fit_preserves_tokens_documents_and_source_counts(self):
        before = self.counts.copy()
        result = fit_model(self.counts, self.config, 50, "background_ubiquity")
        np.testing.assert_array_equal(before, self.counts)
        self.assertEqual(result["document_topics"].shape, (4, 2))
        self.assertEqual(result["full_document_topics"].shape, (4, 3))
        self.assertEqual(result["full_topic_words"].shape, (3, 4))
        self.assertEqual(result["token_count"], self.counts.sum())
        self.assertEqual(result["iterations"], 40)
        np.testing.assert_allclose(result["document_topics"].sum(axis=1), 1)
        self.assertTrue(result["model_bytes"])

    def test_single_worker_fixed_seed_determinism(self):
        for profile in ("engine_11", "background_uniform", "background_ubiquity"):
            first = fit_model(self.counts, self.config, 50, profile)
            second = fit_model(self.counts, self.config, 50, profile)
            np.testing.assert_array_equal(first["document_topics"], second["document_topics"])

    def test_training_api_has_no_label_argument(self):
        self.assertEqual(list(inspect.signature(fit_model).parameters), ["counts", "config", "seed", "profile"])


if __name__ == "__main__":
    unittest.main()
