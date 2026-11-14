import gt_common as c
import gt_core as a
from gt_prepare import interval_row
import unittest
import numpy as np
from scipy import sparse
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits


class CoreTests(unittest.TestCase):
    def test_inclusive_overlap_and_mass(self):
        row=interval_row([('w',0,11)],12,{'w':0}).toarray()[0]
        np.testing.assert_allclose(row,[1/3]*3)
        np.testing.assert_allclose(interval_row([('w',2,5)],12,{'w':0}).toarray()[0],[.5,.5,0])
        with self.assertRaises(ValueError):interval_row([('w',0,12)],12,{'w':0})
    def test_duration_is_different_from_unit_overlap(self):
        events=[('a',0,1),('b',0,11)];lookup={'a':0,'b':1}
        unit=interval_row(events,12,lookup).toarray().reshape(3,2).sum(0)
        duration=interval_row(events,12,lookup,1).toarray().reshape(3,2).sum(0)
        np.testing.assert_allclose(unit,[1,1]);np.testing.assert_allclose(duration,[2,12])
    def test_quadratic_simplex_solver(self):
        coeff=np.array([.5,4.,1.2]);neighbor=np.array([.3,.6,.1]);degree=1.;lam=13.
        theta=a.quadratic_row(coeff,neighbor,degree,lam)
        fn=lambda x: -np.sum(coeff*np.log(x))+lam*degree*np.sum(x*x)-2*lam*neighbor@x
        opt=minimize(fn,np.ones(3)/3,method='SLSQP',bounds=[(1e-9,1)]*3,
            constraints={'type':'eq','fun':lambda x:x.sum()-1},options={'ftol':1e-12,'maxiter':200})
        self.assertTrue(opt.success);self.assertLess(abs(fn(theta)-opt.fun),1e-9)
        grad=coeff/theta-2*lam*(degree*theta-neighbor)
        np.testing.assert_allclose(grad,grad.mean(),rtol=1e-9,atol=1e-9)
    def test_no_graph_closed_form(self):
        coeff=np.array([[1.,2.,3.],[2.,1.,4.]])
        w=sparse.csr_matrix([[0.,1.],[1.,0.]])
        theta=a.graph_theta(coeff,np.ones((2,3))/3,w.indptr,w.indices,w.data,0.,3)
        np.testing.assert_allclose(theta,coeff/coeff.sum(1,keepdims=True))
    def test_graph_gem_objective_and_probabilities(self):
        rng=np.random.RandomState(5);x=sparse.csr_matrix(rng.poisson(2,size=(15,20)).astype(float))
        w=sparse.csr_matrix((np.ones((15,15))-np.eye(15))/14)
        for rho in [0.,1.]:
            model=a.fit_map(x,w,dict(init='random',rho=rho),501,None,1)
            self.assertGreaterEqual(np.diff(model['objective']).min(),-1e-8)
            for probabilities in [model['theta'],model['phi']]:
                np.testing.assert_allclose(probabilities.sum(1),1,atol=1e-12)
                self.assertTrue((probabilities>0).all())
    def test_gibbs_initial_integer_margins(self):
        x=np.array([[2,1,0],[0,3,1],[1,0,2]],dtype=np.int32)
        model=a.InitializedGibbs(501,.01,np.array([1,3,7]));model._initialize(x)
        np.testing.assert_array_equal(model.ndz_.sum(1),x.sum(1))
        np.testing.assert_array_equal(model.nzw_.sum(0),x.sum(0))
        np.testing.assert_array_equal(model.ndz_.sum(0),model.nzw_.sum(1))
        self.assertTrue(np.equal(model.ndz_,np.floor(model.ndz_)).all())
    def test_query_batch_independence(self):
        rng=np.random.RandomState(7);x=sparse.csr_matrix(rng.poisson(2,size=(15,10)).astype(float))
        w=sparse.csr_matrix((np.ones((15,15))-np.eye(15))/14)
        model=a.fit_map(x,w,dict(init='random',rho=1.),501,None,1)
        links=sparse.csr_matrix(np.ones((2,15))/15)
        pred,_=a.infer_map(x[:2],model,links)
        single,_=a.infer_map(x[:1],model,links[:1])
        np.testing.assert_allclose(pred[0],single[0],atol=1e-7)
    def test_duration_encoder_train_mask_and_mass(self):
        counts=sparse.csr_matrix([[2,1],[3,1],[4,1],[2,1],[2,1],[1,1],[0,100]])
        temp=sparse.hstack([counts*2,counts*3,counts*5],format='csr')
        d={'counts':counts,'duration':temp};encoder=a.TopicEncoder('duration').fit(d,np.arange(6))
        x=encoder.transform(d,np.arange(7)).toarray();np.testing.assert_allclose(x.sum(1),2*counts.toarray().sum(1))
        d2=dict(d);d2['counts']=sparse.vstack([counts[:6],sparse.csr_matrix([[1000,0]])],format='csr')
        other=a.TopicEncoder('duration').fit(d2,np.arange(6));np.testing.assert_array_equal(encoder.keep,other.keep)
    def test_deterministic_reuse_requires_same_partition(self):
        x=sparse.csr_matrix(np.random.RandomState(9).poisson(2,size=(15,12)).astype(float))
        d={'counts':x,'hard3':sparse.hstack([x,x,x],format='csr')}
        labels=np.arange(15)%11;permutation=np.arange(11)[::-1]
        p=dict(name='test',engine='map',view='joint',init='spectral',rho=0.)
        artifact=a.fit_group(d,np.arange(15),p,[501,502],[labels,permutation[labels]])
        self.assertEqual(artifact['actual_optimizations'],1)
        np.testing.assert_array_equal(artifact['models'][0]['theta'],artifact['models'][1]['theta'])


if __name__=='__main__':
    with threadpool_limits(limits=1):unittest.main()
