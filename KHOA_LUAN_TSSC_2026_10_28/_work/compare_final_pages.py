from pathlib import Path
import json
from PIL import Image,ImageChops
W=Path(__file__).parent
a=json.loads((W/'page_map_used_v3.json').read_text(encoding='utf8'))
b=json.loads((W/'page_map.json').read_text(encoding='utf8'))
print('INDEX DIFFERENCES',[(k,a.get(k),v) for k,v in b.items() if a.get(k)!=v])
changed=[];identical=[]
for n in range(1,62):
    old=n if n<40 else n+1
    x=Image.open(W/'render_v2'/f'page-{old}.png').convert('RGB')
    y=Image.open(W/'render_v3'/f'page-{n}.png').convert('RGB')
    if x.size==y.size:
        crop=(0,0,x.width,x.height-120)
        equal=ImageChops.difference(x.crop(crop),y.crop(crop)).getbbox() is None
    else:equal=False
    (identical if equal else changed).append(n)
print('BODY CHANGED',changed)
print('BODY IDENTICAL',identical)
(W/'render_v3'/'page_comparison.json').write_text(json.dumps({'changed':changed,'body_identical':identical,'footer_excluded_pixels':120},indent=2),encoding='utf8')
