"""Final independent audit of robustness, ablations, exports, and report references."""
import hybrid_common as c
import hybrid_core as a
import ensemble as b
from selected_model import PhaseGlobalConsensus
from phase3_average_model import Phase3AverageModel
import numpy as np,joblib,importlib.util,sys,re
from threadpoolctl import threadpool_limits
loader=importlib.util.spec_from_file_location('delivery_independent_metric',c.ROOT/'verify.py')
v=importlib.util.module_from_spec(loader);sys.modules['delivery_independent_metric']=v;loader.loader.exec_module(v)


def main():
    b.register();data=c.data();meta=data['metadata'];splits=c.read(c.OUT/'splits.json')[:6];froot=c.ROOT/'outputs/frozen_candidate';aroot=c.ROOT/'outputs/ablation'
    y=np.array([(c.WORK/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'label.txt').read_text(encoding='utf-8').splitlines()[1] for m in meta])
    stress=c.read(froot/'evaluation.json');fitted=c.read(froot/'training_complete.json');registration=c.read(froot/'registration.json')
    for fn,h in registration['source_hashes'].items():assert c.sha(c.ROOT/fn)==h
    assert stress['label_read_utc']>fitted['completed_utc'];models={};maxerr=0.;count=0
    for name,h in fitted['fit_hashes'].items():
        fp=froot/name;assert c.sha(fp)==h;fit=c.read(fp)
        for fn,digest in fit['files'].items():assert c.sha(fp.parent/fn)==digest
        m=joblib.load(fp.parent/'model.joblib');z=np.load(fp.parent/'assignments.npz');s=next(s for s in splits if s['name']==fit['split']);tr=z['train_indices'];te=z['test_indices']
        np.testing.assert_array_equal(tr,s['train']);np.testing.assert_array_equal(te,s['test']);np.testing.assert_array_equal(m.train_indices_,tr)
        labels,_=b.consolidate(m.phase_partitions_,m.global_partitions_,m.spec);np.testing.assert_array_equal(labels,m.labels_)
        pred=m.labels_ if s['name']=='full' else m.predict(data,te);np.testing.assert_array_equal(pred,z['test_clusters'])
        if s['name']!='full':np.testing.assert_array_equal(m.predict(data,te[:1]),pred[:1])
        row=next(r for r in stress['rows'] if r['split']==s['name'] and r['seed_start']==m.seeds[0]);error=abs(v.v_score(y[te],pred)-row['v']);assert error<1e-12;maxerr=max(maxerr,error)
        models[s['name'],m.seeds[0]]=m;count+=1
    for block in stress['blocks']:
        rr=[r for r in stress['rows'] if r['seed_start']==block['seed_start']]
        np.testing.assert_allclose(block['day_v'],np.mean([r['v'] for r in rr if r['split']!='full']),atol=1e-14)
        np.testing.assert_allclose(block['full_v'],next(r['v'] for r in rr if r['split']=='full'),atol=1e-14)
    ablation=c.read(aroot/'evaluation.json');adone=c.read(aroot/'training_complete.json');assert ablation['label_read_utc']>adone['completed_utc'];acount=0
    assert c.read(aroot/'registration.json')['source_sha256']==c.sha(c.ROOT/'ablation.py')
    for name,h in adone['fit_hashes'].items():
        fp=aroot/name;assert c.sha(fp)==h;fit=c.read(fp)
        for fn,digest in fit['files'].items():assert c.sha(fp.parent/fn)==digest
        spec=fit['spec'];base=models[fit['split'],501];z=np.load(fp.parent/'assignments.npz');tr=z['train_indices'];te=z['test_indices']
        labels,_=b.consolidate(base.phase_partitions_,base.global_partitions_,spec);np.testing.assert_array_equal(labels,z['train_clusters'])
        m=joblib.load(fp.parent/'model.joblib');ref=b.transfer_model(labels,base.train_x_,spec,np.ones(len(tr)))
        np.testing.assert_allclose(m['coefficients'],ref['coefficients'],atol=1e-14,rtol=0)
        x=[enc.transform(data,te) for enc in base.encoders_];beta=spec['transfer_global_fraction']
        pred=labels if fit['split']=='full' else (((1-beta)*(x[0]@base.train_x_[0].T).toarray()+beta*(x[1]@base.train_x_[1].T).toarray())@m['coefficients']).argmax(1)
        np.testing.assert_array_equal(pred,z['test_clusters']);row=next(r for r in ablation['rows'] if r['split']==fit['split'] and r['method']==spec['name'])
        error=abs(v.v_score(y[te],pred)-row['v']);assert error<1e-12;maxerr=max(maxerr,error);acount+=1
    stable=c.read(froot/'phase_transfer_stability.json');assert stable['audit_sha256']==c.sha(c.ROOT/'stability_audit.py');pp=np.load(froot/'phase_transfer_stability_predictions.npz');scount=0
    for key in pp.files:
        split,start,mode=key.split('__');start=int(start);s=next(s for s in splits if s['name']==split);tr=np.array(s['train']);te=np.array(s['test']);base=models[split,start]
        for j,p in enumerate(pp[key]):
            if split=='full':expected=base.phase_partitions_[j]
            elif mode=='global_average':
                packed=Phase3AverageModel(start+j)._set_fitted(data,tr,base.encoders_,base.phase_partitions_[j]);expected=packed.predict(data,te)
            else:
                xt=base.encoders_[0].transform(data,te);d=a.pairwise_distances(xt.toarray(),base.train_x_[0].toarray());ids=np.argsort(d,axis=1,kind='stable')[:,:5];values=base.phase_partitions_[j][ids];expected=[]
                for vv in values:
                    votes={int(k):int(np.sum(vv==k)) for k in vv};best=max(votes.values());expected.append(next(k for k in vv if votes[int(k)]==best))
                expected=np.array(expected)
            np.testing.assert_array_equal(expected,p);row=next(r for r in stable['rows'] if r['split']==split and r['seed']==start+j and r['method']==mode)
            error=abs(v.v_score(y[te],p)-row['v']);assert error<1e-12;maxerr=max(maxerr,error);scount+=1
    export=c.read(c.ROOT/'outputs/phase3_average_export/manifest.json');assert export['source_sha256']==c.sha(c.ROOT/'phase3_average_model.py')
    for fn,h in export['files'].items():assert c.sha(c.ROOT/'outputs/phase3_average_export'/fn)==h
    assert export['models_verified']==30 and export['public_api_refits_verified']==6
    evidence=[c.ROOT/'outputs/v1/verification.json',c.ROOT/'outputs/ensemble_v2/verification.json']
    for p in evidence:assert c.read(p)['evaluation_sha256']==c.sha(p.parent/'evaluation.json')
    report=c.WORK/'archive/progress-reports/14_BA_DOAN_KET_HOP_TACH_NGAY_2026_10_18.md';docs=[report,c.ROOT/'README.md',c.WORK/'research/2026-10-17_cross-day-generalization/README.md']
    links=0
    for p in docs:
        text=p.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if target.startswith(('https://','http://','#')):continue
            assert (p.parent/target).exists(),(p,target);links+=1
        assert '\ufffd' not in text
    text=report.read_text(encoding='utf-8');assert '0,68451' in text and 'không' in text and '30 seed' in text
    for stem in ['joint_and_stability','per_day']:
        for suffix in ['png','svg']:assert (c.ROOT/'assets'/f'{stem}.{suffix}').stat().st_size>10000
    for name,required in [('tests.log','Ran 7 tests'),('ensemble_tests.log','Ran 4 tests')]:
        content=(c.ROOT/name).read_text(encoding='utf-8');assert required in content and '\nOK' in content
    verdict={'strict_improvement_both_endpoints_found':False,'robust_joint_candidate_accepted':False,
      'phase3_average_export_status':'optional modest extension; superiority across new days unconfirmed',
      'coassociation_candidate_status':'rejected as primary result after independent seed blocks',
      'main_evaluation_sha256':c.sha(c.ROOT/'outputs/ensemble_v2/evaluation.json'),'robustness_sha256':c.sha(froot/'evaluation.json')}
    c.save(c.ROOT/'outputs/verdict.json',verdict)
    result={'frozen_candidate_models_replayed':count,'ablation_models_replayed':acount,'phase_transfer_seed_models_replayed':scount,
      'exported_models_verified':30,'max_independent_v_error':maxerr,'local_report_links_verified':links,'source_registrations_unchanged':True,
      'documents':{str(p.relative_to(c.WORK)):c.sha(p) for p in docs},'figures':{str(p.relative_to(c.ROOT)):c.sha(p) for p in sorted((c.ROOT/'assets').glob('*'))},
      'tests_passed':11,'verified_utc':c.utc(),'verifier_sha256':c.sha(__file__)}
    c.save(c.ROOT/'outputs/delivery_verification.json',result);print(result,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
