"""Integrity tests; tiny constructed inputs are tests, never benchmark data."""
import unittest,copy,pickle
from common import *
from data import features,load_samples
from models import *
from runner import ContinualExperiment,primary_loss
from threadpoolctl import threadpool_limits

class Integrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.limits=threadpool_limits(limits=1)
        cls.samples,cls.manifest,cls.splits=load_samples()
        cls.training=bounded([s for s in cls.samples if s['recording'] in cls.splits['train'] and s['day']=='2016-04-05'],101,80)
        cls.model=GWRModel(101).fit(cls.training)
    def test_source_counts(self):
        self.assertEqual(sum(x['frames'] for x in self.manifest['clips']),67486)
        self.assertEqual(len(self.manifest['clips']),493)
    def test_split_disjoint(self):
        groups=list(self.splits.values())
        for i,a in enumerate(groups):
            for b in groups[i+1:]:self.assertFalse(set(a)&set(b))
        self.assertEqual(len(self.splits['audit']),12)
    def test_future_and_labels_inaccessible_to_predict(self):
        a=copy.deepcopy(self.training[:8]);b=copy.deepcopy(a)
        for s in b:
            s['targets']={16:np.eye(15)[0]};s['activity']='fabricated-test-label'
        pa,za=self.model.predict([visible(s) for s in a],16)
        pb,zb=self.model.predict([visible(s) for s in b],16)
        np.testing.assert_array_equal(pa,pb);np.testing.assert_array_equal(za,zb)
    def test_causal_feature_extraction(self):
        rng=np.random.default_rng(9);names=['head','torso','left_hand','right_hand','left_shoulder','right_shoulder','left_knee','right_knee']
        camera={j:rng.normal(size=(30,3)) for j in names}
        for a in camera.values():a[:,2]+=5
        obj={'obj':np.array([2.,1.,.3])};pos=np.zeros((30,3));yaw=np.zeros(30)
        x,r=features(camera,pos,yaw,obj)
        changed={j:a.copy() for j,a in camera.items()}
        for a in changed.values():a[15:]+=1000
        y,_=features(changed,pos,yaw,obj)
        z,_=features({j:a[:15] for j,a in camera.items()},pos[:15],yaw[:15],obj)
        np.testing.assert_array_equal(x[:15],y[:15]);np.testing.assert_array_equal(x[:15],z)
        changed['left_hand'][10,2]=0
        _,region=features(changed,pos,yaw,obj);self.assertEqual(region[10],-1)
    def test_paper_distance_and_vectorized_encoding(self):
        g=self.model.gwr;c=g.w[0]+.25
        b,_,d=g._match(c)
        expected=np.sum(g.alpha*np.sum((g.w[b]-c)**2,axis=1))
        self.assertAlmostEqual(d,expected)
        seqs=self.model.project(self.training[:4]);zs=g.encode(seqs);slow=[]
        for seq in seqs:
            prev=np.zeros_like(g.w[0])
            for x in seq:
                c=g._context(x,prev);b,_,_=g._match(c);prev=g.w[b].copy()
            slow.append(g.ids[b])
        np.testing.assert_array_equal(zs,slow)
    def test_snapshot_and_resume(self):
        anchors=self.training[-10:];original=ContinualExperiment(copy.deepcopy(self.model),'v8',101,self.training,anchors)
        restored=pickle.loads(pickle.dumps(original))
        incoming=[s for s in self.samples if s['recording'] in self.splits['test']]
        by=defaultdict(list)
        for s in incoming:by[s['recording']].append(s)
        for recording in sorted(by)[:6]:
            a=original.predict(by[recording],'unit')[0];b=restored.predict(by[recording],'unit')[0]
            self.assertEqual(a,b)
            original.update_completed_recording(by[recording]);restored.update_completed_recording(by[recording])
        np.testing.assert_array_equal(original.pending.gwr.w,restored.pending.gwr.w)
        self.assertLessEqual(len(original.memory),2048)
        self.assertLessEqual(len(original.block),80)
        self.assertLessEqual(len(original.model.gwr.ids),128)
        self.assertEqual(original.model.version,0) # Only one validation recording so far.
    def test_memory_is_recording_capped(self):
        memory=bounded(self.samples,101);by=defaultdict(int)
        for s in memory:by[s['recording']]+=1
        self.assertLessEqual(len(memory),2048);self.assertLessEqual(max(by.values()),16)
    def test_expected_brier(self):
        p=np.arange(1,16,dtype=float);p/=p.sum();ys=np.eye(15)[[1,2,2,4]]
        self.assertAlmostEqual(brier(p,ys.mean(axis=0)),np.mean(np.sum((ys-p)**2,axis=1)))
    def test_online_vb_prior_statistics_and_pure_inference(self):
        counts=np.array([[3.,0.,2.,0.],[0.,4.,0.,1.]])
        m=OnlineVB(4,20,101)
        gamma,ss=m.infer(counts,True)
        np.testing.assert_allclose(ss.sum(axis=0),counts.sum(axis=0),atol=1e-10)
        self.assertTrue(np.all(gamma>=1.5));m.partial_fit(counts)
        saved=pickle.dumps(m);p=m.transform(counts)
        self.assertEqual(saved,pickle.dumps(m))
        np.testing.assert_array_equal(p[0],m.transform(counts[:1])[0])
        np.testing.assert_array_equal(p,pickle.loads(saved).transform(counts))
        self.assertTrue(np.isfinite(p).all());np.testing.assert_allclose(p.sum(axis=1),1.)
    def test_training_ignores_semantic_labels(self):
        other=copy.deepcopy(self.training)
        for i,s in enumerate(other):s['activity']=str(i%7);s['label']='unit-test-only'
        m=GWRModel(101).fit(other)
        np.testing.assert_array_equal(m.gwr.w,self.model.gwr.w)
        a,_=m.predict([visible(s) for s in other],16)
        b,_=self.model.predict([visible(s) for s in other],16)
        np.testing.assert_array_equal(a,b)

if __name__=='__main__':unittest.main(verbosity=2)
