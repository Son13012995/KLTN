from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,r'C:\Users\S\AppData\Local\Temp\kltn-docx-deps-20261025')
import fitz

w=Path(__file__).parent
record=json.loads((w/'POLISH_RECORD.json').read_text(encoding='utf8'))
sources=json.loads((w.parent.parent/'DOI_CHIEU_MO_DAU_2026_10_29/sources.json').read_text(encoding='utf8'))
fm=json.loads((w/'front_matter.json').read_text(encoding='utf8'))
used=json.loads((w/'page_map_used_v2.json').read_text(encoding='utf8'))
actual=json.loads((w/'page_map.json').read_text(encoding='utf8'))
issues=[]
for item in sources.values():
    if hashlib.sha256(Path(item['source']).read_bytes()).hexdigest()!=item['sha256']:
        issues.append('An input DOCX changed: '+item['source'])
for name,expected in record['unchanged_chapter_hashes'].items():
    if hashlib.sha256((w/name).read_bytes()).hexdigest()!=expected:
        issues.append('Unintended chapter change: '+name)
if used!=actual:issues.append('Page references differ from final rendering')
if not 250<=len(fm['abstract'].split())<=300:issues.append('Abstract word count')
if len(fm['keywords'].rstrip('.').split(';'))!=5:issues.append('Keyword count')
stats=json.loads((w/'render_intro_v2/layout_stats.json').read_text(encoding='utf8'))
if any(s['outside'] for s in stats):issues.append('Text outside printable area')
text=(w/'chuong1.md').read_text(encoding='utf8')
for phrase in ['định nghĩa trước','môi trường','Đầu vào','Đầu ra chính','Mục tiêu học','Mục tiêu đánh giá','Các giả định','Phạm vi nghiên cứu','không sử dụng nhãn hành vi','K$','SOMa','CPU','ngoại tuyến']:
    if phrase not in text:issues.append('Missing requirement signal: '+phrase)
pdf=fitz.open(next((w/'render_intro_v2').glob('*.pdf')))
abstract_pages=[i+1 for i,p in enumerate(pdf) if 'Các dịch vụ nhà thông minh cần khai thác' in p.get_text()]
assert abstract_pages==[4],abstract_pages
out={'docx':str(w.parent/'KHOA_LUAN_TSSC_SUA_MO_DAU.docx'),
     'pages':len(pdf),'abstract_words':len(fm['abstract'].split()),'keywords':5,
     'abstract_pdf_page':abstract_pages[0],'toc_targets_matched':len(actual),
     'original_docx_hashes_preserved':{k:v['sha256'] for k,v in sources.items()},
     'chapter1_words_before':record['chapter1_words_before'],'chapter1_words_after':record['chapter1_words_after'],
     'chapters_2_to_5_unchanged':True,
     'chapter1_printed_start':actual['Chương 1 Giới thiệu'],
     'chapter1_printed_end':actual['Chương 2 Các nghiên cứu liên quan']-1 if 'Chương 2 Các nghiên cứu liên quan' in actual else None,
     'issues':issues}
(w/'QA_MO_DAU.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False,indent=2))
assert not issues
