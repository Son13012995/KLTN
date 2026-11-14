"""Train spectral clusters in one space, assign in a separate train-fitted space."""
import st_common as c
import sg_core
import cd_core
import numpy as np
from scipy import sparse
from sklearn.preprocessing import normalize


class HardIdfEncoder:
    def __init__(self,profile):
        self.profile=profile
    def fit(self,data,indices):
        self.train_indices=np.asarray(indices,dtype=int)
        self.keep,self.idf=c.t.fit_idf(data['hard3'],self.train_indices,self.profile['min_df'])
        return self
    def transform(self,data,indices):
        ids=np.asarray(indices,dtype=int);alpha=self.profile['alpha']
        raw=data['hard3'][ids] if alpha==0 else (1-alpha)*data['hard3'][ids]+alpha*data[self.profile['raw']][ids]
        return c.t.weighted(raw,self.keep,self.idf,'legacy32')


def mix(g,h,lam):
    if lam==0:return g
    if lam==1:return h
    return normalize(sparse.hstack([np.sqrt(1-lam)*g,np.sqrt(lam)*h],format='csr')).tocsr()


def assign(x,center,gamma):
    norms=center['norms']
    factor=np.divide(1.,norms**gamma,out=np.zeros_like(norms),where=norms>1e-12)
    scores=(x@center['raw'].multiply(factor[:,None]).T).toarray()
    scores[:,norms<=1e-12]=-np.inf
    pred=scores.argmax(axis=1)
    pred[np.asarray(x.power(2).sum(axis=1)).ravel()<=1e-24]=-1
    return pred


def fit_group(data,tr,profile,seeds,reused=None):
    enc=HardIdfEncoder(profile).fit(data,tr);x=enc.transform(data,tr)
    ge=c.t.Encoder(dict(raw='counts',bins=1,weighting='sqrt')).fit(data,tr)
    he=c.t.Encoder(dict(raw='soft3',bins=3,weighting='sqrt',shared=True)).fit(data,tr)
    g,h=ge.transform(data,tr),he.transform(data,tr)
    assert all(np.all(np.asarray(v.power(2).sum(1)).ravel()>0) for v in [x,g,h])
    weights=cd_core.sample_weights(data['metadata'],tr,'day')
    if reused is not None:
        assert profile['name']=='preserve' and reused['seeds']==seeds
        np.testing.assert_array_equal(reused['encoder'].train_indices,tr)
        np.testing.assert_array_equal(enc.keep,reused['encoder'].keep)
        np.testing.assert_array_equal(enc.idf,reused['encoder'].idf)
        assert (x-reused['train_x']).nnz==0
        models=[{key:m[key] for key in ['backend','labels','seed']} for m in reused['models']]
    else:
        geom=c.t.spectral_geometry(x)
        models=[c.t.cluster(x,{'backend':'spectral'},seed,geom) for seed in seeds]
    spaces={lam:mix(g,h,lam) for lam in sorted({pair[0] for pair in c.transfers(profile).values() if pair is not None})}
    for m in models:
        m['centers']={lam:sg_core.mean_centers(z,m['labels'],weights) for lam,z in spaces.items()}
    return dict(encoder=enc,global_encoder=ge,soft_encoder=he,train_x=x,models=models,weights=weights,profile=profile,seeds=seeds)


def predict_group(artifact,data,indices):
    g=artifact['global_encoder'].transform(data,indices)
    h=artifact['soft_encoder'].transform(data,indices)
    result={}
    for name,pair in c.transfers(artifact['profile']).items():
        if pair is None:
            x=artifact['encoder'].transform(data,indices)
            result[name]=np.array([c.t.predict(m,x,artifact['train_x']) for m in artifact['models']])
        else:
            lam,gamma=pair;x=mix(g,h,lam)
            result[name]=np.array([assign(x,m['centers'][lam],gamma) for m in artifact['models']])
    return result


class SpectralSoftTransfer:
    """Activity labels never enter fit/predict. Inputs are prepared QSR histograms."""
    def __init__(self,profile='preserve',transfer='mix25_g100',seed=501):
        self.profile=next(p for p in c.config()['profiles'] if p['name']==profile)
        if transfer not in c.transfers(self.profile):raise ValueError('Unsupported transfer')
        self.transfer,self.seed=transfer,int(seed)
    def fit(self,data,indices):
        self.artifact_=fit_group(data,np.asarray(indices,dtype=int),self.profile,[self.seed])
        self.labels_=self.artifact_['models'][0]['labels'].copy()
        return self
    def predict(self,data,indices):
        return predict_group(self.artifact_,data,indices)[self.transfer][0]


def package(artifact,transfer,member=0):
    model=SpectralSoftTransfer(artifact['profile']['name'],transfer,artifact['seeds'][member])
    model.artifact_={**artifact,'models':[artifact['models'][member]],'seeds':[artifact['seeds'][member]]}
    model.labels_=artifact['models'][member]['labels'].copy()
    return model
