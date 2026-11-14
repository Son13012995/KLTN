"""Validate the dated supplement; leave original benchmark delivery intact."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import hashlib, json, pathlib, re
ROOT=pathlib.Path(__file__).resolve().parent
FOLDER=ROOT/'cad120_investigation_20261012'
GUIDE=ROOT.parents[1]/'archive/progress-reports/09_V8/GIAI_THICH_V8_LDA_VA_CAD120.md'
read=lambda p:_layout_json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Correct the field label without changing previously observed timestamps/statuses.
diagnostics=read(FOLDER/'diagnostics.json')
for row in diagnostics['attempts']:
    if 'checked_utc' in row:row['checked_at']=row.pop('checked_utc')
    row['request_method']='HEAD' if 'archive' in row['name'] else 'GET'
    row['link_status']='inferred_path_probe' if row['name'].startswith('inferred_') else 'recorded_source_or_diagnostic'
(FOLDER/'diagnostics.json').write_text(json.dumps(diagnostics,indent=2),encoding='utf-8')
guide=GUIDE.read_text(encoding='utf-8')
evidence=read(FOLDER/'explanation_evidence.json')
evaluation=read(ROOT/'outputs/v2/evaluation.json')
assert evidence['evaluation_source_sha256']==sha(ROOT/'outputs/v2/evaluation.json')
assert all(evidence['frozen_code_matches_registration'].values())
for name,digest in read(ROOT/'outputs/v2/registration.json')['code'].items():assert sha(ROOT/name)==digest
for method in evaluation['aggregate']:
    value=f"{method['brier']:.5f}".replace('.',',')
    assert value in guide,(method['method'],value)
links=re.findall(r'\]\((D:/[^)]+)\)',guide)
for link in links:
    path=re.sub(r':\d+$','',link)
    assert pathlib.Path(path).exists(),path
assert read(FOLDER/'public_dns.body')['Status']==3
assert read(FOLDER/'public_dns_web3.body')['Status']==3
look={r['name']:r for r in diagnostics['attempts']}
assert look['cornell_control']['transport']['http_code']==200
assert look['saxena_exact_author_link']['transport']['http_code']==404
assert look['hema_cad120']['transport']['http_code']==404
assert look['raw_archive_http']['curl_exit']==6
assert look['wayback_page_lookup']['transport']['http_code']==429
accepted=evidence['real_update_accepted']
gain=accepted['active_loss']-accepted['candidate_loss']
old_delta=accepted['anchor_after']-accepted['anchor_before']
assert gain>=.005 and old_delta<=.01 and accepted['enough_recordings'] and accepted['accepted']
for value in (gain,old_delta):assert f'{value:.10f}'.replace('.',',') in guide
status={'scope':'dated explanatory supplement, not a new experiment',
 'original_data_archives_downloaded':0,'original_data_archives_verified':0,'cad120_benchmark_runs':0,
 'author_code_downloaded':True,'author_code_commit':evidence['author_code']['commit'],
 'direct_source_blocker':'NXDOMAIN for both original author-linked hosts; www alternatives returned 404',
 'archive_lookup':'HTTP 429; existence of archived copies undetermined',
 'conclusion_limit':'Does not establish deletion of dataset everywhere or corruption of any data file',
 'guide':str(GUIDE),'frozen_core_unchanged':True,'evaluation_unchanged':True,
 'checks':{'benchmark_methods_in_guide':len(evaluation['aggregate']),
           'existing_local_links':len(links),'real_prediction_recomputed':True,
           'real_acceptance_rule_recomputed':True,'dns_results_confirmed':True},
 'research_success':False,'v8_new_training_runs_in_this_supplement':0}
(FOLDER/'completion.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
files=[GUIDE,ROOT/'cad120_followup_20261012.py',ROOT/'explain_v8_evidence.py',pathlib.Path(__file__)]
files += [p for p in FOLDER.iterdir() if p.is_file() and p.name!='supplement_manifest.json']
files += [FOLDER/'author_code/README.md',FOLDER/'author_code/feature_generation/README']
manifest={'scope':'only new supplement and selected author-source evidence; original outputs/v2 manifest unchanged',
          'files':[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]}
(FOLDER/'supplement_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(status,ensure_ascii=False,indent=2))
print('Guide characters:',len(guide),'Evidence files hashed:',len(files))
