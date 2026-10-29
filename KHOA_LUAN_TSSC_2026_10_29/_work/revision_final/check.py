from PIL import Image,ImageDraw
from pathlib import Path
from pypdf import PdfReader
p=Path(__file__).parent
imgs=sorted(p.glob('page-*.jpg'))
for off in range(0,len(imgs),10):
    m=Image.new('RGB',(980,5*303),'#c9d2da');d=ImageDraw.Draw(m)
    for j,f in enumerate(imgs[off:off+10]):
        im=Image.open(f);im.thumbnail((486,274));x=(j%2)*490;y=(j//2)*303;m.paste(im,(x,y));d.text((x+3,y+274),f.stem,fill='black')
    m.save(p/f'grid-{off}.jpg',quality=92)
r=PdfReader(str(next((p.parents[1]/'Trinh_chieu').glob('*ban_cuoi.pdf'))));print('pages',len(r.pages))
for i,pg in enumerate(r.pages):
    tx=pg.extract_text()
    print(i+1,len(tx),tx[:58])
