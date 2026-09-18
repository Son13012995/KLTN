"""Kiểm tra ý nghĩa, quy ước và tính nhất quán của demo; không kiểm định benchmark."""
import unittest
import numpy as np
import demo_thesis as d

class Checks(unittest.TestCase):
    def test_qsr_alignment_and_boundary(self):
        self.assertEqual(d.qdc(1),'touch');self.assertEqual(d.qdc(1.01),'near')
        self.assertEqual(d.qtc_static([3,2,2,3]),[('−','0'),('0','0'),('+','0')])
        result=d.demo_qsr();self.assertEqual(len(result['aligned_qdc_qtc']),len(result['distances'])-1)
    def test_interval_relations_and_inverse(self):
        pairs={'before':((0,1),(2,3)),'meets':((0,1),(1,2)),
               'overlaps':((0,3),(2,4)),'starts':((0,2),(0,4)),
               'during':((1,2),(0,4)),'finishes':((1,4),(0,4)),
               'equals':((0,4),(0,4))}
        inverse={'before':'after','meets':'met_by','overlaps':'overlapped_by',
                 'starts':'started_by','during':'contains','finishes':'finished_by','equals':'equals'}
        for expected,(a,b) in pairs.items():
            self.assertEqual(d.allen(a,b),expected);self.assertEqual(d.allen(b,a),inverse[expected])
    def test_graph_discrepancy_is_visible(self):
        edges=d.interval_graph()
        self.assertEqual(edges,[(1,2,'meets'),(1,4,'overlaps'),(3,4,'meets'),(4,2,'overlaps'),(4,5,'meets')])
        p=d.paths(edges);self.assertEqual(len(p),14)
        self.assertEqual(set(p)-set(d.SOURCE_PATHS),{(1,4,2)})
    def test_published_matrix(self):
        np.testing.assert_array_equal(d.source_histogram(),[[1,1,1,1,1,1,1,0,0],[0,1,1,0,0,1,0,1,1]])
    def test_learners_invariants(self):
        c=d.source_histogram();lsa=d.lsa(c)
        self.assertEqual(lsa['idf'][1],0) # w2 appears in both documents
        lda=d.lda_gibbs(c);np.testing.assert_allclose(np.sum(lda['theta'],axis=1),1)
        np.testing.assert_allclose(np.sum(lda['phi'],axis=1),1)
        self.assertEqual(lda,d.lda_gibbs(c))
        self.assertEqual(len(set(d.kmeans(c)['labels'])),2)
    def test_metrics_label_permutation_and_bad_merge(self):
        self.assertAlmostEqual(d.v_measure([0,0,1,1],[1,1,0,0])['v_measure'],1)
        self.assertAlmostEqual(d.v_measure([0,0,1,1],[0,0,0,0])['v_measure'],0)
        self.assertAlmostEqual(d.cosine([1,2],[2,4]),1)
        with self.assertRaises(ValueError):d.cosine([0,0],[1,2])

if __name__=='__main__':unittest.main(verbosity=2)
