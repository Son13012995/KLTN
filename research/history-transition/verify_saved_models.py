"""Fresh-process verification of trusted local snapshots and frozen input hashes."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import gzip, json, pickle
from pathlib import Path
import numpy as np
import study as s

class TrustedStudyUnpickler(pickle.Unpickler):
    # Multiprocessing writes top-level script classes as __main__/__mp_main__.
    # Resolve only these known classes. This is not a safe untrusted-pickle loader.
    def find_class(self,module,name):
        if module in ('__main__','__mp_main__') and name=='Logit':return s.Logit
        if module in ('__main__','__mp_main__') and name=='Forest':
            from nonlinear_probe import Forest
            return Forest
        return super().find_class(module,name)

def load_trusted(path):
    with Path(path).open('rb') as f:return TrustedStudyUnpickler(f).load()

def main():
    s.register(); samples,_,_=s.load_data(); s.attach_graphlets(samples); lookup={x['id']:x for x in samples}
    checks=[]
    for folder in sorted((s.OUT/'final').iterdir()):
        if not (folder/'model.pkl').exists():continue
        summary=s.read(folder/'summary.json')
        if summary['method']=='no_transition':continue
        model=load_trusted(folder/'model.pkl')
        with gzip.open(folder/'audit_predictions.jsonl.gz','rt',encoding='utf-8') as f:rows=[_layout_json.loads(line) for line in f]
        errors=[]
        for h in (16,32):
            rs=[r for r in rows if r['role']=='audit_final' and r['horizon']==h][:8]
            if not rs:continue
            xs=[lookup[r['id']] for r in rs]
            if isinstance(model,s.Logit):p=model.predict(s.sanitize(xs))
            else:p=s.legalize(model.predict(s.sanitize(xs),h)[0],xs)
            errors.append(float(np.max(np.abs(p-np.array([r['probabilities'] for r in rs])))))
        assert max(errors)<1e-12
        checks.append({'folder':folder.name,'max_difference':max(errors)})
    s.save(s.OUT/'fresh_process_snapshot_checks.json',{'checks':checks,'count':len(checks),'max_difference':max(r['max_difference'] for r in checks)})
    print({'models':len(checks),'max_difference':max(r['max_difference'] for r in checks)})

if __name__=='__main__':main()
