from common import *
from data import load_samples
from models import *
import argparse, importlib.metadata, platform, gzip, warnings
from datetime import datetime,timezone
from concurrent.futures import ProcessPoolExecutor,as_completed
from threadpoolctl import threadpool_limits
warnings.filterwarnings('ignore',message='Graph is not fully connected')

def graphlet_data(samples):
    hist={}
    for clip in sorted({s['clip'] for s in samples}):
        value=read(CACHE/'graphlets'/f'{clip}.json')
        hist.update({f'{clip}:{t}':d for t,d in value['histograms'].items()})
    z=np.load(SOURCE/'outputs/author_2017/features.npz');full={}
    words=z['words']
    for clip,row in zip(z['clip_ids'],z['counts']):
        full[str(clip)]={str(words[i]):int(row[i]) for i in np.flatnonzero(row)}
    assert all(s['id'] in hist for s in samples)
    return hist,full

def register():
    files=['common.py','data.py','graphlets.py','models.py','runner.py','protocol.json']
    reg={'created_utc':datetime.now(timezone.utc).isoformat(),'code':{p:sha(ROOT/p) for p in files},'data_manifest_sha256':sha(CACHE/'data_manifest.json'),'source_features_sha256':sha(SOURCE/'outputs/author_2017/features.npz'),'python':platform.python_version(),'platform':platform.platform(),'packages':{p:importlib.metadata.version(p) for p in ['numpy','scipy','scikit-learn','threadpoolctl']},'thread_limit':1,'protocol':protocol()}
    dest=OUT/'registration.json'
    if dest.exists():
        old=read(dest);old.pop('created_utc');new=dict(reg);new.pop('created_utc')
        if old!=new:raise RuntimeError('Frozen experiment changed; use a new output version and disclose correction')
    else:save(dest,reg)

def write_rows(path,rows):
    with gzip.open(path,'wt',encoding='utf-8') as f:
        for row in rows:f.write(json.dumps(row,allow_nan=False)+'\n')

def forecast(model,samples,method,seed,phase,seen_through,role='active'):
    rows=[]
    obs=[visible(s) for s in samples]
    start=time.perf_counter()
    for h in protocol()['horizons']:
        ps,zs=model.predict(obs,h)
        for s,p,z in zip(samples,ps,zs):
            if h not in s['targets']:continue
            assert np.isfinite(p).all() and np.all(p>=0) and abs(p.sum()-1)<1e-8
            y=s['targets'][h];choice=int(p.argmax());obj=float(1-y[-1])
            rows.append({'id':s['id'],'clip':s['clip'],'recording':s['recording'],'day':s['day'],'tags':s['tags'],'horizon':h,'cut':s['cut'],'observed_frame':s['observed_frame'],'last_training_recording':seen_through,'method':method,'seed':seed,'phase':phase,'role':role,'model_version':model.version,'state':int(z),'current_region':s['current'],'probabilities':p.tolist(),'target_frequency':y.tolist(),'valid_target_frames':s['counts'][h],'brier':brier(p,y),'choice':choice,'object_hit':float(y[choice] if choice<14 else 0),'object_mass':obj,'changed':bool(int(y.argmax())!=s['current']),'none_choice':choice==14})
    return rows,time.perf_counter()-start

def primary_loss(rows):
    by=defaultdict(list)
    for r in rows:
        if r['horizon']==16 and 'grid' in r['tags']:by[r['recording']].append(r['brier'])
    return float(np.mean([np.mean(v) for v in by.values()])) if by else None

def loss_on(model,samples):
    if not samples:return None
    p,_=model.predict([visible(s) for s in samples],16)
    by=defaultdict(list)
    for s,a in zip(samples,p):
        if 16 in s['targets'] and 'grid' in s['tags']:by[s['recording']].append(brier(a,s['targets'][16]))
    return float(np.mean([np.mean(v) for v in by.values()])) if by else None

class ContinualExperiment:
    """Every model mutation occurs only after an entire recording completes."""
    def __init__(self,model,method,seed,memory,anchors):
        self.model=model;self.method=method;self.seed=seed;self.memory=memory;self.anchors=anchors
        self.pending=None;self.pending_event=None;self.block=[];self.events=[];self.gate_active=[];self.gate_candidate=[];self.block_count=0;self.seen_through=max(s['recording'] for s in memory)
        self.pending_seen=None;self.peak_memory=len(memory);self.all_past=[]
    def predict(self,samples,phase):
        rows,seconds=forecast(self.model,samples,self.method,self.seed,phase,self.seen_through)
        q=[]
        if self.pending is not None:
            q,extra=forecast(self.pending,samples,self.method,self.seed,phase,self.pending_seen,'candidate')
            for source,target in ((rows,self.gate_active),(q,self.gate_candidate)):
                loss=primary_loss(source)
                if loss is not None:target.append({'horizon':16,'tags':['grid'],'recording':samples[0]['recording'],'brier':loss})
        return rows,seconds,q
    def update_completed_recording(self,samples):
        cfg=protocol();self.block.extend(bounded(samples,self.seed));self.block_count+=1
        if self.block_count<cfg['proposal_recordings']:return
        block=self.block;self.block=[];self.block_count=0;end=samples[0]['recording']
        if not block:
            self.events.append({'accepted':False,'reason':'no_eligible_update_windows','trained_through':end});return
        self.memory=bounded(self.memory+block,self.seed,cfg['memory_windows']);self.peak_memory=max(self.peak_memory,len(self.memory))
        gated=self.method in ('v8','v8_no_split','v8_no_guard','v8_shuffle')
        if gated and self.pending is not None:
            active=primary_loss(self.gate_active);cand=primary_loss(self.gate_candidate)
            old=loss_on(self.model,self.anchors);new=loss_on(self.pending,self.anchors)
            enough=len({r['recording'] for r in self.gate_candidate if r['horizon']==16 and 'grid' in r['tags']})>=cfg['gate_recordings']
            accept=bool(enough and active is not None and cand is not None and active-cand>=cfg['gate_min_gain'] and (self.method=='v8_no_guard' or new-old<=cfg['max_anchor_deterioration']))
            event=dict(self.pending_event,validated_through=end,active_loss=active,candidate_loss=cand,anchor_before=old,anchor_after=new,accepted=accept,enough_recordings=enough)
            self.events.append(event)
            if accept:self.model=self.pending;self.seen_through=self.pending_seen
            self.pending=None;self.gate_active=[];self.gate_candidate=[]
        if isinstance(self.model,Baseline):
            if self.method in ('v7_refit','pca_kmeans'):self.all_past.extend(block)
            self.model.update(block,self.memory,self.all_past)
            if self.method not in ('v7_frozen','current_region'):self.seen_through=end
        elif self.method=='v8_frozen':pass
        elif self.method in ('gamma_gwr','decoder_only'):
            ev=self.model.update(block,self.memory,grow=self.method=='gamma_gwr',decoder_only=self.method=='decoder_only')
            self.events.append(dict(ev,accepted=True,trained_through=end));self.seen_through=end
        elif gated:
            if len(self.model.gwr.ids)>=cfg['max_states']:
                self.events.append({'accepted':False,'reason':'state_cap','trained_through':end});return
            self.pending=copy.deepcopy(self.model)
            ev=self.pending.update(block,self.memory,split=self.method!='v8_no_split')
            self.pending_seen=end
            self.pending_event=dict(ev,trained_through=end,parent_version=self.model.version,candidate_version=self.pending.version)
    def snapshot(self,path):
        Path(path).write_bytes(pickle.dumps(self,protocol=5))

def run_seed(seed,phase,selected_methods=None):
    with threadpool_limits(limits=1):
        register();samples,manifest,split=load_samples();hist,full=graphlet_data(samples)
        for s in samples:s['histogram']=hist[s['id']];s['full_histogram']=full[s['clip']]
        cfg=protocol();train_recs=set(split['train']);anchor_recs=set(split['anchor']);audit_recs=set(split['audit'])
        if phase=='development':
            train_recs={r for r in train_recs if r.startswith('2016-04-05')}
            stream_recs=sorted(r for r in split['train'] if r.startswith('2016-04-06'))
        else:stream_recs=split['test']
        train=[s for s in samples if s['recording'] in train_recs]
        anchors=bounded([s for s in samples if s['recording'] in anchor_recs],seed,cfg['anchor_windows'])
        audits=[s for s in samples if s['recording'] in audit_recs and 'grid' in s['tags'] and 16 in s['targets']]
        memory=bounded(train,seed,cfg['memory_windows']);by=defaultdict(list)
        for s in samples:by[s['recording']].append(s)
        stream_recs=[r for r in stream_recs if by[r]]
        save(OUT/f'{phase}_splits.json',{'train_recordings':sorted(train_recs),'anchor_recordings':sorted(anchor_recs),'audit_recordings':sorted(audit_recs),'stream_recordings':stream_recs,'all_split':split,'initial_sample_count':len(train),'memory_count':len(memory),'anchor_count':len(anchors),'audit_count':len(audits),'eligible_clips':len({s['clip'] for s in samples}),'eligible_samples':len(samples),'all_clip_count':len(manifest['clips'])})
        methods=selected_methods or cfg['methods'];base=None;shuffled=None
        results=[]
        for method in methods:
            folder=OUT/phase/f'{method}_{seed}';summary=folder/'summary.json'
            if summary.exists():results.append(read(summary));continue
            folder.mkdir(parents=True,exist_ok=True);start=time.perf_counter()
            is_gwr=method.startswith('v8') or method in ('gamma_gwr','decoder_only')
            if is_gwr:
                if method=='v8_shuffle':
                    if shuffled is None:shuffled=GWRModel(seed).fit(memory,shuffle=True)
                    model=copy.deepcopy(shuffled)
                else:
                    if base is None:base=GWRModel(seed).fit(memory)
                    model=copy.deepcopy(base)
            else:model=Baseline(method,seed).fit(train if method.startswith('v7') or method in ('pca_kmeans','online_lda') else memory)
            initial_seconds=time.perf_counter()-start
            audit_initial=loss_on(model,audits) if phase=='final' else None
            experiment=ContinualExperiment(model,method,seed,memory,anchors)
            if method in ('v7_refit','pca_kmeans'):experiment.all_past=list(train)
            all_rows=[];candidate_rows=[];seconds=0;curve=[];update_seconds=0
            for ri,recording in enumerate(stream_recs):
                rows,elapsed,q=experiment.predict(by[recording],phase);all_rows.extend(rows);candidate_rows.extend(q);seconds+=elapsed
                tick=time.perf_counter();experiment.update_completed_recording(by[recording]);update_seconds+=time.perf_counter()-tick
                day=recording.split('/')[0]
                if phase=='final' and (ri==len(stream_recs)-1 or stream_recs[ri+1].split('/')[0]!=day):
                    curve.append({'day':day,'audit_brier':loss_on(experiment.model,audits),'version':experiment.model.version})
            write_rows(folder/'predictions.jsonl.gz',all_rows);write_rows(folder/'candidate_predictions.jsonl.gz',candidate_rows)
            save(folder/'updates.json',experiment.events);save(folder/'forgetting.json',curve)
            if experiment.pending is not None:save(folder/'pending_update.json',dict(experiment.pending_event,status='not_promoted_incomplete_future_validation'))
            final_audit=loss_on(experiment.model,audits) if phase=='final' else None
            # Snapshot excludes read-only baseline source dictionaries; model stores
            # trained parameters and replay only for deployment of the V8 family.
            if is_gwr:experiment.snapshot(folder/'checkpoint.pkl')
            try:
                import psutil
                rss=psutil.Process().memory_info().peak_wset
            except Exception:rss=None
            result={'method':method,'seed':seed,'phase':phase,'brier':primary_loss(all_rows),'predictions':len(all_rows),'recordings':len(stream_recs),'initial_fit_seconds':initial_seconds,'update_seconds':update_seconds,'prediction_seconds':seconds,'wall_seconds':time.perf_counter()-start,'process_peak_rss_bytes':rss,'memory_windows_peak':experiment.peak_memory,'states':len(experiment.model.gwr.ids) if is_gwr else None,'accepted_updates':sum(bool(e.get('accepted')) for e in experiment.events),'proposed_splits':sum(bool(e.get('split')) for e in experiment.events),'accepted_splits':sum(bool(e.get('accepted')) and bool(e.get('split')) for e in experiment.events),'audit_initial':audit_initial,'audit_final':final_audit,'forgetting':final_audit-audit_initial if phase=='final' else None}
            save(summary,result);results.append(result);print(json.dumps(result),flush=True)
        return results

def choose_baseline():
    comparisons=['current_region','global_prior','markov_duration','v7_frozen','v7_refit','pca_kmeans','online_lda','gamma_gwr']
    scores={m:float(np.mean([read(OUT/'development'/f'{m}_{s}'/'summary.json')['brier'] for s in protocol()['seeds']])) for m in comparisons}
    selection={'selected':min(scores,key=scores.get),'development_recording_brier':scores,'selection_metric':'h16 grid recording-macro Brier; all five seeds','chosen_utc':datetime.now(timezone.utc).isoformat(),'protocol_sha256':sha(ROOT/'protocol.json')}
    save(OUT/'baseline_selection.json',selection);return selection

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['development','final']);p.add_argument('--workers',type=int,default=3);p.add_argument('--seed',type=int);p.add_argument('--methods',nargs='+');args=p.parse_args()
    if args.phase=='final' and not (OUT/'baseline_selection.json').exists():raise RuntimeError('Finish development and lock comparator first')
    if args.seed:run_seed(args.seed,args.phase,args.methods)
    else:
        register()
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            jobs=[pool.submit(run_seed,s,args.phase,args.methods) for s in protocol()['seeds']]
            for f in as_completed(jobs):f.result()
        if args.phase=='development' and not args.methods:print(choose_baseline(),flush=True)
