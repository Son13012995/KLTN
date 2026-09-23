import importlib.util,sys,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('temporal_core',Path(__file__).with_name('core.py'))
t=importlib.util.module_from_spec(spec);sys.modules['temporal_core']=t;spec.loader.exec_module(t)
import numpy as np
from scipy import sparse

class TemporalTests(unittest.TestCase):
    def test_mass_and_bins(self):
        occ=[('a',0,2),('b',3,5),('a',6,8),('b',0,8)]
        for bins in range(1,9):
            for mode in ['hard','soft','overlap']:
                row=t.phase_row(occ,9,{'a':0,'b':1},bins,mode).toarray().reshape(bins,2)
                np.testing.assert_allclose(row.sum(axis=0),[2,2],atol=1e-12)
        np.testing.assert_array_equal(t.phase_row(occ[:3],9,{'a':0,'b':1},3).toarray().reshape(3,2),[[1,0],[0,1],[1,0]])
    def test_invalid_intervals(self):
        for start,end in [(-1,2),(3,2),(0,10),(float('nan'),2)]:
            with self.assertRaises(ValueError):t.memberships([start],[end],10,3)
    def test_soft_continuity(self):
        left=t.memberships([3.33332],[3.33332],10,3,'soft')
        right=t.memberships([3.33334],[3.33334],10,3,'soft')
        self.assertLess(np.linalg.norm(left-right),1e-4)
        np.testing.assert_allclose(left.sum(axis=1),1)
    def test_shuffling_preserves_two_marginals(self):
        occ=[('a' if j%3 else 'b',j,j) for j in range(30)]
        a=t.phase_row(occ,30,{'a':0,'b':1},3).toarray().reshape(3,2)
        b=t.phase_row(occ,30,{'a':0,'b':1},3,shuffle_seed=91).toarray().reshape(3,2)
        np.testing.assert_allclose(a.sum(0),b.sum(0));np.testing.assert_allclose(a.sum(1),b.sum(1))
        self.assertFalse(np.array_equal(a,b))
    def test_train_only_idf_and_shared_vocabulary(self):
        raw=sparse.csr_matrix([[3,0,0],[2,1,0],[0,0,500]])
        data={'counts':raw,'hard3':sparse.hstack([raw,raw,raw]).tocsr(),'metadata':[{'day':str(i)} for i in range(3)]}
        e=t.Encoder({'raw':'hard3','bins':3,'shared':True,'min_df':1}).fit(data,[0,1])
        np.testing.assert_array_equal(e.global_keep,[True,True,False]);np.testing.assert_allclose(e.global_idf,[0,np.log(2)])
        changed=dict(data);changed['counts']=sparse.csr_matrix([[3,0,0],[2,1,0],[9999,9999,9999]])
        other=t.Encoder(e.spec).fit(changed,[0,1]);np.testing.assert_array_equal(e.keep,other.keep);np.testing.assert_array_equal(e.idf,other.idf)
    def test_day_balanced_idf(self):
        raw=sparse.csr_matrix([[1,0],[0,1],[0,1],[0,1]])
        keep,idf=t.fit_idf(raw,[0,1,2,3],1,['a','b','b','b'])
        np.testing.assert_allclose(idf,[np.log(2),np.log(2)])
    def test_reversal_and_repeated_vector_invariance(self):
        rng=np.random.RandomState(4);x=t.normalize(rng.rand(12,15));rev=x.reshape(12,3,5)[:,::-1].reshape(12,15)
        np.testing.assert_allclose(t.distances(sparse.csr_matrix(x)),t.distances(sparse.csr_matrix(rev)),atol=1e-14)
        repeated=t.normalize(np.tile(x,(1,3)))
        np.testing.assert_allclose(t.distances(sparse.csr_matrix(x)),t.distances(sparse.csr_matrix(repeated)),atol=1e-14)
    def test_mixture_weight_has_similarity_interpretation(self):
        rng=np.random.RandomState(2);a=t.normalize(rng.rand(8,5));b=t.normalize(rng.rand(8,7));z=np.c_[np.sqrt(.75)*a,np.sqrt(.25)*b]
        np.testing.assert_allclose(z@z.T,.75*(a@a.T)+.25*(b@b.T),atol=1e-14)
    def test_test_batch_independence(self):
        rng=np.random.RandomState(8);train=sparse.csr_matrix(t.normalize(rng.rand(15,8)));x=sparse.csr_matrix(t.normalize(rng.rand(4,8)))
        for model in [{'backend':'medoids','medoids':np.array([1,4,6])},{'backend':'spectral','labels':np.arange(15)%3}]:
            all_pred=t.predict(model,x,train)
            np.testing.assert_array_equal(all_pred,np.concatenate([t.predict(model,x[i:i+1],train) for i in range(4)]))

if __name__=='__main__':unittest.main(verbosity=2)
