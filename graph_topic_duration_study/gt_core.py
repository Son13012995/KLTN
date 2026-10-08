"""Actual topic probabilities, MAP graph prior, and source Gibbs with valid warm counts."""
import gt_common as c
import numpy as np
from scipy import sparse
from scipy.spatial.distance import cdist
from numba import njit
import lda,logging
logging.getLogger('lda').setLevel(logging.WARNING)


def canonical(labels):
    lookup={};result=[]
    for value in labels:
        if int(value) not in lookup:lookup[int(value)]=len(lookup)
        result.append(lookup[int(value)])
    return np.array(result,dtype=np.int64)


class TopicEncoder:
    def __init__(self,view):self.view=view
    def fit(self,data,tr):
        self.train_indices=np.asarray(tr,dtype=int)
        self.keep=np.asarray((data['counts'][tr]>0).sum(0)).ravel()>=c.config()['min_df']
        if not self.keep.any():raise ValueError('Empty train vocabulary')
        self.blocks=1 if self.view=='global' else 3 if self.view=='hard' else 4
        return self
    def transform(self,data,ids):
        ids=np.asarray(ids,dtype=int);glob=data['counts'][ids][:,self.keep].astype(float)
        if self.view=='global':return glob.tocsr()
        raw='hard3' if self.view in ['hard','joint'] else self.view
        temp=data[raw][ids][:,np.tile(self.keep,3)].astype(float)
        if self.view.startswith(('duration','sqrt_duration')):
            total=np.asarray(temp.sum(1)).ravel();target=np.asarray(glob.sum(1)).ravel()
            scale=np.divide(target,total,out=np.zeros_like(target),where=total>0)
            temp=temp.multiply(scale[:,None]).tocsr()
        return temp.tocsr() if self.view=='hard' else sparse.hstack([glob,temp],format='csr')


@njit(cache=True)
def expectations(indptr,indices,values,theta,phi):
    n,k=theta.shape;v=phi.shape[1];nd=np.zeros((n,k));nw=np.zeros((k,v));ll=0.
    for d in range(n):
        for pos in range(indptr[d],indptr[d+1]):
            w=indices[pos];count=values[pos];den=0.
            for z in range(k):den+=theta[d,z]*phi[z,w]
            ll+=count*np.log(den)
            for z in range(k):
                a=count*theta[d,z]*phi[z,w]/den
                nd[d,z]+=a;nw[z,w]+=a
    return nd,nw,ll


@njit(cache=True)
def quadratic_row(a,neighbor,degree,lam):
    # Exact maximizer sum a_k log theta_k - lam*d*||theta||² +2lam*S.theta.
    if lam*degree<=1e-15:return a/a.sum()
    q=2*lam*degree;cc=2*lam*neighbor;lo=cc.min()-q-a.sum();hi=cc.max()+a.sum()
    result=np.empty(len(a))
    for _ in range(55):
        nu=(lo+hi)/2;total=0.
        for k in range(len(a)):
            b=nu-cc[k];root=np.sqrt(b*b+4*q*a[k])
            result[k]=2*a[k]/(root+b) if b>=0 else (root-b)/(2*q)
            total+=result[k]
        if total>1:lo=nu
        else:hi=nu
    return result/result.sum()


@njit(cache=True)
def graph_theta(a,theta,indptr,indices,values,lam,sweeps):
    if lam==0:
        result=a.copy()
        for d in range(len(a)):result[d]/=result[d].sum()
        return result
    result=theta.copy();neighbor=np.zeros_like(theta);degree=np.zeros(len(theta))
    for d in range(len(theta)):
        for j in range(indptr[d],indptr[d+1]):
            neighbor[d]+=values[j]*result[indices[j]];degree[d]+=values[j]
    for _ in range(sweeps):
        for d in range(len(theta)):
            fresh=quadratic_row(a[d],neighbor[d],degree[d],lam);change=fresh-result[d]
            result[d]=fresh
            for j in range(indptr[d],indptr[d+1]):
                neighbor[indices[j]]+=values[j]*change
    return result


def lap_energy(theta,w):
    degree=np.asarray(w.sum(1)).ravel()
    return float(np.sum(degree[:,None]*theta*theta)-np.sum(theta*(w@theta)))


def objective(x,theta,phi,w,lam,alpha_excess,beta_excess):
    _,_,ll=expectations(x.indptr,x.indices,x.data,theta,phi)
    return float(ll+alpha_excess*np.log(theta).sum()+beta_excess*np.log(phi).sum()-lam*lap_energy(theta,w))


def initialize(x,seed,labels=None):
    k=c.config()['K'];rng=np.random.RandomState(seed)
    theta=rng.dirichlet(np.ones(k),size=x.shape[0]) if labels is None else \
        np.full((x.shape[0],k),(1-c.config()['spectral_init_mass'])/k)
    if labels is not None:theta[np.arange(len(labels)),labels]+=c.config()['spectral_init_mass']
    return theta


def fit_map(x,w,profile,seed,labels,blocks):
    cfg=c.config()['map'];a=cfg['theta_prior']-1;b=cfg['phi_prior_excess_base']/blocks
    theta=initialize(x,seed,labels if profile['init']=='spectral' else None)
    phi=np.asarray(x.T@theta).T+b;phi/=phi.sum(1,keepdims=True)
    lam=profile['rho']*float(x.sum()/x.shape[0]);trace=[]
    initial_theta=theta.copy();stable=0
    old=objective(x,theta,phi,w,lam,a,b);trace.append(old)
    for iteration in range(cfg['max_iter']):
        nd,nw,_=expectations(x.indptr,x.indices,x.data,theta,phi)
        newphi=nw+b;newphi/=newphi.sum(1,keepdims=True)
        newtheta=graph_theta(nd+a,theta,w.indptr,w.indices,w.data,lam,cfg['theta_sweeps'])
        value=objective(x,newtheta,newphi,w,lam,a,b)
        if value<old-1e-7*max(1,abs(old)):raise ArithmeticError('GEM decreased the registered objective')
        change=float(np.max(abs(theta-newtheta)));relative=(value-old)/max(1,abs(old))
        stable=stable+1 if relative<cfg['objective_tol'] and change<cfg['theta_tol'] else 0
        theta,phi,old=newtheta,newphi,value;trace.append(value)
        if iteration+1>=cfg['min_iter'] and stable>=cfg['stable']:break
    return dict(theta=theta,phi=phi,initial_theta=initial_theta,objective=np.array(trace),iterations=iteration+1,
        converged=stable>=cfg['stable'],theta_change=change,relative_objective_change=relative,
        lam=lam,alpha_excess=a,beta_excess=b,seed=seed,engine='map')


class InitializedGibbs(lda.LDA):
    """Only change token initialization; subsequent sampler is the source library."""
    def __init__(self,seed,eta,labels=None):
        cfg=c.config()['gibbs'];self.initial_labels=labels
        super().__init__(n_topics=c.config()['K'],n_iter=cfg['iterations'],alpha=cfg['alpha'],
                         eta=eta,random_state=seed,refresh=100)
    def _initialize(self,x):
        super()._initialize(x)
        rng=np.random.RandomState(self.random_state);topics=rng.randint(self.n_topics,size=len(self.WS)).astype(np.intc)
        if self.initial_labels is not None:
            mask=rng.random_sample(len(topics))<c.config()['spectral_init_mass']
            topics[mask]=self.initial_labels[self.DS[mask]]
        self.ZS[:]=topics;self.ndz_.fill(0);self.nzw_.fill(0);self.nz_.fill(0)
        np.add.at(self.ndz_,(self.DS,topics),1);np.add.at(self.nzw_,(topics,self.WS),1);np.add.at(self.nz_,topics,1)
        self.initial_ndz=self.ndz_.copy();self.initial_nzw=self.nzw_.copy()
        self.initial_theta=(self.ndz_+self.alpha)/(self.ndz_.sum(1,keepdims=True)+self.n_topics*self.alpha)


def fit_gibbs(x,profile,seed,labels,blocks):
    if not np.array_equal(x.data,np.floor(x.data)):raise ValueError('Gibbs requires literal integer counts')
    estimator=InitializedGibbs(seed,c.config()['gibbs']['eta_base']/blocks,labels if profile['init']=='spectral' else None)
    estimator.fit(x.astype(np.int32))
    return dict(theta=estimator.doc_topic_,phi=estimator.topic_word_,initial_theta=estimator.initial_theta,
        estimator=estimator,iterations=estimator.n_iter,seed=seed,engine='gibbs')


def cross_links(query,train):
    k=min(int(np.ceil(np.sqrt(len(train)))),len(train)-1)
    distance=cdist(train,train);np.fill_diagonal(distance,np.inf)
    sigma=np.sort(distance,axis=1)[:,k-1];positive=sigma[sigma>1e-12];fallback=np.median(positive) if len(positive) else 1.
    sigma=np.where(sigma>1e-12,sigma,fallback)
    dq=cdist(query,train);order=np.argsort(dq,axis=1,kind='stable')[:,:k]
    sq=np.take_along_axis(dq,order[:,-1:],axis=1).ravel();sq=np.where(sq>1e-12,sq,fallback)
    weights=np.exp(-np.take_along_axis(dq,order,axis=1)**2/(sq[:,None]*sigma[order]))
    weights/=weights.sum(1,keepdims=True)
    return sparse.csr_matrix((weights.ravel(),(np.repeat(np.arange(len(query)),k),order.ravel())),shape=(len(query),len(train)))


def infer_map(x,model,links=None):
    k=model['phi'].shape[0];theta=np.full((x.shape[0],k),1./k);a=model['alpha_excess']
    neighbors=np.zeros_like(theta) if links is None else links@model['theta']
    degree=np.zeros(x.shape[0]) if links is None else np.asarray(links.sum(1)).ravel()
    lam=model['lam'];stable=0
    for iteration in range(500):
        nd,_,_=expectations(x.indptr,x.indices,x.data,theta,model['phi'])
        fresh=np.stack([quadratic_row(nd[i]+a,neighbors[i],degree[i],lam) for i in range(len(theta))])
        change=float(np.max(abs(fresh-theta)));theta=fresh
        stable=stable+1 if change<1e-8 else 0
        if stable>=3:break
    return theta,dict(iterations=iteration+1,converged=stable>=3,max_change=change)


def fit_group(data,tr,profile,seeds,spectral_labels,reused_models=None):
    enc=TopicEncoder(profile['view']).fit(data,tr);x=enc.transform(data,tr)
    graphenc=c.t.Encoder(dict(raw='hard3',bins=3,weighting='legacy32')).fit(data,tr)
    gx=graphenc.transform(data,tr).toarray();w=sparse.csr_matrix(c.t.spectral_geometry(sparse.csr_matrix(gx)))
    models=[];cache={};optimizations=0
    if reused_models is not None:
        for model in reused_models:cache[model['spectral_initial_partition'].tobytes()]=model
    for seed,labels in zip(seeds,spectral_labels):
        labels=canonical(labels);key=labels.tobytes()
        can_reuse=profile['engine']=='map' and profile['init']=='spectral'
        if can_reuse and key in cache:
            model={**cache[key],'seed':seed,'reused_deterministic_optimization':True}
        else:
            model=fit_map(x,w,profile,seed,labels,enc.blocks) if profile['engine']=='map' else fit_gibbs(x,profile,seed,labels,enc.blocks)
            model.update(computed_seed=seed,reused_deterministic_optimization=False,spectral_initial_partition=labels)
            optimizations+=1
            if can_reuse:cache[key]=model
        models.append(model)
    return dict(encoder=enc,graph_encoder=graphenc,graph_train=gx,graph=w,models=models,profile=profile,seeds=seeds,actual_optimizations=optimizations)


def predict_group(art,data,ids):
    x=art['encoder'].transform(data,ids);theta=[];diagnostics=[]
    links=cross_links(art['graph_encoder'].transform(data,ids).toarray(),art['graph_train']) if art['profile']['rho'] else None
    for m in art['models']:
        if m['engine']=='map':q,d=infer_map(x,m,links)
        else:
            cfg=c.config()['gibbs'];q=m['estimator'].transform(x.astype(np.int32),max_iter=cfg['infer_iterations'],tol=cfg['infer_tol']);d={'iterations_limit':cfg['infer_iterations']}
        theta.append(q);diagnostics.append(d)
    return np.array(theta),diagnostics


class GraphTemporalLDA:
    def __init__(self,profile='map_joint_spectral_r1',seed=501):
        self.profile=next(p for p in c.config()['profiles'] if p['name']==profile);self.seed=int(seed)
    def fit(self,data,indices):
        tr=np.asarray(indices,dtype=int)
        enc=c.t.Encoder(dict(raw='hard3',bins=3,weighting='legacy32')).fit(data,tr);x=enc.transform(data,tr)
        labels=c.t.cluster(x,dict(backend='spectral'),self.seed,c.t.spectral_geometry(x))['labels']
        self.artifact_=fit_group(data,tr,self.profile,[self.seed],[labels])
        self.theta_=self.artifact_['models'][0]['theta'];self.phi_=self.artifact_['models'][0]['phi'];self.labels_=self.theta_.argmax(1)
        return self
    def transform(self,data,indices):return predict_group(self.artifact_,data,indices)[0][0]
    def predict(self,data,indices):return self.transform(data,indices).argmax(1)
