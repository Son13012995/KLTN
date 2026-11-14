"""Post-hoc source diagnosis only. Never changes the locked step-based benchmark.

Candidate seconds+nanos decoding is a hypothesis until the exporting code or
independent authoritative format specification is verified.
"""
from pathlib import Path
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import study as s

def one(m):
    root=s.HERE.parent/'research/2026-09-07_duckworth-reproduction/raw/text'/m['clip_id']/'skeleton'
    paths=sorted(root.glob('*.txt'),key=lambda p:int(p.stem)); strings=[]
    for p in paths:
        with p.open('r',encoding='utf-8') as f: strings.append(f.readline().split(':',1)[1].strip())
    old=np.array([float(x) for x in strings]); pieces=[x.split('.') for x in strings]
    assert all(len(x)==2 and x[0].isdigit() and x[1].isdigit() and len(x[1])<=9 for x in pieces)
    candidate=np.array([int(a)*10**9+int(b) for a,b in pieces],dtype=np.int64)
    delta=np.diff(candidate); examples=[]
    for i in np.flatnonzero(np.diff(old)<0)[:2]:
        examples.append({'clip':m['clip_id'],'frame_pair':[paths[i].name,paths[i+1].name],
                         'raw':[strings[i],strings[i+1]],'float_delta':float(old[i+1]-old[i]),
                         'candidate_delta_ns':int(delta[i])})
    return {'clip':m['clip_id'],'recording':m['recording'],'frames':len(paths),
            'fraction_digits':dict(Counter(len(b) for _,b in pieces)),
            'float_negative':int((np.diff(old)<0).sum()),'float_zero':int((np.diff(old)==0).sum()),
            'candidate_negative':int((delta<0).sum()),'candidate_zero':int((delta==0).sum()),
            'candidate_interval_ns':[int(candidate[0]),int(candidate[-1])],
            'candidate_positive_delta_ns_quantiles':np.quantile(delta[delta>0],[0,.25,.5,.75,1]).tolist() if np.any(delta>0) else None,
            'examples':examples}

def main():
    meta=s.read(s.OLD/'cache/data_manifest.json')['clips']
    with ThreadPoolExecutor(max_workers=6) as pool: results=list(pool.map(one,meta))
    totals={k:sum(r[k] for r in results) for k in ('frames','float_negative','float_zero','candidate_negative','candidate_zero')}
    by=defaultdict(list)
    for r in results: by[r['recording']].append(r)
    overlaps=[]
    for rec,rows in by.items():
        rows=sorted(rows,key=lambda r:r['candidate_interval_ns'][0])
        for a,b in zip(rows,rows[1:]):
            if b['candidate_interval_ns'][0]<=a['candidate_interval_ns'][1]:
                overlaps.append({'recording':rec,'clips':[a['clip'],b['clip']]})
    value={'status':'Decoding hypothesis tested against raw strings; exporter not yet verified; benchmark unchanged',
           'candidate_formula':'integer(seconds)*1e9 + integer(digits_after_dot); NOT float decimal fraction',
           'totals':totals,'candidate_overlapping_clip_interval_pairs':overlaps,'clips':results}
    s.save(s.OUT/'timestamp_encoding_audit.json',value); print(totals)

if __name__=='__main__':main()
