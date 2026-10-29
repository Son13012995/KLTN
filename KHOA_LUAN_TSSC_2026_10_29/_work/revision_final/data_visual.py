"""Slide 26. Measured joint and object trajectories in Leeds Kitchen clip vid12."""
import json
from pathlib import Path

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt

PX = 9525
INK, BLUE, TEAL = '192D40', '335E7C', '367C79'
MUTED, RULE, AMBER = '506579', 'CAD7E1', 'B66A27'
BONES = [
    ('head','neck'), ('neck','torso'),
    ('neck','left_shoulder'), ('left_shoulder','left_elbow'), ('left_elbow','left_hand'),
    ('neck','right_shoulder'), ('right_shoulder','right_elbow'), ('right_elbow','right_hand'),
    ('torso','left_hip'), ('left_hip','left_knee'), ('left_knee','left_foot'),
    ('torso','right_hip'), ('right_hip','right_knee'), ('right_knee','right_foot'),
]


def label(sl, txt, x, y, w, h, size, color=INK, bold=False, center=False):
    box = sl.shapes.add_textbox(*[round(a*PX) for a in (x,y,w,h)])
    tf=box.text_frame
    tf.margin_top=tf.margin_bottom=tf.margin_left=tf.margin_right=0
    tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    tf.word_wrap=False
    for i,st in enumerate(txt.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text=st
        p.font.name='Arial'
        p.font.size=Pt(.75*size)
        p.font.bold=bold
        p.font.color.rgb=RGBColor.from_string(color)
        p.space_after=p.space_before=Pt(0)
        p.alignment=PP_ALIGN.CENTER if center else PP_ALIGN.LEFT


def line(sl,x,y,xx,yy,col,width=1.3,dashed=False):
    s=sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,*[round(a*PX) for a in (x,y,xx,yy)])
    s.line.color.rgb=RGBColor.from_string(col)
    s.line.width=Pt(width)
    if dashed:
        s.line.dash_style=MSO_LINE_DASH_STYLE.DASH


def mark(sl,x,y,diam,col,kind=MSO_SHAPE.OVAL):
    s=sl.shapes.add_shape(kind,*[round(v*PX) for v in (x-diam/2,y-diam/2,diam,diam)])
    s.line.fill.background()
    s.fill.solid()
    s.fill.fore_color.rgb=RGBColor.from_string(col)


def build(sl):
    data=json.loads(Path(__file__).with_name('vid12_projection.json').read_text(encoding='utf-8'))
    values=data['hand_object_distance_m']
    label(sl,'Tư thế người trong clip vid12',47,143,640,38,27,BLUE,True)
    label(sl,'Khoảng cách tay phải – tâm số 13',719,143,518,38,27,BLUE,True)
    line(sl,688,149,688,476,RULE,1)
    mark(sl,56,204,12,TEAL)
    label(sl,'Tay phải',70,187,120,34,20,MUTED)
    mark(sl,203,204,15,AMBER,MSO_SHAPE.DIAMOND)
    label(sl,'Tâm vật thể số 13',218,187,212,34,20,MUTED)
    for j,entry in enumerate(data['frames']):
        c=132+j*201
        pts={k:(c+v[0]*128,333-v[1]*128) for k,v in entry['points'].items()}
        for a,b in BONES:
            color=TEAL if a in ('right_shoulder','right_elbow') else '708599'
            line(sl,*pts[a],*pts[b],color,3)
        line(sl,*pts['right_hand'],*pts['object'],AMBER,1,True)
        for k,xy in pts.items():
            if k not in ('right_hand','object'):
                mark(sl,*xy,12 if k=='head' else 5.5,'708599')
        mark(sl,*pts['right_hand'],13,TEAL)
        mark(sl,*pts['object'],15,AMBER,MSO_SHAPE.DIAMOND)
        label(sl,f"Khung {entry['frame']}",c-71,440,150,31,20,INK,True,True)
    left,top,width,height=782,232,420,164
    def xpos(i): return left+width*i/(len(values)-1)
    def ypos(d): return top+height*(1-d/.8)
    label(sl,'Mét',730,190,80,30,19,MUTED)
    for v,txt in ((0,'0'),(.25,'0,25'),(.5,'0,50'),(.75,'0,75')):
        yy=ypos(v)
        label(sl,txt,720,yy-12,54,24,17,MUTED,center=True)
        line(sl,left,yy,left+width,yy,RULE,.8)
    line(sl,left,top,left,top+height,MUTED,1)
    line(sl,left,top+height,left+width,top+height,MUTED,1)
    # A single editable freeform follows all 179 source observations.
    points=[(int(xpos(i)*100),int(ypos(v)*100)) for i,v in enumerate(values)]
    curve=sl.shapes.build_freeform(*points[0],scale=PX/100)
    curve.add_line_segments(points[1:],close=False)
    s=curve.convert_to_shape()
    s.fill.background()
    s.line.color.rgb=RGBColor.from_string(TEAL)
    s.line.width=Pt(2.1)
    for entry in data['frames']:
        i=entry['frame']-1
        x,y=xpos(i),ypos(values[i])
        mark(sl,x,y,9,AMBER)
        line(sl,x,top+height,x,top+height+5,MUTED,.8)
        label(sl,str(i+1),x-19,402,38,27,17,MUTED,center=True)
    label(sl,'179',left+width-14,402,41,27,17,MUTED,center=True)
    label(sl,'Khung hình',887,435,204,31,19,MUTED,center=True)
    line(sl,47,487,1229,487,RULE,1)
    label(sl,'Khoảng cách trong không gian ba chiều tăng từ 0,18 m ở khung 9 lên 0,54 m ở khung 54.',47,504,1183,39,24,INK,True)
    label(sl,'Thực nghiệm dùng 14 tâm vật thể học tự động. Ranh giới clip và số cụm K = 11 được cho trước.',47,550,1183,34,23,MUTED)
    label(sl,'Nguồn dữ liệu Leeds Activity, clip vid12 (179 khung hình). Tọa độ khớp được lọc trung vị qua 11 khung hình.',47,599,1190,30,19,MUTED)


def problem(sl):
    """Research question illustrated by the three lower panels of Duckworth Fig. 6.8."""
    label(sl,'Cùng một lớp hành vi tại khu vực máy in, quan sát từ ba góc nhìn của robot',47,142,1181,39,26,BLUE,True)
    for j,source_panel in enumerate([6,7,8]):
        x=47+398*j
        img=Path(__file__).with_name(f'leeds_fig68_{source_panel}.png')
        # Original panels, with the human pose overlay as published.
        sl.shapes.add_picture(str(img),round(x*PX),round(196*PX),width=round(384*PX),height=round(288*PX))
    label(sl,'Ảnh RGB có đánh dấu vị trí các khớp. Trích từ Hình 6.8 trong luận án của P. Duckworth (2017), tr. 120.',47,489,1182,29,18,MUTED)
    line(sl,47,529,1228,529,RULE,1)
    label(sl,'Đầu vào',47,542,360,31,23,BLUE,True)
    label(sl,'Clip đã có ranh giới.\nSố cụm K = 11.',47,577,366,62,22)
    label(sl,'Bước học',444,542,360,31,23,BLUE,True)
    label(sl,'Nhóm các clip theo tương tác\nngười–vật thể, không dùng nhãn.',444,577,380,62,22)
    label(sl,'Câu hỏi nghiên cứu',842,542,390,31,23,BLUE,True)
    label(sl,'Thời điểm xuất hiện của tương tác\nảnh hưởng thế nào đến phân nhóm?',842,577,390,62,22)
