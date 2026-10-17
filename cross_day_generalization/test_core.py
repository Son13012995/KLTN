import cd_core as a
import numpy as np,unittest,itertools
from scipy import sparse
from scipy.spatial.distance import jensenshannon

class CrossDayTests(unittest.TestCase):
    def test_day_and_recording_weights(self):
        meta=[{'day':'a','recording':'a/1'}]*3+[{'day':'a','recording':'a/2'}]+[{'day':'b','recording':'b/1'}]*2
        w=a.sample_weights(meta,range(6),'day');self.assertAlmostEqual(w[:4].sum(),w[4:].sum());self.assertAlmostEqual(w.mean(),1)
        w=a.sample_weights(meta,range(6),'day_recording');self.assertAlmostEqual(w[:3].sum(),w[3]);self.assertAlmostEqual(w[:4].sum(),w[4:].sum())
    def test_histogram_metrics_against_definitions(self):
        p=np.array([[.1,.3,.6,0],[0,.3,.2,.5]]);q=np.array([[.1,.1,.7,.1],[.5,0,0,.5]])
        for mode in ['chi2','intersection','js']:
            d=a.distance(sparse.csr_matrix(p),sparse.csr_matrix(q),mode)
            for i in range(2):
                for j in range(2):
                    delta=p[i]-q[j];total=p[i]+q[j]
                    expected=(.5*np.sum(np.divide(delta**2,total,out=np.zeros(4),where=total>0)) if mode=='chi2' else .5*abs(delta).sum() if mode=='intersection' else jensenshannon(p[i],q[j],base=2))
                    self.assertAlmostEqual(d[i,j],expected,places=12)
    def test_weighted_pam_swap_is_local_optimum(self):
        x=np.array([0.,1.,2.,8.,9.,16.]);d=abs(x[:,None]-x[None,:]);w=np.array([1.,2.,1.,5.,2.,1.])
        med=a.weighted_pam(d,w,np.array([0,3]));obj=(w*d[:,med].min(1)).sum()
        for j in range(2):
            for h in set(range(6))-set(med):
                swap=med.copy();swap[j]=h;self.assertGreaterEqual((w*d[:,swap].min(1)).sum()+1e-10,obj)
    def test_uniform_pam_reproduces_old(self):
        x=np.random.RandomState(1).rand(20,4);x=a.normalize(x);d=np.maximum(0,1-x@x.T);np.fill_diagonal(d,0)
        old=a.c.t.KMedoids(k=3,seed=501,n_init=10).fit(d);new=a.fit_medoids(d,np.ones(20),501,k=3)
        np.testing.assert_array_equal(old.labels,new['labels']);np.testing.assert_array_equal(old.medoid_indices,new['medoids'])
    def test_train_only_idf(self):
        raw=sparse.csr_matrix([[2,0,1],[1,2,0],[0,0,100]])
        data={'counts':raw,'metadata':[{'day':d} for d in ['a','b','c']]}
        spec={'encoding':'root','min_df':1,'metric':'cosine'};first=a.Encoder(spec).fit(data,[0,1])
        changed=dict(data);changed['counts']=sparse.csr_matrix([[2,0,1],[1,2,0],[99,99,99]])
        second=a.Encoder(spec).fit(changed,[0,1]);np.testing.assert_array_equal(first.idf,second.idf)
    def test_projection_uses_no_target_day(self):
        rng=np.random.RandomState(2);raw=sparse.csr_matrix(rng.randint(0,6,(16,8)))
        data={'counts':raw,'metadata':[{'day':str(i//4)} for i in range(16)]};spec={'encoding':'root','remove_day':.5,'min_df':1}
        first=a.Encoder(spec).fit(data,range(12));other=dict(data);new=raw.toarray();new[12:]*=400;other['counts']=sparse.csr_matrix(new)
        second=a.Encoder(spec).fit(other,range(12));np.testing.assert_allclose(first.basis,second.basis,atol=0)
        np.testing.assert_allclose(first.transform(data,[12]).toarray(),first.transform(data,[12,13]).toarray()[:1],atol=1e-15)
    def test_all_transfers_are_batch_independent(self):
        rng=np.random.RandomState(3);x=sparse.csr_matrix(a.normalize(rng.rand(35,8)));xt=sparse.csr_matrix(a.normalize(rng.rand(3,8)));d=a.distance(x,x);np.fill_diagonal(d,0)
        meta=[{'day':str(i%3),'recording':str(i)} for i in range(35)]
        for mode in ['medoid','centroid','knn5','day_prototypes','average']:
            spec={'metric':'cosine','transfer':mode};model=a.fit(x,d,np.ones(35),meta,range(35),spec,501)
            np.testing.assert_array_equal(a.predict(model,xt,x),np.r_[tuple(a.predict(model,xt[i:i+1],x) for i in range(3))])

if __name__=='__main__':unittest.main(verbosity=2)
