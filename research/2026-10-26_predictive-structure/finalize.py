"""Final delivery inventory and frozen-evidence consistency check."""
from common import *
from datetime import datetime,timezone
import hashlib

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def run():
    reg=read(OUT/'registration.json')
    for p,h in reg['code'].items():assert sha(ROOT/p)==h
    for phase in ['development','final']:
        for method in protocol()['methods']:
            for seed in protocol()['seeds']:
                folder=OUT/phase/f'{method}_{seed}'
                for name in ['summary.json','predictions.jsonl.gz','candidate_predictions.jsonl.gz','updates.json','forgetting.json']:
                    assert (folder/name).is_file(),str(folder/name)
    report=WORK/'archive/progress-reports/09_V8';snapshot=read(report/'report-app/src/data.json');evaluation=read(OUT/'evaluation.json')
    assert snapshot['buildStatus']=='complete'
    assert snapshot['queries']['results']['rows']==evaluation['aggregate']
    assert len(evaluation['aggregate'])==14 and evaluation['verification']['runs']==140
    assert evaluation['verification']['saved_active_predictions_rescored']==734160
    for q in snapshot['queries'].values():assert q['rows'] and 'source' in q
    frozen=[p for p in ROOT.glob('*.py')]+[ROOT/'README.md',ROOT/'PRIOR_ART.md',ROOT/'protocol.json',ROOT/'reproduce.ps1',ROOT/'integrity_test_log.txt']
    frozen+=list((ROOT/'references').glob('*.json'))+[CACHE/'data_manifest.json']
    frozen+=[p for p in OUT.rglob('*') if p.is_file() and p.name not in ['artifact_manifest.json','delivery_status.json']]
    frozen += [report/'BAO_CAO_V8.md',report/'report-app/src/data.json',report/'report-app/src/content/report/ReportContent.jsx',report/'report-app/src/content/report/narrative.json',report/'report-app/src/content/report/report.css',report/'report-app/dist/index.html',report/'report-app/dist/data-app-build.json']
    build=read(report/'report-app/dist/data-app-build.json')
    frozen+=list((report/'report-app/dist').glob('snapshot.*.json'))
    rows=[{'path':str(p),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(set(frozen))]
    save(OUT/'artifact_manifest.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'files':rows,'total_bytes':sum(r['bytes'] for r in rows),
      'excludes':'Per-clip cache binaries use source/hash manifests; original archives stay in research/2026-09-07_duckworth-reproduction. This inventory excludes itself and delivery_status.json.'})
    save(OUT/'delivery_status.json',{'leeds_benchmark':'complete','research_success_criteria_met':False,'real_data':True,
        'development_runs':70,'final_runs':70,'secondary_clip_runs':20,'unit_tests_passed':10,'rescored_predictions':734160,
        'cad120':'not_evaluated_original_source_unavailable; remaining adapter and four subject folds explicitly disclosed',
        'report':str(report/'BAO_CAO_V8.md'),'preview':'http://127.0.0.1:4178/',
        'report_browser_check':'Rendered summary and seven real tables; no console errors; source-menu checked separately; responsive tables scroll internally.',
        'frozen_code_unchanged':True,'snapshot_matches_evaluation':True,'artifact_files':len(rows)})
    print(json.dumps({'files_hashed':len(rows),'total_bytes':sum(r['bytes'] for r in rows),'frozen_code_unchanged':True,'report_snapshot_matches':True}))
if __name__=='__main__':run()
