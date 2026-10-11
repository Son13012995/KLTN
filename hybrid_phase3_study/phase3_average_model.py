"""Three-phase spectral training with day-balanced global-histogram mean transfer.

This preserves the original train clustering. Its modest heldout-day gain is
seed-stable on Leeds but its recording-bootstrap interval still includes zero.
"""
import hybrid_common as c
import hybrid_core as a
import numpy as np
from scipy import sparse


class Phase3AverageModel:
    def __init__(self,seed=501):self.seed=int(seed)

    def _set_fitted(self,data,train_indices,encoders,labels):
        self.train_indices_=np.asarray(train_indices,dtype=int);self.encoders_=encoders;self.labels_=np.asarray(labels)
        root=encoders[1].transform(data,self.train_indices_)
        weights=a.cd_core.sample_weights(data['metadata'],self.train_indices_,'day')
        centers=[]
        for k in range(11):
            mask=self.labels_==k;assert mask.any()
            centers.append(sparse.csr_matrix(root[mask].multiply(weights[mask,None]).sum(axis=0)/weights[mask].sum()))
        self.global_centers_=sparse.vstack(centers,format='csr')
        return self

    def fit(self,data,train_indices):
        tr=np.asarray(train_indices,dtype=int);enc=a.fit_encoders(data,tr);x=[e.transform(data,tr) for e in enc]
        state=a.prepare(x,{'fusion':'graph','global_fraction':0})
        labels=a.fit(x,state,{'fusion':'graph','global_fraction':0,'transfer':'knn5'},self.seed,np.ones(len(tr)))['labels']
        return self._set_fitted(data,tr,enc,labels)

    def predict(self,data,indices):
        root=self.encoders_[1].transform(data,indices)
        return (root@self.global_centers_.T).toarray().argmax(1)
