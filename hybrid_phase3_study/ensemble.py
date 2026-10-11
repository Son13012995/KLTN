"""Registered second stage: consolidate learned three-phase partitions, then transfer."""
import hybrid_common as c
import hybrid_core as a
import numpy as np,joblib,time,argparse
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score
from scipy.linalg import solve
from threadpoolctl import threadpool_limits
from concurrent.futures import ProcessPoolExecutor,as_completed

OUT=c.ROOT/'outputs/ensemble_v2'


def protocol():
    methods=[]
    for fusion,alpha in [('representative',0),('coassociation',0),('coassociation',.15),('coassociation',.3),('coassociation',.5)]:
        for transfer in ['knn5','global_average','ridge_labels']:
            methods.append({'name':f'{fusion}{alpha:g}_{transfer}','fusion':fusion,'global_fraction':alpha,
                'transfer':transfer,'weights':'day' if transfer=='global_average' else 'clip','ridge':1.,'transfer_global_fraction':.5})
    return {'name':'phase3_consensus_v2','status':'Retrospective extension after viewing all v1 results; not a new external validation.',
        'reason':'Direct graph fusion reduced full-cohort V. Consolidate the three-phase partitions before fusing global evidence.',
        'methods':methods,'ensemble_seeds':[501,502,503,504,505],
        'primary':'coassociation0.15_global_average','no_final_random_seed':True,
        'fixed_design':'Five existing phase-three fits and five existing global Hellinger fits. Representative maximizes mean ARI to the other phase-three fits without ground truth. Average-linkage agglomeration of 1-coassociation yields exactly 11 clusters. Three existing heldout transfer rules.',
        'success':'Same-model full V > phase3 baseline and macro-day V > phase3 baseline, with conditional paired CI and selection caveats reported.',
        'limits':c.config()['limits']}


def register():
    c.register();OUT.mkdir(parents=True,exist_ok=True)
    value={'protocol':protocol(),'source_sha256':c.sha(__file__),'v1_training_sha256':c.sha(c.OUT/'training_complete.json'),
      'v1_evaluation_sha256':c.sha(c.OUT/'evaluation.json')}
    p=OUT/'registration.json'
    if p.exists():
        old=c.read(p);old.pop('created_utc');assert old==value,'Frozen ensemble study changed'
    else:c.save(p,{**value,'created_utc':c.utc()})
    c.save(OUT/'protocol.json',protocol());c.save(OUT/'splits.json',c.read(c.OUT/'splits.json'))


def consolidate(phase,global_,spec):
    if spec['fusion']=='representative':
        agreement=np.array([[adjusted_rand_score(p,q) for q in phase] for p in phase])
        selected=int(np.argmax(agreement.mean(1)))
        return phase[selected].copy(),{'selected_member':selected,'pairwise_ari':agreement}
    alpha=spec['global_fraction'];co=(1-alpha)*np.mean(phase[:,:,None]==phase[:,None,:],axis=0)+alpha*np.mean(global_[:,:,None]==global_[:,None,:],axis=0)
    d=np.clip(1-co,0,1);np.fill_diagonal(d,0)
    labels=AgglomerativeClustering(n_clusters=11,metric='precomputed',linkage='average').fit_predict(d)
    return labels,{'coassociation':co}


def transfer_model(labels,x,spec,weights):
    model={'labels':labels,'spec':spec,'weights':weights}
    if spec['transfer']=='ridge_labels':
        beta=spec['transfer_global_fraction'];kernel=(1-beta)*(x[0]@x[0].T).toarray()+beta*(x[1]@x[1].T).toarray()
        model['coefficients']=solve(kernel+np.diag(spec['ridge']/weights),np.eye(11)[labels],assume_a='pos')
    return model


def predict(model,x,xtrain,state):
    query=a.query_state(x,xtrain,state,{'fusion':'graph','global_fraction':0})
    return a.predict(model,x,xtrain,state,query)


def task_fn(split):
    tick=time.perf_counter();data=c.data();tr=np.array(split['train']);te=np.array(split['test']);name=split['name']
    with threadpool_limits(limits=1):
        phasepath=c.OUT/'models'/name/'phase3_baseline';globalpath=c.OUT/'models'/name/'consensus0.5_nystrom'
        for dest in [phasepath,globalpath]:
            fit=c.read(dest/'fit.json')
            for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
        artifact=joblib.load(phasepath/'model.joblib');g=joblib.load(globalpath/'model.joblib')
        phase=np.array([m['labels'] for m in artifact['models']]);global_=g['state']['global_labels']
        x=artifact['train_x'];enc=artifact['encoders'];xt=[e.transform(data,te) for e in enc];state=artifact['state']
        # Cross distances use original phase and global encoders. Each query is independent.
        query=a.query_state(xt,x,state,{'fusion':'graph','global_fraction':0})
        for spec in protocol()['methods']:
            dest=OUT/'models'/name/spec['name']
            if (dest/'fit.json').exists():
                fit=c.read(dest/'fit.json')
                for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
                continue
            labels,diagnostics=consolidate(phase,global_,spec);weights=a.cd_core.sample_weights(data['metadata'],tr,spec['weights'])
            model=transfer_model(labels,x,spec,weights)
            pred=labels if name=='full' else a.predict(model,xt,x,state,query)
            dest.mkdir(parents=True,exist_ok=True)
            joblib.dump({'model':model,'diagnostics':diagnostics,'source_phase':str(phasepath.relative_to(c.WORK)),
                'source_global':str(globalpath.relative_to(c.WORK))},dest/'model.joblib',compress=3)
            np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=labels[None,:],test_clusters=pred[None,:])
            c.save(dest/'fit.json',{'split':name,'spec':spec,'labels_read':False,'completed_utc':c.utc(),
                'files':{fn:c.sha(dest/fn) for fn in ['model.joblib','assignments.npz']}})
    return f'{name}: {time.perf_counter()-tick:.1f}s'


def main():
    register();splits=c.read(OUT/'splits.json')
    with ProcessPoolExecutor(max_workers=3) as pool:
        for f in as_completed([pool.submit(task_fn,s) for s in splits]):print(f.result(),flush=True)
    paths=sorted((OUT/'models').rglob('fit.json'));assert len(paths)==len(splits)*len(protocol()['methods'])
    c.save(OUT/'training_complete.json',{'models':len(paths),'groups':len(paths),'completed_utc':c.utc(),'labels_read':False,
       'source_ensemble_fits_reused':len(splits)*10,'fit_hashes':{str(p.relative_to(OUT)):c.sha(p) for p in paths}})


if __name__=='__main__':main()
