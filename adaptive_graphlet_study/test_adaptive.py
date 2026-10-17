import unittest,itertools
import adaptive_common as a
from adaptive_core import optimal_partition,pool,evenly_spaced,AdaptiveEncoder,AdaptiveLearner,distance_matrix,distance_between
import numpy as np
from scipy import sparse

class AdaptiveTests(unittest.TestCase):
    def test_exact_partition_matches_exhaustive_search(self):
        x=np.random.RandomState(8).normal(size=(8,3));penalty=.7
        ends,value=optimal_partition(x@x.T,2,penalty);best=np.inf
        for size in range(4):
            for inner in itertools.combinations(range(1,8),size):
                bounds=np.asarray([0,*inner,8],dtype=int)
                if np.min(np.diff(bounds))<2:continue
                cost=sum(float(((x[s:e]-x[s:e].mean(axis=0))**2).sum()) for s,e in zip(bounds[:-1],bounds[1:]))+penalty*size
                best=min(best,cost)
        self.assertAlmostEqual(value,best,places=10)

    def test_constant_and_short_sequences(self):
        for n in [1,2,9]:
            ends,_=optimal_partition(np.ones((n,n)),2,.1)
            np.testing.assert_array_equal(ends,[n])

    def test_detects_clear_change(self):
        x=np.r_[np.tile([1.,0.],(4,1)),np.tile([0.,1.],(4,1))]
        ends,_=optimal_partition(x@x.T,2,.2)
        np.testing.assert_array_equal(ends,[4,8])

    def test_larger_penalty_cannot_increase_segments(self):
        x=np.random.RandomState(4).normal(size=(16,4));counts=[]
        for p in [.1,.5,2,10,100]:counts.append(len(optimal_partition(x@x.T,2,p)[0]))
        self.assertEqual(counts,sorted(counts,reverse=True))

    def test_mass_and_empty_window_preserved(self):
        x=sparse.csr_matrix([[1,0],[0,0],[0,2],[3,1],[0,0]])
        merged=pool(x,[2,5]);np.testing.assert_array_equal(merged.sum(axis=0),x.sum(axis=0))
        self.assertEqual(merged.shape,(2,2))

    def test_invalid_boundaries(self):
        for ends in [[],[2],[2,2,3],[4]]:
            with self.assertRaises(ValueError):pool(sparse.eye(3),ends)

    def test_dtw_matches_different_speed_and_penalizes_reversal(self):
        x=sparse.eye(3,format='csr');slow=x[[0,0,1,1,2,2]]
        self.assertAlmostEqual(distance_between(x,slow),0.)
        self.assertGreater(distance_between(x,x[[2,1,0]]),0.)

    def test_empty_vectors_and_fast_matrix(self):
        seq=[sparse.csr_matrix([[0,0],[1,0]]),sparse.csr_matrix([[0,1]]),sparse.csr_matrix([[0,0]])]
        fast=distance_matrix(seq)
        for i in range(3):
            for j in range(3):self.assertAlmostEqual(fast[i,j],distance_between(seq[i],seq[j]),places=12)

    def test_training_only_weighting_noise_and_unseen_words(self):
        raw=[sparse.csr_matrix([[1.,0,0],[0,0,0],[0,0,0],[1,0,0]]) for _ in range(6)]
        raw += [sparse.csr_matrix([[0.,1,0],[0,0,0],[0,0,0],[0,1,0]]) for _ in range(6)]
        raw += [sparse.csr_matrix([[0.,0,10],[0,0,2],[0,0,1],[0,0,0]]) for _ in range(6)]
        data={'counts':np.array([[2.,0,0]]*6+[[0.,2,0]]*6+[[0.,0,13]]*6),'windows':{4:raw},'metadata':[{'clip_id':str(i)} for i in range(18)]}
        one=AdaptiveEncoder().fit(data,np.arange(12));before=one.noise_scale
        np.testing.assert_array_equal(one.weighting.keep,[True,True,False]);self.assertAlmostEqual(before,.5)
        for i in range(12,18):
            data['counts'][i]=[99999,99999,99999];data['windows'][4][i]=sparse.csr_matrix([[99999.,99999,99999]])
        two=AdaptiveEncoder().fit(data,np.arange(12))
        self.assertEqual(before,two.noise_scale);np.testing.assert_array_equal(one.weighting.keep,two.weighting.keep)
        unseen=one.weighting.transform(sparse.csr_matrix([[0,0,8]]))
        self.assertEqual(unseen.nnz,0)

    def test_uniform_matched_covers_short_and_long(self):
        for n,k in [(1,3),(2,3),(11,4),(8,4)]:
            ends=evenly_spaced(n,k);self.assertEqual(ends[-1],n);self.assertTrue(np.all(np.diff(np.r_[0,ends])>0))

if __name__=='__main__':unittest.main()
