"""Post-hoc evaluation. Labels are read only after all 270 models are saved."""
from __future__ import annotations
import common as c
from collections import Counter
from datetime import datetime, timezone
import csv
import time
import joblib
import numpy as np
from numba import njit
from sklearn import metrics
from threadpoolctl import threadpool_limits

def read_labels(meta):
    labels=[]; whole=[]
    for row in meta:
        text=(c.SOURCE/'raw/text'/row['clip_id']/'label.txt').read_text(encoding='utf-8').strip()
        lines=text.splitlines()
        if len(lines)!=2 or lines[0]!=row['recording']:raise ValueError('Unexpected label format')
        labels.append(lines[1]);whole.append(text)
    if len(set(labels))!=11:raise ValueError('Expected exactly 11 original activity names')
    return np.asarray(labels),len(set(whole))

def scores(y,p):
    return {name:float(fn(y,p)) for name,fn in [('v_measure',metrics.v_measure_score),('ari',metrics.adjusted_rand_score),
            ('homogeneity',metrics.homogeneity_score),('completeness',metrics.completeness_score)]}

def stats(values):
    return {'mean':float(np.mean(values)),'sd':float(np.std(values,ddof=1)) if len(values)>1 else 0.}

def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader();writer.writerows(rows)

@njit(cache=True)
def contingency_v(tables):
    result=np.zeros(tables.shape[0])
    for b in range(tables.shape[0]):
        table=tables[b]; total=table.sum()
        if total==0:result[b]=1.;continue
        row=table.sum(axis=1);col=table.sum(axis=0)
        hrow=0.;hcol=0.;mi=0.
        for x in row:
            if x>0:hrow-=(x/total)*np.log(x/total)
        for x in col:
            if x>0:hcol-=(x/total)*np.log(x/total)
        for i in range(len(row)):
            for j in range(len(col)):
                if table[i,j]>0:mi+=(table[i,j]/total)*np.log(table[i,j]*total/(row[i]*col[j]))
        result[b]=2.*mi/(hrow+hcol) if hrow+hcol>1e-15 else 1.
    return result

def bootstrap_weights(meta,repetitions,seed):
    recordings=sorted(set(m['recording'] for m in meta));lookup={r:i for i,r in enumerate(recordings)}
    weights=np.zeros((repetitions,len(recordings)),dtype=float)
    rng=np.random.RandomState(seed)
    for day in sorted(set(m['day'] for m in meta)):
        ids=np.asarray([lookup[r] for r in recordings if r.split('/')[0]==day])
        draws=rng.randint(len(ids),size=(repetitions,len(ids)))
        for j in range(repetitions):weights[j,ids]=np.bincount(draws[j],minlength=len(ids))
    return weights,recordings

def bootstrap_v(y,predictions,meta,weights,recordings):
    truth=np.unique(y,return_inverse=True)[1]; lookup={r:i for i,r in enumerate(recordings)}
    ns=len(predictions);tables=np.zeros((len(recordings),ns,11,12))
    for j,pred in enumerate(predictions):
        for i,row in enumerate(meta):tables[lookup[row['recording']],j,truth[i],int(pred[i])+1]+=1
    combined=(weights @ tables.reshape(len(recordings),-1)).reshape(-1,ns,11,12)
    return contingency_v(combined.reshape(-1,11,12)).reshape(-1,ns).mean(axis=1)

def evaluate():
    c.register();complete=c.read(c.OUT/'training_complete.json')
    if complete['models']!=270:raise ValueError('Do not score incomplete experiment')
    for name,digest in complete['fit_file_hashes'].items():
        if c.sha(c.OUT/name)!=digest:raise ValueError('Fit evidence modified')
    data=joblib.load(c.OUT/'prepared.joblib');meta=data['metadata'];splits=c.read(c.OUT/'splits.json')
    label_read_time=datetime.now(timezone.utc).isoformat()
    y,whole_count=read_labels(meta)
    rows=[];predictions={};fits={}
    for split in splits:
        name=split['name'];test=np.asarray(split['test'])
        for method,width in c.experiment_specs():
            key=c.method_key(method,width);predictions[name,key]=[]
            for seed in c.config()['seeds']:
                directory=c.model_path(name,method,width,seed);fit=c.read(directory/'fit.json')
                for file,digest in fit['files'].items():
                    if c.sha(directory/file)!=digest:raise ValueError('Model or assignments modified')
                assignments=np.load(directory/'assignments.npz');np.testing.assert_array_equal(assignments['test_indices'],test)
                pred=assignments['test_clusters'];predictions[name,key].append(pred);fits[name,key,seed]=fit
                rows.append({'split':name,'method':key,'seed':seed,'clips':len(test),**scores(y[test],pred),
                             'fallback_rate':float(assignments['fallback'].mean()),
                             'fit_seconds_excluding_distances':fit['fit_seconds_excluding_shared_distances'],
                             'model_bytes':fit['model_bytes'],'process_peak_rss_bytes_sampled':fit['process_peak_rss_bytes_sampled']})
    keys=[c.method_key(m,w) for m,w in c.experiment_specs()]
    summary={};seed_rows=[]
    for key in keys:
        summary[key]={}
        for cohort in ['full','heldout_day_macro']:
            values=[]
            for seed in c.config()['seeds']:
                selected=[r for r in rows if r['method']==key and r['seed']==seed and
                          ((r['split']=='full') if cohort=='full' else r['split']!='full')]
                row={'cohort':cohort,'method':key,'seed':seed,**{m:float(np.mean([r[m] for r in selected])) for m in ['v_measure','ari','homogeneity','completeness']}}
                values.append(row);seed_rows.append(row)
            summary[key][cohort]={m:stats([r[m] for r in values]) for m in ['v_measure','ari','homogeneity','completeness']}
    controls=['lda','v7_2017','histogram_medoids','graphlet_shuffled']
    needed=['graphlet_dtw',*controls];reps=c.config()['bootstrap']['repetitions'];bs={};started=time.perf_counter()
    for split in splits:
        ids=np.asarray(split['test']);selected_meta=[meta[i] for i in ids]
        weights,recordings=bootstrap_weights(selected_meta,reps,c.config()['bootstrap']['seed']+splits.index(split))
        for key in needed:
            bs[split['name'],key]=bootstrap_v(y[ids],predictions[split['name'],key],selected_meta,weights,recordings)
        print(f"Scored bootstrap {split['name']}: {len(recordings)} recording blocks",flush=True)
    comparisons=[]
    for cohort in ['full','heldout_day_macro']:
        for control in controls:
            names=['full'] if cohort=='full' else [s['name'] for s in splits if s['name']!='full']
            delta=np.mean([bs[n,'graphlet_dtw']-bs[n,control] for n in names],axis=0)
            diff=summary['graphlet_dtw'][cohort]['v_measure']['mean']-summary[control][cohort]['v_measure']['mean']
            comparisons.append({'cohort':cohort,'reference':control,'delta_v':diff,
                'lower_95':float(np.quantile(delta,.025)),'upper_95':float(np.quantile(delta,.975)),
                'bootstrap_repetitions':reps,'bootstrap_stratified_by_day':True,'conditional_on_saved_models':True})
    full={r['reference']:r for r in comparisons if r['cohort']=='full'}
    gate={f'gain_at_least_0.01_vs_{m}':full[m]['delta_v']>=.01 for m in ['lda','histogram_medoids']}
    gate.update({f'positive_lower_bound_vs_{m}':full[m]['lower_95']>0 for m in ['lda','histogram_medoids','graphlet_shuffled']})
    clusters=[]
    for seed,pred in zip(c.config()['seeds'],predictions['full','graphlet_dtw']):
        representatives=fits['full','graphlet_dtw',seed]['representatives']
        for cluster in sorted(set(pred)):
            ids=np.flatnonzero(pred==cluster);freq=Counter(y[ids]);rep=next(r['clip_id'] for r in representatives if r['cluster']==cluster)
            clusters.append({'seed':seed,'cluster':int(cluster),'size':len(ids),'medoid':rep,'activity_composition':dict(freq),
                             'majority_fraction':max(freq.values())/len(ids),'clip_ids':[meta[i]['clip_id'] for i in ids],
                             'posthoc_interpretation_only':True})
    result={'summary':summary,'comparisons':comparisons,'primary_success_checks':gate,'primary_success':all(gate.values()),
            'beats_v7_with_positive_lower_bound':full['v7_2017']['lower_95']>0,
            'label_audit':{'activities':len(set(y)),'whole_file_pseudo_classes_in_old_script':whole_count,'classes':dict(Counter(y)),
                           'first_label_read_utc':label_read_time,'all_models_completed_utc':complete['completed_utc']},
            'cohort':c.read(c.OUT/'preparation.json'),'bootstrap_seconds':time.perf_counter()-started,
            'limitations':c.config()['limitations']}
    c.save(c.OUT/'evaluation.json',result);c.save(c.OUT/'cluster_examples.json',clusters)
    write_csv(c.OUT/'runs.csv',rows);write_csv(c.OUT/'seed_summary.csv',seed_rows);write_csv(c.OUT/'comparisons.csv',comparisons)
    c.save(c.OUT/'scoring_manifest.json',{'assignment_sha256':{str(p.relative_to(c.OUT)).replace('\\','/'):c.sha(p) for p in (c.OUT/'models').rglob('assignments.npz')},
        'evaluation_sha256':c.sha(c.OUT/'evaluation.json'),'labels_only_used_after_training':True})
    print('Primary success:',result['primary_success'],flush=True)
    return result

if __name__=='__main__':
    with threadpool_limits(limits=1):evaluate()
