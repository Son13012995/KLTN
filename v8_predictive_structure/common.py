from pathlib import Path
import hashlib, json, os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ.setdefault(key, '1')
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent
SOURCE=WORK/'duckworth_reproduction'
OUT=ROOT/'outputs'/'v2'
CACHE=ROOT/'cache'
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def key(s): return hashlib.sha256(str(s).encode()).hexdigest()
def protocol(): return read(ROOT/'protocol.json')
