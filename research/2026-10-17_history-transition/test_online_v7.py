import copy,tempfile,unittest
from pathlib import Path
import numpy as np
import study as s
from online_v7 import OnlineV7
from models import Baseline,Decoder,bounded

class RealDataAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        samples,split,_=s.load_data();s.attach_graphlets(samples)
        cls.train,cls.by,cls.recs,_=s.splits_for(samples,split,'development')
        cls.initial=Baseline('v7_refit',101).fit(cls.train)
        cls.seen=max(x['recording'] for x in cls.train)
    def fresh(self):return OnlineV7(self.initial,101,'new_event',self.seen)
    def test_resume_mid_batch_matches_replay_reference(self):
        live=self.fresh();history=list(self.train)
        for recording in self.recs[:3]:
            xs=self.by[recording];live.update_completed_recording(xs);history.extend(bounded(xs,101))
        with tempfile.TemporaryDirectory(prefix='v7_snapshot_') as tmp:
            path=Path(tmp)/'model.pkl';live.snapshot(path);resumed=OnlineV7.restore_trusted(path)
        self.assertEqual(resumed.pending_recordings,3)
        for recording in self.recs[3:5]:
            xs=self.by[recording];live.update_completed_recording(xs);resumed.update_completed_recording(xs);history.extend(bounded(xs,101))
        query=self.by[self.recs[5]];a=live.predict(query);b=resumed.predict(query)
        self.assertEqual(a,b);self.assertEqual(resumed.pending_recordings,0);self.assertEqual(len(resumed.pending),0)
        reference=copy.deepcopy(self.initial);reference.decoder=Decoder().fit(history,reference.states(history))
        expected=s.legalize(reference.predict(s.sanitize(query),16)[0],query)
        np.testing.assert_allclose([x['probabilities'] for x in a],expected,rtol=0,atol=1e-12)
        self.assertFalse(hasattr(resumed.model,'full'))
    def test_reject_mixed_duplicate_and_out_of_order(self):
        api=self.fresh()
        with self.assertRaises(ValueError):api.update_completed_recording(self.by[self.recs[0]]+self.by[self.recs[1]])
        api.update_completed_recording(self.by[self.recs[1]])
        with self.assertRaises(ValueError):api.update_completed_recording(self.by[self.recs[1]])
        with self.assertRaises(ValueError):api.update_completed_recording(self.by[self.recs[0]])
    def test_future_and_semantic_fields_cannot_change_prediction(self):
        api=self.fresh();xs=copy.deepcopy(self.by[self.recs[0]]);before=api.predict(xs)
        for x in xs:x['targets']={16:np.eye(15)[0]};x['activity']='swapped';x['label']='not used';x['event_info']={16:{'target':13}}
        self.assertEqual(before,api.predict(xs))
    def test_empty_batch_keeps_model_and_explains_reason(self):
        api=self.fresh();version=api.model.version
        for recording in self.recs[:5]:result=api.update_completed_recording([],recording)
        self.assertFalse(result['updated']);self.assertEqual(result['reason'],'no_eligible_completed_windows')
        self.assertEqual(api.model.version,version);self.assertEqual(api.last_training_recording,self.seen)

if __name__=='__main__':unittest.main()
