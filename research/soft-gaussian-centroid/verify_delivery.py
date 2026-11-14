"""Completion audit: requested L2 + Gaussian, controls, robustness, exports and report."""
import sg_common as c
import sg_core as a
from sg_model import SoftCentroidModel
import numpy as np,joblib,re
from threadpoolctl import threadpool_limits


def main():
    c.register();cfg=c.config();data=c.data();splits=c.read(c.OUT/'splits.json');ev=c.read(c.OUT/'evaluation.json')
    first=c.read(c.OUT/'verification.json');robroot=c.ROOT/'outputs/robustness';rob=c.read(robroot/'evaluation.json');second=c.read(robroot/'verification.json')
    assert first['evaluation_sha256']==c.sha(c.OUT/'evaluation.json') and first['training_sha256']==c.sha(c.OUT/'training_complete.json')
    assert second['evaluation_sha256']==c.sha(robroot/'evaluation.json') and second['training_sha256']==c.sha(robroot/'training_complete.json')
    assert first['verifier_sha256']==c.sha(c.ROOT/'verify.py') and second['verifier_sha256']==c.sha(c.ROOT/'verify_robustness.py')
    assert first['all_gaussian_raw_features_reconstructed'] and first['all_centers_recomputed_and_unit_length_verified']
    assert first['historical_partition_ari']==1 and first['nested_choices_verified']==10 and first['base_models_verified']==1120
    assert second['base_fits_verified']==750 and second['frozen_candidate_selection_verified']
    # Hash every source artifact covered by the earlier numerical verifiers.
    for root in [c.OUT,robroot]:
        done=c.read(root/'training_complete.json')
        for name,digest in done['fit_hashes'].items():
            fp=root/name;assert c.sha(fp)==digest;fit=c.read(fp)
            for fn,h in fit['files'].items():assert c.sha(fp.parent/fn)==h
    for width in cfg['sigma']:
        p=next(p for p in cfg['profiles'] if p['name']==f'gauss_{width}_mix_medoids')
        assert p['raw']==f'gauss_{width}' and p['bins']==3 and p['shared'] and p['global_fraction']==.75
        assert f'gauss_{width}_mix_medoids__feature_l2' in ev['summary']
        assert (data[f'gauss_{width}']-data['soft3']).power(2).sum()>0
    for p in cfg['profiles']:
        full=[ev['summary'][p['name']+'__'+mode]['full']['v'] for mode in cfg['transfers']]
        np.testing.assert_allclose(full,full[0],atol=1e-14)
    method='linear_mix_medoids__feature_l2';baseline='linear_mix_medoids__native'
    for start in [501,601,701,801,901,1001]:
        selected=next(r for r in rob['seed_blocks'] if r['method']==method and r['seed_start']==start)
        ref=next(r for r in rob['seed_blocks'] if r['method']==baseline and r['seed_start']==start)
        assert selected['day_v']>ref['day_v'];np.testing.assert_allclose(selected['full_v'],ref['full_v'],atol=1e-14)
    days=sorted({m['day'] for m in data['metadata']})
    wins=sum(next(r['v'] for r in rob['per_day'] if r['method']==method and r['day']==d)>next(r['v'] for r in rob['per_day'] if r['method']==baseline and r['day']==d) for d in days)
    assert wins==4
    exportroot=c.ROOT/'outputs/export';manifest=c.read(exportroot/'manifest.json')
    assert manifest['model_source_sha256']==c.sha(c.ROOT/'sg_model.py') and manifest['exporter_sha256']==c.sha(c.ROOT/'export_models.py')
    assert manifest['models_verified']==90 and manifest['public_fit_refits_verified']==18
    replayed=0
    for name,digest in manifest['files'].items():
        fp=exportroot/name;assert c.sha(fp)==digest;model=joblib.load(fp);split=next(s for s in splits if s['name']==fp.parent.name)
        te=np.array(split['test']);tr=np.array(split['train']);np.testing.assert_array_equal(model.train_indices_,tr)
        z=np.load(c.OUT/'models'/split['name']/model.profile/'assignments.npz')
        predicted=model.labels_ if split['name']=='full' else model.predict(data,te)
        np.testing.assert_array_equal(predicted,z[model.transfer][model.seed-501])
        if split['name']!='full':np.testing.assert_array_equal(model.predict(data,te[:1]),predicted[:1])
        replayed+=1
    docs=[c.ROOT/'README.md',c.WORK/'archive/progress-reports/15_L2_TAM_CUM_GAUSSIAN_2026_10_20.md'];links=0
    for p in docs:
        content=p.read_text(encoding='utf-8');assert '\ufffd' not in content
        for target in re.findall(r'\]\(([^)]+)\)',content):
            if target.startswith(('https://','http://','#')):continue
            assert (p.parent/target).exists(),(p,target);links+=1
    report=docs[1].read_text(encoding='utf-8')
    for number in ['0.67068','0.68687','0.68408','0.66903','0.66207']:assert number in report
    for name in ['gaussian_windows','stability_and_days']:
        for ext in ['png','svg']:assert (c.ROOT/'assets'/f'{name}.{ext}').stat().st_size>10000
    tests=(c.ROOT/'tests.log').read_text(encoding='utf-8');assert 'Ran 7 tests' in tests and '\nOK' in tests
    c.save(c.ROOT/'outputs/verdict.json',{'requested_l2_centers_implemented_and_verified':True,'requested_gaussian_soft_three_windows_implemented_and_verified':True,
      'both_changes_tested_together':True,'normalization_and_window_effects_separately_controlled':True,'primary_registered_hypotheses_succeeded':False,
      'normalization_only_improves_phase3_global_average':False,'gaussian_beats_linear_after_normalization_confirmed':False,
      'promising_variant':method,'full_v_30_seeds':rob['summary'][method]['full']['v'],'day_v_30_seeds':rob['summary'][method]['day']['v'],
      'statistical_superiority_on_new_days_confirmed':False,'historical_studies_preserved':True})
    result={'requirement_audit_passed':True,'exported_models_replayed':replayed,'local_document_links_verified':links,
      'initial_base_fits_verified':1120,'additional_base_fits_verified':750,'tests_passed':7,
      'documents':{str(p.relative_to(c.WORK)):c.sha(p) for p in docs},'figures':{p.name:c.sha(p) for p in sorted((c.ROOT/'assets').glob('*'))},
      'verifier_sha256':c.sha(__file__),'verified_utc':c.utc()}
    c.save(c.ROOT/'outputs/delivery_verification.json',result);print(result,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
