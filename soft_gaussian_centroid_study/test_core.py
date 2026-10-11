import sg_common as c
import sg_core as a
import numpy as np,unittest
from scipy import sparse


class Tests(unittest.TestCase):
    def test_mass_and_symmetry(self):
        t=np.array([0.,1/6,1/3,.5,2/3,5/6,.999])
        for sigma in c.config()['sigma'].values():
            w=a.gaussian_memberships(t*1000,t*1000,1000,sigma)
            np.testing.assert_allclose(w.sum(1),1,atol=1e-15)
            np.testing.assert_allclose(w[1],w[5,::-1],atol=1e-15)
            self.assertEqual(w[1].argmax(),0);self.assertEqual(w[3].argmax(),1);self.assertEqual(w[5].argmax(),2)

    def test_gaussian_is_smooth_at_old_boundaries(self):
        for t in [1/3,2/3]:
            w=a.gaussian_memberships(np.array([t-1e-8,t+1e-8])*1000,np.array([t-1e-8,t+1e-8])*1000,1000,1/6)
            self.assertLess(abs(w[0]-w[1]).max(),1e-6)

    def test_row_preserves_graphword_counts(self):
        row=a.gaussian_row([['A',0,2],['A',3,6],['B',2,9]],10,{'A':0,'B':1},1/6)
        np.testing.assert_allclose(sum(row[:,j*2:(j+1)*2] for j in range(3)).toarray(),[[2,1]],atol=1e-14)

    def test_not_linear_memberships(self):
        t=np.array([.2,.4,.6,.8])*100
        g=a.gaussian_memberships(t,t,100,1/6);linear=c.t.memberships(t,t,100,3,'soft')
        self.assertGreater(abs(g-linear).max(),.01)

    def test_centroid_norm_and_scale_invariance(self):
        from sklearn.preprocessing import normalize
        raw=sparse.csr_matrix([[.1,.1],[.9,.0]]);centers={'raw':raw,'unit':normalize(raw),'norms':np.sqrt(np.asarray(raw.power(2).sum(1)).ravel())}
        x=sparse.csr_matrix([[1.,1.]])/np.sqrt(2)
        self.assertEqual(a.centroid_predict(x,centers,False)[0],1)
        self.assertEqual(a.centroid_predict(x,centers,True)[0],0)
        raw2=raw.multiply(np.array([[7],[.03]])).tocsr()
        cc={'raw':raw2,'unit':normalize(raw2),'norms':np.sqrt(np.asarray(raw2.power(2).sum(1)).ravel())}
        np.testing.assert_array_equal(a.centroid_predict(x,cc,True),a.centroid_predict(x,centers,True))

    def test_day_weighted_mean_formula(self):
        labels=np.repeat(np.arange(11),2);x=sparse.csr_matrix(np.tile([[1.,0],[0,1.]],(11,1)));weights=np.tile([1.,3.],11)
        centers=a.mean_centers(x,labels,weights)
        np.testing.assert_allclose(centers['raw'].toarray(),np.tile([.25,.75],(11,1)))
        np.testing.assert_allclose(np.asarray(centers['unit'].power(2).sum(1)).ravel(),1)
        np.testing.assert_allclose((x@centers['raw'].T).toarray(),(x@centers['unit'].T).toarray()*centers['norms'][None,:])

    def test_zero_query_is_explicit(self):
        raw=sparse.eye(11,format='csr');centers={'raw':raw,'unit':raw,'norms':np.ones(11)}
        np.testing.assert_array_equal(a.centroid_predict(sparse.csr_matrix((1,11)),centers,True),[-1])


if __name__=='__main__':unittest.main(verbosity=2)
