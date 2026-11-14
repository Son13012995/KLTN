"""Render every page and collect text/font/layout diagnostics for visual review."""
from pathlib import Path
import argparse
import json
import sys


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--module-dir');parser.add_argument('--pdf',default='report/latex/thesis.pdf');parser.add_argument('--output',default='report/qa');args=parser.parse_args()
    if args.module_dir:sys.path.insert(0,args.module_dir)
    import pymupdf
    from PIL import Image, ImageDraw
    root=Path(__file__).resolve().parents[1];out=root/args.output;out.mkdir(parents=True,exist_ok=True)
    doc=pymupdf.open(root/args.pdf);pages=[];fonts=set();bad=[];all_text=[]
    for i,page in enumerate(doc):
        page.get_pixmap(matrix=pymupdf.Matrix(1.1,1.1)).save(out/f'page-{i+1:02}.png')
        spans=[s for b in page.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
        fonts.update(s['font'] for s in spans)
        text=page.get_text();all_text.append(text)
        for s in spans:
            x0,y0,x1,y1=s['bbox']
            if x0<0 or y0<0 or x1>page.rect.width+1 or y1>page.rect.height+1:
                bad.append(dict(page=i+1,text=s['text'],bbox=s['bbox']))
        pages.append(dict(page=i+1,characters=len(text),first_lines=text.splitlines()[:4],body_extent=[min((s['bbox'][1] for s in spans),default=0),max((s['bbox'][3] for s in spans),default=0)]))
    for start in range(0,len(doc),18):
        sheet=Image.new('RGB',(1800,1260),'#dddddd');draw=ImageDraw.Draw(sheet)
        for j in range(start,min(start+18,len(doc))):
            im=Image.open(out/f'page-{j+1:02}.png').convert('RGB');im.thumbnail((280,390))
            k=j-start;x=(k%6)*300+(300-im.width)//2;y=(k//6)*420+25
            sheet.paste(im,(x,y));draw.text(((k%6)*300+8,(k//6)*420+5),str(j+1),fill='black')
        sheet.save(out/f'contact-{start+1:02}-{min(start+18,len(doc)):02}.jpg',quality=90)
    result=dict(pdf=args.pdf,pages=len(doc),fonts=sorted(fonts),outside_page=bad,page_details=pages)
    (out/'layout.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'full_text.txt').write_text('\n\n'.join(f'--- PAGE {i+1} ---\n'+t for i,t in enumerate(all_text)),encoding='utf-8')
    print(json.dumps(dict(pages=len(doc),fonts=sorted(fonts),outside_page=len(bad),sparse_pages=[p['page'] for p in pages if p['characters']<180]),ensure_ascii=False))


if __name__=='__main__':main()
