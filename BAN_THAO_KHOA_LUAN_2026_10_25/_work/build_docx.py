from __future__ import annotations
import sys,re,json,csv
from pathlib import Path
sys.path.insert(0,r'C:\Users\S\AppData\Local\Temp\kltn-docx-deps-20261025')
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as A,WD_TAB_ALIGNMENT,WD_TAB_LEADER
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement,parse_xml
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.text.paragraph import Paragraph
from latex2mathml.converter import convert
import mathml2omml

W=Path(__file__).parent;ROOT=W.parent
FM=json.loads((W/'front_matter.json').read_text(encoding='utf8'))
DATA=json.loads((W/'plot_data.json').read_text(encoding='utf8'))
REFS=json.loads((W/'bibliography_review.json').read_text(encoding='utf8'))
FIGS=json.loads((W/'figures/figures.json').read_text(encoding='utf8'))
PM=json.loads((W/'page_map.json').read_text(encoding='utf8')) if (W/'page_map.json').exists() else {}
doc=Document();heads=[];caps=[];eqs=[];citations=[];bid=0

def font(r,size=None,bold=None,name='Times New Roman'):
    r.font.name=name;r.font.color.rgb=RGBColor(0,0,0)
    rp=r._element.get_or_add_rPr();rf=rp.rFonts
    if rf is None:rf=OxmlElement('w:rFonts');rp.insert(0,rf)
    for k in ('ascii','hAnsi','eastAsia','cs'):rf.set(qn('w:'+k),name)
    if size:r.font.size=Pt(size)
    if bold is not None:r.bold=bold

for s in doc.styles:
    if s.type in (WD_STYLE_TYPE.PARAGRAPH,WD_STYLE_TYPE.CHARACTER):
        s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
    if s.type==WD_STYLE_TYPE.PARAGRAPH:
        for b in list(s.element.get_or_add_pPr().findall(qn('w:pBdr'))):b.getparent().remove(b)
normal=doc.styles['Normal'];normal.font.size=Pt(13)
f=normal.paragraph_format;f.line_spacing=1.3;f.space_after=Pt(6);f.first_line_indent=Cm(.7);f.widow_control=True
for lev,size in [(1,19),(2,15),(3,13)]:
    s=doc.styles[f'Heading {lev}'];s.font.size=Pt(size);s.font.bold=True
    f=s.paragraph_format;f.first_line_indent=Cm(0);f.space_before=Pt(18);f.space_after=Pt(9);f.keep_with_next=True
    if lev==1:f.page_break_before=True
for name,size in [('FrontHeading',19),('ContentsTitle',19),('Algorithm',10.2),('FigureCaption',11),('TableCaption',11),('Bibliography',11.5),('Source',10),('TOC 1',11.5),('TOC 2',11.5),('TOC 3',11)]:
    s=doc.styles[name] if name in doc.styles else doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
    s.base_style=normal;s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0);s.font.size=Pt(size)
    f=s.paragraph_format;f.first_line_indent=Cm(0);f.line_spacing=1.1;f.space_after=Pt(4);f.space_before=Pt(0)
    if name in ('FrontHeading','ContentsTitle'):s.font.bold=True;f.page_break_before=True;f.space_after=Pt(22);f.keep_with_next=True
    if name.endswith('Caption'):f.space_before=Pt(5);f.space_after=Pt(8);f.keep_with_next=name=='TableCaption'
    if name=='Algorithm':s.font.name='Consolas';f.left_indent=Cm(.2);f.line_spacing=1.05;f.space_after=Pt(2)
    if name=='Source':s.font.italic=True
    if name.startswith('TOC '):f.left_indent=Cm(.45*(int(name[-1])-1));f.tab_stops.add_tab_stop(Cm(16),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
title=doc.styles['Title'];title.font.size=Pt(20);title.font.bold=True;title.font.color.rgb=RGBColor(0,0,0);title.paragraph_format.first_line_indent=Cm(0);title.paragraph_format.line_spacing=1.2
for s in doc.sections:
    s.page_width=Cm(21);s.page_height=Cm(29.7);s.top_margin=Cm(2.5);s.bottom_margin=Cm(2.5);s.left_margin=Cm(3);s.right_margin=Cm(2);s.footer_distance=Cm(1.25)

def bookmark(p,key):
    global bid
    bid+=1;b=OxmlElement('w:bookmarkStart');b.set(qn('w:id'),str(bid));b.set(qn('w:name'),key)
    e=OxmlElement('w:bookmarkEnd');e.set(qn('w:id'),str(bid));p._p.insert(0,b);p._p.append(e)

def cite(t):
    def sub(m):
        nums=[]
        for key in re.findall(r'@([\w]+)',m[0]):
            if key not in REFS:raise ValueError('Unknown cite '+key)
            if key not in citations:citations.append(key)
            nums.append(str(citations.index(key)+1))
        return '['+', '.join(nums)+']'
    return re.sub(r'\[@[^\]]+\]',sub,t)

def math(tex):
    mml=convert(tex)
    try:x=mathml2omml.convert(mml).replace('<m:oMath>','<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">',1)
    except Exception:
        print('Failed MathML:',tex)
        (W/'failed_mathml.xml').write_text(mml,encoding='utf8')
        raise
    # Correct the upstream accent serializer's closing-property typo.
    x=x.replace('</m:groupChr><m:e>','</m:groupChrPr><m:e>')
    try:e=parse_xml(x)
    except Exception:
        (W/'failed_equation.xml').write_text(x,encoding='utf8')
        print('Failed equation:',tex)
        raise
    for nary in e.iter(qn('m:nary')):
        pr=nary.find(qn('m:naryPr'))
        if pr is None:pr=OxmlElement('m:naryPr');nary.insert(0,pr)
        for part in ('sub','sup'):
            child=nary.find(qn('m:'+part))
            if child is None or not ''.join(child.itertext()).strip():
                hide=OxmlElement('m:'+part+'Hide');hide.set(qn('m:val'),'1');pr.append(hide)
    for mr in e.iter(qn('m:r')):
        text=mr.find(qn('m:t'));mprop=mr.find(qn('m:rPr'))
        if text is not None and text.text in ('𝔼','ℝ'):
            text.text={'𝔼':'E','ℝ':'R'}[text.text]
            if mprop is None:mprop=OxmlElement('m:rPr');mr.insert(0,mprop)
            sc=OxmlElement('m:scr');sc.set(qn('m:val'),'double-struck');mprop.insert(0,sc)
            sty=mprop.find(qn('m:sty'))
            if sty is not None:sty.set(qn('m:val'),'p')
        if text is not None and text.text=='∣':text.text='|'
        rp=OxmlElement('w:rPr');rf=OxmlElement('w:rFonts');rf.set(qn('w:ascii'),'Cambria Math');rf.set(qn('w:hAnsi'),'Cambria Math');rp.append(rf)
        sz=OxmlElement('w:sz');sz.set(qn('w:val'),'24');rp.append(sz);mr.insert(1 if mprop is not None else 0,rp)
    return e

def inline(p,t,size=None):
    t=cite(t);t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1',t)
    for v in re.split(r'(\*\*[^*]+\*\*|`[^`]+`|\$[^$\n]+\$)',t):
        if not v:continue
        if v.startswith('$') and v.endswith('$'):p._p.append(math(v[1:-1]));continue
        b=v.startswith('**') and v.endswith('**');c=v.startswith('`') and v.endswith('`')
        text=v[2:-2] if b else v[1:-1] if c else v
        if c:text=text.replace('_','_\u200b').replace('/','/\u200b').replace('\\','\\\u200b')
        pieces=[text] if c else re.split(r'((?<![A-Za-z_])(?:Θ|Φ|θ|φ|σ|δ|ν|ℓ|Σ|df|[A-Za-z])_[A-Za-z]+(?![A-Za-z_]))',text)
        for piece in pieces:
            if not piece:continue
            if not c and re.fullmatch(r'(?:Θ|Φ|θ|φ|σ|δ|ν|ℓ|Σ|df|[A-Za-z])_[A-Za-z]+',piece):
                base,sub=piece.split('_');sub=r'\mathrm{'+sub+'}' if len(sub)>2 else sub
                p._p.append(math(base+'_{'+sub+'}'))
            else:
                r=p.add_run(piece);font(r,min(size or 12,10) if c else size,True if b else None,'Consolas' if c else 'Times New Roman')

def p(text='',style=None,align=A.JUSTIFY):
    a=doc.add_paragraph(style=style);a.alignment=align
    if text:inline(a,text)
    return a

def heading(text,level=1):
    a=p(text,f'Heading {level}',A.LEFT);key='h'+str(len(heads)+1);bookmark(a,key);heads.append({'text':text,'level':level,'bookmark':key});return a

def caption(text,kind):
    a=p(text,'TableCaption' if kind=='Bảng' else 'FigureCaption',A.CENTER);key='c'+str(len(caps)+1);bookmark(a,key);caps.append({'text':text,'kind':kind,'bookmark':key});return a

def table(rows,widths=None,size=10.5):
    n=len(rows[0]);widths=widths or [16/n]*n
    t=doc.add_table(rows=1,cols=n);t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for col,w in zip(t.columns,widths):col.width=Cm(w)
    borders=OxmlElement('w:tblBorders')
    for k in ('top','left','bottom','right','insideH','insideV'):
        b=OxmlElement('w:'+k)
        for a,v in [('val','single'),('sz','5'),('color','D9D9D9')]:b.set(qn('w:'+a),v)
        borders.append(b)
    t._tbl.tblPr.append(borders)
    for ri,row in enumerate(rows):
        cells=t.rows[0].cells if ri==0 else t.add_row().cells
        tr=t.rows[ri]._tr.get_or_add_trPr();tr.append(OxmlElement('w:cantSplit'))
        if ri==0:tr.append(OxmlElement('w:tblHeader'))
        for ci,(cell,val,w) in enumerate(zip(cells,row,widths)):
            cell.width=Cm(w);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tc=cell._tc.get_or_add_tcPr();mar=OxmlElement('w:tcMar')
            for k,v in [('top',55),('bottom',55),('left',90),('right',90)]:
                e=OxmlElement('w:'+k);e.set(qn('w:w'),str(v));e.set(qn('w:type'),'dxa');mar.append(e)
            tc.append(mar)
            if ri==0:
                shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E7EBEF');tc.append(shade)
            a=cell.paragraphs[0];f=a.paragraph_format;f.first_line_indent=Cm(0);f.line_spacing=1.05;f.space_after=Pt(0)
            a.alignment=A.LEFT if ci==0 or len(str(val))>24 else A.CENTER
            inline(a,str(val).replace('<br>','\n'),size)
            for r in a.runs:
                font(r,size,ri==0 or r.bold)
                if '_' in r.text:r.text=r.text.replace('_','_\u200b')
    a=p();a.paragraph_format.space_after=Pt(2);a.paragraph_format.line_spacing=.2
    return t

def widths(rows):
    n=len(rows[0]);h=' '.join(rows[0]).lower()
    if n==2:return [4.3,11.7]
    if n==3:return [8,4,4] if 'v ' in h or 'toàn tập' in h else [3.6,6.1,6.3]
    if n==4:return [3.2,6.4,3.2,3.2] if 'ngày ngoài' in h else [4,4,4,4]
    if n==5:return [5.4,2.65,2.65,2.65,2.65]
    if n==6:return [3,2.6,2.6,2.6,2.6,2.6]
    return [16/n]*n

def picture(fid,cap):
    a=p();a.alignment=A.CENTER;a.paragraph_format.keep_with_next=True;a.paragraph_format.first_line_indent=Cm(0)
    im=a.add_run().add_picture(FIGS[fid]['path'],width=Cm(14.8 if fid=='convergence' else 15.8));im._inline.docPr.set('descr',cap);caption(cap,'Hình')

fallback_caps={'scenario':'Hình 1.1 Kịch bản phân nhóm các quan sát hành vi đã được cung cấp','query':'Hình 3.3 Suy luận clip mới với trạng thái train giữ cố định'}

def equation(tex):
    if tex.startswith('J(\\Theta,\\Phi)=') and '+a\\sum' in tex:
        first,second=tex.split('+a\\sum',1)
        equation(first)
        doc.paragraphs[-1].paragraph_format.keep_with_next=True
        equation(r'+a\sum'+second)
        return
    a=p();a.alignment=A.CENTER;a.paragraph_format.first_line_indent=Cm(0);a.paragraph_format.space_before=Pt(5);a.paragraph_format.space_after=Pt(8);a._p.append(math(tex));eqs.append(tex)

def markdown(path):
    lines=path.read_text(encoding='utf8').splitlines();i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        m=re.match(r'^(#{1,3})\s+(.*)',line)
        if m:heading(m[2],len(m[1]));i+=1;continue
        if line.startswith('[FIG:'):
            fid=re.search(r'\[FIG:([^\]]+)\]',line)[1];j=i+1
            while j<len(lines) and not lines[j].strip():j+=1
            if j<len(lines) and re.match(r'^Hình\s+\d',lines[j].strip()):cap=lines[j].strip();i=j
            else:cap=fallback_caps.get(fid,FIGS[fid]['caption'])
            picture(fid,cap);i+=1;continue
        if line.startswith('$$'):
            tex=line[2:]
            while not tex.endswith('$$'):i+=1;tex+=' '+lines[i].strip()
            equation(tex[:-2]);i+=1;continue
        if line.startswith('```'):
            i+=1
            while i<len(lines) and not lines[i].startswith('```'):
                a=p(lines[i],'Algorithm',A.LEFT)
                for r in a.runs:font(r,10.2,name='Consolas')
                if lines[i].startswith(('Thuật toán','Hàm ','Đầu vào','Đầu ra')):a.paragraph_format.keep_with_next=True
                i+=1
            i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'[:\-\s]+',x or '-') for x in row):rows.append(row)
                i+=1
            if any(len(r)!=len(rows[0]) for r in rows):raise ValueError('Table mismatch '+str(path))
            table(rows,widths(rows));continue
        j=i+1
        while j<len(lines) and not lines[j].strip():j+=1
        if re.match(r'^(?:\*\*)?Bảng\s+\d',line) and j<len(lines) and lines[j].strip().startswith('|'):
            caption(line.strip('*'),'Bảng');i+=1;continue
        if line.startswith('---'):i+=1;continue
        if line.startswith('- '):a=p('• '+line[2:]);a.paragraph_format.first_line_indent=Cm(0);i+=1;continue
        p(line,'Source' if line.startswith(('Nguồn:','Ghi chú:')) else None);i+=1

def centered(text,size,bold=False,before=0,after=10,style=None):
    a=doc.add_paragraph(style=style);a.alignment=A.CENTER;f=a.paragraph_format;f.first_line_indent=Cm(0);f.space_before=Pt(before);f.space_after=Pt(after);font(a.add_run(text),size,bold);return a

centered(FM['university'],14,True,10,5);centered(FM['school'],14,True,0,80)
centered(FM['title'].upper(),20,True,0,36,'Title');centered('KHÓA LUẬN TỐT NGHIỆP CHÍNH QUY',15,True,0,12);centered('Bản thảo nội dung',13,False,0,24)
for label in ('Sinh viên','Mã sinh viên','Ngành','Lớp'):
    a=p(label+':',align=A.LEFT);a.paragraph_format.first_line_indent=Cm(0);a.paragraph_format.left_indent=Cm(2)
a=p('Cán bộ hướng dẫn: '+FM['supervisor'],align=A.LEFT);a.paragraph_format.first_line_indent=Cm(0);a.paragraph_format.left_indent=Cm(2)
centered('HÀ NỘI 2026',13,True,38,0)
s=doc.add_section(WD_SECTION_START.NEW_PAGE);s.footer.is_linked_to_previous=False
num=OxmlElement('w:pgNumType');num.set(qn('w:start'),'1');s._sectPr.append(num)
a=s.footer.paragraphs[0];a.alignment=A.CENTER;a.paragraph_format.first_line_indent=Cm(0)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');a._p.append(field)
for title,text in [('Lời cảm ơn','Phần lời cảm ơn dành cho sinh viên hoàn thiện theo những đóng góp và sự hỗ trợ thực tế trước khi nộp bản chính thức.'),('Lời cam đoan','Phần lời cam đoan và chữ ký dành cho sinh viên kiểm tra, xác nhận và hoàn thiện theo mẫu của đơn vị đào tạo trước khi nộp bản chính thức.')]:
    a=p(title,'FrontHeading',A.CENTER)
    if title=='Lời cảm ơn':a.paragraph_format.page_break_before=False
    p(text).runs[0].italic=True
p('Tóm tắt','FrontHeading',A.CENTER);p(FM['abstract']);p('Từ khóa: '+FM['keywords'])
anchors=[]
for name in ('Mục lục','Danh sách hình vẽ','Danh sách bảng'):p(name,'ContentsTitle',A.CENTER);anchors.append(doc.add_paragraph())
p('Danh mục chữ viết tắt','FrontHeading',A.CENTER);table([['Viết tắt','Tên đầy đủ tiếng Anh','Nghĩa tiếng Việt']]+FM['abbreviations'],[2.3,6.7,7],11)
for c in range(1,6):markdown(W/f'chuong{c}.md')
heading('Tài liệu tham khảo')
for n,key in enumerate(citations,1):
    ref=REFS[key];a=p(f'[{n}] '+ref['text'],'Bibliography',A.LEFT);f=a.paragraph_format;f.left_indent=Cm(.75);f.first_line_indent=Cm(-.75);f.space_after=Pt(8)
    a.add_run(' ');link=OxmlElement('w:hyperlink');link.set(qn('r:id'),a.part.relate_to(ref['url'],RT.HYPERLINK,is_external=True))
    rr=OxmlElement('w:r');tt=OxmlElement('w:t');tt.text=ref['url'];rr.append(tt);link.append(rr);a._p.append(link)

exec((W/'appendices.py').read_text(encoding='utf8'))

def index(anchor,items,code):
    first=OxmlElement('w:p');anchor._p.addprevious(first)
    for tag,val in [('w:fldChar','begin'),('w:instrText',' '+code+' '),('w:fldChar','separate')]:
        rr=OxmlElement('w:r');el=OxmlElement(tag)
        if tag=='w:fldChar':el.set(qn('w:fldCharType'),val)
        else:el.text=val;el.set(qn('xml:space'),'preserve')
        rr.append(el);first.append(rr)
    for item in items:
        pe=OxmlElement('w:p');anchor._p.addprevious(pe);a=Paragraph(pe,anchor._parent);lev=item.get('level',1);a.style=doc.styles[f'TOC {lev}'];a.paragraph_format.keep_with_next=False
        h=OxmlElement('w:hyperlink');h.set(qn('w:anchor'),item['bookmark']);rr=OxmlElement('w:r');rp=OxmlElement('w:rPr')
        if lev==1 and 'level' in item:rp.append(OxmlElement('w:b'))
        rr.append(rp);tt=OxmlElement('w:t');tt.text=item['text'];rr.append(tt);h.append(rr);a._p.append(h);a.add_run('\t'+str(PM.get(item['text'],'')))
    pe=OxmlElement('w:p');anchor._p.addprevious(pe);rr=OxmlElement('w:r');el=OxmlElement('w:fldChar');el.set(qn('w:fldCharType'),'end');rr.append(el);pe.append(rr);anchor._p.getparent().remove(anchor._p)

index(anchors[0],heads,'TOC \\o "1-3" \\h \\z')
index(anchors[1],[c for c in caps if c['kind']=='Hình'],'TOC \\t "FigureCaption,1" \\h \\z')
index(anchors[2],[c for c in caps if c['kind']=='Bảng'],'TOC \\t "TableCaption,1" \\h \\z')
for a in doc.paragraphs:
    if a._p.pPr is not None:
        for b in list(a._p.pPr.findall(qn('w:pBdr'))):b.getparent().remove(b)
    if a.style.name in ('Title','Heading 1','Heading 2','Heading 3','FrontHeading','ContentsTitle'):
        for r in a.runs:r.font.color.rgb=RGBColor(0,0,0)
up=OxmlElement('w:updateFields');up.set(qn('w:val'),'false');doc.settings.element.append(up)
doc.core_properties.title=FM['title'];doc.core_properties.subject='Phân nhóm hành vi bằng TriG-LDA trên dữ liệu Leeds';doc.core_properties.author='';doc.core_properties.last_modified_by=''
OUT=ROOT/'KHOA_LUAN_TRIG_LDA_BAN_THAO.docx';doc.save(OUT)
(W/'build_manifest.json').write_text(json.dumps({'output':str(OUT),'headings':heads,'captions':caps,'citations':citations,'equations':eqs,'words':sum(len((W/f'chuong{i}.md').read_text(encoding='utf8').split()) for i in range(1,6))},ensure_ascii=False,indent=2),encoding='utf8')
print(OUT);print('Headings',len(heads),'captions',len(caps),'equations',len(eqs),'citations',len(citations))
