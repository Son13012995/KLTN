"""Independent score arithmetic and saved-model checks for every benchmark run."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import time
import joblib
import numpy as np
from scipy.special import xlogy
from sklearn.metrics import confusion_matrix, silhouette_score
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits
import torch
from run_study import Encoder

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parents[1]/'research/2026-09-07_duckworth-reproduction'
OUT=ROOT/'outputs/benchmark_v1'

def save(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')

def classification(y,p):
    classes=np.unique(y)
    tp=np.array([sum((y==c)&(p==c)) for c in classes],float)
    actual=np.array([sum(y==c) for c in classes],float)
    predicted=np.array([sum(p==c) for c in classes],float)
    return {'accuracy':float(np.mean(y==p)), 'macro_f1':float(np.mean(2*tp/(actual+predicted))),
            'balanced_accuracy':float(np.mean(tp/actual))}

def clusters(y,p):
    _,a=np.unique(y,return_inverse=True); _,b=np.unique(p,return_inverse=True)
    table=np.zeros((max(a)+1,max(b)+1),float)
    np.add.at(table,(a,b),1)
    n=table.sum(); rows=table.sum(1); cols=table.sum(0)
    prob=table/n; expect=rows[:,None]*cols[None,:]/n**2
    nz=prob>0; mi=float(np.sum(prob[nz]*np.log(prob[nz]/expect[nz])))
    hy=-sum(xlogy(rows/n,rows/n)); hp=-sum(xlogy(cols/n,cols/n))
    hom=mi/hy if hy else 1.; comp=mi/hp if hp else 1.
    v=2*hom*comp/(hom+comp) if hom+comp else 0.
    pairs=lambda z:np.sum(z*(z-1)/2)
    rr,cc,tt=pairs(rows),pairs(cols),pairs(table)
    exp=rr*cc/(n*(n-1)/2); upper=(rr+cc)/2
    ari=(tt-exp)/(upper-exp) if upper!=exp else 1.
    return {'v_measure':float(v),'ari':float(ari),'homogeneity':float(hom),'completeness':float(comp)}

def check_scores(actual,expected):
    for k,v in actual.items():
        np.testing.assert_allclose(v,expected[k],atol=1e-12,rtol=1e-10,err_msg=k)

def stats(a):
    a=np.asarray(a,dtype=float)
    return {'mean':float(a.mean()),'sd':float(a.std(ddof=1)) if len(a)>1 else 0.,'n':len(a),'values':a.tolist()}

def main():
    start=time.perf_counter(); torch.set_num_threads(1)
    result=_layout_json.loads((OUT/'results.json').read_text()); rows=result['rows']
    plan=_layout_json.loads((OUT/'plan.json').read_text()); config=plan['config']
    assert not result['smoke'] and len(rows)==125
    assert hashlib.sha256((ROOT/'run_study.py').read_bytes()).hexdigest()==plan['code_sha256']
    d=np.load(SOURCE/'outputs/author_2017/features.npz'); counts,clips=d['counts'],d['clip_ids']
    labels=[];dates=[];recordings=[]
    for clip in clips:
        record,label=(SOURCE/'raw/text'/str(clip)/'label.txt').read_text().splitlines()
        labels.append(label);recordings.append(record);dates.append(record.split('/')[0])
    labels=np.asarray(labels);dates=np.asarray(dates);recordings=np.asarray(recordings)
    splits=_layout_json.loads((OUT/'splits.json').read_text()); fold_info=[]; vectors={}
    for split in splits:
        name=split['name']; p=np.load(OUT/name/'preprocessing.npz')
        tr,te=p['train_indices'],p['test_indices']
        np.testing.assert_array_equal(clips[tr],split['train_clips']);np.testing.assert_array_equal(clips[te],split['test_clips'])
        if name!='full':
            assert not set(tr)&set(te) and not set(recordings[tr])&set(recordings[te])
            np.testing.assert_array_equal(te,np.flatnonzero(dates==name))
        df=(counts[tr]>0).sum(0);keep=df>=config['minimum_document_frequency'];idf=np.log(len(tr)/df[keep])
        np.testing.assert_array_equal(keep,p['keep']);np.testing.assert_array_equal(idf,p['idf'])
        xx=[]
        for ids in [tr,te]:
            z=np.log1p(counts[ids][:,keep])*idf
            norms=np.linalg.norm(z,axis=1,keepdims=True);z=z/np.where(norms==0,1,norms)
            xx.append(z.astype(np.float32))
        vectors[name]=(tr,te,*xx)
        fold_info.append({'date':name,'train_n':len(tr),'test_n':len(te),'words':int(keep.sum()),
                          'test_token_fraction_removed':float(counts[te][:,~keep].sum()/counts[te].sum()),
                          'test_zero_vectors':int((np.linalg.norm(xx[1],axis=1)==0).sum()),
                          'test_classes':len(set(labels[te])),
                          'classes_unseen_in_train':sorted(set(labels[te])-set(labels[tr]))})
    oof={}; checked_neural=0; flat=[]; hashes={}
    with threadpool_limits(limits=1):
        for row in rows:
            name,method,seed=row['split'],row['method'],row['seed']
            folder=OUT/name/f'{method}_seed{seed}'
            tr,te,x,t=vectors[name]
            saved=np.load(folder/'unsupervised.npz');a,b=saved['train_embedding'],saved['test_embedding']
            check_scores(clusters(labels[te],saved['test_cluster']),row['clustering'])
            km=joblib.load(folder/'kmeans.joblib')
            np.testing.assert_array_equal(km.predict(a),saved['train_cluster'])
            np.testing.assert_array_equal(km.predict(b),saved['test_cluster'])
            if method=='tfidf':
                np.testing.assert_allclose(a,x,atol=1e-6);np.testing.assert_allclose(b,t,atol=1e-6)
            elif method=='pca32':
                pca=joblib.load(folder/'pca.joblib')
                np.testing.assert_allclose(b,normalize(pca.transform(t)),atol=1e-6)
            else:
                ckpt=torch.load(folder/'model.pt',weights_only=True)
                enc=Encoder(x.shape[1],config);enc.load_state_dict(ckpt['encoder']);enc.eval()
                with torch.no_grad():
                    expected=normalize(enc(torch.from_numpy(t)*np.sqrt(t.shape[1])).numpy())
                np.testing.assert_allclose(b,expected,atol=2e-6)
                losses=_layout_json.loads((folder/'losses.json').read_text());assert len(losses)==100 and np.isfinite(losses).all()
                checked_neural+=1
            flatrow={k:row[k] for k in ['split','seed','method','train_n','test_n','features','fit_seconds','cluster_seconds']}
            flatrow.update({'cluster_'+k:v for k,v in row['clustering'].items()})
            if name=='full':
                np.testing.assert_allclose(silhouette_score(a,saved['train_cluster']),row['silhouette_embedding'],atol=1e-7)
            else:
                predictions=np.load(folder/'predictions.npz');np.testing.assert_array_equal(predictions['y_true'],labels[te])
                np.testing.assert_array_equal(predictions['test_indices'],te)
                low=predictions['low_label_train_indices'];assert set(low)<=set(tr) and not set(low)&set(te)
                scaler=joblib.load(folder/'probe_scaler.joblib')
                np.testing.assert_allclose(scaler.mean_,a.mean(0,dtype=np.float64),atol=1e-8)
                for probe in ['linear','linear_10pct','knn']:
                    model=joblib.load(folder/f'{probe}.joblib')
                    predicted=model.predict(b if probe=='knn' else scaler.transform(b))
                    np.testing.assert_array_equal(predicted,predictions[probe]);check_scores(classification(labels[te],predicted),row[probe])
                    key=(method,seed,probe)
                    if key not in oof:oof[key]=np.full(len(clips),'',dtype=labels.dtype)
                    assert np.all(oof[key][te]=='');oof[key][te]=predicted
                    flatrow.update({probe+'_'+k:v for k,v in row[probe].items()})
            flat.append(flatrow)
            for path in folder.iterdir():
                hashes[str(path.relative_to(OUT))]=hashlib.sha256(path.read_bytes()).hexdigest()
    pooled=[]
    for (method,seed,probe),pred in oof.items():
        assert np.all(pred!='')
        pooled.append({'method':method,'seed':seed,'probe':probe,**classification(labels,pred)})
    full={};heldout={};per_day=[]
    for method in config['representations']+[config['full_cohort_ablation']]:
        rr=[r for r in rows if r['method']==method and r['split']=='full']
        full[method]={key:stats([r['clustering'][key] for r in rr]) for key in ['v_measure','ari']}
        full[method]['silhouette']=stats([r['silhouette_embedding'] for r in rr])
        full[method]['fit_seconds']=stats([r['fit_seconds'] for r in rr])
        if method==config['full_cohort_ablation']:continue
        heldout[method]={}
        for probe in ['linear','linear_10pct','knn']:
            rr=[r for r in pooled if r['method']==method and r['probe']==probe]
            heldout[method][probe]={key:stats([r[key] for r in rr]) for key in ['accuracy','macro_f1','balanced_accuracy']}
        for day in sorted(set(dates)):
            rr=[r for r in rows if r['method']==method and r['split']==day]
            per_day.append({'method':method,'day':day,'n':rr[0]['test_n'],
                            'linear_macro_f1':stats([r['linear']['macro_f1'] for r in rr]),
                            'cluster_v':stats([r['clustering']['v_measure'] for r in rr])})
    differences={};rng=np.random.default_rng(20261011)
    baseline=np.array([r['linear_macro_f1']['mean'] for r in per_day if r['method']=='tfidf'])
    for method in ['pca32','ae32','contrastive32']:
        candidate=np.array([r['linear_macro_f1']['mean'] for r in per_day if r['method']==method])
        diff=candidate-baseline
        boots=diff[rng.integers(0,5,size=(10000,5))].mean(1)
        differences[method]={'mean_day_macro_f1_difference':float(diff.mean()),'per_day':diff.tolist(),
                             'exploratory_day_bootstrap_95':np.quantile(boots,[.025,.975]).tolist(),
                             'caveat':'Only five recording days; overlapping training folds and previously examined dataset; descriptive interval, not external confirmation'}
    keys=list(dict.fromkeys(k for r in flat for k in r))
    with (OUT/'all_runs.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=keys);writer.writeheader();writer.writerows(flat)
    save('summary.json',{'full_cohort':full,'heldout_pooled':heldout,'per_day':per_day,
         'paired_day_differences':differences,'fold_info':fold_info,'pooled_per_seed':pooled,
         'class_counts':dict(Counter(labels)),'recordings':len(set(recordings)),
         'macro_f1_definition':'Mean over ground-truth classes present in the evaluated population; pooled OOF contains all 11 classes',
         'standard_deviation_definition':'Sample SD across 5 seeds; does not represent population uncertainty',
         'fit_seconds_definition':'Encoder/decomposition fit plus saving neural checkpoint/losses; excludes raw QSR extraction, kmeans and probes'})
    save('artifact_hashes.json',hashes)
    audit={'all_125_run_metrics_independently_recomputed':True,'all_saved_kmeans_predictions_recomputed':True,
           'all_300_probe_predictions_recomputed':True,'all_65_neural_checkpoints_forward_checked':checked_neural==65,
           'all_preprocessors_train_only':True,'no_day_or_recording_overlap_in_heldout_folds':True,
           'every_OOF_clip_predicted_exactly_once_per_seed_method_probe':True,'neural_checkpoints_checked':checked_neural,
           'raw_original_activity_labels_read_for_scoring':True,'artifact_files_hashed':len(hashes),
           'independent_arithmetic':'Contingency entropy for V-measure; pair counts for ARI; direct TP/FP/FN for F1',
           'seconds':time.perf_counter()-start}
    assert checked_neural==65
    save('verification.json',audit);print(json.dumps(audit,indent=2),flush=True)

if __name__=='__main__':main()
