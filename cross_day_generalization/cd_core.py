"""Training-only weighted clustering, histogram geometry and prototype transfer."""
import cd_common as c
import numpy as np
from scipy import sparse
from sklearn.preprocessing import normalize
from sklearn.cluster import KMeans,AgglomerativeClustering
from numba import njit

def sample_weights(meta,train,mode='clip'):
    from collections import Counter
    rows=[meta[i] for i in train];days=Counter(m['day'] for m in rows);records=Counter(m['recording'] for m in rows)
    records_per_day={d:len({m['recording'] for m in rows if m['day']==d}) for d in days}
    if mode=='clip':w=np.ones(len(train))
    elif mode in ['day','day_half']:w=np.array([days[m['day']]**(-1 if mode=='day' else -.5) for m in rows])
    elif mode=='recording':w=np.array([1/records[m['recording']] for m in rows])
    elif mode=='day_recording':w=np.array([1/(records_per_day[m['day']]*records[m['recording']]) for m in rows])
    else:raise ValueError(mode)
    return w/w.mean()

class Encoder:
    def __init__(self,spec):self.spec=spec
    def fit(self,data,train):
        self.train=np.asarray(train);s=self.spec;raw=data['counts'];self.kind=s.get('encoding','root')
        min_df=int(np.ceil(.015*len(train))) if s.get('min_df')=='relative' else s.get('min_df',6)
        if self.kind=='mix':
            self.original=c.t.Encoder({'raw':'soft3','bins':3,'mode':'soft','shared':True,'global_fraction':.75,'weighting':'sqrt','min_df':min_df}).fit(data,train)
            self.keep,self.idf=self.original.global_keep,self.original.global_idf
        else:
            days=[m['day'] for m in data['metadata']] if s.get('idf')=='day' else None
            self.keep,self.idf=c.t.fit_idf(raw,train,min_df,days)
            if s.get('idf')=='none':self.idf=np.ones_like(self.idf)
        self.basis=None
        if s.get('remove_day',0):
            x=self._base(data,train).toarray();day=np.array([data['metadata'][i]['day'] for i in train]);means=np.array([x[day==d].mean(0) for d in sorted(set(day))]);means-=means.mean(0)
            u,singular,v=np.linalg.svd(means,full_matrices=False)
            self.basis=v[singular>max(1e-12,singular.max()*1e-10)]
        return self
    def _base(self,data,indices):
        ids=np.asarray(indices,dtype=int)
        if self.kind=='mix':return self.original.transform(data,ids)
        raw=data['counts'][ids][:,self.keep].astype(float).copy()
        if self.kind=='log':
            raw.data=np.log1p(raw.data);return normalize(raw.multiply(self.idf).tocsr())
        p=normalize(raw.multiply(self.idf).tocsr(),norm='l1')
        if self.spec.get('metric','cosine') in ['chi2','intersection','js']:return p
        p.data=np.sqrt(p.data)
        return normalize(p).tocsr()
    def transform(self,data,indices):
        x=self._base(data,indices)
        if self.basis is not None:
            a=x.toarray();a-=self.spec['remove_day']*((a@self.basis.T)@self.basis);x=sparse.csr_matrix(normalize(a))
        return x.tocsr()

@njit(cache=True,nogil=True)
def histogram_distance(ad,ai,ap,bd,bi,bp,kind):
    out=np.zeros((len(ap)-1,len(bp)-1))
    for i in range(len(ap)-1):
        for j in range(len(bp)-1):
            x=ap[i];y=bp[j];v=0.
            while x<ap[i+1] or y<bp[j+1]:
                if y==bp[j+1] or (x<ap[i+1] and ai[x]<bi[y]):a=ad[x];b=0.;x+=1
                elif x==ap[i+1] or bi[y]<ai[x]:a=0.;b=bd[y];y+=1
                else:a=ad[x];b=bd[y];x+=1;y+=1
                if a+b<=0:continue
                if kind==0:v+=(a-b)**2/(a+b)/2
                elif kind==1:v+=abs(a-b)/2
                else:
                    m=(a+b)/2
                    if a>0:v+=a*np.log(a/m)/2
                    if b>0:v+=b*np.log(b/m)/2
            out[i,j]=np.sqrt(max(0.,v/np.log(2))) if kind==2 else v
    return out

def distance(x,y,metric='cosine'):
    if metric in ['cosine','hellinger']:
        d=np.clip(1-(x@y.T).toarray(),0,2)
        a=np.asarray(x.power(2).sum(1)).ravel()==0;b=np.asarray(y.power(2).sum(1)).ravel()==0
        d[a,:]=1;d[:,b]=1;d[np.ix_(a,b)]=0
        if metric=='hellinger':d=np.sqrt(d)
        return d
    x=x.copy();y=y.copy();x.sort_indices();y.sort_indices()
    d=histogram_distance(x.data,x.indices,x.indptr,y.data,y.indices,y.indptr,{'chi2':0,'intersection':1,'js':2}[metric])
    a=np.asarray(x.sum(1)).ravel()==0;b=np.asarray(y.sum(1)).ravel()==0
    d[a,:]=1;d[:,b]=1;d[np.ix_(a,b)]=0
    return d

@njit(cache=True,nogil=True)
def weighted_pam(distance,weights,medoids,max_iter=100,tolerance=1e-10):
    n=len(distance);k=len(medoids);medoids=medoids.copy()
    for iteration in range(max_iter):
        nearest=np.zeros(n,np.int64);first=np.full(n,np.inf);second=np.full(n,np.inf)
        for i in range(n):
            for j in range(k):
                d=distance[i,medoids[j]]
                if d<first[i]:second[i]=first[i];first[i]=d;nearest[i]=j
                elif d<second[i]:second[i]=d
        best=-tolerance;best_h=-1;best_j=-1
        for h in range(n):
            if h in medoids:continue
            changes=np.zeros(k);base=0.
            for i in range(n):
                alt=min(distance[i,h],first[i]);base+=weights[i]*(alt-first[i])
                changes[nearest[i]]+=weights[i]*(min(distance[i,h],second[i])-alt)
            for j in range(k):
                delta=base+changes[j]
                if delta<best:best=delta;best_h=h;best_j=j
        if best_h<0:break
        medoids[best_j]=best_h
    return medoids

def fit_medoids(d,weights,seed,k=11,n_init=10):
    if not np.isfinite(d).all() or not np.allclose(d,d.T,atol=1e-10) or not np.allclose(np.diag(d),0):raise ValueError('Invalid distances')
    if np.any(weights<=0) or len(weights)!=len(d):raise ValueError('Invalid weights')
    if np.all(weights==1):
        a=c.t.KMedoids(k=k,seed=seed,n_init=n_init,max_iter=100,tolerance=1e-10).fit(d)
        return {'labels':a.labels,'medoids':a.medoid_indices,'objective':a.objective}
    rng=np.random.RandomState(seed);best=np.inf
    for _ in range(n_init):
        chosen=[int(rng.choice(len(d),p=weights/weights.sum()))]
        while len(chosen)<k:
            probs=weights*np.square(d[:,chosen].min(1));probs[chosen]=0
            remaining=np.setdiff1d(np.arange(len(d)),chosen)
            chosen.append(int(rng.choice(len(d),p=probs/probs.sum())) if probs.sum()>0 else int(rng.choice(remaining)))
        medoids=np.sort(weighted_pam(d,weights,np.asarray(chosen)))
        labels=d[:,medoids].argmin(1);objective=float((weights*d[np.arange(len(d)),medoids[labels]]).sum())
        if objective<best:best=objective;result={'labels':labels,'medoids':medoids,'objective':objective}
    return result

def fit(x,d,weights,meta,train,spec,seed):
    backend=spec.get('backend','medoids');mode=spec.get('transfer','medoid')
    if backend=='medoids':model=fit_medoids(d,weights,seed)
    elif backend=='kmeans':
        a=KMeans(n_clusters=11,n_init=20,random_state=seed).fit(x,sample_weight=weights)
        model={'labels':a.labels_,'centers':sparse.csr_matrix(normalize(a.cluster_centers_))}
    elif backend in ['average','complete','ward']:
        a=AgglomerativeClustering(n_clusters=11,metric='euclidean' if backend=='ward' else 'precomputed',linkage=backend)
        model={'labels':a.fit_predict(x.toarray() if backend=='ward' else d)}
    else:raise ValueError(backend)
    labels=model['labels'];medoids=[]
    if 'medoids' not in model:
        for k in range(11):
            ids=np.flatnonzero(labels==k);medoids.append(int(ids[np.argmin(weights[ids]@d[np.ix_(ids,ids)])]))
        model['medoids']=np.array(medoids)
    if mode=='centroid':
        model['centers']=sparse.vstack([sparse.csr_matrix(np.asarray(x[labels==k].multiply(weights[labels==k,None]).sum(0))/weights[labels==k].sum()) for k in range(11)])
        model['centers']=normalize(model['centers'],norm='l1' if spec.get('metric') in ['chi2','intersection','js'] else 'l2').tocsr()
    if mode=='day_prototypes':
        day=np.array([meta[i]['day'] for i in train]);protos=[];classes=[]
        for k in range(11):
            group=np.flatnonzero(labels==k);usable=[]
            for domain in sorted(set(day[group])):
                ids=group[day[group]==domain]
                if len(ids)>=2:usable.append(int(ids[np.argmin(weights[ids]@d[np.ix_(ids,ids)])]))
            usable=usable or [int(model['medoids'][k])];protos.extend(usable);classes.extend([k]*len(usable))
        model['prototypes']=np.array(protos);model['prototype_labels']=np.array(classes)
    model.update(spec=spec,seed=seed,weights=weights)
    return model

def predict(model,x,train_x,precomputed=None):
    spec=model['spec'];mode=spec.get('transfer','medoid');metric=spec.get('metric','cosine')
    if mode=='centroid':return distance(x,model['centers'],metric).argmin(1)
    d=distance(x,train_x,metric) if precomputed is None else precomputed
    if mode=='medoid':return d[:,model['medoids']].argmin(1)
    if mode=='day_prototypes':return model['prototype_labels'][d[:,model['prototypes']].argmin(1)]
    if mode=='average':
        scores=np.column_stack([np.average(d[:,model['labels']==k],axis=1,weights=model['weights'][model['labels']==k]) for k in range(11)])
        return scores.argmin(1)
    if mode=='knn5':
        ids=np.argsort(d,axis=1,kind='stable')[:,:5];out=[]
        for neighbors in ids:
            labels=model['labels'][neighbors];counts=np.bincount(labels,minlength=11);out.append(next(int(k) for k in labels if counts[k]==counts.max()))
        return np.array(out)
    raise ValueError(mode)
