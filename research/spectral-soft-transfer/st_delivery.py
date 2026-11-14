"""Fast, read-only verification of frozen artifacts and the completed delivery."""
import st_common as c
import st_core as a
import numpy as np,joblib,re
from threadpoolctl import threadpool_limits


def main():
    registration=c.read(c.OUT/'registration.json')
    for name,h in registration['files'].items():assert c.sha(c.WORK/name)==h
    assert registration['protocol']==c.config()
    ver=c.read(c.OUT/'verification.json')
    assert c.sha(c.ROOT/'st_verify.py')==ver['verifier_sha256']
    for name,h in ver['evidence_hashes'].items():assert c.sha(c.OUT/name)==h
    scoring=c.read(c.OUT/'scoring_registration.json')
    assert c.sha(c.ROOT/'st_evaluate.py')==scoring['source_sha256']
    assert c.sha(c.OUT/'training_complete.json')==scoring['training_sha256']
    complete=c.read(c.OUT/'training_complete.json')
    assert complete['new_spectral_fits']==780 and complete['reused_spectral_fits']==230
    assert ver['preserved_partitions_exact']==230 and ver['nested_decisions']==15
    assert ver['public_refits']==18 and ver['replayed_assignments']==1202920
    for name,h in complete['fit_hashes'].items():
        path=c.OUT/name;assert c.sha(path)==h
        for fn,digest in c.read(path)['files'].items():assert c.sha(path.parent/fn)==digest
    diag=c.read(c.OUT/'april8_diagnostic.json')
    assert c.sha(c.ROOT/'st_diagnostics.py')==diag['source_sha256']
    for name,h in diag['sources'].items():assert c.sha(c.WORK/name/'assignments.npz')==h
    assert diag['summary']['spectral']['printing_train_merged_seeds']==30
    assert diag['summary']['spectral']['printing_test_merged_seeds']==30
    data=c.data();splits={s['name']:s for s in c.read(c.OUT/'splits.json')}
    manifest=c.read(c.ROOT/'outputs/export/manifest.json');replayed=0
    for item in manifest['models']:
        path=c.ROOT/item['path'];assert c.sha(path)==item['sha256'];model=joblib.load(path)
        split=path.parent.name;s=splits[split];profile=model.profile['name'];mode=model.transfer
        z=np.load(c.OUT/'models'/split/profile/'501/assignments.npz')
        np.testing.assert_array_equal(model.labels_,z['train_clusters'][0])
        if split!='full':np.testing.assert_array_equal(model.predict(data,s['test']),z[mode][0])
        replayed+=1
    assert replayed==24
    docs=[c.ROOT/'README.md',c.WORK/'archive/progress-reports/16_GHEP_SPECTRAL_TAM_MEM_2026_10_20.md'];links=0
    for path in docs:
        text=path.read_text(encoding='utf-8');assert '\ufffd' not in text
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if target.startswith(('https://','http://','#')):continue
            assert (path.parent/target).exists(),(path,target);links+=1
    report=docs[1].read_text(encoding='utf-8')
    for number in ['0.71271','0.60662','0.61431','0.68687','0.27186']:assert number in report
    ev=c.read(c.OUT/'evaluation.json')
    readme=docs[0].read_text(encoding='utf-8')
    for method in ['preserve__mix0_g0','preserve__mix25_g100','preserve__mix25_g50',
                   'blend25_df6__mix25_g50','blend50_df6__mix25_g100','pam_l2']:
        stats=ev['robust'][method]
        assert f"| {stats['full']['v']:.5f} | {stats['day']['v']:.5f} |" in readme
    assert not any(t['success'] for t in ev['primary_tests'])
    assert ev['robust']['preserve__mix25_g50']['day']['v']<.66
    assert ev['robust']['preserve__mix25_g100']['full']['v']==ev['robust']['preserve__native']['full']['v']
    figures=list((c.ROOT/'assets').glob('transfer_results.*'))
    assert {p.suffix for p in figures}=={'.png','.svg'}
    for path in figures:assert path.stat().st_size>10000
    result=dict(requirements_implemented_and_audited=True,export_models_replayed=replayed,local_links=links,
        historical_partitions_preserved=230,new_spectral_fits=780,primary_success=False,secondary_success=False,
        source_hashes_valid=True,diagnostic_30_seed_merge_confirmed=True,
        documents={str(p.relative_to(c.WORK)):c.sha(p) for p in docs},
        figures={p.name:c.sha(p) for p in figures},verifier_sha256=c.sha(__file__),completed_utc=c.utc())
    c.save(c.ROOT/'outputs/delivery_verification.json',result)
    print(result,flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):main()
