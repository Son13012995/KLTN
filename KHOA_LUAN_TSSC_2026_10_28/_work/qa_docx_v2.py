from pathlib import Path
import json,re,zipfile,hashlib
from lxml import etree
W=Path(__file__).parent;M=json.loads((W/'build_manifest.json').read_text(encoding='utf8'));f=Path(M['output'])
with zipfile.ZipFile(f) as z:r=etree.fromstring(z.read('word/document.xml'))
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
text=' '.join(r.xpath('//w:t/text()',namespaces=ns))
unknown=[t for t in r.xpath('//m:t/text()',namespaces=ns) if '\\' in t]
bad=[s for s in ['1.730','2.980','checkpoint','float32','fit.json','source_gibbs','map_joint','Ctrl+','C:\\KLTN','Chạy lại trên Leeds','Bản thảo nội dung','LP-Mine','RQ1'] if s in text]
numbers=[x['label'] for x in M['equations']]
report={'file':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'headings':len(M['headings']),'captions':len(M['captions']),'display_equations':len(M['equations']),'native_math_objects':len(r.xpath('//m:oMath',namespaces=ns)),'references':len(M['citations']),'unknown_math_commands':unknown,'unwanted_draft_terms':bad,'equation_labels':numbers,'algorithm_titles':re.findall(r'Thuật toán [23]\.\d [^:]{0,80}',text),'abstract_word_count':len(json.loads((W/'front_matter.json').read_text(encoding='utf8'))['abstract'].split())}
(W/'QA_CAU_TRUC_V2.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in report.items() if k not in ('algorithm_titles','equation_labels')},ensure_ascii=False,indent=2))
assert not unknown and not bad
assert len(numbers)==len(set(numbers))
