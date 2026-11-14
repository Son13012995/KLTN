"""Read-only final consistency and provenance checks for the research delivery."""
import gt_common as c
import re


def main():
    c.register();sources={};groups=0
    for filename in ['training_complete.json','robustness_complete.json']:
        complete=c.read(c.OUT/filename);groups+=complete['groups']
        for name,digest in complete['fit_hashes'].items():
            path=c.OUT/name;assert c.sha(path)==digest
            for fn,h in c.read(path)['files'].items():assert c.sha(path.parent/fn)==h
        sources[filename]=c.sha(c.OUT/filename)
    for suffix in ['initial','confirmation']:
        ver=c.read(c.OUT/f'{suffix}_verification.json')
        assert c.sha(c.ROOT/'gt_verify.py')==ver['source_sha256']
        assert c.sha(c.OUT/f'{suffix}_evaluation.json')==ver['evaluation_sha256']
        assert c.sha(c.OUT/f'{suffix}_group_audit.json')==ver['group_audit_sha256']
        assert c.sha(c.OUT/'training_complete.json')==ver['training_complete_sha256']
        assert c.sha(c.OUT/'nested_selection.json')==ver['nested_selection_sha256']
        scoring=c.read(c.OUT/f'{suffix}_scoring_registration.json')
        assert c.sha(c.ROOT/'gt_evaluate.py')==scoring['source_sha256']
        ev=c.read(c.OUT/f'{suffix}_evaluation.json')
        for name,h in ev['baseline_sources'].items():
            path=c.WORK/name;assert c.sha(path)==h
            for fn,digest in c.read(path)['files'].items():assert c.sha(path.parent/fn)==digest
        for name in [f'{suffix}_verification.json',f'{suffix}_evaluation.json',f'{suffix}_runs.csv',f'{suffix}_comparisons.csv']:
            sources[name]=c.sha(c.OUT/name)
    assert groups==ver['groups']
    prep=c.read(c.OUT/'preparation_verification.json')
    assert prep['source_sha256']==c.sha(c.ROOT/'gt_integrity.py')
    assert prep['prepared_sha256']==c.sha(c.OUT/'prepared.joblib')
    for clip,digest in c.read(c.OUT/'preparation.json')['cache_hashes'].items():
        assert c.sha(c.WORK/'research/2026-09-07_duckworth-reproduction/outputs/global_temporal_graphlets_v4/cache'/f'{clip}.json')==digest
    execution=c.read(c.OUT/'execution_registration.json');equivalence=c.read(c.OUT/'execution_equivalence.json')
    assert execution['source_sha256']==equivalence['source_sha256']==c.sha(c.ROOT/'gt_resume.py')
    assert execution['core_sha256']==equivalence['core_sha256']==c.sha(c.ROOT/'gt_core.py')
    manifest=c.read(c.ROOT/'outputs/export/manifest.json')
    assert manifest['source_sha256']==c.sha(c.ROOT/'gt_export.py')
    assert len(manifest['public_refits'])==6
    for model in manifest['models']:assert c.sha(c.ROOT/model['path'])==model['sha256']
    cv=c.ROOT/'outputs/convergence';registration=c.read(cv/'registration.json')
    assert registration['source_sha256']==c.sha(c.ROOT/'gt_convergence.py')
    assert registration['core_sha256']==c.sha(c.ROOT/'gt_core.py')
    assert c.read(cv/'evaluation.json')['source_sha256']==c.sha(c.ROOT/'gt_integrity.py')
    for entry in c.read(cv/'complete.json')['entries']:
        assert c.sha(cv/entry['profile']/'model.joblib')==entry['artifact_sha256']
    diagnostic=c.read(c.OUT/'diagnostics.json')
    assert diagnostic['source_sha256']==c.sha(c.ROOT/'gt_diagnostics.py')
    assert diagnostic['evaluation_sha256']==c.sha(c.OUT/'confirmation_evaluation.json')
    for method in ['map_joint_spectral_r1','map_overlap_spectral_r1','map_duration_spectral_r1']:
        selected=[r for r in diagnostic['april8_rows'] if r['method']==method]
        assert len(selected)==10
        for row in selected:
            for cohort in ['train','test']:
                assert len({k for counts in row[cohort]['activity_clusters'].values() for k in counts})==1
    sources['diagnostics.json']=c.sha(c.OUT/'diagnostics.json')
    docs=[c.ROOT/'README.md',c.ROOT/'METHODS.md',c.ROOT/'COMPARISONS.md',
          c.WORK/'archive/progress-reports/17_TLDA_DO_THI_DURATION_2026_10_21.md']
    links=0
    for path in docs:
        content=path.read_text(encoding='utf-8');assert '\ufffd' not in content
        for target in re.findall(r'\]\(([^)]+)\)',content):
            if target.startswith(('https://','http://','#')):continue
            assert (path.parent/target).exists(),(path,target);links+=1
    report=docs[-1].read_text(encoding='utf-8');readme=docs[0].read_text(encoding='utf-8')
    initial=c.read(c.OUT/'initial_evaluation.json')['summary'];final=c.read(c.OUT/'confirmation_evaluation.json')['summary']
    for method in c.config()['primary']:
        row=f"| `{method}` | {initial[method]['full']['v']:.5f} | {initial[method]['day']['v']:.5f} | {final[method]['full']['v']:.5f} | {final[method]['day']['v']:.5f} |"
        assert row in report and row in readme
    for ext in ['png','svg']:
        figure=c.ROOT/'assets'/f'topic_results.{ext}'
        assert figure.stat().st_size>10000
        sources[f'topic_results.{ext}']=c.sha(figure)
    sources['gt_report.py']=c.sha(c.ROOT/'gt_report.py')
    sources['export/manifest.json']=c.sha(c.ROOT/'outputs/export/manifest.json')
    sources['convergence/evaluation.json']=c.sha(cv/'evaluation.json')
    result=dict(training_groups=groups,verified_seed_models=ver['seed_models'],actual_optimizations=ver['actual_optimizations'],
        exports=len(manifest['models']),fresh_public_fits=len(manifest['public_refits']),local_links=links,
        sources=sources,documents={str(p.relative_to(c.WORK)):c.sha(p) for p in docs},
        source_sha256=c.sha(__file__),completed_utc=c.utc())
    c.save(c.ROOT/'outputs/delivery_verification.json',result);print(result,flush=True)


if __name__=='__main__':main()
