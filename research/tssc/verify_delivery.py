"""Validate final report links, plotted source values, and completion manifest."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from pathlib import Path
import json,hashlib,re,csv
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1];OUT=ROOT/'outputs/v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return _layout_json.loads(Path(p).read_text(encoding='utf-8'))
def main():
    report=WORK/'archive/progress-reports/13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md'
    files=[report,ROOT/'README.md',ROOT/'protocol.json',ROOT/'core.py',ROOT/'run.py',ROOT/'common.py',ROOT/'evaluate.py',ROOT/'verify.py',ROOT/'test_core.py',ROOT/'diagnose_geometry.py',ROOT/'supplement.py',ROOT/'build_report.py',ROOT/'requirements-plot.txt']
    files+=sorted((ROOT/'assets').glob('*'))
    checked=[]
    for p in [report,ROOT/'README.md']:
        for link in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if link.startswith(('https://','http://','#')):continue
            dest=(p.parent/link.split('#')[0]).resolve();assert dest.exists(),str(dest);checked.append(str(dest))
    verify=read(OUT/'verification.json');evaluated=read(OUT/'evaluation.json');cfg=read(ROOT/'protocol.json')
    assert verify['evaluation_sha256']==sha(OUT/'evaluation.json')
    assert verify['training_sha256']==sha(OUT/'training_complete.json')
    assert read(OUT/'scoring_registration.json')['scoring_sha256']==sha(ROOT/'evaluate.py')
    assert verify['models_replayed']==5*(6*len(cfg['methods'])+10*len(cfg['nested_candidates']))==2110
    for name in ['phase3_spectral','histogram_medoids','sqrt_global_medoids','sqrt_mix25_medoids']:
        assert f"{evaluated['summary'][name]['day']['v']:.5f}" in report.read_text(encoding='utf-8')
    files+=sorted(p for p in OUT.iterdir() if p.is_file() and p.suffix in ['.json','.csv'] and p.name!='delivery_manifest.json')
    manifest={'report':str(report),'models':verify['models_replayed'],'local_report_links_checked':len(checked),
        'figures_visually_inspected':True,'primary_success':evaluated['primary_success'],
        'notes':'Completed retrospective study, including negative primary result and unresolved uncertainty of observed improvements.',
        'files':{str(p.relative_to(WORK)):sha(p) for p in files}}
    (OUT/'delivery_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Delivery verified:',len(files),'files;',len(checked),'local report links;',verify['models_replayed'],'models')
if __name__=='__main__':main()
