import sys,json,re
from pathlib import Path
sys.path.insert(0,r'C:\Users\S\AppData\Local\Temp\kltn-docx-deps-20261025')
import fitz
from PIL import Image,ImageOps,ImageDraw,ImageFont
W=Path(__file__).parent
folder=W/(sys.argv[1] if len(sys.argv)>1 else 'render_v1')
pdf=next(folder.glob('*.pdf'));d=fitz.open(pdf)
manifest=json.loads((W/'build_manifest.json').read_text(encoding='utf8'))
def norm(s):return re.sub(r'\s+',' ',s).strip()
outline=d.get_toc();pages={}
for level,title,page in outline:
    pages[norm(title)]=page-1 # Printed page 1 follows the unnumbered cover.
stats=[]
texts=[norm(pg.get_text()) for pg in d]
body_start=next((page-1 for level,title,page in outline if norm(title)=='Chương 1 Giới thiệu'),10)
for item in manifest['headings']+manifest['captions']:
    key=item['text'];n=norm(key)
    if n in pages:pages[key]=pages[n];continue
    matches=[i for i in range(body_start,len(d)) if n in texts[i]]
    if matches:pages[key]=matches[0]
    else:print('MISSING PAGE',key)
for i,page in enumerate(d):
    spans=[s for b in page.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
    # Text outside printable page or under the footer is always suspect.
    outside=[s['text'] for s in spans if s['bbox'][0]<45 or s['bbox'][2]>page.rect.width-30 or s['bbox'][3]>page.rect.height-20]
    stats.append({'pdf_page':i+1,'chars':len(page.get_text()),'outside':outside,'start':page.get_text()[:90]})
(W/'page_map.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf8')
(folder/'layout_stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
(folder/'text.txt').write_text('\n\n'.join(f'=== PAGE {i+1} ===\n'+pg.get_text() for i,pg in enumerate(d)),encoding='utf8')
pngs=sorted(folder.glob('page-*.png'),key=lambda p:int(re.search(r'(\d+)\.png$',p.name)[1]))
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for start in range(0,len(pngs),12):
    canvas=Image.new('RGB',(1200,1740),'#dddddd');dr=ImageDraw.Draw(canvas)
    for idx,path in enumerate(pngs[start:start+12]):
        im=Image.open(path).convert('RGB');im.thumbnail((284,391))
        x=(idx%4)*300+(300-im.width)//2;y=(idx//4)*580+28
        canvas.paste(im,(x,y));dr.text(((idx%4)*300+12,(idx//4)*580+5),f'PDF {start+idx+1}',font=font,fill='black')
    canvas.save(folder/f'contact_{start+1:03d}.png')
print('PAGES',len(d),'BODY START PDF',body_start+1,'TOC entries',len(outline),'mapped',len(pages))
print('Outside',[(s['pdf_page'],s['outside'][:3]) for s in stats if s['outside']])
print('Short pages',[(s['pdf_page'],s['chars'],s['start'][:65]) for s in stats if s['chars']<300])
