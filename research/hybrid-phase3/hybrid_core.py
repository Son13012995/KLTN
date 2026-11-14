"""One model joins midpoint-three-phase structure and global graphlet similarity."""
import hybrid_common as c
import numpy as np
from scipy.linalg import eigh,solve
from sklearn.cluster import SpectralClustering
from sklearn.metrics import pairwise_distances
from sklearn.preprocessing import normalize
from collections import Counter
import cd_core

def fit_encoders(data,tr):
    phase=c.t.Encoder({'raw':'hard3','bins':3,'weighting':'legacy32'}).fit(data,tr)
    global_=c.t.Encoder({'raw':'counts','bins':1,'weighting':'sqrt'}).fit(data,tr)
    return [phase,global_]

def graph_from_distance(d):
    d=d.copy();np.fill_diagonal(d,np.inf);k=min(int(np.ceil(np.sqrt(len(d)))),len(d)-1)
    ids=np.argsort(d,axis=1,kind='stable')[:,:k];sigma=np.take_along_axis(d,ids[:,-1:],axis=1).ravel()
    positive=sigma[sigma>1e-12];fallback=float(np.median(positive)) if len(positive) else 1.
    sigma=np.where(sigma>1e-12,sigma,fallback)
    support=np.zeros_like(d,dtype=bool);np.put_along_axis(support,ids,True,axis=1);support|=support.T
    w=np.zeros_like(d);w[support]=np.exp(-d[support]**2/(sigma[:,None]*sigma[None,:])[support]);scale=w.sum()/len(w);w/=scale
    return w,{'k':k,'sigma':sigma,'scale':scale,'fallback':fallback}

def query_graph(d,state):
    k=state['k'];ids=np.argsort(d,axis=1,kind='stable')[:,:k];radius=np.take_along_axis(d,ids[:,-1:],axis=1).ravel()
    radius=np.where(radius>1e-12,radius,state['fallback'])
    support=d<=state['sigma'][None,:];np.put_along_axis(support,ids,True,axis=1)
    weights=np.exp(-d**2/(radius[:,None]*state['sigma'][None,:]));weights[~support]=0
    return weights/state['scale']

def nystrom(cross,embedding,eigenvalues):
    degree=cross.sum(1);assert np.all(degree>0)
    return (cross/degree[:,None])@(embedding/eigenvalues[None,:])

def prepare(x,spec):
    alpha=spec['global_fraction'];fusion=spec.get('fusion','graph')
    distances=[pairwise_distances(v.toarray()) for v in x];parts=[graph_from_distance(d) for d in distances]
    state={'distances':distances,'views':[v[1] for v in parts]}
    if fusion=='graph':w=(1-alpha)*parts[0][0]+alpha*parts[1][0]
    elif fusion=='distance':
        d=np.sqrt(np.maximum(0,(1-alpha)*distances[0]**2+alpha*distances[1]**2));w,state['mixed']=graph_from_distance(d)
    elif fusion=='consensus':
        d=np.clip(1-(x[1]@x[1].T).toarray(),0,2);np.fill_diagonal(d,0)
        models=[c.t.KMedoids(k=11,seed=seed,n_init=10).fit(d) for seed in [501,502,503,504,505]]
        p=np.array([m.labels for m in models]);co=np.mean(p[:,:,None]==p[:,None,:],axis=0);np.fill_diagonal(co,0);scale=co.sum()/len(co);co/=scale
        state.update(global_medoids=[m.medoid_indices for m in models],global_labels=p,co_scale=scale)
        w=(1-alpha)*parts[0][0]+alpha*co
    else:raise ValueError(fusion)
    degree=w.sum(1);normalized=w/np.sqrt(degree[:,None]*degree[None,:]);values,u=eigh(normalized,subset_by_index=[len(w)-11,len(w)-1]);values=values[::-1];u=u[:,::-1]
    assert values.min()>1e-7,'Ill-conditioned extension'
    embedding=u/np.sqrt(degree[:,None]);state.update(graph=w,embedding=embedding,eigenvalues=values)
    return state

def query_state(x,xtrain,state,spec):
    alpha=spec['global_fraction'];fusion=spec.get('fusion','graph');distances=[pairwise_distances(v.toarray(),tr.toarray()) for v,tr in zip(x,xtrain)]
    if fusion=='graph':cross=(1-alpha)*query_graph(distances[0],state['views'][0])+alpha*query_graph(distances[1],state['views'][1])
    elif fusion=='distance':cross=query_graph(np.sqrt(np.maximum(0,(1-alpha)*distances[0]**2+alpha*distances[1]**2)),state['mixed'])
    else:
        root_d=np.clip(1-(x[1]@xtrain[1].T).toarray(),0,2)
        labels=np.array([root_d[:,m].argmin(1) for m in state['global_medoids']]);co=np.mean(labels[:,:,None]==state['global_labels'][:,None,:],axis=0)/state['co_scale']
        cross=(1-alpha)*query_graph(distances[0],state['views'][0])+alpha*co
    return cross,distances

def fit(x,state,spec,seed,weights):
    estimator=SpectralClustering(n_clusters=11,n_components=11,affinity='precomputed',assign_labels='kmeans',n_init=20,eigen_solver='arpack',eigen_tol=0.,random_state=seed)
    labels=estimator.fit_predict(state['graph']);centers=np.stack([state['embedding'][labels==k].mean(0) for k in range(11)])
    model={'labels':labels,'embedding_centers':centers,'seed':seed,'spec':spec,'weights':weights}
    mode=spec['transfer']
    if mode.startswith('ridge'):
        beta=spec.get('transfer_global_fraction',.5);kernel=(1-beta)*(x[0]@x[0].T).toarray()+beta*(x[1]@x[1].T).toarray()
        target=np.eye(11)[labels] if mode=='ridge_labels' else state['embedding'];reg=spec.get('ridge',1.)
        model['coefficients']=solve(kernel+np.diag(reg/weights),target,assume_a='pos')
    return model

def predict(model,x,xtrain,state,query=None):
    spec=model['spec'];mode=spec['transfer'];cross,ds=query if query is not None else query_state(x,xtrain,state,spec)
    if mode=='nystrom':return pairwise_distances(nystrom(cross,state['embedding'],state['eigenvalues']),model['embedding_centers']).argmin(1)
    if mode=='knn5':
        d=(1-spec['global_fraction'])*ds[0]**2+spec['global_fraction']*ds[1]**2;ids=np.argsort(d,axis=1,kind='stable')[:,:5];result=[]
        for neighbors in ids:
            values=model['labels'][neighbors];votes=Counter(values);best=max(votes.values());result.append(next(int(v) for v in values if votes[v]==best))
        return np.array(result)
    if mode=='global_average':
        sim=(x[1]@xtrain[1].T).toarray()
        scores=np.stack([np.average(sim[:,model['labels']==k],axis=1,weights=model['weights'][model['labels']==k]) for k in range(11)],axis=1)
        return scores.argmax(1)
    if mode.startswith('ridge'):
        beta=spec.get('transfer_global_fraction',.5);kernel=(1-beta)*(x[0]@xtrain[0].T).toarray()+beta*(x[1]@xtrain[1].T).toarray();z=kernel@model['coefficients']
        return z.argmax(1) if mode=='ridge_labels' else pairwise_distances(z,model['embedding_centers']).argmin(1)
    raise ValueError(mode)
