"""Paired seed sensitivity audit; no new fitted partitions or parameter search."""
import hybrid_common as c
import hybrid_core as a
import ensemble as b
from selected_model import PhaseGlobalConsensus
import numpy as np,joblib,importlib.util,sys
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('stability_score_helpers',c.ROOT/'evaluate.py')
e=importlib.util.module_from_spec(loader);sys.modules['stability_score_helpers']=e;loader.loader.exec_module(e)
OUT=c.ROOT/'outputs/frozen_candidate'


def main():
    data=c.data();meta=data['metadata'];splits=c.read(c.OUT/'splits.json')[:6];done=c.read(OUT/'training_complete.json');pred={};diagnostics=[];allpred=[]
    for s in splits:
        tr=np.array(s['train']);te=np.array(s['test']);reference=joblib.load(OUT/s['name']/'501/model.joblib')
        for start in [501,601,701,801,901,1001]:
            dest=OUT/s['name']/str(start);fit=c.read(dest/'fit.json');assert c.sha(dest/'fit.json')==done['fit_hashes'][str((dest/'fit.json').relative_to(OUT))]
            for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
            model=joblib.load(dest/'model.joblib');x=model.train_x_;xt=[enc.transform(data,te) for enc in model.encoders_]
            ds=[a.pairwise_distances(v.toarray(),trv.toarray()) for v,trv in zip(xt,x)]
            for mode in ['knn5','global_average']:
                weights=a.cd_core.sample_weights(meta,tr,'day' if mode=='global_average' else 'clip')
                spec={'global_fraction':0,'fusion':'graph','transfer':mode};pp=[]
                for seed,labels in zip(model.seeds,model.phase_partitions_):
                    m={'labels':labels,'weights':weights,'spec':spec};p=labels if s['name']=='full' else a.predict(m,xt,x,None,(None,ds))
                    if start==501:
                        before=np.load(c.OUT/'models'/s['name']/('phase3_baseline' if mode=='knn5' else 'phase3_global_average')/'assignments.npz')
                        np.testing.assert_array_equal(p,before['test_clusters'][seed-501])
                    pp.append(p)
                pred[s['name'],start,mode]=np.array(pp)
            z=np.load(dest/'assignments.npz')
            diagnostics.append({'split':s['name'],'seed_start':start,'phase_partition_mean_ari_to_original':float(np.mean([adjusted_rand_score(p,q) for p in model.phase_partitions_ for q in reference.phase_partitions_])),
              'global_partition_mean_ari_to_original':float(np.mean([adjusted_rand_score(p,q) for p in model.global_partitions_ for q in reference.global_partitions_])),
              'joint_train_ari_to_original':float(adjusted_rand_score(model.labels_,reference.labels_)),
              'maximum_partition_consensus_difference':float(abs(np.mean(model.global_partitions_[:,:,None]==model.global_partitions_[:,None,:],axis=0)-np.mean(reference.global_partitions_[:,:,None]==reference.global_partitions_[:,None,:],axis=0)).max())})
    # Save all new transfer assignments before reading activity labels in this audit.
    np.savez_compressed(OUT/'phase_transfer_stability_predictions.npz',**{'__'.join(map(str,k)):v for k,v in pred.items()})
    label_time=c.utc();y,_=e.e.read_labels(meta);rows=[];blocks=[]
    for s in splits:
        te=np.array(s['test'])
        for start in [501,601,701,801,901,1001]:
            for mode in ['knn5','global_average']:
                for j,p in enumerate(pred[s['name'],start,mode]):rows.append({'split':s['name'],'seed':start+j,'block':start,'method':mode,**e.score(y[te],p)})
    for mode in ['knn5','global_average']:
        for start in [501,601,701,801,901,1001]:
            rr=[r for r in rows if r['method']==mode and r['block']==start]
            blocks.append({'method':mode,'seed_start':start,'full_v':float(np.mean([r['v'] for r in rr if r['split']=='full'])),
              'day_v':float(np.mean([r['v'] for r in rr if r['split']!='full']))})
    perday=[];boot=[]
    for j,s in enumerate(splits[1:],1):
        te=np.array(s['test']);m=[meta[i] for i in te];w,recs=e.e.bootstrap_weights(m,5000,20261020+j)
        pp={mode:np.concatenate([pred[s['name'],start,mode] for start in [501,601,701,801,901,1001]]) for mode in ['knn5','global_average']}
        boot.append(e.e.bootstrap_v(y[te],pp['global_average'],m,w,recs)-e.e.bootstrap_v(y[te],pp['knn5'],m,w,recs))
        perday.append({'day':s['name'],**{mode:float(np.mean([e.metrics.v_measure_score(y[te],p) for p in pp[mode]])) for mode in pp}})
    delta=np.mean(boot,axis=0)
    c.save(OUT/'phase_transfer_stability.json',{'rows':rows,'blocks':blocks,'per_day':perday,'diagnostics':diagnostics,
      'paired_delta_day_v':float(np.mean([r['global_average']-r['knn5'] for r in perday])),
      'conditional_recording_bootstrap_lower95':float(np.quantile(delta,.025)),'conditional_recording_bootstrap_upper95':float(np.quantile(delta,.975)),
      'original_30_models_reproduced':True,'label_read_utc':label_time,'audit_sha256':c.sha(__file__),'status':'Diagnostic reuse of already fitted partitions; no new model selection.'})
    print(blocks,flush=True);print('paired transfer delta / CI',np.mean([r['global_average']-r['knn5'] for r in perday]),np.quantile(delta,[.025,.975]),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
