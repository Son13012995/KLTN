import unittest

import numpy as np
from sklearn.metrics import adjusted_rand_score

from manifold.model import cluster_graph, fuse_graphs, local_graph, topic_graph, word_graph


class ManifoldTests(unittest.TestCase):
    def test_local_graph_symmetric_nonnegative_zero_diagonal(self):
        graph = local_graph(np.asarray([[0., 0.], [1., 0.], [1., 1.], [0., 1.]]), 2)
        affinity = graph["affinity"]
        np.testing.assert_array_equal(affinity, affinity.T)
        np.testing.assert_array_equal(np.diag(affinity), 0)
        self.assertTrue((affinity >= 0).all())
        self.assertAlmostEqual(affinity.sum(), 4)
        self.assertEqual(graph["connected_components"], 1)

    def test_scaling_does_not_change_local_graph(self):
        vectors = np.random.RandomState(2).normal(size=(12, 3))
        np.testing.assert_allclose(local_graph(vectors, 4)["affinity"], local_graph(vectors * 30, 4)["affinity"], atol=1e-12)

    def test_word_graph_ignores_document_scale(self):
        vectors = np.random.RandomState(2).uniform(size=(12, 4))
        np.testing.assert_allclose(word_graph(vectors, 4)["affinity"],
                                   word_graph(vectors * np.arange(1, 13)[:, None], 4)["affinity"], atol=1e-12)

    def test_topic_permutation_does_not_change_graph(self):
        probabilities = np.random.RandomState(2).dirichlet(np.ones(3), size=12)
        np.testing.assert_allclose(topic_graph(probabilities, 4)["affinity"],
                                   topic_graph(probabilities[:, [2, 0, 1]], 4)["affinity"], atol=1e-12)

    def test_duplicate_documents_have_finite_bandwidths(self):
        vectors = np.asarray([[0.], [0.], [0.], [1.], [2.]])
        graph = local_graph(vectors, 1)
        self.assertTrue(np.isfinite(graph["affinity"]).all())
        self.assertTrue((graph["bandwidth"] > 0).all())

    def test_identical_documents_have_finite_graph(self):
        graph = local_graph(np.ones((8, 3)), 3)
        self.assertTrue(np.isfinite(graph["affinity"]).all())
        self.assertTrue((graph["affinity"].sum(axis=1) > 0).all())

    def test_fusion_matches_extreme_weights_and_preserves_mass(self):
        left = local_graph(np.arange(12)[:, None], 4)["affinity"]
        right = local_graph(np.random.RandomState(2).normal(size=(12, 2)), 4)["affinity"]
        np.testing.assert_array_equal(fuse_graphs(left, right, 1), left)
        np.testing.assert_array_equal(fuse_graphs(left, right, 0), right)
        self.assertAlmostEqual(fuse_graphs(left, right, .5).sum(), 12)

    def test_graph_permutation_preserves_edge_and_degree_multisets(self):
        graph = local_graph(np.arange(12)[:, None], 4)["affinity"]
        order = np.random.RandomState(2).permutation(12)
        shuffled = graph[np.ix_(order, order)]
        np.testing.assert_allclose(np.sort(shuffled.sum(axis=1)), np.sort(graph.sum(axis=1)), atol=1e-12)
        np.testing.assert_array_equal(np.sort(shuffled.ravel()), np.sort(graph.ravel()))

    def test_spectral_recovers_two_connected_groups(self):
        affinity = np.full((12, 12), .001)
        affinity[:6, :6] = affinity[6:, 6:] = 1
        np.fill_diagonal(affinity, 0)
        first, second = cluster_graph(affinity, 2, 20), cluster_graph(affinity, 2, 20)
        np.testing.assert_array_equal(first["assignments"], second["assignments"])
        self.assertEqual(adjusted_rand_score(first["assignments"], [0] * 6 + [1] * 6), 1)
        self.assertTrue(first["accepted"].all())

    def test_invalid_input_is_not_silently_repaired(self):
        for vectors, neighbors in (([[np.nan], [0], [1]], 1), ([[0], [1], [2]], 3)):
            with self.assertRaises(ValueError):
                local_graph(vectors, neighbors)
        with self.assertRaises(ValueError):
            topic_graph([[.2, .2], [.4, .6], [.8, .2]], 1)
        with self.assertRaises(ValueError):
            word_graph(np.zeros((3, 2)), 1)
        with self.assertRaises(ValueError):
            fuse_graphs(np.eye(3), np.eye(3), 2)


if __name__ == "__main__":
    unittest.main()
