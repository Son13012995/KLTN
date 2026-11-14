"""Frozen candidate: equal phase/global partition consensus with inductive ridge transfer.

Inputs are graphlet count matrices; ground-truth activity labels are never accepted.
Full-cohort clustering is ``labels_``; unseen clips are assigned by ``predict``.
"""
import hybrid_common as c
import hybrid_core as a
import ensemble as b
import numpy as np


class PhaseGlobalConsensus:
    def __init__(self,seeds=(501,502,503,504,505)):
        self.seeds=tuple(seeds)
        self.spec={'name':'coassociation0.5_ridge_labels','fusion':'coassociation','global_fraction':.5,
          'transfer':'ridge_labels','weights':'clip','ridge':1.,'transfer_global_fraction':.5}

    def fit(self,data,train_indices):
        self.train_indices_=np.asarray(train_indices,dtype=int)
        self.encoders_=a.fit_encoders(data,self.train_indices_)
        self.train_x_=[e.transform(data,self.train_indices_) for e in self.encoders_]
        state=a.prepare(self.train_x_,{'fusion':'graph','global_fraction':0})
        phase_spec={'fusion':'graph','global_fraction':0,'transfer':'knn5'}
        phase=np.array([a.fit(self.train_x_,state,phase_spec,seed,np.ones(len(self.train_indices_)))['labels'] for seed in self.seeds])
        root=self.train_x_[1];d=np.clip(1-(root@root.T).toarray(),0,2);np.fill_diagonal(d,0)
        global_=np.array([c.t.KMedoids(k=11,seed=seed,n_init=10).fit(d).labels for seed in self.seeds])
        self.phase_partitions_=phase;self.global_partitions_=global_
        self.labels_,_=b.consolidate(phase,global_,self.spec)
        self.model_=b.transfer_model(self.labels_,self.train_x_,self.spec,np.ones(len(self.train_indices_)))
        return self

    def predict(self,data,indices):
        x=[e.transform(data,indices) for e in self.encoders_]
        kernel=.5*(x[0]@self.train_x_[0].T).toarray()+.5*(x[1]@self.train_x_[1].T).toarray()
        return (kernel@self.model_['coefficients']).argmax(1)
