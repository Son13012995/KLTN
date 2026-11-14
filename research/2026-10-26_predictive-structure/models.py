"""Unlabelled recurrent prototypes, shared geometric forecast decoder, baselines.

Gamma-GWR core independently implements weighted context distances, habituation,
Hebbian edges and incremental weights (Parisi et al., 2017). QSR/PCA input and
bounded replay are study adaptations, not a full replication of the visual hierarchy.
"""
from common import *
import copy, pickle, time
import numpy as np
from collections import defaultdict
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans, SpectralClustering
from sklearn.preprocessing import normalize
from sklearn.metrics import pairwise_distances
from scipy.special import digamma
from scipy.spatial.distance import cdist

def brier(p,y):return float(p@p-2*p@y+1)
def visible(s):return {k:v for k,v in s.items() if k not in ('targets','counts','label','activity','full_histogram')}
def bounded(samples,seed,limit=2048):
    by=defaultdict(dict)
    for s in samples:
        if 'grid' in s['tags'] and 16 in s.get('targets',{}) and s['valid_input']:by[s['recording']][s['id']]=s
    chosen=[]
    for r,vals in by.items():
        chosen.extend(sorted(vals.values(),key=lambda s:key(f'{seed}:{s["id"]}'))[:16])
    return sorted(sorted(chosen,key=lambda s:key(f'memory:{seed}:{s["id"]}'))[:limit],key=lambda s:(s['recording'],int(s['clip'][3:]),s['cut']))

class Decoder:
    def fit(self,samples,states):
        self.global_=defaultdict(lambda:np.zeros(15))
        self.markov=defaultdict(lambda:np.zeros(15));self.states=defaultdict(lambda:np.zeros(15))
        for s,z in zip(samples,states):
            for h,y in s['targets'].items():
                self.global_[h]+=y;self.markov[(s['current'],s['duration'],h)]+=y
                if z>=0:self.states[(int(z),s['current'],s['duration'],h)]+=y
        # Plain dictionaries keep snapshots portable and pickleable.
        self.global_=dict(self.global_);self.markov=dict(self.markov);self.states=dict(self.states)
        return self
    def predict(self,s,z,h,kind='state'):
        g=self.global_.get(h,np.zeros(15))+1/15;g=g/g.sum()
        if kind=='global':return g
        a=self.markov.get((s['current'],s['duration'],h),np.zeros(15));p=(a+10*g)/(a.sum()+10)
        if kind=='markov' or z<0:return p
        a=self.states.get((int(z),s['current'],s['duration'],h),np.zeros(15))
        return (a+protocol()['decoder_smoothing']*p)/(a.sum()+protocol()['decoder_smoothing'])

class OnlineVB:
    """Hoffman 2010 online VB; alpha=1.5 from Duckworth ch7 is valid mathematically.

    Fixed K/vocabulary adaptation; deterministic variational inference ensures
    predicting never mutates RNG/model state. This bypasses a sklearn API bound,
    not an algorithmic prior restriction.
    """
    def __init__(self,words,documents,seed):
        self.k=12;self.alpha=1.5;self.eta=.65;self.documents=documents;self.updates=0
        self.lam=np.random.default_rng(seed).gamma(100.,.01,(self.k,words))
    def infer(self,counts,statistics=False):
        beta=np.exp(digamma(self.lam)-digamma(self.lam.sum(axis=1))[:,None]);ss=np.zeros_like(self.lam)
        gammas=[]
        for row in counts:
            ix=np.flatnonzero(row);cts=row[ix];b=beta[:,ix]
            gamma=np.full(self.k,self.alpha+cts.sum()/self.k)
            for _ in range(100):
                theta=np.exp(digamma(gamma)-digamma(gamma.sum()));normal=theta@b+1e-100
                new=self.alpha+theta*(b@(cts/normal))
                if np.mean(np.abs(new-gamma))<.001:gamma=new;break
                gamma=new
            gammas.append(gamma)
            if statistics:
                theta=np.exp(digamma(gamma)-digamma(gamma.sum()));normal=theta@b+1e-100
                ss[:,ix]+=theta[:,None]*(cts/normal)[None,:]*b
        gamma=np.asarray(gammas)
        return (gamma,ss) if statistics else gamma/gamma.sum(axis=1,keepdims=True)
    def partial_fit(self,counts):
        _,ss=self.infer(counts,True);rho=(2.+self.updates)**(-.7)
        self.lam=(1-rho)*self.lam+rho*(self.eta+self.documents*ss/len(counts));self.updates+=1
    def transform(self,counts):return self.infer(counts)

class GammaGWR:
    def __init__(self,seed,cfg):
        self.cfg=cfg;self.rng=np.random.default_rng(seed);self.ids=[];self.next_id=0;self.w=None
        self.alpha=np.exp(-np.arange(cfg['context']+1));self.alpha/=self.alpha.sum()
    def _add(self,w):
        self.w=np.array([w]) if self.w is None else np.concatenate([self.w,w[None]],axis=0)
        self.hab=np.append(getattr(self,'hab',np.array([])),1.)
        n=len(self.w);a=np.full((n,n),-1,dtype=np.int32)
        if n>1:a[:-1,:-1]=self.ages
        self.ages=a;self.ids.append(self.next_id);self.next_id+=1;return n-1
    def _context(self,x,prev):
        c=np.empty_like(prev);c[0]=x
        c[1:]=self.cfg['beta']*prev[:-1]+(1-self.cfg['beta'])*prev[1:]
        return c
    def _match(self,c):
        d=((self.w-c)**2).sum(axis=2)@self.alpha
        order=np.argsort(d,kind='stable')[:2]
        return int(order[0]),int(order[1]),float(d[order[0]])
    def fit(self,sequences,cap,epochs=1,grow=True):
        if self.w is None:
            flat=np.concatenate(sequences);sel=self.rng.choice(len(flat),2,replace=False)
            for i in sel:
                initial=np.zeros((len(self.alpha),flat.shape[1]));initial[0]=flat[i];self._add(initial)
            self.ages[0,1]=self.ages[1,0]=0
        for epoch in range(epochs):
            for seq in sequences:
                prev=np.zeros_like(self.w[0])
                for x in seq:
                    c=self._context(x,prev);b,s,d=self._match(c);prev=self.w[b].copy()
                    neigh=np.flatnonzero(self.ages[b]>=0)
                    self.ages[b,neigh]+=1;self.ages[neigh,b]=self.ages[b,neigh]
                    if grow and np.exp(-d)<self.cfg['activation'] and self.hab[b]<self.cfg['hab_threshold'] and len(self.ids)<cap:
                        j=self._add(.5*(self.w[b]+c));self.ages[b,s]=self.ages[s,b]=-1
                        for k in (b,s):self.ages[k,j]=self.ages[j,k]=0
                    else:
                        self.w[b]+=self.cfg['epsilon_b']*self.hab[b]*(c-self.w[b])
                        self.hab[b]+=self.cfg['tau_b']*(1.05*(1-self.hab[b])-1)
                        for j in neigh:
                            self.w[j]+=self.cfg['epsilon_n']*self.hab[j]*(c-self.w[j])
                            self.hab[j]+=self.cfg['tau_n']*(1.05*(1-self.hab[j])-1)
                        self.ages[b,s]=self.ages[s,b]=0
                    self.ages[self.ages>self.cfg['max_age']]=-1
            keep=np.flatnonzero((self.ages>=0).any(axis=1))
            if len(keep)>=2 and len(keep)<len(self.ids):
                self.w=self.w[keep];self.hab=self.hab[keep];self.ages=self.ages[np.ix_(keep,keep)];self.ids=[self.ids[i] for i in keep]
        return self
    def encode(self,sequences,contexts=False):
        sequences=np.asarray(sequences);prev=np.zeros((len(sequences),*self.w[0].shape))
        scale=np.sqrt(self.alpha)[None,:,None]
        weights=(self.w*scale).reshape(len(self.w),-1)
        for t in range(sequences.shape[1]):
            c=np.empty_like(prev);c[:,0]=sequences[:,t]
            c[:,1:]=self.cfg['beta']*prev[:,:-1]+(1-self.cfg['beta'])*prev[:,1:]
            d=cdist((c*scale).reshape(len(c),-1),weights,'sqeuclidean')
            ix=d.argmin(axis=1);prev=self.w[ix]
        zs=np.asarray(self.ids)[ix]
        return (zs,c) if contexts else zs

class GWRModel:
    def __init__(self,seed):self.seed=seed;self.version=0;self.cfg=protocol();self.split_history=[]
    def project(self,samples,shuffle=False):
        raw=np.asarray([s['seq'] for s in samples]);shape=raw.shape
        z=self.pca.transform(raw.reshape(-1,shape[-1])).reshape(shape[0],shape[1],-1)
        if shuffle:
            for i,s in enumerate(samples):
                rng=np.random.default_rng(int(key(f'{self.seed}:{s["id"]}')[:8],16));rng.shuffle(z[i],axis=0)
        return z
    def fit(self,samples,shuffle=False):
        self.shuffle=shuffle
        raw=np.concatenate([s['seq'] for s in samples])
        self.pca=PCA(n_components=min(32,raw.shape[1],len(raw)),svd_solver='full').fit(raw)
        self.gwr=GammaGWR(self.seed,self.cfg['gwr'])
        self.gwr.fit(self.project(samples,shuffle),self.cfg['max_initial_states'],self.cfg['gwr']['initial_epochs'])
        self.refit_decoder(samples);return self
    def states(self,samples):return self.gwr.encode(self.project(samples))
    def refit_decoder(self,samples):
        self.decoder=Decoder().fit(samples,self.states(samples));return self
    def predict(self,samples,h):
        states=self.states(samples)
        return np.asarray([self.decoder.predict(s,z,h) for s,z in zip(samples,states)]),states
    def update(self,new,memory,grow=False,decoder_only=False,split=False):
        self.version+=1
        if not decoder_only:
            replay=bounded(memory,self.seed,self.cfg['replay_windows_per_update'])
            train=bounded(new+replay,self.seed,self.cfg['memory_windows'])
            self.gwr.fit(self.project(train,self.shuffle),self.cfg['max_states'],1,grow)
        self.refit_decoder(memory)
        event={'split':False,'states':len(self.gwr.ids)}
        if split:event=self.propose_split(memory)
        return event
    def propose_split(self,memory):
        if len(self.gwr.ids)>=self.cfg['max_states']:return {'split':False,'reason':'state_cap'}
        zs,contexts=self.gwr.encode(self.project(memory),True)
        eligible=[]
        for z in np.unique(zs):
            ix=np.flatnonzero(zs==z)
            if len(ix)<self.cfg['split_min_windows'] or len({memory[i]['recording'] for i in ix})<self.cfg['split_min_recordings']:continue
            losses=[brier(self.decoder.predict(memory[i],z,16),memory[i]['targets'][16]) for i in ix]
            eligible.append((float(np.mean(losses)),int(z),ix))
        if not eligible:return {'split':False,'reason':'insufficient_state_support'}
        _,z,ix=max(eligible,key=lambda a:(a[0],-a[1]))
        c=contexts[ix];flat=c.reshape(len(c),-1)
        km=KMeans(2,n_init=10,random_state=self.seed).fit(flat)
        sizes=np.bincount(km.labels_,minlength=2)
        if sizes.min()<5:return {'split':False,'reason':'child_support_below_5','parent':z}
        b=self.gwr.ids.index(z);old=self.gwr.w[b].copy()
        centers=km.cluster_centers_.reshape(2,*old.shape)
        # Preserve parent ID on the closest child, append a fresh stable child ID.
        k=int(np.argmin(((centers-old)**2).sum(axis=(1,2))))
        self.gwr.w[b]=centers[k];j=self.gwr._add(centers[1-k]);self.gwr.ages[b,j]=self.gwr.ages[j,b]=0
        self.gwr.hab[b]=1
        event={'split':True,'parent':z,'child':self.gwr.ids[j],'support':len(ix),'child_support':sizes.tolist(),'states':len(self.gwr.ids)}
        self.split_history.append(event);self.refit_decoder(memory);return event
    def snapshot(self,path):
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        Path(path).write_bytes(pickle.dumps(self,protocol=5))

class Baseline:
    def __init__(self,method,seed):
        self.method=method;self.seed=seed;self.version=0
    def _counts(self,samples):
        x=np.zeros((len(samples),len(self.words)))
        for i,s in enumerate(samples):
            for w,c in s['histogram'].items():
                if w in self.word_index:x[i,self.word_index[w]]=c
        return x
    def _clip_counts(self,clips):
        x=np.zeros((len(clips),len(self.words)))
        for i,clip in enumerate(clips):
            for w,c in self.full[clip].items():
                if w in self.word_index:x[i,self.word_index[w]]=c
        return x
    def fit(self,samples):
        if self.method in ('current_region','global_prior','markov_duration'):
            self.decoder=Decoder().fit(samples,np.zeros(len(samples),int));return self
        clips=sorted({s['clip'] for s in samples},key=lambda s:int(s[3:]));df=defaultdict(int)
        self.full={s['clip']:s['full_histogram'] for s in samples}
        for clip in clips:
            for word in self.full[clip]:df[word]+=1
        self.words=sorted(w for w,c in df.items() if c>=6)
        if not self.words:self.words=sorted(df)
        self.word_index={w:i for i,w in enumerate(self.words)}
        counts=self._clip_counts(clips);self.idf=np.log(len(counts)/np.maximum(1,(counts>0).sum(axis=0)))
        x=normalize(np.log1p(counts)*self.idf)
        if self.method.startswith('v7'):
            x=x[np.linalg.norm(x,axis=1)>0]
            d=pairwise_distances(x);np.fill_diagonal(d,np.inf);k=min(len(x)-1,int(np.ceil(np.sqrt(len(counts)))))
            order=np.argsort(d,axis=1,kind='stable')[:,:k];scale=np.take_along_axis(d,order[:,-1:],axis=1).ravel()
            positive=scale[scale>1e-12];fallback=float(np.median(positive)) if len(positive) else 1.
            scale=np.where(scale>1e-12,scale,fallback)
            mask=np.zeros_like(d,dtype=bool);np.put_along_axis(mask,order,True,axis=1);mask|=mask.T
            graph=np.zeros_like(d);denom=scale[:,None]*scale[None,:];graph[mask]=np.exp(-d[mask]**2/denom[mask]);graph/=graph.sum()/len(graph)
            self.labels=SpectralClustering(11,affinity='precomputed',assign_labels='kmeans',n_init=20,random_state=self.seed,eigen_solver='arpack',eigen_tol=0).fit_predict(graph)
            self.train_x=x
        elif self.method=='pca_kmeans':
            self.pca=PCA(min(32,len(x),x.shape[1]),svd_solver='full').fit(x)
            self.kmeans=KMeans(11,n_init=20,random_state=self.seed).fit(self.pca.transform(x))
        elif self.method=='online_lda':
            # Online VB of Hoffman 2010/Duckworth ch7, fixed K=12 adaptation.
            # 14 auto objects and train-only vocabulary; no original-score claim.
            self.lda=OnlineVB(len(self.words),len(counts),self.seed)
            for i in range(0,len(counts),5):self.lda.partial_fit(counts[i:i+5])
            self.seen=set(clips)
        self.decoder=Decoder().fit(samples,self.states(samples));return self
    def states(self,samples):
        if self.method in ('current_region','global_prior','markov_duration'):return np.zeros(len(samples),int)
        counts=self._counts(samples);x=normalize(np.log1p(counts)*self.idf)
        if self.method.startswith('v7'):
            d=pairwise_distances(x,self.train_x);ans=[]
            for row in d:
                ix=np.argsort(row,kind='stable')[:5];votes=np.bincount(self.labels[ix],minlength=11);tied=np.flatnonzero(votes==votes.max())
                ans.append(next(int(self.labels[j]) for j in ix if self.labels[j] in tied))
            z=np.array(ans)
        elif self.method=='pca_kmeans':z=self.kmeans.predict(self.pca.transform(x))
        else:z=self.lda.transform(counts).argmax(axis=1)
        invalid=counts.sum(axis=1)==0 if self.method=='online_lda' else np.linalg.norm(x,axis=1)==0
        z[invalid]=-1;return z
    def predict(self,samples,h):
        zs=self.states(samples);out=[]
        for s,z in zip(samples,zs):
            if self.method=='current_region' and s['current']>=0:p=np.eye(15)[s['current']]
            else:p=self.decoder.predict(s,z,h,{'current_region':'global','global_prior':'global','markov_duration':'markov'}.get(self.method,'state'))
            out.append(p)
        return np.asarray(out),zs
    def update(self,new,memory,all_past):
        self.version+=1
        if self.method=='v7_frozen' or self.method=='current_region':return
        if self.method in ('v7_refit','pca_kmeans'):self.fit(all_past)
        elif self.method=='online_lda':
            clips=sorted({s['clip'] for s in new}-self.seen,key=lambda s:int(s[3:]))
            if clips:
                self.full.update({s['clip']:s['full_histogram'] for s in new})
                counts=self._clip_counts(clips)
                for i in range(0,len(counts),5):self.lda.partial_fit(counts[i:i+5])
                self.seen.update(clips)
            self.decoder=Decoder().fit(memory,self.states(memory))
        else:self.decoder=Decoder().fit(memory,np.zeros(len(memory),int))
