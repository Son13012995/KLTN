"""Disentangle rebuilding V7 representation from refreshing future statistics."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import argparse, copy, pickle, time, importlib.util
from datetime import datetime,timezone
from collections import defaultdict
import numpy as np
from threadpoolctl import threadpool_limits
import study as s
from models import Baseline, Decoder, bounded, visible, brier
from data import load_samples
from runner import graphlet_data

CFG=s.read(s.HERE/'v7_update_protocol.json');OUT=s.HERE/'outputs/v7_update_v1'

def register():
    s.register(); value={'created_utc':datetime.now(timezone.utc).isoformat(),'code':{p:s.sha(s.HERE/p) for p in ('v7_update_protocol.json','v7_update_ablation.py','study.py')},'protocol':CFG}
    dest=OUT/'registration.json'
    if dest.exists():assert s.read(dest)['code']==value['code']
    else:s.save(dest,value)

def get_data(target):
    if target=='new_event':samples,split,_=s.load_data()
    else:samples,_,split=load_samples()
    hist,full=graphlet_data(samples)
    for x in samples:x['histogram']=hist[x['id']];x['full_histogram']=full[x['clip']]
    return samples,split

def rows_for(model,samples,target,seed,method,seen,role):
    eligible=[x for x in samples if 16 in x['targets'] and 'grid' in x['tags']]
    if not eligible:return []
    p,z=model.predict([visible(x) for x in eligible],16)
    if target=='new_event':p=s.legalize(p,eligible)
    return [{'id':x['id'],'recording':x['recording'],'day':x['day'],'target_type':target,'method':method,'seed':seed,
             'last_training_recording':seen,'model_version':model.version,'role':role,'current':x['current'],
             'probabilities':a.tolist(),'target_frequency':x['targets'][16].tolist(),'brier':brier(a,x['targets'][16])} for x,a in zip(eligible,p)]

def run(seed,phase,target):
    register();samples,split=get_data(target);train,by,recs,audit=s.splits_for(samples,split,phase)
    start=time.perf_counter();cpu=time.process_time();initial=Baseline('v7_refit',seed).fit(train)
    initial_wall=time.perf_counter()-start;initial_cpu=time.process_time()-cpu
    for method in CFG['methods']:
        folder=OUT/phase/f'{target}_{method}_{seed}'
        if (folder/'summary.json').exists():continue
        start=time.perf_counter();model=copy.deepcopy(initial);mem=bounded(train,seed);all_past=list(train)
        seen=max(x['recording'] for x in train);rows=[];updates=[];block=[];update_cpu=0.;update_wall=0.;predict_wall=0.
        before=rows_for(model,audit,target,seed,method,seen,'audit_initial') if phase=='final' else []
        for i,r in enumerate(recs):
            tick=time.perf_counter();rows.extend(rows_for(model,by[r],target,seed,method,seen,'stream'));predict_wall+=time.perf_counter()-tick
            block.extend(bounded(by[r],seed))
            if (i+1)%5==0:
                tick=time.perf_counter();cpu=time.process_time();mem=bounded(mem+block,seed)
                if method.endswith('growing'):all_past.extend(block);fit_samples=all_past
                else:fit_samples=mem
                model.version+=1
                if '_refit_' in method:model.fit(fit_samples)
                else:model.decoder=Decoder().fit(fit_samples,model.states(fit_samples))
                update_cpu+=time.process_time()-cpu;update_wall+=time.perf_counter()-tick;seen=r
                updates.append({'through':r,'version':model.version,'memory_windows':len(mem),'fit_windows':len(fit_samples),'fit_recordings':len({x['recording'] for x in fit_samples})})
                block=[]
        s.write_gz(folder/'predictions.jsonl.gz',rows);s.save(folder/'updates.json',updates)
        after=rows_for(model,audit,target,seed,method,seen,'audit_final') if phase=='final' else []
        forgetting=s.macro(after,[r['brier'] for r in after])-s.macro(before,[r['brier'] for r in before]) if before else None
        if before:s.write_gz(folder/'audit_predictions.jsonl.gz',before+after)
        blob=pickle.dumps(model,protocol=5);(folder/'model.pkl').write_bytes(blob)
        result={'method':method,'target':target,'seed':seed,'phase':phase,'brier':s.macro(rows,[r['brier'] for r in rows]),'forgetting':forgetting,
                'windows':len(rows),'recordings':len({r['recording'] for r in rows}),'initial_fit_cpu_seconds':initial_cpu,'initial_fit_wall_seconds':initial_wall,
                'update_cpu_seconds':update_cpu,'update_wall_seconds':update_wall,'predict_wall_seconds':predict_wall,'wall_seconds_excluding_initial':time.perf_counter()-start,
                'model_bytes':len(blob),'update_count':len(updates),'max_memory_windows':max([len(bounded(train,seed))]+[u['memory_windows'] for u in updates]),
                'max_fit_windows':max([len(train)]+[u['fit_windows'] for u in updates])}
        s.save(folder/'summary.json',result);print(result,flush=True)

def evaluate():
    register();all_rows=[];per_record={};cohorts={};error=0.;count=0;result_rows=[]
    for target in CFG['targets']:
        for method in CFG['methods']:
            seed_values=[];summaries=[];audit_values=[]
            for seed in CFG['seeds']:
                folder=OUT/'final'/f'{target}_{method}_{seed}';summary=s.read(folder/'summary.json');summaries.append(summary)
                import gzip,json
                with gzip.open(folder/'predictions.jsonl.gz','rt',encoding='utf-8') as f:rows=[_layout_json.loads(line) for line in f]
                ids=sorted(r['id'] for r in rows)
                if target in cohorts:assert ids==cohorts[target]
                else:cohorts[target]=ids
                by=defaultdict(list)
                for r in rows:
                    p=np.array(r['probabilities']);y=np.array(r['target_frequency']);assert abs(p.sum()-1)<1e-9 and np.all(p>=0)
                    assert r['last_training_recording']<r['recording']
                    error=max(error,abs(float(p@p-2*p@y+1)-r['brier']));by[r['recording']].append(r['brier'])
                count+=len(rows);seed_values.append({r:float(np.mean(v)) for r,v in by.items()})
                with gzip.open(folder/'audit_predictions.jsonl.gz','rt',encoding='utf-8') as f:audit=[_layout_json.loads(line) for line in f]
                before=defaultdict(list);after=defaultdict(list)
                for row in audit:(before if row['role']=='audit_initial' else after)[row['recording']].append(row['brier'])
                audit_values.append({r:float(np.mean(after[r])-np.mean(before[r])) for r in before})
            recs=sorted(seed_values[0]);assert all(sorted(v)==recs for v in seed_values)
            means={r:float(np.mean([v[r] for v in seed_values])) for r in recs};per_record[(target,method)]=means
            audit_means=np.array([np.mean([v[r] for v in audit_values]) for r in sorted(audit_values[0])])
            rng=np.random.default_rng(8102);boot=audit_means[rng.integers(0,len(audit_means),size=(5000,len(audit_means)))].mean(1)
            result_rows.append({'target':target,'method':method,'brier':float(np.mean(list(means.values()))),
                'forgetting':float(audit_means.mean()),'forgetting_ci95':np.quantile(boot,[.025,.975]).tolist(),
                'worst_seed_forgetting':max(x['forgetting'] for x in summaries),
                'update_cpu_seconds':float(np.mean([x['update_cpu_seconds'] for x in summaries])),
                'update_wall_seconds':float(np.mean([x['update_wall_seconds'] for x in summaries])),
                'model_bytes':float(np.mean([x['model_bytes'] for x in summaries])),
                'windows':summaries[0]['windows'],'recordings':len(means),
                'day_brier':{day:float(np.mean([v for r,v in means.items() if r.startswith(day)])) for day in s.CFG['final_days']}})
    comparisons=[]
    for target in CFG['targets']:
        for policy in ('growing','bounded'):
            a='v7_decoder_'+policy;b='v7_refit_'+policy;recs=sorted(per_record[(target,a)])
            difference=np.array([per_record[(target,a)][r]-per_record[(target,b)][r] for r in recs])
            rng=np.random.default_rng(8102);boot=difference[rng.integers(0,len(difference),size=(5000,len(difference)))].mean(1);ci=np.quantile(boot,[.025,.975])
            ra=next(r for r in result_rows if r['target']==target and r['method']==a);rb=next(r for r in result_rows if r['target']==target and r['method']==b)
            saving=1-ra['update_cpu_seconds']/rb['update_cpu_seconds']
            comparisons.append({'target':target,'candidate':a,'reference':b,'brier_candidate_minus_reference':float(difference.mean()),'ci95':ci.tolist(),
                'update_cpu_saving_fraction':saving,'empirical_simplification_criterion':bool(ci[1]<=.005 and saving>=.5 and ra['forgetting']<=.01)})
    value={'overall':result_rows,'comparisons':comparisons,'verification':{'predictions':count,'max_score_error':error,'same_cohort_within_target':True,'frozen_sources_unchanged':True}}
    s.save(OUT/'evaluation.json',value);print(value)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['development','final','evaluate']);p.add_argument('--workers',type=int,default=3);args=p.parse_args();register()
    if args.phase=='evaluate':evaluate()
    else:
        from concurrent.futures import ProcessPoolExecutor,as_completed
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            jobs=[pool.submit(run,seed,args.phase,target) for seed in CFG['seeds'] for target in CFG['targets']]
            for job in as_completed(jobs):job.result()
