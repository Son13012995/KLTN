"""Label-free temporal representations and clustering. m = bins; K = clusters."""
import importlib.util, sys
from pathlib import Path
if 'final_common' not in sys.modules:
    spec=importlib.util.spec_from_file_location('final_common',Path(__file__).with_name('common.py'))
    c=importlib.util.module_from_spec(spec);sys.modules['final_common']=c;spec.loader.exec_module(c)
else:c=sys.modules['final_common']
import numpy as np
from scipy import sparse
from sklearn.preprocessing import normalize
from sklearn.metrics import pairwise_distances
from sklearn.cluster import SpectralClustering
from collections import Counter
from core import KMedoids

def memberships(start,end,frames,bins,mode='hard'):
    start,end=np.asarray(start,dtype=float),np.asarray(end,dtype=float)
    if frames<1 or bins<1 or not np.all(np.isfinite(start+end)) or np.any(start<0) or np.any(end<start) or np.any(end>=frames):
        raise ValueError('Invalid interval or bin count')
    t=(start+end)/2/frames
    if mode=='hard':
        result=np.zeros((len(t),bins));result[np.arange(len(t)),np.minimum((t*bins).astype(int),bins-1)]=1
    elif mode=='soft':
        z=np.clip(t*bins-.5,0,bins-1);lo=np.floor(z).astype(int);hi=np.minimum(lo+1,bins-1)
        result=np.zeros((len(t),bins));result[np.arange(len(t)),lo]+=1-(z-lo)
        result[np.arange(len(t)),hi]+=z-lo
    elif mode=='overlap':
        edges=np.linspace(0,frames,bins+1)
        result=np.maximum(0,np.minimum(end[:,None]+1,edges[1:])-np.maximum(start[:,None],edges[:-1]))/(end-start+1)[:,None]
    else: raise ValueError(mode)
    return result

def phase_row(occurrences,frames,lookup,bins,mode='hard',shuffle_seed=None):
    words=np.asarray([lookup[str(o[0])] for o in occurrences]);starts=np.asarray([o[1] for o in occurrences]);ends=np.asarray([o[2] for o in occurrences])
    mass=memberships(starts,ends,frames,bins,mode)
    if shuffle_seed is not None:mass=mass[np.random.RandomState(shuffle_seed).permutation(len(mass))]
    i,j=np.nonzero(mass)
    return sparse.coo_matrix((mass[i,j],(np.zeros(len(i),dtype=int),j*len(lookup)+words[i])),shape=(1,bins*len(lookup))).tocsr()

def fit_idf(raw,train,min_df=6,days=None):
    df=np.asarray((raw[train]>0).sum(axis=0)).ravel();keep=df>=min_df
    if not keep.any(): raise ValueError('Empty train vocabulary')
    if days is None:idf=np.log(len(train)/df[keep])
    else:
        day_values=np.asarray(days)[train];rates=[]
        for day in sorted(set(day_values)):
            rows=np.asarray(train)[day_values==day]
            rates.append(np.asarray((raw[rows]>0).mean(axis=0)).ravel()[keep])
        idf=-np.log(np.mean(rates,axis=0))
    return keep,idf

def weighted(raw,keep,idf,kind='log'):
    if kind=='legacy32':
        return sparse.csr_matrix(normalize(np.log1p(raw[:,keep].toarray().astype(np.float32))*idf))
    x=raw[:,keep].astype(np.float64).copy()
    if kind=='log': x.data=np.log1p(x.data);x=x.multiply(idf).tocsr()
    elif kind=='sqrt':
        x=x.multiply(idf).tocsr();x=normalize(x,norm='l1');x.data=np.sqrt(x.data)
    else:raise ValueError(kind)
    return normalize(x,norm='l2').tocsr()

class Encoder:
    def __init__(self,spec):self.spec=spec
    def fit(self,data,train):
        self.train_indices=np.asarray(train,dtype=int);s=self.spec
        counts=data['counts'];raw=data[s['raw']]
        days=[m['day'] for m in data['metadata']] if s.get('day_balanced') else None
        if s.get('shared'):
            self.global_keep,self.global_idf=fit_idf(counts,train,s.get('min_df',6),days)
            self.keep=np.tile(self.global_keep,s['bins']);self.idf=np.tile(self.global_idf,s['bins'])
        else:self.keep,self.idf=fit_idf(raw,train,s.get('min_df',6))
        if s.get('global_fraction',0) and not s.get('shared'):raise ValueError('Mixtures require shared vocabulary')
        return self
    def transform(self,data,indices):
        s=self.spec;ids=np.asarray(indices,dtype=int);kind=s.get('weighting','log')
        temporal=weighted(data[s['raw']][ids],self.keep,self.idf,kind)
        alpha=s.get('global_fraction',0)
        if alpha:
            global_x=weighted(data['counts'][ids],self.global_keep,self.global_idf,kind)
            temporal=normalize(sparse.hstack([np.sqrt(alpha)*global_x,np.sqrt(1-alpha)*temporal],format='csr'))
        return temporal.tocsr()
    def diagnostics(self,data,indices):
        raw=data[self.spec['raw']][indices];total=np.asarray(raw.sum(axis=1)).ravel()
        kept=np.asarray(raw[:,self.keep].sum(axis=1)).ravel()
        return {'dimensions':int(self.keep.sum()),'mean_discarded_mass':float(np.mean(np.divide(total-kept,total,out=np.zeros_like(total,dtype=float),where=total>0))),
                'zero_vectors':int(np.sum(np.asarray(self.transform(data,indices).power(2).sum(axis=1)).ravel()==0))}

def legacy():
    if 'final_legacy' not in sys.modules:
        spec=importlib.util.spec_from_file_location('final_legacy',c.WORK/'research/2026-09-28_spectral-validation/pipeline.py')
        module=importlib.util.module_from_spec(spec);sys.modules['final_legacy']=module;spec.loader.exec_module(module)
    return sys.modules['final_legacy']

def distances(x):
    d=np.clip(1-(x@x.T).toarray(),0,2)
    zero=np.asarray(x.power(2).sum(axis=1)).ravel()==0
    d[zero,:]=1;d[:,zero]=1;d[np.ix_(zero,zero)]=0;np.fill_diagonal(d,0)
    return d

def spectral_geometry(x):
    # Dense Euclidean reproduces the exact historical graph implementation.
    return legacy().graph(x.toarray(),int(np.ceil(np.sqrt(x.shape[0]))))[0]

def cluster(x,spec,seed,geometry):
    if spec['backend']=='spectral':
        estimator=SpectralClustering(n_clusters=11,n_components=11,affinity='precomputed',assign_labels='kmeans',n_init=20,eigen_solver='arpack',eigen_tol=0.,random_state=seed)
        pred=estimator.fit_predict(geometry)
        return {'backend':'spectral','labels':pred,'seed':seed}
    estimator=KMedoids(k=11,seed=seed,n_init=10,max_iter=100,tolerance=1e-10).fit(geometry)
    return {'backend':'medoids','labels':estimator.labels,'medoids':estimator.medoid_indices,'seed':seed,'objective':estimator.objective}

def predict(model,x,train_x):
    if model['backend']=='medoids':
        prototypes=train_x[model['medoids']];d=np.clip(1-(x@prototypes.T).toarray(),0,2)
        a=np.asarray(x.power(2).sum(axis=1)).ravel()==0;b=np.asarray(prototypes.power(2).sum(axis=1)).ravel()==0
        d[a,:]=1;d[:,b]=1;d[np.ix_(a,b)]=0
        return d.argmin(axis=1)
    d=pairwise_distances(x.toarray(),train_x.toarray());ids=np.argsort(d,axis=1,kind='stable')[:,:5]
    result=np.full(x.shape[0],-1,dtype=int)
    for i in np.flatnonzero(np.asarray(x.power(2).sum(axis=1)).ravel()>0):
        labels=model['labels'][ids[i]];votes=Counter(labels.tolist());best=max(votes.values())
        result[i]=next(int(v) for v in labels if votes[v]==best)
    return result
