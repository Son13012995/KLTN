"""Exploratory diagnosis, separate from adaptive model selection and scoring."""
import adaptive_common as a
from collections import Counter
from datetime import datetime,timezone
import numpy as np
from sklearn.cluster import SpectralClustering
from sklearn.metrics import pairwise_distances,accuracy_score,adjusted_rand_score
from threadpoolctl import threadpool_limits
import math

def vote(labels,neighbours):
    result=[]
    for ids in neighbours:
        counts=Counter(labels[ids]);top=max(counts.values())
        result.append(next(int(v) for v in labels[ids] if counts[v]==top))
    return np.asarray(result)

def fit(counts,train,seeds):
    legacy=a.old.legacy();keep,idf=legacy.fit_weighting(counts[train],6)
    x=legacy.transform(counts[train],keep,idf)
    affinity,_=legacy.graph(x,math.ceil(math.sqrt(len(train))))
    predictions=[]
    for seed in seeds:
        predictions.append(SpectralClustering(n_clusters=11,n_components=11,affinity='precomputed',
            assign_labels='kmeans',n_init=20,eigen_solver='arpack',eigen_tol=0.,random_state=seed).fit_predict(affinity))
    return keep,idf,x,np.asarray(predictions)

def mixed_recording_split(meta,size,seed):
    """Exact clip-count subset sum of whole recordings, without reading activities."""
    recordings=sorted(set(m['recording'] for m in meta));rng=np.random.RandomState(seed);rng.shuffle(recordings)
    groups={r:[i for i,m in enumerate(meta) if m['recording']==r] for r in recordings}
    subsets={0:[]}
    for r in recordings:
        n=len(groups[r])
        for count,chosen in list(subsets.items())[::-1]:
            if count+n<=size and count+n not in subsets:subsets[count+n]=chosen+[r]
        if size in subsets:break
    if size not in subsets:raise ValueError('No matching recording split')
    test=np.array(sorted(i for r in subsets[size] for i in groups[r]));train=np.setdiff1d(np.arange(len(meta)),test)
    return train,test

def main():
    data=a.data();meta=data['metadata'];splits=a.read(a.old.OUT/'splits.json');seeds=a.old.config()['seeds']
    audit=np.load(a.WORKSPACE/'_audit/temporal_phases_20261014/assignments.npz')
    cached_full={'phase3':audit['full__phase3']}
    cached_full['static']=np.array([np.load(a.old.model_path('full','v7_2017',8,s)/'assignments.npz')['test_clusters'] for s in seeds])
    recording=np.array([m['recording'] for m in meta]);unscored={};details=[]
    for method,counts in [('static',data['counts']),('phase3',a.phase_counts(data))]:
        for j,split in enumerate(splits[1:]):
            tr=np.array(split['train']);te=np.array(split['test']);day=split['name']
            keep,idf,x,labels=fit(counts,tr,seeds)
            xt=a.old.legacy().transform(counts[te],keep,idf)
            distances=pairwise_distances(xt,x);nn=np.argsort(distances,axis=1,kind='stable')[:,:5]
            pred=np.array([vote(p,nn) for p in labels])
            # Same-recording exclusion checks transfer fidelity to train's own clusters.
            within=pairwise_distances(x,x);within[recording[tr,None]==recording[tr][None,:]]=np.inf
            train_nn=np.argsort(within,axis=1,kind='stable')[:,:5]
            train_transfer=np.array([vote(p,train_nn) for p in labels])
            mr,mt=mixed_recording_split(meta,len(te),20261014+j)
            mk,mi,mx,mp=fit(counts,mr,seeds)
            mxt=a.old.legacy().transform(counts[mt],mk,mi)
            mn=np.argsort(pairwise_distances(mxt,mx),axis=1,kind='stable')[:,:5]
            mixed=np.array([vote(p,mn) for p in mp])
            df=(counts[tr]>0).sum(axis=0)
            mass=counts[te].sum(axis=1)
            # Full-fit teacher transfer is deliberately transductive diagnostic only.
            fk,fi=a.old.legacy().fit_weighting(counts,6);fx=a.old.legacy().transform(counts,fk,fi)
            fn=np.argsort(pairwise_distances(fx[te],fx[tr]),axis=1,kind='stable')[:,:5]
            teacher=np.array([vote(p[tr],fn) for p in cached_full[method]])
            key=f'{method}__{day}'
            unscored[key]={'train':tr,'test':te,'pred':pred,'train_clusters':labels,
                'train_transfer':train_transfer,'full_same_test':cached_full[method][:,te],
                'teacher_transfer':teacher,'mixed_train':mr,'mixed_test':mt,'mixed_pred':mixed,
                'nn_train_indices':tr[nn]}
            details.append({'method':method,'day':day,'test_clips':len(te),
                'train_kept_features':int(keep.sum()),'empty_test_vectors':int(np.count_nonzero(np.linalg.norm(xt,axis=1)==0)),
                'unseen_mass_fraction_mean':float(np.mean(counts[te][:,df==0].sum(axis=1)/mass)),
                'discarded_mass_fraction_mean':float(np.mean(counts[te][:,~keep].sum(axis=1)/mass)),
                'nearest_test_distance_mean':float(distances.min(axis=1).mean()),
                'nearest_train_other_recording_distance_mean':float(within.min(axis=1).mean()),
                'train_cluster_5nn_agreement':float(np.mean([accuracy_score(p,q) for p,q in zip(labels,train_transfer)])),
                'full_teacher_5nn_agreement':float(np.mean([accuracy_score(p,q) for p,q in zip(cached_full[method][:,te],teacher)])),
                'mixed_train_days':sorted(set(meta[i]['day'] for i in mr)),
                'mixed_test_days':sorted(set(meta[i]['day'] for i in mt))})
            print('Diagnosis fits',method,day,flush=True)
    a.OUT.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(a.OUT/'diagnostic_assignments.npz',**{f'{key}__{name}':value for key,row in unscored.items() for name,value in row.items()})
    import evaluate as prior_evaluate
    y,_=prior_evaluate.read_labels(meta)
    for row in details:
        u=unscored[f"{row['method']}__{row['day']}"];te=u['test'];tr=u['train']
        for name,ids in [('pred',te),('train_clusters',tr),('train_transfer',tr),('full_same_test',te),('teacher_transfer',te),('mixed_pred',u['mixed_test'])]:
            row[name+'_v']=float(np.mean([prior_evaluate.scores(y[ids],p)['v_measure'] for p in u[name]]))
        row['test_activity_counts']=dict(Counter(y[te]));row['test_unseen_activities']=sorted(set(y[te])-set(y[tr]))
        row['same_activity_in_5nn_fraction']=float(np.mean(np.any(y[u['nn_train_indices']]==y[te,None],axis=1)))
    summaries={}
    for method in ['static','phase3']:
        selected=[d for d in details if d['method']==method]
        summaries[method]={key:float(np.mean([d[key] for d in selected])) for key in selected[0]
                           if key.endswith('_v') or key.endswith('_mean') or key.endswith('_agreement') or key.endswith('_fraction')}
    a.save(a.OUT/'diagnosis.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'summary':summaries,'per_day':details,
        'notes':['The same formula divides every heldout clip into equal thirds; no missing segmentation rule',
                 'full_same_test and teacher_transfer use a model that saw test clips: diagnostics, NEVER heldout results',
                 'Mixed split keeps entire recordings and matches each day split clip counts, but different test contents remain a confound',
                 'No true phase annotations: semantic alignment failure is not established',
                 'Retrospective diagnostic; no change to model settings based on these scores']})
    print(summaries,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
