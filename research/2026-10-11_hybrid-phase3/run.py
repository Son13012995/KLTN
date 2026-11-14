import hybrid_common as c
import hybrid_core as a
import numpy as np,joblib,time,argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits

def task_fn(task):
    split,spec=task;dest=c.OUT/'models'/split['name']/spec['name']
    if (dest/'fit.json').exists():
        fit=c.read(dest/'fit.json')
        if any(c.sha(dest/f)!=h for f,h in fit['files'].items()):raise ValueError('Saved artifacts modified')
        return split['name']+'/'+spec['name']+' cached'
    tick=time.perf_counter();data=c.data();tr=np.array(split['train']);te=np.array(split['test'])
    with threadpool_limits(limits=1):
        encoders=a.fit_encoders(data,tr);x=[e.transform(data,tr) for e in encoders];xt=[e.transform(data,te) for e in encoders]
        state=a.prepare(x,spec);query=a.query_state(xt,x,state,spec);weights=a.cd_core.sample_weights(data['metadata'],tr,spec.get('weights','clip'))
        models=[];preds=[];train_preds=[]
        for seed in c.config()['seeds']:
            model=a.fit(x,state,spec,seed,weights);models.append(model);train_preds.append(model['labels'])
            preds.append(model['labels'] if split['name']=='full' else a.predict(model,xt,x,state,query))
        replay=a.nystrom(state['graph'],state['embedding'],state['eigenvalues']);error=float(abs(replay-state['embedding']).max());assert error<1e-9
        dest.mkdir(parents=True,exist_ok=True);joblib.dump({'encoders':encoders,'train_x':x,'state':state,'models':models},dest/'model.joblib',compress=3)
        np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=np.array(train_preds),test_clusters=np.array(preds))
        c.save(dest/'fit.json',{'split':split['name'],'spec':spec,'seconds':time.perf_counter()-tick,'labels_read':False,'completed_utc':c.utc(),
          'nystrom_train_operator_reconstruction_error':error,'minimum_retained_eigenvalue':float(state['eigenvalues'].min()),
          'files':{f:c.sha(dest/f) for f in ['model.joblib','assignments.npz']}})
    return f"{split['name']}/{spec['name']} {time.perf_counter()-tick:.1f}s"

def main(workers):
    c.register();splits=c.read(c.WORK/'research/2026-09-23_tssc/outputs/v1/splits.json');c.save(c.OUT/'splits.json',splits)
    tasks=[(s,m) for s in splits for m in c.config()['methods']]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures=[pool.submit(task_fn,t) for t in tasks]
        for j,future in enumerate(as_completed(futures),1):print(f'{j}/{len(tasks)} {future.result()}',flush=True)
    paths=sorted((c.OUT/'models').rglob('fit.json'));assert len(paths)==len(tasks)
    c.save(c.OUT/'training_complete.json',{'models':len(paths)*5,'groups':len(paths),'completed_utc':c.utc(),'labels_read':False,'fit_hashes':{str(p.relative_to(c.OUT)):c.sha(p) for p in paths}})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=3);main(p.parse_args().workers)
