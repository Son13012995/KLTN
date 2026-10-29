from pathlib import Path
import copy
import importlib.util
import json
import math
import re
import sys
import zipfile
from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from pptx.oxml.xmlchemy import OxmlElement

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'full_v2'
OUTPUT = ROOT.parent.parent / 'Trinh_chieu' / 'KLTN_Hoc_khong_giam_sat.pptx'
INPUT = ROOT.parent.parent / 'Trinh_chieu' / 'Bao_cao_KLTN_tu_hoc_nha_thong_minh_v2.pptx'
INK, BLUE, MUTED, PALE, TEAL, LINE = '192D40', '335E7C', '506579', 'EDF3F8', '518B8A', 'CBD7E1'
EMU = 9525
FONT = 'Arial'
FONT_FILES = {'Arial': 'C:/Windows/Fonts/arial.ttf', 'Arial Bold': 'C:/Windows/Fonts/arialbd.ttf', 'Consolas': 'C:/Windows/Fonts/consola.ttf'}
layout_log = []

def rgb(value):
    return RGBColor.from_string(value)

def face(size, bold=False, mono=False):
    name = 'Consolas' if mono else 'Arial Bold' if bold else 'Arial'
    return ImageFont.truetype(FONT_FILES[name], round(size * 4))

def measure(value, size, bold=False, mono=False):
    return face(size, bold, mono).getlength(value) / 4

def wrapped(value, width, size, bold=False, mono=False):
    lines = []
    for para in str(value).split('\n'):
        line = ''
        for word in para.split(' '):
            next_line = (line + ' ' + word).strip()
            if line and measure(next_line, size, bold, mono) > width:
                lines.append(line)
                line = word
            else:
                line = next_line
        lines.append(line)
    return '\n'.join(lines)

def rectangle(sl, x, y, w, h, fill=PALE, outline=None, rounded=False):
    shape = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, round(x*EMU), round(y*EMU), round(w*EMU), round(h*EMU))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if outline:
        shape.line.color.rgb = rgb(outline)
        shape.line.width = Pt(.7)
    else:
        shape.line.fill.background()
    return shape

def text(sl, value, x, y, w, h, size=28, color=INK, bold=False, mono=False, align=None):
    shape = sl.shapes.add_textbox(round(x*EMU), round(y*EMU), round(w*EMU), round(h*EMU))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    rendered = wrapped(value, w-2, size, bold, mono)
    needed = len(rendered.split('\n')) * size * 1.16
    if needed > h + 2:
        layout_log.append({'slide': current_n, 'text': value[:70], 'needed': round(needed), 'height': h})
    for i, line in enumerate(rendered.split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = 'Consolas' if mono else FONT
        p.font.size = Pt(size*.75)
        p.font.bold = bold
        p.font.color.rgb = rgb(color)
        p.space_before = p.space_after = Pt(0)
        p.line_spacing = Pt(size*.75*1.16)
        if align is not None:
            p.alignment = align
    return shape

def block(sl, b, x, y, w, h, size=26, heading_size=25):
    heading = b.get('heading', '')
    header_h = len(wrapped(heading, w, heading_size, True).split('\n'))*heading_size*1.16+16 if heading else 0
    if heading:
        text(sl, heading, x, y, w, header_h, heading_size, BLUE, True)
    text(sl, b.get('body',''), x, y+header_h, w, h-header_h, size)

def cols(sl, blocks, top=288, height=350, cards=False, size=26):
    if len(blocks)==4:
        for i,b in enumerate(blocks):
            block(sl,b,42+(i%2)*615,top+(i//2)*180,574,170,24)
        return
    gap=36
    width=(1196-gap*(len(blocks)-1))/len(blocks)
    for i,b in enumerate(blocks):
        x=42+i*(width+gap)
        if cards:
            rectangle(sl,x,top,width,height,PALE)
        pad=20 if cards else 0
        block(sl,b,x+pad,top+pad,width-2*pad,height-2*pad,size)

def heading(sl,row):
    title=row['title']
    size=44
    while measure(title,size,True)>1190 and size>30:
        size-=1
    text(sl,title,42,35,1196,66,size,INK,True)
    idx=math.floor(row['originalN'])
    section=outline[idx-1]['section']
    text(sl,section,42,116,1196,30,19,MUTED)
    text(sl,row.get('lead',''),42,164,1196,88,27)

def source_label(row):
    value=re.sub(r'^Pre_final\.docx[,\s·]*','',row['source'])
    value=value.replace('Pre_final.docx','Khóa luận')
    # Bibliographic and implementation detail remains in the notes.
    value=value.split(';')[0]
    return 'Nguồn · Khóa luận, '+value if not value.startswith('Khóa luận') else 'Nguồn · '+value

def footer(sl,row):
    text(sl,source_label(row),42,674,1125,31,13,MUTED)
    text(sl,f"{row['n']:02}",1204,674,36,24,14,MUTED)

def fit_image(sl, path, x,y,w,h):
    im=Image.open(path)
    iw,ih=im.size
    ratio=min(w/iw,h/ih)
    width,height=iw*ratio,ih*ratio
    sl.shapes.add_picture(str(path),round((x+(w-width)/2)*EMU),round((y+(h-height)/2)*EMU),round(width*EMU),round(height*EMU))

def equation_slide(sl,row):
    assets=sorted((ROOT/'assets').glob(f"eq-{row['n']:02}-*.png"))
    count=len(assets)
    eq_h=85 if count==1 else 140 if count==2 else 180
    rectangle(sl,42,270,1196,eq_h,PALE)
    each=(eq_h-16)/max(1,count)
    for i,asset in enumerate(assets):
        fit_image(sl,asset,64,278+i*each,1152,each-3)
    cols(sl,row['blocks'],270+eq_h+25,642-(270+eq_h+25),False,24)

def code_slide(sl,row):
    code=row['code']
    rectangle(sl,42,272,774,346,PALE)
    size=24
    while max(measure(line,size,False,True) for line in code.split('\n'))>730 or len(code.split('\n'))*size*1.2>305:
        size-=1
    text(sl,code,62,292,734,310,size,INK,False,True)
    for i,b in enumerate(row['blocks'][:2]):
        block(sl,b,856,278+i*177,378,166,23)
    if len(row['blocks'])>2:
        b=row['blocks'][2]
        text(sl,b['heading']+' · '+b['body'],42,634,1196,36,19,MUTED)

def native_table(sl,row,shape):
    shape.left=42*EMU
    shape.top=269*EMU
    shape.width=1196*EMU
    shape.height=345*EMU
    table=shape.table
    widths=[2.65]+[1]*(len(table.columns)-1)
    if len(table.columns)==4: widths=[1.4,1,0.7,1]
    for c,width in zip(table.columns,widths):c.width=round(1196*width/sum(widths)*EMU)
    for i,r in enumerate(table.rows):
        r.height=round(345/len(table.rows)*EMU)
        for j,cell in enumerate(r.cells):
            cell.margin_top=cell.margin_bottom=round(3*EMU)
            cell.margin_left=cell.margin_right=round(8*EMU)
            cell.vertical_anchor=MSO_ANCHOR.MIDDLE
            cell.fill.solid();cell.fill.fore_color.rgb=rgb(PALE if i==0 else 'F6F8FA' if i%2==0 else 'FFFFFF')
            for p in cell.text_frame.paragraphs:
                p.font.name=FONT;p.font.size=Pt(16.5);p.font.bold=i==0;p.font.color.rgb=rgb(BLUE if i==0 else INK)
                p.alignment=PP_ALIGN.LEFT if j==0 else PP_ALIGN.CENTER
                for run in p.runs:run.font.name=FONT;run.font.size=Pt(16.5);run.font.bold=i==0
    label=' '.join(b['body'] for b in row['blocks'])
    text(sl,label,42,625,1196,44,18,MUTED)

def native_chart(sl,row,shape):
    shape.left=42*EMU;shape.top=274*EMU;shape.width=830*EMU;shape.height=352*EMU
    chart=shape.chart
    for attr in ['category_axis','value_axis']:
        try:
            axis=getattr(chart,attr);axis.tick_labels.font.name=FONT;axis.tick_labels.font.size=Pt(13.5)
            if axis.has_title:
                for p in axis.axis_title.text_frame.paragraphs:
                    p.font.name=FONT;p.font.size=Pt(13.5)
                    for run in p.runs:run.font.name=FONT
        except ValueError:pass
    for i,b in enumerate(row['blocks'][:2]):block(sl,b,917,283+i*181,318,173,23)
    if len(row['blocks'])>2:text(sl,row['blocks'][2]['body'],42,635,1196,34,19,MUTED)

def process(sl,blocks):
    width=(1196-48*(len(blocks)-1))/len(blocks)
    for i,b in enumerate(blocks):
        x=42+i*(width+48)
        text(sl,f'{i+1:02}',x,278,width,34,20,MUTED)
        rectangle(sl,x,326,width,3,BLUE)
        block(sl,b,x,359,width,254,26)
        if i<len(blocks)-1:text(sl,'→',x+width+7,405,38,50,32,MUTED)

def architecture(sl,row):
    rectangle(sl,350,270,580,70,PALE)
    text(sl,'Graphword và các lần xuất hiện',370,289,540,40,28,BLUE,True,align=PP_ALIGN.CENTER)
    for x1,x2 in [(520,330),(760,950)]:
        arrow=sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,x1*EMU,342*EMU,x2*EMU,390*EMU)
        arrow.line.color.rgb=rgb(BLUE);arrow.line.width=Pt(1.4)
        tail=OxmlElement('a:tailEnd');tail.set('type','triangle');arrow._element.spPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}ln').append(tail)
    for i,(title,steps,output) in enumerate([
        ('TSSC · phân cụm chính','Đếm theo đoạn → TF-IDF → đồ thị → tọa độ phổ','Mỗi clip nhận một mã cụm'),
        ('TriG-LDA · mở rộng chủ đề','Đếm toàn clip + ba đoạn → MAP có điều chuẩn','Phân phối clip–chủ đề và chủ đề–từ')]):
        x=42+615*i;rectangle(sl,x,403,580,211,PALE)
        text(sl,title,x+20,424,540,45,29,BLUE,True)
        text(sl,steps,x+20,481,540,70,25)
        text(sl,output,x+20,565,540,40,23,MUTED)

def clean_xml_fonts(path):
    with zipfile.ZipFile(path) as z:parts={n:z.read(n) for n in z.namelist()}
    for name,data in list(parts.items()):
        if name.endswith('.xml') and name.startswith('ppt/'):
            root=etree.fromstring(data)
            for el in root.xpath('//*[@typeface]'):
                family=el.get('typeface')
                if family not in ('Arial','Consolas','Cambria Math'):
                    el.set('typeface','Arial')
            ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
            supers='⁰¹²³⁴⁵⁶⁷⁸⁹⁻ᐟ';subs='₀₁₂₃₄₅₆₇₈₉'
            sup_map=str.maketrans(supers,'0123456789-/')
            sub_map=str.maketrans(subs,'0123456789')
            for run in list(root.findall('.//a:r',ns)):
                node=run.find('a:t',ns)
                if node is None or not node.text:continue
                value=node.text.replace('⌈','ceil(').replace('⌉',')')
                if not any(c in supers+subs for c in value):
                    node.text=value;continue
                groups=re.findall('['+supers+']+|['+subs+']+|[^'+supers+subs+']+',value)
                parent=run.getparent();at=parent.index(run)
                for i,group in enumerate(groups):
                    new=copy.deepcopy(run);t=new.find('a:t',ns)
                    if group[0] in supers+subs:
                        rpr=new.find('a:rPr',ns)
                        if rpr is None:rpr=OxmlElement('a:rPr');new.insert(0,rpr)
                        default=parent.find('a:pPr/a:defRPr',ns)
                        sz=int(rpr.get('sz') or (default.get('sz') if default is not None else 1800))
                        rpr.set('sz',str(round(sz*.72)));rpr.set('baseline','30000' if group[0] in supers else '-25000')
                        t.text=group.translate(sup_map if group[0] in supers else sub_map)
                    else:t.text=group
                    parent.insert(at+i,new)
                parent.remove(run)
            parts[name]=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in parts.items():z.writestr(name,data)

content=json.loads((ROOT/'content_polished.json').read_text(encoding='utf8'))
outline=json.loads((ROOT.parent/'khung_nha_thich_nghi/slides.json').read_text(encoding='utf8'))
prs=Presentation(INPUT)
prs.core_properties.title=content[0]['title']
prs.core_properties.author=''
prs.core_properties.last_modified_by=''
prs.core_properties.comments=''
assert len(prs.slides)==len(content)==52
spec=importlib.util.spec_from_file_location('native_visuals',ROOT/'visuals.py')
visuals=importlib.util.module_from_spec(spec);spec.loader.exec_module(visuals)
for row,sl in zip(content,prs.slides):
    current_n=row['n']
    kept=[]
    for sh in list(sl.shapes):
        if sh.has_chart or sh.has_table:
            kept.append(sh)
        else:
            el=sh._element;el.getparent().remove(el)
    sl.background.fill.solid();sl.background.fill.fore_color.rgb=rgb(PALE if row['n'] in (1,52) else 'FFFFFF')
    sl.notes_slide.notes_text_frame.text=row.get('notes','')+'\n\nNguồn\n'+row['source']
    if row['n']==1:
        rectangle(sl,42,39,1196,1.5,LINE)
        text(sl,'Nghiên cứu kỹ thuật tự học không giám sát\nđể phân tích hành vi con người',42,162,1196,210,53,INK,True)
        text(sl,'Học cấu trúc hành vi để hướng tới nhà thông minh tự thích nghi',42,460,1120,95,30,BLUE)
        continue
    heading(sl,row);footer(sl,row)
    if row['n']==2:
        agenda=[('01','Bài toán và yêu cầu tự học','03–08'),('02','Các hướng nghiên cứu và lựa chọn phương án','09–24'),('03','Phương pháp và hiện thực','25–39'),('04','Thực nghiệm và thảo luận','40–49'),('05','Kết luận và phát triển','50–52')]
        for i,(n,title,rg) in enumerate(agenda):
            y=280+i*64;text(sl,n,42,y,65,42,24,MUTED);text(sl,title,132,y,865,46,28);text(sl,rg,1080,y,155,42,26,BLUE)
    elif kept:
        for sh in kept:
            if sh.has_table:native_table(sl,row,sh)
            elif sh.has_chart:native_chart(sl,row,sh)
    elif visuals.draw_visual(sl,current_n):
        if current_n==32:
            for sh in list(sl.shapes):
                if sh.has_text_frame and sh.text.startswith('Y = D'):
                    el=sh._element;el.getparent().remove(el)
            fit_image(sl,ROOT/'assets/spectral_y.png',714,260,320,47)
            text(sl,'1–4 · tọa độ gần trùng',835,349,350,36,21,BLUE)
            text(sl,'5–8 · tọa độ gần trùng',835,493,350,36,21,TEAL)
    elif row['n']==25:
        architecture(sl,row)
    elif row['n']==42:
        cols(sl,row['blocks'],cards=True,size=24)
    elif row.get('code'):
        code_slide(sl,row)
    elif row.get('equations'):
        equation_slide(sl,row)
    elif row['kind']=='flow':
        process(sl,row['blocks'])
    else:
        cols(sl,row['blocks'],cards=len(row['blocks'])==3,size=25)
OUTPUT.parent.mkdir(exist_ok=True)
prs.save(OUTPUT)
clean_xml_fonts(OUTPUT)
(ROOT/'layout_log.json').write_text(json.dumps(layout_log,ensure_ascii=False,indent=2),encoding='utf8')
print('Saved',OUTPUT,'slides',len(content),'layout checks',len(layout_log))
