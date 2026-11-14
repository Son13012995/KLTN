"""Deployable stable-encoder V7 with exact incremental decoder updates.

The caller supplies already causal prefix graphlets. This does not extract
skeletons from video or discover new graphlet vocabulary/cluster states online.
"""
from pathlib import Path
import copy,pickle
import numpy as np
import study as s
from models import bounded
from incremental_v7 import add_statistics

class OnlineV7:
    def __init__(self,fitted_model,seed,target,last_training_recording):
        if target not in ('occupancy','new_event'):raise ValueError('Unknown target')
        self.model=copy.deepcopy(fitted_model)
        if hasattr(self.model,'full'):del self.model.full
        self.seed=seed;self.target=target;self.last_training_recording=last_training_recording
        self.last_completed_recording=last_training_recording;self.pending=[];self.pending_recordings=0
        self.total_updates=0;self.total_added_windows=0

    def predict(self,observations,horizon=16):
        if horizon not in (16,32):raise ValueError('Horizon must be 16 or 32 observation steps')
        # Whitelist: even accidental target/label fields never reach the model.
        xs=[{k:x[k] for k in ('id','histogram','current','duration')} for x in observations]
        p,z=self.model.predict(xs,horizon)
        if self.target=='new_event':p=s.legalize(p,xs)
        return [{'id':x['id'],'probabilities':a.tolist(),'state':int(state),'model_version':self.model.version,
                 'last_training_recording':self.last_training_recording,'horizon':horizon} for x,a,state in zip(xs,p,z)]

    def update_completed_recording(self,samples,recording=None):
        records={x['recording'] for x in samples}
        if len(records)>1:raise ValueError('One complete recording per update call; mixed recordings rejected')
        recording=recording or next(iter(records),None)
        if recording is None or (records and records!={recording}):raise ValueError('Recording identity missing or inconsistent')
        if recording<=self.last_completed_recording:raise ValueError('Duplicate or out-of-order recording')
        chosen=bounded(samples,self.seed)
        keep=('id','clip','recording','day','cut','current','duration','histogram','targets','counts','tags','valid_input')
        self.pending.extend({k:copy.deepcopy(x[k]) for k in keep if k in x} for x in chosen)
        self.pending_recordings+=1;self.last_completed_recording=recording
        assert len(self.pending)<=80
        if self.pending_recordings<5:
            return {'updated':False,'reason':'waiting_for_five_completed_recordings','pending_recordings':self.pending_recordings,'pending_windows':len(self.pending)}
        count=len(self.pending)
        if not count:
            self.pending=[];self.pending_recordings=0
            return {'updated':False,'reason':'no_eligible_completed_windows','pending_recordings':0,'pending_windows':0}
        add_statistics(self.model.decoder,self.pending,self.model.states(self.pending))
        self.model.version+=1;self.total_updates+=1;self.total_added_windows+=count
        self.last_training_recording=recording;self.pending=[];self.pending_recordings=0
        return {'updated':True,'new_windows':count,'version':self.model.version,'last_training_recording':recording,
                'old_replay_windows':0,'encoder_changed':False}

    def snapshot(self,path):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(pickle.dumps(self,protocol=5))

    @staticmethod
    def restore_trusted(path):
        # Pickle is executable: only use this on this project's own local files.
        value=pickle.loads(Path(path).read_bytes())
        if not isinstance(value,OnlineV7):raise TypeError('Not an OnlineV7 snapshot')
        return value
