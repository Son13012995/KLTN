"""Exact online sufficient-statistic updates for an unchanged V7 encoder.

This is an engineering improvement, not a claim to invent online count updates.
"""
import argparse,copy,pickle,time,gzip,json
from datetime import datetime,timezone
import numpy as np
import study as s
from models import Baseline,Decoder,bounded,visible
from v7_update_ablation import get_data,rows_for

CFG=s.read(s.HERE/'incremental_decoder_protocol.json'); OUT=s.HERE/'outputs/incremental_v1'

def add_statistics(decoder,samples,states):
    """Sums the same target vectors and keys as Decoder.fit; no new estimator."""
    for sample,z in zip(samples,states):
        for h,y in sample['targets'].items():
            decoder.global_.setdefault(h,np.zeros(15))[:] += y
            decoder.markov.setdefault((sample['current'],sample['duration'],h),np.zeros(15))[:] += y
            if z>=0:
                decoder.states.setdefault((int(z),sample['current'],sample['duration'],h),np.zeros(15))[:] += y

def register():
    s.register(); value={'created_utc':datetime.now(timezone.utc).isoformat(),'code':{p:s.sha(s.HERE/p) for p in ('incremental_decoder_protocol.json','incremental_v7.py','v7_update_ablation.py','study.py')},'protocol':CFG}
    path=OUT/'registration.json'
    if path.exists():assert s.read(path)['code']==value['code']
    else:s.save(path,value)

def probability(model,xs,target):
    p=model.predict([visible(x) for x in xs],16)[0]
    return s.legalize(p,xs) if target=='new_event' else p

def run(seed,target):
    register();folder=OUT/'final'/f'{target}_{seed}'
    if (folder/'summary.json').exists():return
    samples,split=get_data(target);train,by,recs,audit=s.splits_for(samples,split,'final')
    reference=Baseline('v7_refit',seed).fit(train);inc=copy.deepcopy(reference)
    del inc.full  # unused by prefix inference; original encoder arrays untouched
    all_past=list(train);block=[];seen=max(x['recording'] for x in train)
    rows=[];events=[];inc_cpu=0.;ref_cpu=0.;inc_wall=0.;ref_wall=0.;maxdiff=0.;count_checks=0
    audit_before=rows_for(inc,audit,target,seed,'v7_incremental_decoder',seen,'audit_initial')
    initial_bytes=len(pickle.dumps(inc,protocol=5));max_pending=0
    for i,r in enumerate(recs):
        xs=[x for x in by[r] if 16 in x['targets'] and 'grid' in x['tags']]
        if xs:
            a=probability(inc,xs,target);b=probability(reference,xs,target)
            maxdiff=max(maxdiff,float(np.max(np.abs(a-b))));count_checks+=len(xs)
            assert maxdiff<=1e-12
            rows.extend(rows_for(inc,by[r],target,seed,'v7_incremental_decoder',seen,'stream'))
        block.extend(bounded(by[r],seed));max_pending=max(max_pending,len(block));assert max_pending<=80
        if (i+1)%5==0:
            tick=time.perf_counter();cpu=time.process_time()
            add_statistics(inc.decoder,block,inc.states(block));inc.version+=1
            ic=time.process_time()-cpu;iw=time.perf_counter()-tick;inc_cpu+=ic;inc_wall+=iw
            all_past.extend(block)
            tick=time.perf_counter();cpu=time.process_time()
            reference.decoder=Decoder().fit(all_past,reference.states(all_past));reference.version+=1
            rc=time.process_time()-cpu;rw=time.perf_counter()-tick;ref_cpu+=rc;ref_wall+=rw
            for attr in ('global_','markov','states'):
                aa=getattr(inc.decoder,attr);bb=getattr(reference.decoder,attr);assert aa.keys()==bb.keys()
                for k in aa:np.testing.assert_allclose(aa[k],bb[k],rtol=0,atol=1e-10)
            events.append({'through':r,'new_windows':len(block),'reference_history_windows':len(all_past),'incremental_cpu':ic,'reference_cpu':rc,
                           'incremental_wall':iw,'reference_wall':rw,'decoder_state_keys':len(inc.decoder.states)})
            seen=r;block=[]
    after=rows_for(inc,audit,target,seed,'v7_incremental_decoder',seen,'audit_final')
    forgetting=s.macro(after,[x['brier'] for x in after])-s.macro(audit_before,[x['brier'] for x in audit_before])
    s.write_gz(folder/'predictions.jsonl.gz',rows);s.write_gz(folder/'audit_predictions.jsonl.gz',audit_before+after);s.save(folder/'updates.json',events)
    blob=pickle.dumps(inc,protocol=5);(folder/'model.pkl').write_bytes(blob)
    check=[x for x in audit if 16 in x['targets'] and 'grid' in x['tags']][:8]
    assert np.array_equal(probability(inc,check,target),probability(pickle.loads(blob),check,target))
    summary={'seed':seed,'target':target,'brier':s.macro(rows,[x['brier'] for x in rows]),'forgetting':forgetting,
             'windows':len(rows),'recordings':len({x['recording'] for x in rows}),'incremental_update_cpu_seconds':inc_cpu,'replay_reference_update_cpu_seconds':ref_cpu,
             'incremental_update_wall_seconds':inc_wall,'replay_reference_update_wall_seconds':ref_wall,
             'cpu_saving_fraction':1-inc_cpu/ref_cpu,'initial_model_bytes':initial_bytes,'final_model_bytes':len(blob),
             'max_pending_new_windows':max_pending,'old_replay_windows_in_deployed_model':0,'forecast_probability_checks':count_checks,'max_probability_difference':maxdiff,
             'updates':len(events),'decoder_global_keys':len(inc.decoder.global_),'decoder_markov_keys':len(inc.decoder.markov),'decoder_state_keys':len(inc.decoder.states)}
    s.save(folder/'summary.json',summary);print(summary,flush=True)

def evaluate():
    register();data=[s.read(p) for p in (OUT/'final').glob('*/summary.json')];assert len(data)==10
    base=s.read(s.HERE/'outputs/v7_update_v1/evaluation.json');results=[]
    for target in CFG['targets']:
        selected=[x for x in data if x['target']==target];assert sorted(x['seed'] for x in selected)==CFG['seeds']
        reference=next(x for x in base['overall'] if x['target']==target and x['method']=='v7_decoder_growing')
        mean=lambda k:float(np.mean([x[k] for x in selected]))
        assert abs(mean('brier')-reference['brier'])<1e-12
        row={'target':target,'brier':mean('brier'),'forgetting':mean('forgetting'),'worst_seed_forgetting':max(x['forgetting'] for x in selected),
             'incremental_update_cpu_seconds':mean('incremental_update_cpu_seconds'),'replay_reference_update_cpu_seconds':mean('replay_reference_update_cpu_seconds'),
             'cpu_saving_fraction':1-mean('incremental_update_cpu_seconds')/mean('replay_reference_update_cpu_seconds'),
             'final_model_bytes':mean('final_model_bytes'),'initial_model_bytes':mean('initial_model_bytes'),
             'max_probability_difference':max(x['max_probability_difference'] for x in selected),'windows_per_seed':selected[0]['windows'],
             'max_pending_windows':max(x['max_pending_new_windows'] for x in selected),'old_replay_windows':0,
             'same_forecast_as_v7_decoder_growing':True,'model_storage_is_not_process_RAM':True}
        results.append(row)
    value={'overall':results,'runs':data,'scope':'Exact equality to stable-encoder growing-history decoder; NOT equality to full graph-refit V7',
           'reference_full_v7_comparisons':[x for x in base['comparisons'] if x['candidate']=='v7_decoder_growing']}
    s.save(OUT/'evaluation.json',value);print(value)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['run','evaluate']);p.add_argument('--workers',type=int,default=3);args=p.parse_args();register()
    if args.phase=='evaluate':evaluate()
    else:
        from concurrent.futures import ProcessPoolExecutor,as_completed
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            jobs=[pool.submit(run,seed,target) for seed in CFG['seeds'] for target in CFG['targets']]
            for job in as_completed(jobs):job.result()
