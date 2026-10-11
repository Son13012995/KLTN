"""Reusable studied configurations; activity labels are not inputs to fit/predict."""
import sg_common as c
import sg_core as a
import numpy as np


class SoftCentroidModel:
    def __init__(self,profile='gauss_narrow_mix_medoids',transfer='feature_l2',seed=501):
        self.profile=profile;self.transfer=transfer;self.seed=int(seed)
        if transfer not in c.config()['transfers']:raise ValueError('Unknown transfer')
        self.spec=next(p for p in c.config()['profiles'] if p['name']==profile)

    def fit(self,data,train_indices):
        self.train_indices_=np.asarray(train_indices,dtype=int)
        self.artifact_=a.fit_group(data,self.train_indices_,self.spec,[self.seed])
        self.labels_=self.artifact_['models'][0]['labels'].copy()
        return self

    def predict(self,data,indices):
        art=self.artifact_;model=art['models'][0]
        if self.transfer=='native':
            x=art['encoder'].transform(data,indices)
            return c.t.predict(model,x,art['train_x'])
        view,kind=self.transfer.split('_')
        enc=art['global_encoder'] if view=='global' else art['encoder']
        return a.centroid_predict(enc.transform(data,indices),model['centers'][view],kind=='l2')


def package(artifact,transfer,member):
    model=SoftCentroidModel(artifact['profile']['name'],transfer,artifact['seeds'][member])
    model.train_indices_=artifact['encoder'].train_indices.copy()
    model.artifact_={**artifact,'models':[artifact['models'][member]],'seeds':[artifact['seeds'][member]]}
    model.labels_=artifact['models'][member]['labels'].copy()
    return model
