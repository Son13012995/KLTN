"""Synthetic arrays below are unit checks, never benchmark results."""
import unittest, copy, pickle
import numpy as np
import study as s

class Integrity(unittest.TestCase):
    def test_future_target_and_censoring(self):
        r=np.array([0]*16+[1,1,0,2,2,2,1,1,1]+[14]*7)
        self.assertEqual(s.event_target(r,16,16),(2,4,6))
        self.assertIsNone(s.event_target(r,16,32))
        r[-1]=-1; self.assertIsNone(s.event_target(r,16,16))
        r=np.array([14]*16+[3,3,3]+[14]*13)
        self.assertEqual(s.event_target(r,16,16),(3,1,3))
        r=np.array([0]*16+[0]*14+[1]*2)
        self.assertEqual(s.event_target(r,16,16),(14,None,None))
    def test_future_cannot_change_past(self):
        rng=np.random.default_rng(10); x=rng.normal(size=(48,272)); r=np.repeat([0,1,2],16)
        a=s.past_view(x,r,16); x[16:]=999; r[16:]=14; b=s.past_view(x,r,16)
        for k in a: np.testing.assert_array_equal(a[k],b[k])
    def test_features_ignore_labels_and_targets(self):
        x=np.arange(32*272).reshape(32,272); r=np.repeat([0,1],16)
        a=dict(id='unit:16',**s.past_view(x,r,16)); b=copy.deepcopy(a)
        b.update(label='arbitrary',activity='changed',targets={16:np.eye(15)[4]})
        for kind in s.CFG['logit_features']:
            np.testing.assert_array_equal(s.feature_matrix([a],kind,101),s.feature_matrix([b],kind,101))
    def test_order_control_preserves_current_and_bag(self):
        r=np.arange(32)%15; x=np.arange(32*272).reshape(32,272)
        a=dict(id='unit:16',**s.past_view(x,r,16))
        original=s.feature_matrix([a],'region_order',101)[0][120:].reshape(16,15)
        shuffled=s.feature_matrix([a],'region_shuffled',101)[0][120:].reshape(16,15)
        np.testing.assert_array_equal(original.sum(0),shuffled.sum(0))
        np.testing.assert_array_equal(original[-1],shuffled[-1])
    def test_real_split_memory_and_snapshot(self):
        samples,split,_=s.load_data()
        groups=[set(split[k]) for k in ('train','test','audit','anchor')]
        for i,a in enumerate(groups):
            for b in groups[i+1:]: self.assertFalse(a&b)
        train=[x for x in samples if x['recording'] in groups[0] and x['day']=='2016-04-05']
        mem=s.memory(train,101); self.assertLessEqual(len(mem),2048)
        self.assertLessEqual(max(s.Counter(x['recording'] for x in mem).values()),16)
        model=s.Logit('region_dwell',101,.3,16).fit(mem); obs=s.sanitize(mem[:8]); p=model.predict(obs)
        np.testing.assert_array_equal(p,pickle.loads(pickle.dumps(model)).predict(obs))
        np.testing.assert_allclose(p.sum(1),1)
        for a,q in zip(obs,p):
            if a['current']<14:self.assertEqual(q[a['current']],0)
        targets=np.array([x['targets'][16].argmax() for x in mem[:8]])
        np.testing.assert_allclose(s.scores(p,targets)[0],((p-np.eye(15)[targets])**2).sum(1))

if __name__=='__main__': unittest.main()
