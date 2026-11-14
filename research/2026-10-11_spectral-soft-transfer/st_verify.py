"""Independent dense recomputation, source reproduction, leakage and metric audit."""
import st_common as c
import st_core as a
import numpy as np,joblib,csv
from sklearn import metrics
from threadpoolctl import threadpool_limits
from scipy import sparse


def v_score(y,p):
    _,yi=np.unique(y,return_inverse=True);_,pi=np.unique(p,return_inverse=True)
    tab=np.zeros((yi.max()+1,pi.max()+1));np.add.at(tab,(yi,pi),1.)
    joint=tab/tab.sum();row=joint.sum(1);col=joint.sum(0)
    def entropy(v):
        v=v[v>0];return -float(np.sum(v*np.log(v)))
    i,j=np.nonzero(joint);mi=float(np.sum(joint[i,j]*np.log(joint[i,j]/(row[i]*col[j]))))
    denom=entropy(row)+entropy(col)
    return 2*mi/denom if denom else 1.


def read_labels(meta):
    labels=[]
    for m in meta:
        lines=(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()
        assert lines[0].strip()==m['recording']
        labels.append(lines[1].strip())
    return np.array(labels)


def check_encoder(encoder,raw,tr,min_df,shared=False):
    df=np.asarray((raw[tr]>0).sum(0)).ravel()
    mask=df>=min_df;idf=np.log(len(tr)/df[mask])
    if shared:mask=np.tile(mask,3);idf=np.tile(idf,3)
    np.testing.assert_array_equal(encoder.keep,mask)
    np.testing.assert_array_equal(encoder.idf,idf)
    np.testing.assert_array_equal(encoder.train_indices,tr)


def main():
    c.register();cfg=c.config();data=c.data();meta=data['metadata'];day=np.array([m['day'] for m in meta]);y=read_labels(meta)
    assert len(set(y))==11
    splits={s['name']:s for s in c.read(c.OUT/'splits.json')};complete=c.read(c.OUT/'training_complete.json')
    evaluation=c.read(c.OUT/'evaluation.json');metric_error=0.;predicted=0;partition_checks=0;refits=0;exports=[];fidelity=[]
    with (c.OUT/'runs.csv').open(encoding='utf-8-sig',newline='') as f:
        score_rows=list(csv.DictReader(f))
    rowlookup={(r['split'],r['method'],int(r['seed'])):r for r in score_rows}
    for ix,(name,digest) in enumerate(complete['fit_hashes'].items(),1):
        path=c.OUT/name;assert c.sha(path)==digest;fit=c.read(path)
        for fn,h in fit['files'].items():assert c.sha(path.parent/fn)==h
        art=joblib.load(path.parent/'model.joblib');z=np.load(path.parent/'assignments.npz')
        s=splits[fit['split']];tr=np.array(s['train']);te=np.array(s['test']);p=fit['profile'];start=fit['seeds'][0]
        np.testing.assert_array_equal(z['train_indices'],tr);np.testing.assert_array_equal(z['test_indices'],te)
        if fit['split']!='full':
            assert not set(day[tr])&set(day[te])
            assert not {meta[i]['recording'] for i in tr}&{meta[i]['recording'] for i in te}
        check_encoder(art['encoder'],data['hard3'],tr,p['min_df'])
        check_encoder(art['global_encoder'],data['counts'],tr,6)
        check_encoder(art['soft_encoder'],data['counts'],tr,6,True)
        # Independently rebuild pre-log mixed TF and legacy precision.
        raw=(1-p['alpha'])*data['hard3'][tr]+p['alpha']*data[p['raw']][tr]
        x=np.log1p(raw[:,art['encoder'].keep].toarray().astype(np.float32))*art['encoder'].idf
        norms=np.linalg.norm(x,axis=1);x=np.divide(x,norms[:,None],out=np.zeros_like(x),where=norms[:,None]>0)
        np.testing.assert_allclose(x,art['train_x'].toarray(),rtol=1e-12,atol=1e-14)
        g=art['global_encoder'].transform(data,tr);h=art['soft_encoder'].transform(data,tr)
        gt=art['global_encoder'].transform(data,te);ht=art['soft_encoder'].transform(data,te)
        weights=np.array([1./np.sum(day[tr]==d) for d in day[tr]]);weights/=weights.mean()
        np.testing.assert_allclose(weights,art['weights'],rtol=1e-14)
        if fit['source']:
            src=c.WORK/fit['source']['path'];assert c.sha(src/'fit.json')==fit['source']['fit_sha256']
            for fn,hsh in fit['source']['files'].items():assert c.sha(src/fn)==hsh
            old=np.load(src/'assignments.npz')
            np.testing.assert_array_equal(z['train_clusters'],old['train_clusters'])
            for mode,field in [('native','native'),('mix0_g0','global_mean'),('mix0_g100','global_l2')]:
                np.testing.assert_array_equal(z[mode],old[field])
            partition_checks+=len(art['models'])
        replay=a.predict_group(art,data,te)
        for j,m in enumerate(art['models']):
            np.testing.assert_array_equal(z['train_clusters'][j],m['labels'])
            for lam,center in m['centers'].items():
                trainspace=a.mix(g,h,lam).toarray();query=a.mix(gt,ht,lam).toarray()
                mean=np.stack([np.average(trainspace[m['labels']==k],axis=0,weights=weights[m['labels']==k]) for k in range(11)])
                norms=np.linalg.norm(mean,axis=1)
                np.testing.assert_allclose(mean,center['raw'].toarray(),rtol=1e-12,atol=1e-14)
                np.testing.assert_allclose(norms,center['norms'],rtol=1e-12)
                for mode,pair in c.transfers(p).items():
                    if pair is None or pair[0]!=lam:continue
                    gamma=pair[1];scaled=mean/np.maximum(norms[:,None],1e-12)**gamma
                    predicted_labels=(query@scaled.T).argmax(1)
                    predicted_labels[np.linalg.norm(query,axis=1)<=1e-12]=-1
                    np.testing.assert_array_equal(predicted_labels,replay[mode][j])
                    if fit['split']=='full':
                        fidelity.append(dict(profile=p['name'],mode=mode,seed=m['seed'],
                            match_rate=float(np.mean(predicted_labels==m['labels'])),
                            cluster_ari=float(metrics.adjusted_rand_score(m['labels'],predicted_labels)),
                            fit_v=v_score(y[te],m['labels']),predict_train_v=v_score(y[te],predicted_labels)))
            for mode in c.transfers(p):
                expected=m['labels'] if fit['split']=='full' else replay[mode][j]
                np.testing.assert_array_equal(expected,z[mode][j]);predicted+=len(expected)
                if not fit['split'].startswith('inner'):
                    row=rowlookup[fit['split'],p['name']+'__'+mode,m['seed']]
                    metric_error=max(metric_error,abs(v_score(y[te],expected)-float(row['v'])))
                    for metric,fn in [('ari',metrics.adjusted_rand_score),('ami',metrics.adjusted_mutual_info_score)]:
                        assert abs(fn(y[te],expected)-float(row[metric]))<1e-12
        # Singleton/batch invariance for every group.
        for one in te[:2]:
            single=a.predict_group(art,data,[int(one)])
            pos=int(np.flatnonzero(te==one)[0])
            for mode in single:np.testing.assert_array_equal(single[mode][:,0],replay[mode][:,pos])
        if start==501 and not fit['split'].startswith('inner') and p['name'] in cfg['robust_profiles']:
            fresh=a.SpectralSoftTransfer(p['name'],seed=501).fit(data,tr)
            np.testing.assert_array_equal(fresh.labels_,z['train_clusters'][0]);refits+=1
            modes=['mix25_g100','mix25_g50'] if p['name']=='preserve' else ['mix25_g100']
            for mode in modes:
                packaged=a.package(art,mode);dest=c.ROOT/'outputs/export'/f"{p['name']}__{mode}"/fit['split']/'model_501.joblib'
                dest.parent.mkdir(parents=True,exist_ok=True);joblib.dump(packaged,dest,compress=3)
                loaded=joblib.load(dest);np.testing.assert_array_equal(loaded.predict(data,te),replay[mode][0])
                np.testing.assert_array_equal(loaded.labels_,z['train_clusters'][0])
                exports.append(dict(path=str(dest.relative_to(c.ROOT)),sha256=c.sha(dest)))
        if ix%20==0:print('verified groups',ix,'/',len(complete['fit_hashes']),flush=True)
    assert metric_error<1e-12
    # Check all aggregates directly from rows, including the reused external reference.
    for section in ['initial','robust']:
        for method,summary in evaluation[section].items():
            for cohort,stats in summary.items():
                rr=[r for r in score_rows if r['method']==method and (r['split']=='full')==(cohort=='full') and (section=='robust' or int(r['block'])==501)]
                for metric in ['v','ari','ami']:assert abs(np.mean([float(r[metric]) for r in rr])-stats[metric])<1e-12
    # Independently check inner-day scores, choices and outer predictions.
    inner_rows=[]
    with (c.OUT/'inner_runs.csv').open(encoding='utf-8-sig',newline='') as f:inner_rows=list(csv.DictReader(f))
    for row in inner_rows:
        split='inner_'+'_'.join(sorted([row['outer_day'],row['validation_day']]))
        profile,mode=row['method'].split('__');s=splits[split];tr=np.array(s['train']);te=np.array(s['test'])
        z=np.load(c.OUT/'models'/split/profile/'501/assignments.npz');mask=day[te]==row['validation_day']
        assert row['outer_day'] not in set(day[tr]) and row['validation_day'] not in set(day[tr])
        assert abs(np.mean([v_score(y[te[mask]],p[mask]) for p in z[mode]])-float(row['v']))<1e-12
        assert abs(np.mean([v_score(y[tr],p) for p in z['train_clusters']])-float(row['train_v']))<1e-12
    nested=c.read(c.OUT/'nested_selection.json')['decisions']
    for dec in nested:
        held=dec['day'];means={m:np.mean([float(r['v']) for r in inner_rows if r['outer_day']==held and r['method']==m]) for m in dec['inner_means']}
        trainmeans={m:np.mean([float(r['train_v']) for r in inner_rows if r['outer_day']==held and r['method']==m]) for m in dec['inner_means']}
        for m in means:
            assert abs(means[m]-dec['inner_means'][m])<1e-12
            assert abs(trainmeans[m]-dec['inner_train_means'][m])<1e-12
        allowed=list(means)
        if dec['policy']=='nested_preserve':allowed=[m for m in allowed if m.startswith('preserve__')]
        if dec['policy']=='nested_train_guard':allowed=[m for m in allowed if trainmeans[m]>=trainmeans['preserve__native']-.005-1e-10]
        assert means[dec['chosen']]>=max(means[m] for m in allowed)-1e-10
        for seed in cfg['seeds']:
            for metric in ['v','ari','ami']:
                assert rowlookup[held,dec['policy'],seed][metric]==rowlookup[held,dec['chosen'],seed][metric]
    c.save(c.ROOT/'outputs/export/manifest.json',dict(models=exports,refit_checks=refits,full_score_uses_fit_labels=True))
    c.save(c.OUT/'verification.json',dict(groups=len(complete['fit_hashes']),replayed_assignments=predicted,
        preserved_partitions_exact=partition_checks,public_refits=refits,exports=len(exports),max_independent_v_error=metric_error,
        nested_decisions=len(nested),train_only_masks_idf=True,independent_dense_centers=True,
        singleton_batch_checked=True,source_hashes_valid=True,completed_utc=c.utc(),
        evidence_hashes={name:c.sha(c.OUT/name) for name in ['evaluation.json','runs.csv','nested_selection.json','training_complete.json','registration.json']},
        verifier_sha256=c.sha(__file__)))
    c.save(c.OUT/'train_centroid_fidelity.json',dict(rows=fidelity,warning='Diagnostic only: predict(train) must not replace the transductive fit partition score.'))
    print('VERIFIED',predicted,'assignments;',partition_checks,'preserved partitions;',refits,'fresh fits;',len(exports),'exports; V error',metric_error,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
