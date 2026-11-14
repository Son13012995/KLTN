import cd_common as c
import cd_core as a
import numpy as np,joblib,time,argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits

def task_fn(task):
    split,spec=task;dest=c.OUT/'models'/split['name']/spec['name']
    if (dest/'fit.json').exists():
        fit=c.read(dest/'fit.json')
        if any(c.sha(dest/f)!=h for f,h in fit['files'].items()):raise ValueError('Saved model changed')
        return split['name']+'/'+spec['name']+' cached'
    tick=time.perf_counter();data=c.data();tr=np.asarray(split['train']);te=np.asarray(split['test'])
    with threadpool_limits(limits=1):
        enc=a.Encoder(spec).fit(data,tr);x=enc.transform(data,tr);xt=enc.transform(data,te)
        if np.any(np.asarray(x.power(2).sum(1)).ravel()==0):raise ValueError('Unexpected empty train vector')
        metric=spec['metric'];d=a.distance(x,x,metric);d=(d+d.T)/2;np.fill_diagonal(d,0)
        dt=a.distance(xt,x,metric)
        weights=a.sample_weights(data['metadata'],tr,spec['weights']);models=[];preds=[];train_preds=[]
        for seed in c.config()['seeds']:
            model=a.fit(x,d,weights,data['metadata'],tr,spec,seed);models.append(model);train_preds.append(model['labels'])
            preds.append(model['labels'] if split['name']=='full' else a.predict(model,xt,x,dt))
        dest.mkdir(parents=True,exist_ok=True)
        joblib.dump({'encoder':enc,'train_x':x,'models':models},dest/'model.joblib',compress=3)
        np.savez_compressed(dest/'assignments.npz',train_indices=tr,test_indices=te,train_clusters=np.asarray(train_preds),test_clusters=np.asarray(preds))
        totals=np.asarray(data['counts'][te].sum(1)).ravel();kept=np.asarray(data['counts'][te][:,enc.keep].sum(1)).ravel()
        day=np.array([data['metadata'][i]['day'] for i in tr])
        c.save(dest/'fit.json',{'split':split['name'],'spec':spec,'seconds':time.perf_counter()-tick,'labels_read':False,'completed_utc':c.utc(),
          'features_kept':int(enc.keep.sum()),'test_discarded_mass':float(np.mean((totals-kept)/totals)),
          'day_weight_sums':{v:float(weights[day==v].sum()) for v in sorted(set(day))},
          'files':{name:c.sha(dest/name) for name in ['model.joblib','assignments.npz']}})
    return f"{split['name']}/{spec['name']} {time.perf_counter()-tick:.1f}s"

def main(workers):
    c.register();splits=c.read(c.WORK/'research/2026-09-23_tssc/outputs/v1/splits.json');c.save(c.OUT/'splits.json',splits);cfg=c.config();tasks=[]
    for split in splits:
        for spec in cfg['methods']:
            if split['name'].startswith('inner_') and spec['name'] not in cfg['nested_candidates']:continue
            tasks.append((split,spec))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures=[pool.submit(task_fn,task) for task in tasks]
        for i,future in enumerate(as_completed(futures),1):print(f'{i}/{len(tasks)} {future.result()}',flush=True)
    paths=sorted((c.OUT/'models').rglob('fit.json'));assert len(paths)==len(tasks)
    c.save(c.OUT/'training_complete.json',{'groups':len(paths),'models':len(paths)*len(cfg['seeds']),'labels_read':False,'completed_utc':c.utc(),
        'fit_hashes':{str(p.relative_to(c.OUT)):c.sha(p) for p in paths}})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=3);main(parser.parse_args().workers)
