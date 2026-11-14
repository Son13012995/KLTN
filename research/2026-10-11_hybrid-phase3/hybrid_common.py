from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1];OUT=ROOT/'outputs/v1'
sys.path.insert(0,str(WORK/'research/2026-10-17_cross-day-generalization'))
import cd_common as previous
t=previous.t
data,read,save,sha,utc=previous.data,previous.read,previous.save,previous.sha,previous.utc
def config():return read(ROOT/'protocol.json')
def register():
    paths=[ROOT/n for n in ['hybrid_common.py','hybrid_core.py','run.py','protocol.json']]
    paths += [WORK/'research/2026-09-23_tssc'/n for n in ['core.py','common.py','outputs/v1/prepared.joblib','outputs/v1/splits.json']]
    paths += [WORK/'research/2026-10-17_cross-day-generalization'/n for n in ['cd_common.py','cd_core.py']]
    value={'files':{str(p.relative_to(WORK)):sha(p) for p in paths},'protocol':config()}
    p=OUT/'registration.json'
    if p.exists():
        old=read(p);old.pop('created_utc');assert old==value,'Frozen source changed'
    else:save(p,{**value,'created_utc':utc()})
