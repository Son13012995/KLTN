"""Classical variable-length segmentation and unlabeled fit/predict."""
import adaptive_common as a
import hashlib
import numpy as np
from scipy import sparse
from numba import njit

@njit(cache=True)
def optimal_partition(gram, minimum, penalty):
    n=len(gram)
    if n==0:raise ValueError('Empty sequence')
    if minimum<1 or penalty<0:raise ValueError('Invalid segmentation settings')
    sums=np.zeros((n+1,n+1));norms=np.zeros(n+1)
    for i in range(n):
        norms[i+1]=norms[i]+gram[i,i]
        for j in range(n):sums[i+1,j+1]=gram[i,j]+sums[i,j+1]+sums[i+1,j]-sums[i,j]
    if n<minimum:
        return np.array([n]),max(0.,norms[n]-sums[n,n]/n)
    costs=np.full(n+1,np.inf);previous=np.full(n+1,-1);costs[0]=-penalty
    for end in range(minimum,n+1):
        for start in range(0,end-minimum+1):
            if not np.isfinite(costs[start]):continue
            total=sums[end,end]-sums[start,end]-sums[end,start]+sums[start,start]
            dispersion=max(0.,norms[end]-norms[start]-total/(end-start))
            value=costs[start]+dispersion+penalty
            if value<costs[end]-1e-12:
                costs[end]=value;previous[end]=start
    ends=[];end=n
    while end>0:
        ends.append(end);end=previous[end]
    return np.array(ends[::-1]),costs[n]

def pool(raw,ends):
    raw=sparse.csr_matrix(raw);ends=np.asarray(ends,dtype=int)
    if len(ends)==0 or ends[-1]!=raw.shape[0] or np.any(np.diff(np.r_[0,ends])<=0):
        raise ValueError('Invalid segment boundaries')
    starts=np.r_[0,ends[:-1]]
    return sparse.vstack([sparse.csr_matrix(raw[s:e].sum(axis=0)) for s,e in zip(starts,ends)],format='csr')

def evenly_spaced(n,k):
    return np.asarray([(i*n)//min(k,n) for i in range(1,min(k,n)+1)],dtype=int)

class AdaptiveEncoder:
    def __init__(self,method='adaptive',seed=501):self.method,self.seed=method,seed

    def fit(self,data,train):
        self.train_indices=np.asarray(train,dtype=int)
        counts=data['phase3'] if self.method=='phase3_medoids' else data['counts']
        self.weighting=a.classic.GraphletWeighting().fit(counts[self.train_indices],6)
        self.noise_scale=None
        if self.method!='phase3_medoids':
            differences=[]
            for i in self.train_indices:
                x=self.weighting.transform(data['windows'][4][i]);delta=x[1:]-x[:-1]
                d=np.asarray(delta.multiply(delta).sum(axis=1)).ravel()/2
                differences.extend(d[d>1e-12])
            self.noise_scale=float(np.median(differences)) if differences else 1e-6
        return self

    def transform_clip(self,data,i):
        if self.method=='phase3_medoids':
            return self.weighting.transform(data['phase3'][i:i+1]),{'segments':1,'ends_atomic':[]}
        raw=data['windows'][4][i];x=self.weighting.transform(raw);n=x.shape[0]
        multiplier={'adaptive_half':.5,'adaptive_double':2.}.get(self.method,1.)
        penalty=multiplier*self.noise_scale*np.log(max(n,2))
        ends,objective=optimal_partition((x@x.T).toarray(),2,penalty)
        if self.method=='uniform_matched':ends=evenly_spaced(n,len(ends))
        elif self.method=='fixed3_dtw':ends=evenly_spaced(n,3)
        merged=pool(raw,ends);encoded=self.weighting.transform(merged)
        if self.method=='adaptive_shuffled':
            salt=int.from_bytes(hashlib.sha256(data['metadata'][i]['clip_id'].encode()).digest()[:4],'little')
            rng=np.random.RandomState((self.seed+salt+902600)%2**32)
            encoded=encoded[rng.permutation(len(ends))]
        return encoded,{'segments':len(ends),'ends_atomic':ends.tolist(),'penalty':float(penalty),
                        'adaptive_objective_before_control':float(objective)}

    def transform(self,data,indices):
        pairs=[self.transform_clip(data,i) for i in indices]
        return [p[0] for p in pairs],[p[1] for p in pairs]

def distance_between(left,right,static=False):
    cost=a.classic.local_cost(left,right,'cosine')
    return float(cost[0,0] if static else a.classic.dtw_cost(cost))

def distance_matrix(sequences,static=False):
    stack=sparse.vstack(sequences,format='csr');offset=np.r_[0,np.cumsum([x.shape[0] for x in sequences])]
    zero=np.asarray(stack.multiply(stack).sum(axis=1)).ravel()==0
    result=np.zeros((len(sequences),len(sequences)))
    a.classic.dtw_cost(np.zeros((1,1)))
    for i,x in enumerate(sequences):
        cost=np.clip(1.-(x@stack.T).toarray(),0.,2.)
        iz=zero[offset[i]:offset[i+1]]
        cost[iz,:]=1.;cost[:,zero]=1.;cost[np.ix_(iz,zero)]=0.
        for j in range(i):
            block=np.ascontiguousarray(cost[:,offset[j]:offset[j+1]])
            result[i,j]=result[j,i]=float(block[0,0] if static else a.classic.dtw_cost(block))
    return result

class AdaptiveLearner:
    def __init__(self,method='adaptive',seed=501):self.method,self.seed=method,seed

    def fit(self,data,train,_encoder=None,_sequences=None,_distance=None):
        train=np.asarray(train,dtype=int)
        self.encoder=_encoder or AdaptiveEncoder(self.method,self.seed).fit(data,train)
        if _sequences is None:
            sequences,_=self.encoder.transform(data,train)
            distance=distance_matrix(sequences,self.method=='phase3_medoids')
        else:
            sequences=[_sequences[i] for i in train];distance=_distance[np.ix_(train,train)]
        self.clusterer=a.classic.KMedoids(seed=self.seed,**a.config()['kmedoids']).fit(distance)
        self.assignments=self.clusterer.labels.copy()
        self.prototypes=[sequences[j] for j in self.clusterer.medoid_indices]
        self.medoid_clip_ids=[data['metadata'][train[j]]['clip_id'] for j in self.clusterer.medoid_indices]
        return self

    def predict(self,data,indices):
        sequences,_=self.encoder.transform(data,indices)
        distances=np.array([[distance_between(x,p,self.method=='phase3_medoids') for p in self.prototypes] for x in sequences])
        return distances.argmin(axis=1)
