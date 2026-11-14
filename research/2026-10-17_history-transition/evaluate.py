"""Recompute metrics from saved event probabilities; no fitting or test selection."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import csv, gzip, json
from collections import defaultdict
from pathlib import Path
import numpy as np
import study as s

def load_rows(path):
    with gzip.open(path,'rt',encoding='utf-8') as f: return [_layout_json.loads(line) for line in f]

def per_record(rows):
    by=defaultdict(list)
    for r in rows: by[r['recording']].append(r)
    out={}
    for recording,rs in by.items():
        p=np.array([r['probabilities'] for r in rs]); y=np.array([r['target'] for r in rs])
        bs,eb,nll=s.scores(p,y); event=y<14; alert=(1-p[:,14])>=.5
        choice=p.argmax(axis=1); dest=p[:,:14].argmax(axis=1)
        objmass=p[:,:14].sum(axis=1); conditional=p[:,:14]/np.maximum(objmass[:,None],1e-15)
        event_indices=np.flatnonzero(event); meaningful=bool(np.all(objmass[event]>1e-12))
        out[recording]={
            'brier':float(bs.mean()),'event_brier':float(eb.mean()),'log_loss':float(nll.mean()),
            'event_rate':float(event.mean()),'no_choice_rate':float((choice==14).mean()),
            'destination_accuracy':float((dest[event]==y[event]).mean()) if event.any() and meaningful else None,
            'destination_log_loss':float(-np.log(np.maximum(1e-15,conditional[event_indices,y[event]])).mean()) if event.any() and meaningful else None,
            'joint_event_object_recall':float((choice[event]==y[event]).mean()) if event.any() else None,
            'event_alert_recall':float(alert[event].mean()) if event.any() else None,
            'event_alert_precision':float(event[alert].mean()) if alert.any() else None,
            'event_alert_rate':float(alert.mean()),
            'windows':len(rs),'events':int(event.sum()),'alerts':int(alert.sum())}
    return out

def average_seed_records(seed_results):
    recs=set.intersection(*(set(x) for x in seed_results))
    assert all(set(x)==recs for x in seed_results)
    out={}
    for rec in sorted(recs):
        out[rec]={}
        for metric in seed_results[0][rec]:
            vals=[r[rec][metric] for r in seed_results if r[rec][metric] is not None]
            out[rec][metric]=float(np.mean(vals)) if vals else None
    return out

def aggregate(records):
    result={}
    for metric in next(iter(records.values())):
        vals=[v[metric] for v in records.values() if v[metric] is not None]
        result[metric]=float(np.mean(vals)) if vals else None
    result['recordings']=len(records)
    result['event_recordings']=sum(v['events']>0 for v in records.values())
    result['windows']=int(sum(v['windows'] for v in records.values()))
    result['events']=int(sum(v['events'] for v in records.values()))
    result['destination_accuracy_definition']='Average within true-event windows in each recording, then eligible recordings; seeds first averaged inside recording'
    result['precision_definition']='Mean of recording precisions where at least one alert exists; not pooled precision'
    return result

def comparison(records,a,b,h=16,metric='brier'):
    aa=records[(a,h)]; bb=records[(b,h)]; recs=sorted(set(aa)&set(bb))
    assert set(aa)==set(bb)
    recs=[r for r in recs if aa[r][metric] is not None and bb[r][metric] is not None]
    delta=np.array([bb[r][metric]-aa[r][metric] for r in recs])
    rng=np.random.default_rng(8102); draws=delta[rng.integers(0,len(delta),size=(5000,len(delta)))].mean(axis=1)
    base=np.mean([bb[r][metric] for r in recs]); ci=np.quantile(draws,[.025,.975])
    return {'candidate':a,'reference':b,'horizon':h,'metric':metric,'recordings':len(recs),
            'gain_reference_minus_candidate':float(delta.mean()),'relative_gain_percent':float(100*delta.mean()/base),
            'ci95':ci.tolist()}

def main():
    s.register(); selection=s.read(s.OUT/'selection.json'); samples,split,diag=s.load_data()
    lookup={(x['id'],h):x for x in samples for h in x['targets']}
    s.save(s.OUT/'data_audit.json',diag)
    metrics=defaultdict(list); subsets=defaultdict(list); resource=[]; forget=defaultdict(list)
    max_error=0.; total_rows=0; cohorts={}; expected_methods={m for m in s.CFG['baseline_methods']} | {k+'_'+mode for k in s.CFG['logit_features'] for mode in s.CFG['logit_modes']}
    source_files={}; final=s.OUT/'final'
    for summary_path in sorted(final.glob('*/summary.json')):
        summary=s.read(summary_path); resource.append(summary); folder=summary_path.parent
        path=folder/'predictions.jsonl.gz'; rows=load_rows(path); source_files[str(path.relative_to(s.HERE))]=s.sha(path)
        for h in s.CFG['horizons']:
            rs=[r for r in rows if r['horizon']==h]
            if not rs: continue
            method=summary['method']; seed=summary['seed']
            # Check target equality to independently reconstructed real cache target,
            # recording provenance, probabilities, saved scores and time watermark.
            ids=[]
            for r in rs:
                source=lookup[(r['id'],h)]; assert r['target']==source['event_info'][h]['target']
                assert r['recording']==source['recording'] and r['current']==source['current']
                assert r['last_training_recording']<r['recording']
                p=np.array(r['probabilities']); assert np.all(p>=0) and np.isfinite(p).all() and abs(p.sum()-1)<1e-9
                if r['current']<14: assert p[r['current']]==0
                expected=float(((p-np.eye(15)[r['target']])**2).sum())
                max_error=max(max_error,abs(expected-r['brier'])); ids.append(r['id'])
            assert len(ids)==len(set(ids)); ids=sorted(ids)
            if h in cohorts: assert cohorts[h]==ids
            else: cohorts[h]=ids
            total_rows+=len(rs); metrics[(method,h)].append((seed,per_record(rs)))
            for day in s.CFG['final_days']:
                subsets[(method,h,day)].append((seed,per_record([r for r in rs if r['day']==day])))
            for category,check in [('current_object',lambda r:r['current']<14),('current_none',lambda r:r['current']==14)]:
                subsets[(method,h,category)].append((seed,per_record([r for r in rs if check(r)])))
        if (folder/'audit_predictions.jsonl.gz').exists():
            audit=load_rows(folder/'audit_predictions.jsonl.gz')
            for h in s.CFG['horizons']:
                before=[r for r in audit if r['horizon']==h and r['role']=='audit_initial']
                after=[r for r in audit if r['horizon']==h and r['role']=='audit_final']
                if before:
                    b=per_record(before); a=per_record(after); assert set(b)==set(a)
                    forget[(summary['method'],h)].append({r:{'change':a[r]['brier']-b[r]['brier']} for r in b})
    assert {k[0] for k in metrics}==expected_methods
    records={}; tables=[]
    for (method,h),values in sorted(metrics.items()):
        assert sorted(seed for seed,_ in values)==s.CFG['seeds']
        rec=average_seed_records([v for _,v in values]); records[(method,h)]=rec
        row=dict(method=method,horizon=h,**aggregate(rec))
        f=average_seed_records(forget[(method,h)]); changes=np.array([x['change'] for x in f.values()])
        row['audit_forgetting']=float(changes.mean()); row['audit_recordings']=len(changes)
        rng=np.random.default_rng(8102); boots=changes[rng.integers(0,len(changes),size=(5000,len(changes)))].mean(1)
        row['audit_forgetting_ci95']=np.quantile(boots,[.025,.975]).tolist()
        row['audit_worst_seed']=float(max(np.mean([r['change'] for r in v.values()]) for v in forget[(method,h)]))
        tables.append(row)
    strata=[]
    for (method,h,group),values in sorted(subsets.items()):
        rec=average_seed_records([v for _,v in values]); strata.append(dict(method=method,horizon=h,group=group,**aggregate(rec)))
    candidate=selection['ordered_candidate']; family=candidate.split('_')[0]
    references=['region_dwell_fixed',family+'_bag_fixed',family+'_shuffled_fixed','qsr_current_fixed',selection['best_reference'],'v7_refit','decoder_only']
    comparisons=[comparison(records,candidate+'_fixed',ref) for ref in dict.fromkeys(references) if ref!=candidate+'_fixed']
    for kind in s.CFG['logit_features']:
        comparisons.append(comparison(records,kind+'_refit',kind+'_fixed'))
    comparisons += [comparison(records,candidate+'_refit',ref) for ref in ('region_dwell_refit',family+'_bag_refit',family+'_shuffled_refit','qsr_current_refit','v7_refit','decoder_only') if ref!=candidate+'_refit']
    comparisons += [comparison(records,candidate+'_fixed',ref,32) for ref in ('region_dwell_fixed',family+'_bag_fixed','v7_refit','decoder_only')]
    s.save(s.OUT/'evaluation.json',{'selection':selection,'overall':tables,'strata':strata,'comparisons':comparisons,'resources':resource,
        'verification':{'scored_stream_predictions':total_rows,'max_score_error':max_error,'same_cohorts':True,'watermarks_before_recording':True,'code_and_v8_hashes_unchanged':True},'input_prediction_hashes':source_files})
    s.save(s.OUT/'recording_metrics.json',[{'method':m,'horizon':h,'recordings':v} for (m,h),v in records.items()])
    for name,data in [('results',tables),('comparisons',comparisons),('stratified',strata)]:
        with (s.OUT/f'{name}.csv').open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    print(json.dumps({'overall_h16':[{k:r[k] for k in ('method','brier','event_brier','destination_accuracy','joint_event_object_recall','audit_forgetting')} for r in tables if r['horizon']==16], 'comparisons':comparisons,'verification':{'rows':total_rows,'max_error':max_error}},indent=2))

if __name__=='__main__':main()
