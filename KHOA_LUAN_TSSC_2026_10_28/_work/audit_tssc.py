from pathlib import Path
import json,re,zipfile,hashlib
from lxml import etree
W=Path(__file__).parent;manifest=json.loads((W/'build_manifest.json').read_text(encoding='utf8'));f=Path(manifest['output'])
with zipfile.ZipFile(f) as z:root=etree.fromstring(z.read('word/document.xml'))
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
plain=' '.join(root.xpath('//w:t/text()',namespaces=ns))
mathtext=root.xpath('//m:t/text()',namespaces=ns)
issues=[]
for bad in ['$','\\rho','\\in','Theta','Phi','lambda *','nu_lo','df >=','tínhđầyđủ','V ngày','tách ngày','ngày mới','clip mới','leave-one-day','Trung bình đều ngày','trơn tru','vượt bậc','ổn định tuyệt đối','sắc nét','giải quyết triệt để','source_gibbs','checkpoint']:
    if bad in plain:issues.append('Plain text contains '+bad)
if any('\\' in s for s in mathtext):issues.append('Unknown math command')
for ch in [2,3,4]:
    labels=[x['label'] for x in manifest['equations'] if x['label'].startswith(f'({ch}.')]
    if labels!=[f'({ch}.{n})' for n in range(1,len(labels)+1)]:issues.append(f'Equation numbering chapter {ch}')
for kind,expected in [('Bảng',list(range(1,8))),('Hình',list(range(1,5)))]:
    actual=[int(re.search(r'4\.(\d+)',x['text'])[1]) for x in manifest['captions'] if x['text'].startswith(kind+' 4.')]
    if actual!=expected:issues.append(f'{kind} chapter4 order {actual}')
ch3=(W/'chuong3.md').read_text(encoding='utf8')
for bad in ['493','K=11','2.875','20.647','df>=6','df}\\ge6']:
    if bad in ch3:issues.append('Dataset detail in ch3 '+bad)
for fn in [f'chuong{i}.md' for i in range(1,6)]:
    for n,line in enumerate((W/fn).read_text(encoding='utf8').splitlines(),1):
        if line.count('$')%2:issues.append(f'Odd math delimiter {fn}:{n}')
        if any(ord(c)<32 and c not in '\t\r\n' for c in line):issues.append(f'Control character {fn}:{n}')
for required in ['TSSC','0,71271','0,63','14 tâm','SOMa','20 khởi tạo']:
    if required not in plain:issues.append('Missing required text '+required)
out={'docx':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'issues':issues,'headings':len(manifest['headings']),'captions':len(manifest['captions']),'display_equations':len(manifest['equations']),'native_math_objects':len(root.xpath('//m:oMath',namespaces=ns)),'citations':len(manifest['citations']),'abstract_words':len(json.loads((W/'front_matter.json').read_text(encoding='utf8'))['abstract'].split())}
(W/'QA_TSSC.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False,indent=2));assert not issues
