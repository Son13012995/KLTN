from pathlib import Path
import json, sys, re, zipfile, hashlib
from xml.etree import ElementTree as ET
B=Path(__file__).resolve().parent;O=B.parent;R=Path('D:/KLTN')
sys.path.insert(0,str(B/'python_deps'))
import fitz
from pypdf import PdfReader
s=json.loads((B/'slides.json').read_text(encoding='utf8'))
assert len(s)==40
assert all('?' not in json.dumps({k:v for k,v in d.items() if k!='notes'},ensure_ascii=False) for d in s)
sources=json.loads((B/'sources.json').read_text(encoding='utf8'))
assert all((R/v['path']).is_file() for v in sources.values())
deck=O/'BAO_CAO_TIEN_DO_17_10_2026.pptx'
with zipfile.ZipFile(deck) as z:
 slides=[x for x in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',x)]
 notes=[x for x in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',x)]
 assert len(slides)==len(notes)==40
 for x in notes:
  text=' '.join(ET.fromstring(z.read(x)).itertext());assert len(text)>350
receipt=json.loads(Path('D:/KLTN/.report_validation_20261017/validation.json').read_text(encoding='utf8'))
assert receipt['finalSha256']==hashlib.sha256(deck.read_bytes()).hexdigest()
results={}
for f in O.glob('*.pdf'):
 d=fitz.open(f);out=[]
 for i,p in enumerate(d):
  t=p.get_text();assert len(t)>70
  assert '\ufffd' not in t
  spans=[v for b in p.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for v in l['spans']]
  for span in spans:
   x0,y0,x1,y1=span['bbox']
   if not (x0>=40 and x1<=p.rect.width-40 and y0>=28 and y1<=p.rect.height-20):
    out.append({'page':i+1,'bbox':span['bbox'],'text':span['text'][:60]})
 assert not out,out
 results[f.name]={'pages':len(d),'text_extracts':True,'text_within_page':True}
print(json.dumps({'slide_count':40,'notes_count':40,'source_paths_exist':True,'pdf':results},indent=2))
(B/'delivery_checks.json').write_text(json.dumps(results,indent=2),encoding='utf8')
files=[p for p in O.iterdir() if p.is_file() and p.suffix in ['.pptx','.pdf','.md','.py']]
with zipfile.ZipFile(O/'BO_BAO_CAO_17_10_2026.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(f,f.name)
 for f in sorted((O/'script_hinh').glob('*.png')):z.write(f,'script_hinh/'+f.name)
print('Bundle files:',len(files))
