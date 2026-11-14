import unittest
import ensemble as b
import numpy as np
from scipy import sparse
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits


class EnsembleTests(unittest.TestCase):
    def setUp(self):
        rng=np.random.RandomState(42);self.phase=np.array([np.tile(np.arange(11),3) for _ in range(5)])
        self.phase[1,0]=1;self.phase[2,2]=5
        self.global_=np.array([rng.randint(0,11,33) for _ in range(5)])
        self.x=[sparse.csr_matrix(rng.rand(33,13)),sparse.csr_matrix(rng.rand(33,8))]

    def test_cluster_name_permutation_has_no_effect(self):
        for spec in b.protocol()['methods']:
            p,_=b.consolidate(self.phase,self.global_,spec)
            q,_=b.consolidate(10-self.phase,10-self.global_,spec)
            self.assertEqual(adjusted_rand_score(p,q),1)

    def test_zero_global_weight_does_not_depend_on_global_partition(self):
        spec={'fusion':'coassociation','global_fraction':0}
        p,d=b.consolidate(self.phase,self.global_,spec);q,e=b.consolidate(self.phase,np.zeros_like(self.global_),spec)
        np.testing.assert_array_equal(p,q);np.testing.assert_array_equal(d['coassociation'],e['coassociation'])

    def test_identical_members_preserve_partition(self):
        phase=np.repeat(self.phase[:1],5,axis=0)
        for fusion in ['representative','coassociation']:
            p,_=b.consolidate(phase,self.global_,{'fusion':fusion,'global_fraction':0})
            self.assertEqual(adjusted_rand_score(p,phase[0]),1)

    def test_transfer_queries_are_independent(self):
        state=b.a.prepare(self.x,{'fusion':'graph','global_fraction':0})
        for spec in b.protocol()['methods']:
            labels,_=b.consolidate(self.phase,self.global_,spec);model=b.transfer_model(labels,self.x,spec,np.ones(33))
            pred=b.predict(model,[v[:3] for v in self.x],self.x,state)
            singles=[b.predict(model,[v[i:i+1] for v in self.x],self.x,state)[0] for i in range(3)]
            np.testing.assert_array_equal(pred,singles)


if __name__=='__main__':
    with threadpool_limits(limits=1):unittest.main(verbosity=2)
