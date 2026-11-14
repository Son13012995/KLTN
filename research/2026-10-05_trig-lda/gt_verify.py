"""Numerical and leakage audit; no optimization by activity scores."""
import gt_common as c
import gt_core as a
import numpy as np,joblib,csv,argparse
from scipy import sparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from sklearn import metrics
from threadpoolctl import threadpool_limits


def labels(meta):
    result=[]
    for m in meta:
        text=(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()
        assert text[0].strip()==m['recording'];result.append(text[1].strip())
    return np.array(result)


def independent_v(y,p):
    _,i=np.unique(y,return_inverse=True);_,j=np.unique(p,return_inverse=True)
    tab=np.zeros((i.max()+1,j.max()+1));np.add.at(tab,(i,j),1)
    joint=tab/tab.sum();r=joint.sum(1);s=joint.sum(0)
    entropy=lambda x:-float(np.sum(x[x>0]*np.log(x[x>0])))
    ii,jj=np.nonzero(joint);mi=np.sum(joint[ii,jj]*np.log(joint[ii,jj]/(r[ii]*s[jj])))
    den=entropy(r)+entropy(s)
    return float(2*mi/den) if den else 1.


def independent_objective(x,model,w):
    theta,phi=model['theta'],model['phi'];coo=x.tocoo()
    probability=np.sum(theta[coo.row]*phi[:,coo.col].T,axis=1)
    likelihood=float(coo.data@np.log(probability))
    edge=w.tocoo();penalty=.5*np.sum(edge.data*np.sum((theta[edge.row]-theta[edge.col])**2,axis=1))
    return likelihood+model['alpha_excess']*np.log(theta).sum()+model['beta_excess']*np.log(phi).sum()-model['lam']*penalty


def audit_group(task):
    name,digest=task;path=c.OUT/name;assert c.sha(path)==digest;fit=c.read(path);dest=path.parent
    for fn,h in fit['files'].items():assert c.sha(dest/fn)==h
    data=c.data();meta=data['metadata'];y=labels(meta);days=np.array([m['day'] for m in meta])
    z=np.load(dest/'assignments.npz');tr=z['train_indices'];te=z['test_indices'];art=joblib.load(dest/'model.joblib')
    p=fit['profile'];enc=art['encoder'];df=np.asarray((data['counts'][tr]>0).sum(0)).ravel()
    np.testing.assert_array_equal(enc.keep,df>=6);np.testing.assert_array_equal(enc.train_indices,tr)
    if fit['split']!='full':
        assert not set(days[tr])&set(days[te])
        assert not {meta[i]['recording'] for i in tr}&{meta[i]['recording'] for i in te}
    gd=np.asarray((data['hard3'][tr]>0).sum(0)).ravel();ge=art['graph_encoder']
    np.testing.assert_array_equal(ge.keep,gd>=6)
    np.testing.assert_array_equal(ge.idf,np.log(len(tr)/gd[gd>=6]))
    with threadpool_limits(limits=1):
        x=enc.transform(data,tr);target=np.asarray(data['counts'][tr][:,enc.keep].sum(1)).ravel()
        np.testing.assert_allclose(np.asarray(x.sum(1)).ravel(),target*(1 if enc.blocks in [1,3] else 2),rtol=1e-12,atol=1e-9)
        np.testing.assert_allclose(ge.transform(data,tr).toarray(),art['graph_train'],rtol=0,atol=0)
        w=art['graph'];np.testing.assert_allclose(w.toarray(),w.T.toarray(),atol=1e-14);assert not np.any(w.diagonal())
        np.testing.assert_allclose(float(w.sum()/len(tr)),1.,atol=1e-12)
        np.testing.assert_allclose(c.t.spectral_geometry(sparse.csr_matrix(art['graph_train'])),w.toarray(),rtol=0,atol=0)
        src=c.WORK/fit['spectral_source'];assert c.sha(src/'assignments.npz')==fit['spectral_sha256']
        spectral=np.load(src/'assignments.npz')['train_clusters'];rows=[];maxobjerr=0.;maxphierr=0.;replay=0;checked={}
        for j,m in enumerate(art['models']):
            for prob in [m['theta'],m['phi'],z['test_theta'][j]]:
                assert np.isfinite(prob).all() and (prob>0).all()
                np.testing.assert_allclose(prob.sum(1),1,rtol=1e-11,atol=1e-12)
            np.testing.assert_array_equal(z['train_theta'][j],m['theta'])
            np.testing.assert_array_equal(z['train_clusters'][j],m['theta'].argmax(1))
            np.testing.assert_array_equal(z['test_clusters'][j],z['test_theta'][j].argmax(1))
            np.testing.assert_array_equal(m['spectral_initial_partition'],a.canonical(spectral[j]))
            if p['init']=='spectral' and m['engine']=='map':
                assert metrics.adjusted_rand_score(m['initial_theta'].argmax(1),spectral[j])==1.
            if m['engine']=='map':
                expected_beta=.03/enc.blocks
                assert m['alpha_excess']==.5 and m['beta_excess']==expected_beta
                np.testing.assert_allclose(m['lam'],p['rho']*float(x.sum()/len(tr)),atol=1e-12)
                obj=independent_objective(x,m,w);err=abs(obj-m['objective'][-1]);maxobjerr=max(maxobjerr,err)
                assert err<1e-6 and np.diff(m['objective']).min()>-1e-6
            else:
                est=m['estimator'];xx=x.astype(np.int32)
                np.testing.assert_array_equal(est.ndz_.sum(1),np.asarray(xx.sum(1)).ravel())
                np.testing.assert_array_equal(est.nzw_.sum(0),np.asarray(xx.sum(0)).ravel())
                np.testing.assert_array_equal(est.ndz_.sum(0),est.nzw_.sum(1))
                np.testing.assert_array_equal(est.nz_,est.nzw_.sum(1))
                np.testing.assert_array_equal(est.initial_ndz.sum(1),est.ndz_.sum(1))
                np.testing.assert_array_equal(est.initial_nzw.sum(0),est.nzw_.sum(0))
                np.testing.assert_array_equal(est.initial_ndz.sum(0),est.initial_nzw.sum(1))
                words,documents=a.lda.utils.matrix_to_lists(xx)
                rng=np.random.RandomState(m['seed']);topics=rng.randint(11,size=len(words)).astype(np.intc)
                if p['init']=='spectral':
                    chosen=rng.random_sample(len(words))<.9
                    topics[chosen]=a.canonical(spectral[j])[documents[chosen]]
                expected_ndz=np.zeros_like(est.initial_ndz);expected_nzw=np.zeros_like(est.initial_nzw)
                np.add.at(expected_ndz,(documents,topics),1);np.add.at(expected_nzw,(topics,words),1)
                np.testing.assert_array_equal(est.initial_ndz,expected_ndz)
                np.testing.assert_array_equal(est.initial_nzw,expected_nzw)
                np.testing.assert_allclose(m['initial_theta'],(expected_ndz+.5)/(expected_ndz.sum(1,keepdims=True)+5.5),rtol=1e-13)
                np.testing.assert_allclose(m['theta'],(est.ndz_+.5)/(est.ndz_.sum(1,keepdims=True)+11*.5),rtol=1e-13)
                expected_phi=(est.nzw_+est.eta)/(est.nzw_.sum(1,keepdims=True)+x.shape[1]*est.eta)
                maxphierr=max(maxphierr,float(np.abs(m['phi']-expected_phi).max()))
                # Library sums floats after adding eta; independent formula sums integers first.
                # Different summation order across thousands of columns causes roundoff.
                np.testing.assert_allclose(m['phi'],expected_phi,rtol=1e-11,atol=1e-14)
                assert est.n_iter==1000 and est.eta==.03/enc.blocks
            one={**art,'models':[m],'seeds':[m['seed']]}
            key=(m['theta'].tobytes(),m['phi'].tobytes())
            if fit['split']!='full':
                if key not in checked:
                    checked[key]=(a.predict_group(one,data,te)[0][0],a.predict_group(one,data,te[:1])[0][0][0])
                replayed,singleton=checked[key]
                np.testing.assert_allclose(replayed,z['test_theta'][j],rtol=1e-12,atol=1e-12)
                np.testing.assert_allclose(singleton,z['test_theta'][j,0],rtol=1e-5,atol=1e-7)
                assert singleton.argmax()==z['test_clusters'][j,0]
            else:np.testing.assert_array_equal(z['test_theta'][j],m['theta'])
            replay+=len(te)
            if not fit['split'].startswith('inner'):
                rows.append(dict(split=fit['split'],method=p['name'],seed=m['seed'],
                    v=independent_v(y[te],z['test_clusters'][j]),ari=float(metrics.adjusted_rand_score(y[te],z['test_clusters'][j])),
                    ami=float(metrics.adjusted_mutual_info_score(y[te],z['test_clusters'][j]))))
    return dict(path=name,replayed=replay,max_objective_error=maxobjerr,max_gibbs_phi_error=maxphierr,score_rows=rows,
        actual_optimizations=art['actual_optimizations'],models=len(art['models']))


def main(extra=False,workers=3):
    c.register();suffix='confirmation' if extra else 'initial';results=[]
    initial_complete=c.read(c.OUT/'training_complete.json')
    if extra:
        previous=c.read(c.OUT/'initial_verification.json')
        assert previous['source_sha256']==c.sha(__file__)
        assert previous['group_audit_sha256']==c.sha(c.OUT/'initial_group_audit.json')
        assert previous['training_complete_sha256']==c.sha(c.OUT/'training_complete.json')
        assert previous['nested_selection_sha256']==c.sha(c.OUT/'nested_selection.json')
        for name,digest in initial_complete['fit_hashes'].items():
            path=c.OUT/name;assert c.sha(path)==digest
            for fn,h in c.read(path)['files'].items():assert c.sha(path.parent/fn)==h
        results=c.read(c.OUT/'initial_group_audit.json')['results']
        tasks=list(c.read(c.OUT/'robustness_complete.json')['fit_hashes'].items())
    else:tasks=list(initial_complete['fit_hashes'].items())
    reused=len(results)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(audit_group,t):t[0] for t in tasks}
        for i,f in enumerate(as_completed(futures),1):
            try:results.append(f.result())
            except Exception:
                print('AUDIT FAILED',futures[f],flush=True)
                for pending in futures:pending.cancel()
                raise
            if i%20==0:print('verified',i,'/',len(tasks),flush=True)
    c.save(c.OUT/f'{suffix}_group_audit.json',dict(results=results,source_sha256=c.sha(__file__)))
    with (c.OUT/f'{suffix}_runs.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    lookup={(r['split'],r['method'],int(r['seed'])):r for r in rows};maxerr=0.
    for result in results:
        for r in result['score_rows']:
            old=lookup[r['split'],r['method'],r['seed']]
            for key in ['v','ari','ami']:
                error=abs(r[key]-float(old[key]));assert error<1e-12;maxerr=max(maxerr,error)
    evaluation=c.read(c.OUT/f'{suffix}_evaluation.json')
    data=c.data();y=labels(data['metadata']);baseline_scores=0
    for name,digest in evaluation['baseline_sources'].items():
        path=c.WORK/name;assert c.sha(path)==digest;fit=c.read(path)
        for fn,h in fit['files'].items():assert c.sha(path.parent/fn)==h
        z=np.load(path.parent/'assignments.npz');te=z['test_indices']
        if fit.get('method')=='lda':
            fields={'source_gibbs':z['test_clusters'][None,:]};seeds=[fit['seed']]
        else:
            seeds=fit.get('seeds',c.config()['seeds'])
            fields={'pam_l2':z['feature_l2']} if fit['profile']['name']=='linear_mix_medoids' else {
                'spectral_native':z['native'],'spectral_global_mean':z['global_mean']}
        for method,pp in fields.items():
            for seed,pred in zip(seeds,pp):
                row=lookup[fit['split'],method,seed]
                for key,value in [('v',independent_v(y[te],pred)),('ari',metrics.adjusted_rand_score(y[te],pred)),
                                  ('ami',metrics.adjusted_mutual_info_score(y[te],pred))]:
                    assert abs(value-float(row[key]))<1e-12
                baseline_scores+=1
    for m,summary in evaluation['summary'].items():
        for cohort,stats in summary.items():
            rr=[r for r in rows if r['method']==m and (r['split']=='full')==(cohort=='full')]
            for key in ['v','ari','ami']:assert abs(np.mean([float(r[key]) for r in rr])-stats[key])<1e-12
            assert len({r['seed'] for r in rr})==stats['seed_count']
    nested=c.read(c.OUT/'nested_selection.json')['decisions']
    if not extra:
        data=c.data();y=labels(data['metadata']);days=np.array([m['day'] for m in data['metadata']])
        splits={s['name']:s for s in c.read(c.OUT/'splits.json')}
        for decision in nested:
            means={};held=decision['day']
            for method in decision['inner_means']:
                values=[]
                for val in sorted(set(days)-{held}):
                    split='inner_'+'_'.join(sorted([held,val]));s=splits[split];te=np.array(s['test']);mask=days[te]==val
                    assert not set(days[s['train']])&{held,val}
                    z=np.load(c.OUT/'models'/split/method/'501/assignments.npz')
                    values.append(np.mean([independent_v(y[te[mask]],p[mask]) for p in z['test_clusters']]))
                means[method]=float(np.mean(values))
                assert abs(means[method]-decision['inner_means'][method])<1e-12
            assert means[decision['chosen']]>=max(means.values())-1e-10
            for seed in c.config()['seeds']:
                assert lookup[held,'nested_map',seed]['v']==lookup[held,decision['chosen'],seed]['v']
    result=dict(groups=len(results),seed_models=sum(r['models'] for r in results),
        actual_optimizations=sum(r['actual_optimizations'] for r in results),
        replayed_assignments=sum(r['replayed'] for r in results),max_independent_v_error=maxerr,
        max_independent_objective_error=max(r['max_objective_error'] for r in results),
        max_gibbs_phi_formula_error=max(r['max_gibbs_phi_error'] for r in results),
        baseline_score_rows_checked=baseline_scores,gibbs_integer_margins_checked=True,
        maps_probabilistic_and_monotone_checked=True,train_only_and_query_independence_checked=True,nested_decisions=5,
        evaluation_sha256=c.sha(c.OUT/f'{suffix}_evaluation.json'),source_sha256=c.sha(__file__),
        group_audit_sha256=c.sha(c.OUT/f'{suffix}_group_audit.json'),workers=workers,
        training_complete_sha256=c.sha(c.OUT/'training_complete.json'),nested_selection_sha256=c.sha(c.OUT/'nested_selection.json'),
        reused_verified_groups=reused,newly_audited_groups=len(tasks),completed_utc=c.utc())
    c.save(c.OUT/f'{suffix}_verification.json',result);print(result,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--extra',action='store_true');parser.add_argument('--workers',type=int,default=3)
    args=parser.parse_args();main(args.extra,args.workers)
