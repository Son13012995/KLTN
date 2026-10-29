"""Editable explanatory figures for the thesis slides, in a 1280×720 canvas.

Only slide bodies are drawn here. Titles, leads, citations and notes belong to
the deck builder. Numerical toy examples are visibly labelled as illustrations.
"""
from math import cos, sin, pi

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt


INK = "192D40"
BLUE = "335E7C"
PALE = "EDF3F8"
TEAL = "518B8A"
MUTED = "60778A"
LINE = "C5D3DE"
AMBER = "A8743D"
WHITE = "FFFFFF"
EMU = 9525


def _rgb(value):
    return RGBColor.from_string(value)


def _px(value):
    return int(round(value * EMU))


def _rect(slide, x, y, w, h, fill=PALE, stroke=None, radius=False):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(kind, _px(x), _px(y), _px(w), _px(h))
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = _rgb(fill)
    else:
        sh.fill.background()
    if stroke:
        sh.line.color.rgb = _rgb(stroke)
        sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    return sh


def _text(slide, value, x, y, w, h, size=25, color=INK, bold=False,
          align=PP_ALIGN.LEFT):
    sh = slide.shapes.add_textbox(_px(x), _px(y), _px(w), _px(h))
    tf = sh.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(value.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_after = Pt(2)
        for run in p.runs:
            run.font.name = "Arial"
            run.font.size = Pt(size * .75)
            run.font.bold = bold
            run.font.color.rgb = _rgb(color)
    return sh


def _line(slide, x1, y1, x2, y2, color=LINE, width=1.8, arrow=False):
    sh = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, _px(x1), _px(y1), _px(x2), _px(y2))
    sh.line.color.rgb = _rgb(color)
    sh.line.width = Pt(width * .75)
    if arrow:
        end = OxmlElement("a:tailEnd")
        end.set("type", "triangle")
        end.set("w", "med")
        end.set("len", "med")
        sh.line._get_or_add_ln().append(end)
    return sh


def _dot(slide, x, y, r=7, fill=BLUE, stroke=None):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, _px(x-r), _px(y-r), _px(2*r), _px(2*r))
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = _rgb(fill)
    else:
        sh.fill.background()
    if stroke:
        sh.line.color.rgb = _rgb(stroke)
        sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    return sh


def _pill(slide, label, x, y, w, color=BLUE):
    _rect(slide, x, y, w, 43, fill=PALE, stroke=LINE)
    _text(slide, label, x+8, y+8, w-16, 29, 22, color, True, PP_ALIGN.CENTER)


def _room(slide, x, y, w, h, occupied=False, on=False):
    """A small line illustration with a desk, person, lamp and air conditioner."""
    _rect(slide, x, y, w, h, fill=WHITE, stroke=LINE)
    _rect(slide, x+w-135, y+20, 106, 34, fill=PALE, stroke=BLUE)
    for k in range(4):
        _line(slide, x+w-119+20*k, y+43, x+w-107+20*k, y+43, BLUE, 1)
    _text(slide, "Điều hòa", x+w-140, y+64, 120, 30, 17, MUTED)
    # Desk and computer are recognizable pieces of the domestic scene.
    _line(slide, x+51, y+h-69, x+200, y+h-69, BLUE, 2)
    _line(slide, x+65, y+h-69, x+65, y+h-20, BLUE, 2)
    _line(slide, x+186, y+h-69, x+186, y+h-20, BLUE, 2)
    _rect(slide, x+91, y+h-126, 82, 52, fill=PALE, stroke=BLUE)
    _line(slide, x+132, y+h-74, x+132, y+h-69, BLUE, 2)
    # A simple ceiling lamp, its state encoded by fill and a direct label.
    _line(slide, x+49, y+3, x+49, y+36, BLUE, 2)
    _dot(slide, x+49, y+52, 16, TEAL if on else WHITE, BLUE)
    _text(slide, "Đèn bật" if on else "Đèn tắt", x+8, y+77, 90, 26, 17, MUTED)
    if occupied:
        _dot(slide, x+235, y+h-126, 15, fill=TEAL)
        _line(slide, x+235, y+h-109, x+235, y+h-62, TEAL, 4)
        _line(slide, x+235, y+h-96, x+185, y+h-83, TEAL, 4)
        _line(slide, x+235, y+h-62, x+268, y+h-21, TEAL, 4)
        _line(slide, x+235, y+h-62, x+213, y+h-21, TEAL, 4)


def _home_schedule(slide):
    _text(slide, "Một quy tắc đã cài", 42, 263, 520, 40, 26, BLUE, True)
    _room(slide, 42, 314, 510, 230, occupied=False, on=False)
    _text(slide, "Sau giờ cả nhà đi làm", 70, 559, 450, 40, 26, BLUE, True)
    _rect(slide, 616, 314, 622, 230, PALE)
    _text(slide, "Nếu đến giờ đã đặt", 648, 344, 555, 40, 28, BLUE, True)
    _text(slide, "→ Tắt đèn và điều hòa", 648, 407, 555, 48, 31)
    _text(slide, "Gia đình bớt một việc lặp lại mỗi ngày.", 648, 482, 555, 45, 25)
    _text(slide, "Tình huống minh họa", 1010, 600, 228, 28, 18, MUTED)


def _home_change(slide):
    _text(slide, "Cả nhà đến cơ quan", 42, 264, 550, 42, 27, BLUE, True)
    _text(slide, "Một người làm việc tại nhà", 682, 264, 556, 42, 27, BLUE, True)
    _room(slide, 42, 319, 555, 228, occupied=False, on=False)
    _room(slide, 682, 319, 556, 228, occupied=True, on=False)
    _line(slide, 612, 430, 663, 430, BLUE, 2, arrow=True)
    _text(slide, "Lịch tắt thiết bị vẫn phù hợp", 62, 566, 515, 53, 25)
    _text(slide, "Thiết bị tắt khi người ở vẫn cần dùng", 702, 566, 515, 58, 25, AMBER)
    _text(slide, "Tình huống minh họa", 1010, 621, 228, 24, 17, MUTED)


def _learning_service(slide):
    labels = ["Khám phá mẫu", "Nhận biết thay đổi", "Điều chỉnh phục vụ"]
    subs = ["Các sinh hoạt lặp lại", "Kiểu sinh hoạt mới xuất hiện", "Cấu hình phù hợp với người ở"]
    for i, (lab, sub) in enumerate(zip(labels, subs)):
        x = 42+412*i
        _rect(slide, x, 287, 372, 252, PALE)
        _text(slide, lab, x+22, 306, 328, 40, 28, BLUE, True)
        if i == 0:
            for j, (dx, dy) in enumerate([(0,0),(25,15),(13,36),(95,5),(116,28),(92,46)]):
                _dot(slide, x+114+dx, 380+dy, 9, BLUE if j<3 else TEAL)
        elif i == 1:
            for j in range(5):
                _dot(slide, x+65+j*43, 397, 9, BLUE if j<3 else TEAL)
            _line(slide, x+32, 433, x+322, 433, MUTED, 1, arrow=True)
            _text(slide, "quan sát bổ sung", x+75, 443, 230, 28, 19, MUTED)
        else:
            _pill(slide, "Mẫu đã học", x+71, 367, 230)
            _line(slide, x+186, 414, x+186, 445, BLUE, 2, arrow=True)
            _text(slide, "Đèn · điều hòa", x+71, 457, 230, 36, 26, TEAL, True, PP_ALIGN.CENTER)
        _text(slide, sub, x+22, 553, 328, 55, 24)
        if i<2:
            _line(slide, x+379, 410, x+405, 410, BLUE, 2, arrow=True)
    _text(slide, "Chuỗi chức năng hướng tới dịch vụ tự thích nghi", 42, 618, 1180, 28, 20, MUTED)


def _qsr_graphlet(slide):
    # Symbols illustrate the representation stages, not a measured trajectory.
    xs = [42, 456, 870]
    for x, title in zip(xs, ["Tương tác quan sát", "Quan hệ định tính", "Cấu trúc cục bộ"]):
        _text(slide, title, x, 266, 367, 42, 26, BLUE, True)
    _rect(slide, 73, 369, 60, 90, WHITE, BLUE)
    _text(slide, "vật thể", 55, 478, 96, 30, 20, MUTED)
    for k,(cx,cy) in enumerate([(247,349),(166,412),(256,464)]):
        _dot(slide, cx, cy, 11, TEAL)
        _text(slide, str(k+1), cx+14, cy-14, 28, 28, 18, MUTED)
    _line(slide, 235, 357, 178, 401, TEAL, 2, arrow=True)
    _line(slide, 180, 421, 243, 456, TEAL, 2, arrow=True)
    _text(slide, "Bàn tay tiến gần rồi rời vật thể", 42, 537, 367, 65, 24)
    for j,label in enumerate(["xa", "gần", "xa"]):
        _pill(slide, label, 483+j*108, 382, 91, TEAL if j==1 else BLUE)
        if j<2:_line(slide, 576+j*108, 403, 588+j*108, 403, BLUE, 1, arrow=True)
    _text(slide, "Gộp các thời điểm có cùng quan hệ thành khoảng.", 456, 486, 367, 100, 24)
    for x,y,label in [(951,373,"q₁"),(1116,373,"q₂"),(1034,493,"q₃")]:
        _dot(slide,x,y,30,PALE,BLUE)
        _text(slide,label,x-25,y-18,50,35,25,BLUE,True,PP_ALIGN.CENTER)
    _line(slide, 982,373,1084,373,BLUE,2,arrow=True)
    _line(slide, 970,396,1016,468,BLUE,2)
    _line(slide,1097,396,1052,468,BLUE,2)
    _text(slide,"trước",1001,335,75,28,19,MUTED)
    _text(slide,"Các quan hệ và cấu trúc thời gian bên trong mẫu",870,548,367,60,23)
    _text(slide,"Minh họa các bước mã hóa",42,620,1196,27,18,MUTED)


def _word_histogram(slide):
    _text(slide,"Các lần xuất hiện",42,267,470,42,27,BLUE,True)
    sequence=["A","B","A","C","A","B"]
    for i,t in enumerate(sequence):
        x=42+i*81
        _rect(slide,x,361,66,68,PALE,LINE)
        _text(slide,t,x,377,66,40,30,BLUE,True,PP_ALIGN.CENTER)
    _line(slide,42,469,513,469,MUTED,1,arrow=True)
    _text(slide,"Một đoạn hoạt động",42,488,480,34,24)
    _line(slide,574,396,666,396,BLUE,2,arrow=True)
    _text(slide,"Histogram toàn đoạn",706,267,530,42,27,BLUE,True)
    for i,(label,value) in enumerate([('A',3),('B',2),('C',1)]):
        x=758+i*145;h=value*58
        _rect(slide,x,535-h,85,h,BLUE if i==0 else TEAL)
        _text(slide,str(value),x,499-h,85,30,25,INK,True,PP_ALIGN.CENTER)
        _text(slide,label,x,548,85,35,25,BLUE,True,PP_ALIGN.CENTER)
    _line(slide,717,535,1221,535,MUTED,1)
    _text(slide,"Ví dụ minh họa · A, B, C là định danh graphword",42,620,1196,28,20,MUTED)


def _topic_mixture(slide):
    _text(slide,"Đoạn X",42,267,410,42,29,BLUE,True)
    _text(slide,"Tỷ lệ chủ đề Θ",42,321,410,35,24,MUTED)
    _rect(slide,42,382,385,72,BLUE)
    _rect(slide,427,382,165,72,TEAL)
    _text(slide,"70% · chủ đề 1",56,402,357,35,27,WHITE,True,PP_ALIGN.CENTER)
    _text(slide,"30%",439,402,140,35,27,WHITE,True,PP_ALIGN.CENTER)
    _text(slide,"Một hoạt động có thể pha trộn nhiều mẫu tương tác.",42,492,550,80,27)
    _text(slide,"Mẫu quan hệ nổi bật Φ",689,267,549,42,29,BLUE,True)
    rows=[("Chủ đề 1",[.6,.3,.1],BLUE),("Chủ đề 2",[.1,.2,.7],TEAL)]
    for i,(lab,vals,color) in enumerate(rows):
        y=354+i*115;_text(slide,lab,689,y+12,147,40,24,color,True)
        x=858
        for v,name in zip(vals,['A','B','C']):
            ww=360*v
            _rect(slide,x,y,ww,49,color)
            _text(slide,name,x,y+11,ww,30,22,WHITE,True,PP_ALIGN.CENTER)
            x+=ww+2
    _text(slide,"Ví dụ giả định · các tỷ lệ dùng để giải thích hai ma trận",42,620,1196,28,20,MUTED)


def _same_counts(slide):
    for j,(lab,seq) in enumerate([("Đoạn P",['A','A','B','B']),("Đoạn Q",['B','B','A','A'])]):
        y=316+j*135;_text(slide,lab,42,y+15,145,40,28,BLUE,True)
        for i,t in enumerate(seq):
            x=211+i*105;_rect(slide,x,y,81,74,BLUE if t=='A' else TEAL)
            _text(slide,t,x,y+20,81,38,30,WHITE,True,PP_ALIGN.CENTER)
        _text(slide,"đầu",211,y-32,120,25,19,MUTED)
        _text(slide,"cuối",526,y-32,120,25,19,MUTED)
    _line(slide,656,410,734,410,BLUE,2,arrow=True)
    _rect(slide,780,316,458,241,PALE)
    _text(slide,"Cùng một histogram",805,338,408,44,28,BLUE,True)
    _text(slide,"A = 2        B = 2",805,410,408,48,34)
    _text(slide,"Vị trí của A và B khác nhau",805,485,408,55,25)
    _text(slide,"Ví dụ minh họa · chỉ thay vị trí, giữ nguyên số lần xuất hiện",42,620,1196,28,20,MUTED)


def _midpoint_segments(slide):
    x0,x1=254,1214;scale=(x1-x0)/12
    for i,lab in enumerate(["Đầu","Giữa","Cuối"]):
        x=x0+i*4*scale
        _rect(slide,x,280,4*scale,295,PALE if i!=1 else 'F5F8FA')
        _text(slide,lab,x,289,4*scale,35,25,BLUE,True,PP_ALIGN.CENTER)
    for k in [0,4,8,12]:
        x=x0+k*scale;_line(slide,x,328,x,574,LINE,1)
        _text(slide,str(k),x-20,581,40,25,19,MUTED,False,PP_ALIGN.CENTER)
    data=[('A',0,11,5.5,1),('B',2,5,3.5,0),('C',8,8,8,2)]
    for i,(lab,s,e,mid,r) in enumerate(data):
        y=361+i*82
        _text(slide,f'{lab}  [{s}, {e}]',42,y-16,196,36,25,BLUE,True)
        _line(slide,x0+s*scale,y,x0+e*scale,y,TEAL,4)
        _dot(slide,x0+mid*scale,y,9,BLUE)
        _text(slide,f't = {mid/12:.4f}'.replace('.',','),x0+mid*scale-66,y+16,145,30,21,BLUE)
    _text(slide,"A trải qua nhiều đoạn nhưng trung điểm quyết định một lần gán.",42,620,1196,28,22,MUTED)


def _local_graph(slide):
    coords=[(135,385),(210,357),(260,437),(170,495),(684,425),(862,400),(1040,526),(773,509)]
    edges=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3),(4,5),(4,6),(4,7),(5,6),(5,7),(6,7)]
    _text(slide,"Vùng quan sát dày",42,266,500,40,26,BLUE,True)
    _text(slide,"Vùng quan sát thưa",660,266,578,40,26,BLUE,True)
    for i,j in edges:
        a,b=coords[i],coords[j];_line(slide,*a,*b,LINE,2)
    for i,(x,y) in enumerate(coords):
        _dot(slide,x,y,12,BLUE if i<4 else TEAL)
    _dot(slide,135,385,60,None,BLUE)
    _dot(slide,684,425,120,None,TEAL)
    _text(slide,"σ nhỏ",311,381,160,37,27,BLUE,True)
    _text(slide,"σ lớn",1061,383,166,37,27,TEAL,True)
    _text(slide,"Khoảng cách được xét tương đối với mật độ quanh từng clip.",42,570,1196,42,27)
    _text(slide,"Minh họa thang đo cục bộ · các đỉnh là clip",42,620,1196,27,20,MUTED)


def _spectral(slide):
    import numpy as np
    # A fully specified toy graph permits an actual spectral embedding.
    w=np.zeros((8,8),dtype=float)
    for a in [range(4),range(4,8)]:
        for i in a:
            for j in a:
                if i!=j:w[i,j]=1
    w[3,4]=w[4,3]=.08
    degree=w.sum(1);inv=np.diag(1/np.sqrt(degree));lap=np.eye(8)-inv@w@inv
    _,u=np.linalg.eigh(lap);y=inv@u[:,:2]
    _text(slide,"Đồ thị W",42,264,320,42,26,BLUE,True)
    pos=[(105,369),(204,342),(244,430),(130,462),(425,371),(524,342),(563,430),(450,462)]
    for i in range(8):
        for j in range(i+1,8):
            if w[i,j]:_line(slide,*pos[i],*pos[j],LINE,2 if w[i,j]==1 else 1)
    for i,(x,z) in enumerate(pos):
        _dot(slide,x,z,15,BLUE if i<4 else TEAL)
        _text(slide,str(i+1),x-9,z-11,18,24,16,WHITE,True,PP_ALIGN.CENTER)
    _line(slide,604,409,675,409,BLUE,2,arrow=True)
    _text(slide,"Y = Dδ⁻¹ᐟ²U",714,264,524,42,28,BLUE,True)
    _line(slide,738,548,1201,548,MUTED,1)
    _line(slide,738,548,738,325,MUTED,1)
    # Plot the two eigen-coordinates. Small within-cluster differences are retained.
    xx=(y[:,0]-y[:,0].min())/(np.ptp(y[:,0])+1e-12)
    yy=(y[:,1]-y[:,1].min())/(np.ptp(y[:,1])+1e-12)
    for i in range(8):
        x,z=790+xx[i]*352,506-yy[i]*143
        _dot(slide,float(x),float(z),10,BLUE if i<4 else TEAL)
    _text(slide,"K-means trên các hàng tọa độ Y",714,574,524,40,24)
    _text(slide,"Ví dụ tính toán minh họa · 8 đỉnh, K = 2",42,620,1196,27,20,MUTED)


def _topic_outputs(slide):
    _text(slide,"Số đếm ghép của một clip",42,265,1196,40,26,BLUE,True)
    groups=[('Toàn clip C',[1,1,1]),('Đầu H₀',[0,1,0]),('Giữa H₁',[1,0,0]),('Cuối H₂',[0,0,1])]
    for i,(lab,vals) in enumerate(groups):
        x=42+i*307;_rect(slide,x,326,275,112,PALE)
        _text(slide,lab,x+12,339,251,34,25,BLUE,True)
        _text(slide,'   '.join(map(str,vals)),x+12,389,251,35,30,INK,False,PP_ALIGN.CENTER)
    _text(slide,"Từ vựng minh họa A, B, C · mỗi lần xuất hiện được đếm ở hai khối",42,454,1196,30,21,MUTED)
    for x,lab,desc in [(42,'Θ · clip–chủ đề','Một clip pha trộn những chủ đề nào?'),(658,'Φ · chủ đề–từ','Những graphword nào đặc trưng cho mỗi chủ đề?')]:
        _rect(slide,x,511,580,108,PALE)
        _text(slide,lab,x+20,526,540,35,27,BLUE,True)
        _text(slide,desc,x+20,577,540,40,24)


def _em_cycle(slide):
    stages=[('Bước E','Θ, Φ → số đếm kỳ vọng','n của clip–chủ đề và chủ đề–từ'),('Bước M','Số đếm → Φ và Θ mới','Θ cập nhật từng hàng với láng giềng cố định'),('Kiểm tra','Theo dõi J và Θ','Dừng khi hai tiêu chí giữ đủ số vòng liên tiếp')]
    for i,(title,main,sub) in enumerate(stages):
        x=42+i*412;_rect(slide,x,298,372,235,PALE)
        _text(slide,title,x+20,318,332,38,28,BLUE,True)
        _text(slide,main,x+20,384,332,60,28)
        _text(slide,sub,x+20,463,332,60,23,MUTED)
        if i<2:_line(slide,x+379,414,x+404,414,BLUE,2,arrow=True)
    _line(slide,1120,553,1120,586,TEAL,2)
    _line(slide,1120,586,178,586,TEAL,2)
    _line(slide,178,586,178,553,TEAL,2,arrow=True)
    _text(slide,"Tiếp tục lặp nếu chưa đạt ngưỡng dừng",356,599,616,36,24,TEAL,False,PP_ALIGN.CENTER)


_DRAWERS={3:_home_schedule,4:_home_change,6:_learning_service,
          18:_qsr_graphlet,19:_word_histogram,21:_topic_mixture,
          23:_same_counts,27:_midpoint_segments,30:_local_graph,
          32:_spectral,33:_topic_outputs,35:_em_cycle}


def draw_visual(slide, actualslideNumber):
    """Draw a native figure for a supported actual slide number.

    Returns True if it has drawn the entire body, so the caller can skip its
    generic columns. All text uses Arial and all elements remain editable.
    """
    fn=_DRAWERS.get(int(actualslideNumber))
    if fn is None:
        return False
    fn(slide)
    return True
