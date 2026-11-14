import st_common as c
import st_core as a
import numpy as np
from scipy import sparse
import unittest
from threadpoolctl import threadpool_limits


class MathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=c.data()
        cls.tr=np.array(c.read(c.WORK/'research/2026-09-23_tssc/outputs/v1/splits.json')[1]['train'])
    def test_zero_alpha_exact_legacy(self):
        p=c.config()['profiles'][0]
        enc=a.HardIdfEncoder(p).fit(self.data,self.tr)
        old=c.t.Encoder(dict(raw='hard3',bins=3,weighting='legacy32')).fit(self.data,self.tr)
        self.assertEqual((enc.transform(self.data,self.tr)-old.transform(self.data,self.tr)).nnz,0)
    def test_softening_keeps_hard_mask_and_idf(self):
        enc=[a.HardIdfEncoder(p).fit(self.data,self.tr) for p in c.config()['profiles'] if p['min_df']==6]
        for obj in enc[1:]:
            np.testing.assert_array_equal(enc[0].keep,obj.keep)
            np.testing.assert_array_equal(enc[0].idf,obj.idf)
    def test_smoothing_before_log(self):
        p=next(p for p in c.config()['profiles'] if p['name']=='blend25_df6')
        enc=a.HardIdfEncoder(p).fit(self.data,self.tr);ids=self.tr[:2]
        raw=.75*self.data['hard3'][ids]+.25*self.data['soft3'][ids]
        expected=c.t.weighted(raw,enc.keep,enc.idf,'legacy32')
        self.assertEqual((expected-enc.transform(self.data,ids)).nnz,0)
    def test_transfer_exact_existing_mix(self):
        ge=c.t.Encoder(dict(raw='counts',bins=1,weighting='sqrt')).fit(self.data,self.tr)
        he=c.t.Encoder(dict(raw='soft3',bins=3,weighting='sqrt',shared=True)).fit(self.data,self.tr)
        old=c.t.Encoder(dict(raw='soft3',bins=3,weighting='sqrt',shared=True,global_fraction=.75)).fit(self.data,self.tr)
        self.assertEqual((a.mix(ge.transform(self.data,self.tr),he.transform(self.data,self.tr),.25)-old.transform(self.data,self.tr)).nnz,0)
    def test_damping_scores_and_zero(self):
        raw=sparse.csr_matrix([[.3,.4],[0.,.9]])
        center={'raw':raw,'norms':np.array([.5,.9])}
        x=sparse.csr_matrix([[1.,0.],[0.,1.],[0.,0.]])
        for gamma in [0,.5,1]:
            expected=(x.toarray()@(raw.toarray()/center['norms'][:,None]**gamma).T).argmax(1);expected[-1]=-1
            np.testing.assert_array_equal(a.assign(x,center,gamma),expected)
    def test_test_counts_cannot_change_fitted_encoder(self):
        p=c.config()['profiles'][2];enc=a.HardIdfEncoder(p).fit(self.data,self.tr)
        te=np.setdiff1d(np.arange(493),self.tr);fake=dict(self.data)
        replacement=self.data['hard3'].tolil(copy=True);replacement[te,:]=0;fake['hard3']=replacement.tocsr()
        second=a.HardIdfEncoder(p).fit(fake,self.tr)
        np.testing.assert_array_equal(enc.keep,second.keep);np.testing.assert_array_equal(enc.idf,second.idf)


if __name__=='__main__':
    with threadpool_limits(limits=1):unittest.main()
