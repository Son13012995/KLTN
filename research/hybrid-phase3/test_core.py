import hybrid_core as a
import numpy as np,unittest
from scipy import sparse
from threadpoolctl import threadpool_limits

class HybridTests(unittest.TestCase):
    def setUp(self):
        rng=np.random.RandomState(12);self.x=[sparse.csr_matrix(a.normalize(rng.rand(32,12))) for _ in range(2)]
    def test_graph_matches_legacy(self):
        x=self.x[0].toarray();w,state=a.graph_from_distance(a.pairwise_distances(x));old,_=a.c.t.legacy().graph(x,int(np.ceil(np.sqrt(len(x)))))
        np.testing.assert_allclose(w,old,atol=0,rtol=0)
    def test_nystrom_reproduces_train_operator(self):
        spec={'fusion':'graph','global_fraction':.25};state=a.prepare(self.x,spec)
        np.testing.assert_allclose(a.nystrom(state['graph'],state['embedding'],state['eigenvalues']),state['embedding'],atol=1e-12)
    def test_zero_global_fraction_is_legacy(self):
        one=a.prepare(self.x,{'fusion':'graph','global_fraction':0});x2=[self.x[0],self.x[1]*.25]
        two=a.prepare(x2,{'fusion':'graph','global_fraction':0});np.testing.assert_allclose(one['graph'],two['graph'],atol=0)
    def test_all_transfer_modes_batch_independent(self):
        query=[x[:3] for x in self.x]
        for mode in ['knn5','nystrom','ridge_labels','ridge_embedding','global_average']:
            spec={'fusion':'graph','global_fraction':.25,'transfer':mode,'ridge':1}
            state=a.prepare(self.x,spec);model=a.fit(self.x,state,spec,501,np.ones(32));batch=a.predict(model,query,self.x,state)
            single=np.concatenate([a.predict(model,[q[i:i+1] for q in query],self.x,state) for i in range(3)])
            np.testing.assert_array_equal(batch,single)
    def test_ridge_solves_training_pseudo_targets(self):
        spec={'fusion':'graph','global_fraction':.25,'transfer':'ridge_labels','ridge':1,'transfer_global_fraction':.5}
        state=a.prepare(self.x,spec);weights=np.linspace(.5,1.5,32);model=a.fit(self.x,state,spec,501,weights)
        kernel=sum((x@x.T).toarray()/2 for x in self.x)
        np.testing.assert_allclose((kernel+np.diag(1/weights))@model['coefficients'],np.eye(11)[model['labels']],atol=1e-12)
    def test_consensus_permutation_invariant(self):
        spec={'fusion':'consensus','global_fraction':.25};state=a.prepare(self.x,spec);labels=state['global_labels'];renamed=(labels+3)%11
        np.testing.assert_array_equal(labels[:,:,None]==labels[:,None,:],renamed[:,:,None]==renamed[:,None,:])
    def test_distance_fusion_preserves_units(self):
        spec={'fusion':'distance','global_fraction':.25};state=a.prepare(self.x,spec)
        d=np.sqrt(.75*a.pairwise_distances(self.x[0].toarray())**2+.25*a.pairwise_distances(self.x[1].toarray())**2)
        np.testing.assert_allclose(state['graph'],a.graph_from_distance(d)[0],atol=0)

if __name__=='__main__':
    with threadpool_limits(limits=1):unittest.main(verbosity=2)
