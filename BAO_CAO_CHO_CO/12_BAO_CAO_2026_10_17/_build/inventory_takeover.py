from pathlib import Path
from collections import Counter,defaultdict
import os,json
R=Path('D:/KLTN');OUT=Path(__file__).parent
totals=defaultdict(lambda:{'files':0,'bytes':0,'ext':Counter()})
largest=[]
dirs=Counter()
for base,subdirs,files in os.walk(R):
    rel=Path(base).relative_to(R)
    top=rel.parts[0] if rel.parts else '(root)'
    dirs[top]+=1
    for name in files:
        p=Path(base)/name
        try:s=p.stat().st_size
        except OSError:continue
        e=p.suffix.lower() or '(none)';v=totals[top];v['files']+=1;v['bytes']+=s;v['ext'][e]+=1
        if s>100_000_000:largest.append({'path':str(p.relative_to(R)),'bytes':s})
report={'top_level':{k:{'files':v['files'],'gb':round(v['bytes']/1e9,3),'extensions':v['ext'].most_common(12),'directories':dirs[k]} for k,v in totals.items()},'large_files':sorted(largest,key=lambda z:z['bytes'],reverse=True)[:60]}
(OUT/'takeover_inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=list),encoding='utf8')
print(json.dumps(report,ensure_ascii=False,indent=2)[:22000])
