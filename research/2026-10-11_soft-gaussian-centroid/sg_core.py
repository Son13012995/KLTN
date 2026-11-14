import sg_common as c
import numpy as np
from scipy import sparse
from sklearn.preprocessing import normalize
import cd_core


def gaussian_memberships(start,end,frames,sigma):
    start=np.asarray(start,dtype=float);end=np.asarray(end,dtype=float)
    if frames<1 or not np.isfinite(sigma) or sigma<=0 or np.any(~np.isfinite(start+end)) or np.any(start<0) or np.any(end<start) or np.any(end>=frames):
        raise ValueError('Invalid occurrence interval or Gaussian width')
    midpoint=(start+end)/(2*frames);centers=np.array([1/6,1/2,5/6])
    logits=-(midpoint[:,None]-centers[None,:])**2/(2*sigma**2);logits-=logits.max(axis=1,keepdims=True)
    mass=np.exp(logits);mass/=mass.sum(1,keepdims=True)
    return mass


def gaussian_row(occurrences,frames,lookup,sigma):
    words=np.array([lookup[str(o[0])] for o in occurrences],dtype=int)
    mass=gaussian_memberships([o[1] for o in occurrences],[o[2] for o in occurrences],frames,sigma)
    indices=(np.arange(3)[None,:]*len(lookup)+words[:,None]).ravel()
    return sparse.coo_matrix((mass.ravel(),(np.zeros(len(indices),dtype=int),indices)),shape=(1,3*len(lookup))).tocsr()


def mean_centers(x,labels,weights):
    centers=[]
    for k in range(11):
        mask=labels==k
        if not mask.any():raise ValueError('Empty learned cluster')
        centers.append(sparse.csr_matrix(x[mask].multiply(weights[mask,None]).sum(axis=0)/weights[mask].sum()))
    raw=sparse.vstack(centers,format='csr');norms=np.sqrt(np.asarray(raw.power(2).sum(axis=1)).ravel())
    return {'raw':raw,'unit':normalize(raw).tocsr(),'norms':norms}


def centroid_predict(x,centers,unit):
    mu=centers['unit' if unit else 'raw'];scores=(x@mu.T).toarray()
    scores[:,centers['norms']<=1e-12]=-np.inf
    p=scores.argmax(1);p[np.asarray(x.power(2).sum(axis=1)).ravel()<=1e-24]=-1
    return p


def fit_group(data,tr,profile,seeds):
    enc=c.t.Encoder(profile).fit(data,tr)
    rootenc=c.t.Encoder({'raw':'counts','bins':1,'weighting':'sqrt'}).fit(data,tr)
    x=enc.transform(data,tr);root=rootenc.transform(data,tr)
    assert np.all(np.asarray(x.power(2).sum(1)).ravel()>0) and np.all(np.asarray(root.power(2).sum(1)).ravel()>0)
    geometry=c.t.spectral_geometry(x) if profile['backend']=='spectral' else c.t.distances(x)
    weights=cd_core.sample_weights(data['metadata'],tr,'day');models=[]
    for seed in seeds:
        model=c.t.cluster(x,profile,seed,geometry)
        model['centers']={'global':mean_centers(root,model['labels'],weights),'feature':mean_centers(x,model['labels'],weights)}
        models.append(model)
    return {'encoder':enc,'global_encoder':rootenc,'train_x':x,'train_global':root,'models':models,'weights':weights,'profile':profile,'seeds':seeds}


def predict_group(artifact,data,indices):
    x=artifact['encoder'].transform(data,indices);root=artifact['global_encoder'].transform(data,indices)
    result={mode:[] for mode in c.config()['transfers']}
    for model in artifact['models']:
        result['native'].append(c.t.predict(model,x,artifact['train_x']))
        for mode in c.config()['transfers'][1:]:
            view,kind=mode.split('_')
            result[mode].append(centroid_predict(root if view=='global' else x,model['centers'][view],kind=='l2'))
    return {mode:np.array(rows) for mode,rows in result.items()}
