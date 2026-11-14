"""Small constructed inputs are correctness tests, not benchmark observations."""
import unittest
from itertools import permutations
from unittest.mock import patch
import common as c
import numpy as np
from scipy import sparse
from core import (window_counts,GraphletWeighting,SkeletonScaling,local_cost,dtw,dtw_cost,
                  KMedoids,SequenceLearner,shuffle_windows)
from study import make_splits
from evaluate import contingency_v
from sklearn.metrics import v_measure_score

class EncodingTests(unittest.TestCase):
    def test_mass_boundary_overlap_short_final(self):
        occ=[('a',0,0),('b',1,8),('a',0,8),('z',1,2)]
        x=window_counts(occ,9,['a','b'],8).toarray()
        np.testing.assert_allclose(x.sum(axis=0),[2,1])
        np.testing.assert_allclose(x,[[1+8/9,7/8],[1/9,1/8]])
        self.assertEqual(x.shape,(2,2))
    def test_permutation_invariance(self):
        occ=[('a',0,4),('b',1,3),('a',0,4)]
        expected=window_counts(occ,5,['a','b'],2).toarray()
        for order in permutations(occ):np.testing.assert_array_equal(window_counts(order,5,['a','b'],2).toarray(),expected)
    def test_invalid_intervals(self):
        for start,end in [(-1,1),(1,5),(3,2),(0,float('nan'))]:
            with self.assertRaises(ValueError):window_counts([('a',start,end)],5,['a'],2)
    def test_train_only_vocabulary_unknown_empty(self):
        train=np.array([[1,0,0],[0,2,0],[1,0,0]])
        w=GraphletWeighting().fit(train,1)
        np.testing.assert_allclose(w.idf,np.log(3/np.array([2,1])))
        np.testing.assert_array_equal(w.transform([[0,0,999]]).toarray(),[[0,0]])
        before=w.idf.copy();w.transform([[100,99,1000]])
        np.testing.assert_array_equal(w.idf,before)
    def test_skeleton_train_median_missing_and_constants(self):
        x=np.ones((3,64));x[:,0]=[1,np.nan,3];x[:,1]=np.nan
        s=SkeletonScaling().fit([x]);self.assertEqual(s.median[0],2);self.assertEqual(s.median[1],0)
        before=s.mean.copy();out=s.transform(np.full((1,64),np.nan))
        self.assertTrue(np.isfinite(out).all());self.assertEqual(out.shape,(1,72))
        s.transform(np.full((2,64),1e9));np.testing.assert_array_equal(before,s.mean)
    def test_empty_window_cost(self):
        z=sparse.csr_matrix([[0.,0.],[1.,0.]])
        np.testing.assert_array_equal(local_cost(z,z,'cosine'),[[0,1],[1,0]])
    def test_shuffle_preserves_all_windows(self):
        a=np.arange(20).reshape(10,2);b=shuffle_windows(a,'vid7',501)
        self.assertEqual(sorted(map(tuple,a)),sorted(map(tuple,b)))
        np.testing.assert_array_equal(b,shuffle_windows(a,'vid7',501))

class AlgorithmTests(unittest.TestCase):
    def test_dtw_against_full_dynamic_program(self):
        rng=np.random.RandomState(3)
        for n,m in [(1,1),(1,6),(5,2),(4,4)]:
            cost=rng.rand(n,m);table=np.full((n+1,m+1),np.inf);table[0,0]=0
            for i in range(n):
                for j in range(m):table[i+1,j+1]=cost[i,j]+min(table[i,j],table[i+1,j],table[i,j+1])
            self.assertAlmostEqual(dtw_cost(cost),table[-1,-1]/(n+m),places=12)
            self.assertAlmostEqual(dtw_cost(cost),dtw_cost(np.ascontiguousarray(cost.T)),places=12)
    def test_dtw_identity_repeated_speed_and_order(self):
        a=np.eye(3)
        self.assertAlmostEqual(dtw(a,np.repeat(a,2,axis=0)),0)
        self.assertGreater(dtw(a,a[::-1]),0)
    def test_pam_matches_exhaustive_small_problem(self):
        from itertools import combinations
        x=np.array([0,1,2,10,11,12])
        d=abs(x[:,None]-x[None,:]).astype(float)
        model=KMedoids(2,501,10).fit(d)
        best=min(d[:,list(ms)].min(axis=1).sum() for ms in combinations(range(6),2))
        self.assertEqual(model.objective,best)
        np.testing.assert_array_equal(model.labels,model.predict(d))
    def test_pam_duplicates_all_zero(self):
        model=KMedoids(3,501,2).fit(np.zeros((5,5)))
        self.assertEqual(len(set(model.medoid_indices)),3);self.assertEqual(model.objective,0)
    def test_independent_v_matches_sklearn(self):
        rng=np.random.RandomState(4)
        for _ in range(10):
            y=rng.randint(4,size=30);p=rng.randint(3,size=30);table=np.zeros((4,3))
            np.add.at(table,(y,p),1)
            self.assertAlmostEqual(contingency_v(table[None])[0],v_measure_score(y,p),places=12)
    def test_recording_split_disjoint(self):
        meta=[{'day':'a','recording':'a/r'},{'day':'b','recording':'b/r'},{'day':'a','recording':'a/r'}]
        splits=make_splits(meta)
        self.assertEqual(splits[1]['test'],[0,2]);self.assertEqual(splits[1]['train'],[1])
    def test_public_unlabeled_api_and_no_mutation_by_test(self):
        counts=np.eye(6);windows=[sparse.csr_matrix(counts[i:i+1]) for i in range(6)]
        data={'counts':counts,'metadata':[{'clip_id':f'vid{i}'} for i in range(6)],'windows':{8:windows}}
        cfg=c.config();cfg.update(n_clusters=2,minimum_document_frequency=1)
        cfg['kmedoids']['n_init']=2
        with patch('common.config',return_value=cfg):
            model=SequenceLearner().fit(data,np.array([0,1,2,3]))
            before=model.weighting.idf.copy()
            self.assertEqual(model.predict(data,[4,5]).shape,(2,))
            np.testing.assert_array_equal(before,model.weighting.idf)
            self.assertEqual(model.train_clip_ids,['vid0','vid1','vid2','vid3'])
    def test_batched_distances_match_public_api_with_empty_windows(self):
        import tempfile
        import joblib
        from pathlib import Path
        from study import distance_task,distance_path
        windows=[sparse.csr_matrix(a) for a in [
            [[1,0,0],[0,0,0],[0,1,0]], [[0,1,0],[0,0,1]], [[1,0,0]],
            [[0,0,0],[0,0,2],[1,0,0]], [[0,1,0]]]]
        counts=np.stack([np.asarray(a.sum(axis=0)).ravel() for a in windows])
        data={'counts':counts,'metadata':[{'clip_id':f'vid{i}'} for i in range(5)],'windows':{8:windows}}
        cfg=c.config();cfg['minimum_document_frequency']=1;cfg['seeds']=[501,502]
        split={'name':'test','train':[0,1,2],'test':[3,4]}
        with tempfile.TemporaryDirectory() as tmp,patch('common.OUT',Path(tmp)),patch('common.config',return_value=cfg):
            joblib.dump(data,Path(tmp)/'prepared.joblib')
            distance_task((split,'graphlet_dtw',8))
            for method,seed in [('graphlet_dtw',501),('graphlet_shuffled',501),('graphlet_shuffled',502)]:
                learner=SequenceLearner(method,seed,8);seq=learner.encode_fit(data,split['train'])
                d=np.load(distance_path('test',method,8,seed))
                for i in range(5):
                    for j in range(5):self.assertAlmostEqual(d[i,j],dtw(seq[i],seq[j]),places=12)

if __name__=='__main__':unittest.main(verbosity=2)
