from pathlib import Path
import re, json, sys, html, hashlib

BUILD = Path(__file__).resolve().parent
OUT = BUILD.parent
sys.path.insert(0, str(BUILD / 'python_deps'))
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
    Spacer, PageBreak, Image, Table, TableStyle, Preformatted, KeepTogether)
from reportlab.platypus.tableofcontents import TableOfContents
import fitz
from PIL import Image as PILImage, ImageDraw
from script_tung_slide import LESSONS

NAME = 'SCRIPT_THUYET_TRINH_VA_GIAI_DAP'
FIG = OUT / 'script_hinh'
FIG.mkdir(exist_ok=True)
QA = BUILD / 'kiem_tra_script_moi'
QA.mkdir(exist_ok=True)
for name, filename in [('Arial','arial.ttf'),('ArialB','arialbd.ttf'),('ArialI','ariali.ttf'),('Code','consola.ttf')]:
    pdfmetrics.registerFont(TTFont(name, 'C:/Windows/Fonts/' + filename))
pdfmetrics.registerFontFamily('Arial', normal='Arial', bold='ArialB', italic='ArialI', boldItalic='ArialB')
INK = '#193C49'
TEAL = '#087F86'
ORANGE = '#C56A26'
BLUE = '#486FA3'
PALE = '#ECF6F6'

def figure(name, title, draw):
    temp = QA / (name + '.pdf')
    c = canvas.Canvas(str(temp), pagesize=(1000, 520))
    c.setFillColor(colors.HexColor('#F8FBFC')); c.rect(0,0,1000,520,fill=1,stroke=0)
    c.setFillColor(colors.HexColor(INK)); c.setFont('ArialB',25); c.drawString(35,475,title)
    draw(c)
    c.setFillColor(colors.HexColor('#526C77')); c.setFont('Arial',14)
    c.drawString(35,20,'Ví dụ và sơ đồ tự dựng để học hiểu; không phải số đo thực nghiệm.')
    c.save()
    with fitz.open(temp) as d:
        d[0].get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(FIG / (name+'.png'))

def box(c,x,y,w,h,title,body='',color=TEAL):
    c.setFillColor(colors.HexColor('#FFFFFF')); c.setStrokeColor(colors.HexColor(color))
    c.setLineWidth(2); c.roundRect(x,y,w,h,12,fill=1,stroke=1)
    st=ParagraphStyle('fig',fontName='ArialB',fontSize=20,leading=26,textColor=colors.HexColor(color),alignment=1)
    p=Paragraph(html.escape(title),st); _,ph=p.wrap(w-20,h); p.drawOn(c,x+10,y+h-ph-14)
    if body:
        st=ParagraphStyle('figbody',fontName='Arial',fontSize=18,leading=25,textColor=colors.HexColor(INK),alignment=1)
        p=Paragraph(html.escape(body).replace('\n','<br/>'),st); _,ph=p.wrap(w-24,h); p.drawOn(c,x+12,y+h-ph-60)

def arrow(c,x1,y1,x2,y2,color=TEAL):
    from math import atan2, cos, sin, pi
    c.setStrokeColor(colors.HexColor(color)); c.setFillColor(colors.HexColor(color)); c.setLineWidth(3)
    c.line(x1,y1,x2,y2)
    a=atan2(y2-y1,x2-x1)
    p=c.beginPath();p.moveTo(x2,y2)
    p.lineTo(x2-12*cos(a-pi/6),y2-12*sin(a-pi/6));p.lineTo(x2-12*cos(a+pi/6),y2-12*sin(a+pi/6));p.close()
    c.drawPath(p,fill=1,stroke=0)

def label(c,x,y,text,size=18,color=INK):
    c.setFillColor(colors.HexColor(color)); c.setFont('Arial',size); c.drawString(x,y,text)

def make_figures():
    def f1(c):
        box(c,35,225,275,180,'Lịch ghé địa điểm','Nhà → Cơ quan → Siêu thị\nTìm các lịch ghé lặp')
        box(c,362,225,275,180,'Log thiết bị','Đèn bật → Ấm bật → Ấm tắt\nTìm chuỗi và khoảng lặp')
        box(c,690,225,275,180,'Quan sát robot','Tay, cốc, vòi nước\nHọc nhóm hoặc dự báo')
        for x in (172,500,827): arrow(c,x,220,x,168)
        box(c,150,65,700,100,'Câu hỏi chung','Biểu diễn quan sát ra sao và kiểm tra bằng chứng thế nào?',BLUE)
    figure('01_ban_do','Từ câu hỏi cụ thể đến câu hỏi nghiên cứu',f1)
    def f2(c):
        box(c,35,100,280,320,'Một lần dừng','Ở lại trong một vùng\nđủ lâu theo thiết lập\n\nLần ghé thứ Hai')
        arrow(c,325,260,395,260)
        box(c,410,100,550,320,'Nhiều lần dừng → cấu trúc địa điểm','Các đám chấm gần nhau qua nhiều ngày')
        for xx,yy in [(485,220),(505,235),(520,210),(495,195),(530,240),(730,210),(752,225),(776,205),(755,185)]:
            c.setFillColor(colors.HexColor(TEAL if xx<600 else BLUE));c.circle(xx,yy,7,fill=1,stroke=0)
        c.setFillColor(colors.HexColor(ORANGE));c.circle(640,175,6,fill=1,stroke=0)
        label(c,455,140,'Địa điểm 1');label(c,715,140,'Địa điểm 2')
    figure('02_optics','Hai bước: phát hiện dừng rồi gom các lần dừng',f2)
    def f3(c):
        data=[(35,'{A}','3 ngày','Không đóng:\nthêm B vẫn 3 ngày',ORANGE),
              (362,'{A, B}','3 ngày','Đóng; chưa tối đại:\nthêm C còn 2 ngày',TEAL),
              (690,'{A, B, C}','2 ngày','Đóng và tối đại\ntrong ví dụ này',BLUE)]
        for x,t,n,b,co in data: box(c,x,135,275,250,t,n+'\n\n'+b,co)
        arrow(c,315,260,350,260);arrow(c,645,260,678,260)
        label(c,160,70,'Ngưỡng thường xuyên: ít nhất 2 trong 4 ngày',22)
    figure('03_closed','Cùng tần suất khác với còn đạt ngưỡng',f3)
    def f4(c):
        box(c,35,280,275,130,'Log sự kiện','A → B → C → A → B → C')
        arrow(c,320,345,350,345)
        box(c,365,280,275,130,'Quét cặp liền nhau','A→B, B→C, C→A, ...')
        arrow(c,650,345,680,345)
        box(c,695,280,270,130,'Bảng tra cứu','Mã cặp, số lần, vị trí')
        arrow(c,830,265,830,215)
        box(c,365,65,600,145,'Mở rộng mẫu đủ điều kiện','A→B được thử nối C thành A→B→C\nKiểm tra mức lặp và quy luật thời gian',BLUE)
        label(c,45,175,'A = đèn bật');label(c,45,140,'B = ấm bật');label(c,45,105,'C = ấm tắt')
    figure('04_fpam','FPAM: nhớ các vị trí để thử chuỗi dài hơn',f4)
    def f5(c):
        for yy,day in [(330,'Ngày 1'),(175,'Ngày 2')]:
            label(c,40,yy,day,22);arrow(c,180,yy,925,yy,BLUE)
            c.setFillColor(colors.HexColor(TEAL));c.roundRect(280,yy-15,170,30,6,fill=1,stroke=0)
            label(c,270,yy+40,'07:00');label(c,425,yy+40,'07:10')
        label(c,270,405,'Giờ bắt đầu');label(c,295,265,'Thời lượng: 10 phút',20)
        arrow(c,230,325,230,185,ORANGE)
        label(c,500,235,'Khoảng lặp giữa hai lần bắt đầu: 24 giờ',20)
        label(c,270,90,'Có hai lần chỉ gợi ý khoảng lặp; cần thêm bằng chứng về chu kỳ.',18)
    figure('05_thoi_gian','Ba loại thông tin thời gian cần phân biệt',f5)
    def f6(c):
        box(c,35,255,250,140,'Khoảng 1','Tay xa cốc')
        box(c,375,255,250,140,'Khoảng 2','Tay gần cốc')
        arrow(c,292,325,366,325)
        label(c,292,365,'tiếp giáp',17)
        label(c,55,215,'Hai nút và cạnh: một mẫu đồ thị minh họa',20)
        box(c,45,65,580,115,'Cấu trúc trên → một mã g1','Cặp thực thể tay–cốc được giữ trong mẫu',BLUE)
        label(c,700,410,'Đếm trong clip',21)
        label(c,700,380,'g1, g2, g3',18)
        for j,n in enumerate([3,1,2]):
            x=710+j*80
            c.setFillColor(colors.HexColor([TEAL,BLUE,ORANGE][j]));c.rect(x,160,45,n*53,fill=1,stroke=0)
            label(c,x+15,170+n*53,str(n),20)
            label(c,x+10,130,'g'+str(j+1),18)
        c.setStrokeColor(colors.HexColor(INK));c.line(690,160,955,160)
        label(c,725,80,'[3, 1, 2]',26,BLUE)
    figure('06_graphlet','Một mẫu cục bộ khác với bảng đếm toàn clip',f6)
    def f7(c):
        box(c,35,270,270,140,'Bảng đổi trọng số','Clip × graphword\nVí dụ dùng TF-IDF')
        arrow(c,315,340,375,340)
        box(c,390,270,180,140,'LSA / SVD','Phân rã\nđại số')
        arrow(c,580,340,640,340)
        box(c,655,270,310,140,'Tọa độ ít chiều','Có thể âm hoặc dương\nkhông phải xác suất')
        box(c,35,70,270,140,'Bảng số đếm nguyên','Mỗi lần xuất hiện\nlà một token',BLUE)
        arrow(c,315,140,375,140,BLUE)
        box(c,390,70,180,140,'LDA','Mô hình\nxác suất',BLUE)
        arrow(c,580,140,640,140,BLUE)
        box(c,655,70,310,140,'Các bảng phân phối','Clip → tỷ lệ chủ đề\nChủ đề → tỷ lệ mẫu',BLUE)
    figure('07_lsa_lda','Cùng tìm cấu trúc ẩn; đầu ra có ý nghĩa khác nhau',f7)
    def f8(c):
        box(c,35,255,450,160,'Độ thuần','Mỗi cụm ít trộn các nhãn hoạt động\nMột clip / cụm có thể rất thuần')
        box(c,515,255,450,160,'Độ đầy đủ','Các clip cùng nhãn được gom cùng nhau\nMột clip / cụm dễ làm vỡ nhóm',BLUE)
        label(c,220,210,'V-measure cân bằng cả hai yêu cầu',23)
        for i in range(5):
            co=ORANGE if i==4 else TEAL
            box(c,45+i*190,75,170,95,'Ngày '+str(i+1),'Giữ riêng' if i==4 else 'Học mô hình',co)
        label(c,70,48,'Lặp năm lượt: mỗi ngày được giữ riêng một lần.',17)
    figure('08_danh_gia','Đo cấu trúc nhóm và kiểm tra ngày chưa dùng để học',f8)
    def f9(c):
        for i,t in enumerate(['Đầu','Giữa','Cuối']): box(c,55+300*i,300,280,110,t,'Ba phần theo tỷ lệ thời gian')
        label(c,60,255,'Căn chuỗi với tốc độ khác nhau (ý tưởng DTW):',21)
        for x,t in [(90,'gần'),(280,'chạm'),(470,'rời')]:label(c,x,210,t,22,TEAL)
        for x,t in [(65,'gần'),(155,'gần'),(280,'chạm'),(470,'rời')]:label(c,x,155,t,22,BLUE)
        for x1,x2 in [(107,82),(107,172),(300,300),(485,485)]:
            c.setStrokeColor(colors.HexColor('#A3BCC4'));c.setLineWidth(1.8);c.line(x1,200,x2,178)
        box(c,55,55,890,80,'Thích nghi: chỉ thêm ranh giới khi lợi ích đủ bù mức phạt','')
        label(c,600,195,'Giữ thứ tự, cho phép co giãn',18)
    figure('09_thoi_gian_chuoi','Ba lựa chọn giữ cấu trúc thời gian',f9)
    def f10(c):
        box(c,40,290,420,120,'Dự đoán p','[0,7; 0,2; 0,1]')
        box(c,540,290,420,120,'Vùng thật: vùng 1','[1; 0; 0]',BLUE)
        label(c,110,230,'Brier = (0,7 - 1)² + (0,2 - 0)² + (0,1 - 0)²',25)
        box(c,230,80,540,110,'= 0,09 + 0,04 + 0,01 = 0,14','Điểm thấp hơn là tốt hơn',ORANGE)
    figure('10_brier','Chấm xác suất bằng một phép tính có thể tự làm',f10)

EXTRA = '''
## Bảng ký hiệu dùng trong phụ lục công thức

Trong các công thức, Σ nghĩa là cộng các hạng theo chỉ số; j là vị trí ô; |D| là số phần tử của tập D; H là entropy, mức bất định. Với xác suất 0, hạng 0 log 0 được quy ước bằng 0. Dấu Δ chỉ chênh lệch. min/max chọn nhỏ/lớn nhất; floor làm tròn xuống; ceil làm tròn lên; sqrt là căn bậc hai; exp là hàm mũ cơ số e. I là ma trận đơn vị, chỉ có các ô chéo bằng 1. Số mũ -1/2 trên ma trận chéo trong công thức đồ thị nghĩa là lấy nghịch đảo căn bậc hai từng giá trị chéo hợp lệ.

Sigma (σ) trong đồ thị là thang khoảng cách ở quanh một điểm; lambda (λ) trong chia đoạn là hệ số phạt. Các ký hiệu giống chữ cái Hy Lạp không tự mang cùng ý nghĩa giữa mọi công thức; hãy đọc định nghĩa tại nơi dùng. Trong phép chia ba phần, s,e là vị trí bắt đầu và kết thúc lần xuất hiện; T là độ dài clip. Trong công thức phân đoạn, K là số đoạn, khác K số chủ đề ở LDA.

Prototype là mẫu đại diện mà một trạng thái giữ. Markov là cách mô hình hóa bước tiếp dựa trên trạng thái hiện tại theo giả định đã chọn. Minibatch là một nhóm nhỏ dữ liệu dùng trong một lần cập nhật. Refit là học lại. Prequential là dự báo trước, nhận kết quả rồi mới học thêm. Audit là bước đối chiếu kiểm chứng. Mask/mặt nạ là dấu chỉ ra những quan sát nào được phép đưa vào phép chấm. Làm trơn số đếm là bổ sung ảnh hưởng từ nguồn thống kê hoặc tiên nghiệm để tránh ước lượng cực đoan khi dữ liệu ít.

Các tên B1, C1, D1 là mã thí nghiệm của luận án; V1-V8 là mã phiên bản thử nghiệm của dự án. Chúng không phải tên thuật toán mới cần học thuộc. Mã LP, R, D, CL, AD, IN, CHECK dưới các slide dùng để tra nguồn ở cuối sách. Mã nguồn viết LDA/LSA trong danh mục tương ứng với tệp tái lập hai nhánh, không phải một khái niệm mới ngoài LDA/LSA đã học.

# Phần B. Hiểu và trình bày theo từng slide

Mỗi slide bắt đầu bằng ý cần nắm rồi mới đến lời gợi ý. Hãy kể ví dụ trước khi nhìn phần chi tiết. Đoạn “Chi tiết và số liệu để đối chiếu” giữ thông tin cấu hình và giới hạn bằng chứng của báo cáo gốc, dùng để tra khi cô hỏi sâu. Không cần đọc nguyên đoạn đó lúc trình bày.

**Bốn mức bằng chứng:** “Nguồn” là kết quả tác giả báo cáo trong đúng tài liệu; “dự án” là kết quả có code và tệp lưu; “minh họa” là ví dụ giải thích; “đề xuất” là việc chưa thực hiện. Trang PDF tính từ trang đầu tệp, có thể khác số in trên trang. Mọi so sánh phải kèm đối tượng, độ phủ, cách chia và thước đo.
'''

def assemble():
    slides=json.loads((BUILD/'slides.json').read_text(encoding='utf-8'))
    chunks=[(BUILD/'script_nen_tang.md').read_text(encoding='utf-8'), EXTRA]
    for s, (learn, understand, speech, question, answer) in zip(slides,LESSONS):
        n=s['number']
        chunks += [f"\n## Slide {n:02}. {s['title']}\n",
                   f"**Ôn trước:** mục {learn}.\n",
                   '### Ý cần hiểu\n', understand+'\n',
                   '### Lời trình bày gợi ý\n', '> '+speech+'\n',
                   '### Nếu cô hỏi tiếp\n', '**'+question+'**\n',answer+'\n',
                   '### Chi tiết và số liệu để đối chiếu\n',s['notes']+'\n',
                   '**Căn cứ:** '+', '.join(s['refs'])+'.\n']
    original=(BUILD/'script_truoc_khi_viet_lai'/f'{NAME}.md').read_text(encoding='utf-8-sig')
    appendix=original[original.index('# V-measure: ý nghĩa và cách tính'):]
    # Bảo toàn toàn bộ phụ lục phép tính và bằng chứng, phân cấp lại tiêu đề.
    appendix=re.sub(r'^# (.+)$',r'## \1',appendix,flags=re.M)
    appendix=re.sub(r'^### (.+)$',r'### \1',appendix,flags=re.M)
    chunks += ['\n# Phần C. Tra phép tính, cấu hình và bằng chứng\n',
               'Phần này để đối chiếu sau khi đã đọc ví dụ ở phần A. Các số liệu và giới hạn của bản trước được giữ lại. Khi trả lời cô, nêu điều đã biết trước, giải thích bằng ví dụ rồi mới mở công thức hoặc đường dẫn.\n',appendix]
    sources=json.loads((BUILD/'sources.json').read_text(encoding='utf-8'))
    chunks += ['\n### CHECK - Đối chiếu phục vụ báo cáo\n', 'D:/KLTN/'+sources['CHECK']['path']+'\n',
               '\n## Nguồn bổ sung cho phần giải thích thuật toán\n',
               'Các tài liệu này dùng để đối chiếu ý nghĩa thuật toán, không cung cấp số liệu thực nghiệm mới cho dự án.\n',
               '- [OPTICS - Ankerst và cộng sự, 1999](https://www.dbs.ifi.lmu.de/Publikationen/Papers/OPTICS.pdf).\n',
               '- [CLOSET+ - Wang, Han và Pei, 2003](https://www.cs.sfu.ca/~jpei/publications/closet_kdd03.pdf).\n',
               '- [CloSpan - Yan, Han và Afshar, 2003](https://epubs.siam.org/doi/10.1137/1.9781611972733.15).\n',
               '- [LSA - Deerwester và cộng sự, 1990](https://www.cs.csustan.edu/~mmartin/LDS/Deerwester-et-al.pdf).\n',
               '- [LDA - Blei, Ng và Jordan, 2003](https://www.jmlr.org/papers/v3/blei03a.html).\n']
    text='\n'.join(chunks).replace('–','-').replace('—','-').replace('\u2011','-')
    (OUT/f'{NAME}.md').write_text(text,encoding='utf-8')
    return text, slides

STYLE={
 'title':ParagraphStyle('title',fontName='ArialB',fontSize=25,leading=32,textColor=colors.HexColor(INK),spaceAfter=18,keepWithNext=True),
 'h2':ParagraphStyle('h2',fontName='ArialB',fontSize=17,leading=23,textColor=colors.HexColor(TEAL),spaceBefore=14,spaceAfter=12,keepWithNext=True),
 'h3':ParagraphStyle('h3',fontName='ArialB',fontSize=11.5,leading=16,textColor=colors.HexColor(INK),spaceBefore=9,spaceAfter=6,keepWithNext=True),
 'body':ParagraphStyle('body',fontName='Arial',fontSize=10.5,leading=15.8,textColor=colors.HexColor(INK),spaceAfter=10,splitLongWords=True),
 'quote':ParagraphStyle('quote',fontName='Arial',fontSize=11,leading=17,textColor=colors.HexColor(INK),backColor=colors.HexColor(PALE),borderPadding=10,leftIndent=11,rightIndent=11,spaceBefore=8,spaceAfter=14),
 'small':ParagraphStyle('small',fontName='Arial',fontSize=8.8,leading=12.8,textColor=colors.HexColor('#526C77'),spaceAfter=9,splitLongWords=True),
 'code':ParagraphStyle('code',fontName='Code',fontSize=8,leading=11,textColor=colors.HexColor(INK),backColor=colors.HexColor(PALE),borderPadding=6,spaceAfter=10),
 'cell':ParagraphStyle('cell',fontName='Arial',fontSize=9,leading=13,textColor=colors.HexColor(INK)),
}

def inline(t):
    t=html.escape(t)
    t=re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',r'<link href="\2" color="#087F86">\1</link>',t)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    t=re.sub(r'`([^`]+)`',r'<font name="Code">\1</font>',t)
    return t

class StudyDoc(BaseDocTemplate):
    def __init__(self,path):
        super().__init__(str(path),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=49,bottomMargin=53,
                         title='Hiểu bài để tự trình bày và trả lời cô',author='Báo cáo nghiên cứu Leeds Kitchen',allowSplitting=1)
        self.addPageTemplates(PageTemplate(id='study',frames=[Frame(48,53,A4[0]-96,A4[1]-102,id='body',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=self.footer))
    def beforeDocument(self):
        self.section='Sổ tay học hiểu'; self.heading_count=0
    def footer(self,c,doc):
        c.saveState();c.setStrokeColor(colors.HexColor('#D1E2E5'));c.line(48,43,A4[0]-48,43)
        c.setFont('Arial',8);c.setFillColor(colors.HexColor('#526C77'))
        c.drawString(48,28,'Báo cáo 17/10/2026 | Học hiểu trước khi tập nói')
        c.drawRightString(A4[0]-48,28,str(doc.page));c.restoreState()
    def afterFlowable(self,f):
        if isinstance(f,Paragraph) and hasattr(f,'_toc_level'):
            key='h'+str(self.heading_count);self.heading_count+=1
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(f.getPlainText(),key,f._toc_level,False)
            self.notify('TOCEntry',(f._toc_level,f.getPlainText(),self.page,key))

def render(text):
    story=[]
    lines=text.splitlines();i=0;code=False;buf=[]
    seen_first=False
    while i<len(lines):
        line=lines[i].strip();i+=1
        if not line: continue
        if line=='---':story.append(Spacer(1,12));continue
        if line.startswith('```'):
            block=[]
            while i<len(lines) and not lines[i].startswith('```'):
                block.append(lines[i]);i+=1
            i+=1;story.append(Preformatted('\n'.join(block),STYLE['code']));continue
        if line.startswith('|'):
            rows=[line]
            while i<len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip());i+=1
            data=[]
            for row in rows:
                if re.fullmatch(r'[| :\-]+',row):continue
                data.append([Paragraph(inline(x.strip()),STYLE['cell']) for x in row.strip('|').split('|')])
            n=len(data[0]); widths=[(A4[0]-96)/n]*n
            table=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#DCEFF0')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F5F9FA')]),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#C5DADD')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
            story.extend([table,Spacer(1,12)]);continue
        im=re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)',line)
        if im:
            path=OUT/im.group(2)
            width=460
            story.append(KeepTogether([Image(str(path),width=width,height=width*0.52),
                                       Paragraph(im.group(1),STYLE['small'])]));continue
        hm=re.match(r'^(#{1,3}) (.+)',line)
        if hm:
            level=len(hm.group(1));title=hm.group(2)
            if level==1:
                if seen_first:
                    story.append(PageBreak())
                p=Paragraph(inline(title),STYLE['title'])
                if title.startswith('Phần '):p._toc_level=0
                story.append(p)
                if not seen_first:
                    story.append(Paragraph('SỔ TAY HỌC HIỂU • 40 SLIDE • VÍ DỤ VÀ CÂU HỎI',STYLE['small']))
                seen_first=True
            elif level==2:
                if title.startswith('Slide ') or (title.startswith('A') and re.match(r'A\d+\.',title)):
                    follows_part=bool(story and isinstance(story[-1],Paragraph) and story[-1].getPlainText().startswith('Phần '))
                    if not follows_part and not title.startswith('Slide 01.'): story.append(PageBreak())
                elif title.startswith(('Toàn tập,', 'Brier:', 'Thuật ngữ:', 'Gợi ý trả lời', 'Danh mục nguồn', 'Nguồn bổ sung', 'Bảng ký hiệu')):
                    story.append(PageBreak())
                p=Paragraph(inline(title),STYLE['h2'])
                p._toc_level=1
                # Những tiêu đề trước phần A không vào mục lục phân cấp.
                if title in ('Cách học với tài liệu này','Bản đồ của câu chuyện nghiên cứu'):
                    delattr(p,'_toc_level')
                story.append(p)
            else: story.append(Paragraph(inline(title),STYLE['h3']))
            continue
        if line.startswith('> '):story.append(Paragraph(inline(line[2:]),STYLE['quote']));continue
        ispath=line.startswith('D:/KLTN/')
        if ispath:
            line=line.replace('/','/\u200b').replace('_','_\u200b')
        style='small' if ispath or line.startswith('**Căn cứ:') else 'body'
        story.append(Paragraph(inline(line),STYLE[style]))
        if line.startswith('Nếu còn vướng một câu,'):
            pass
    toc=TableOfContents()
    toc.levelStyles=[
        ParagraphStyle('toc0',fontName='ArialB',fontSize=12,leading=18,textColor=colors.HexColor(INK),spaceBefore=12,leftIndent=0,rightIndent=20),
        ParagraphStyle('toc1',fontName='Arial',fontSize=9.1,leading=13,textColor=colors.HexColor(INK),spaceBefore=2.5,leftIndent=12,rightIndent=20)]
    # Mục lục sau phần mở đầu, trước phần A.
    idx=next(j for j,x in enumerate(story) if isinstance(x,Paragraph) and x.getPlainText().startswith('Phần A.'))
    if isinstance(story[idx-1],PageBreak): idx-=1
    story[idx:idx]=[PageBreak(),Paragraph('Mục lục - chọn mục để chuyển đến',STYLE['title']),toc]
    doc=StudyDoc(OUT/f'{NAME}.pdf');doc.multiBuild(story)

def verify_and_render(slides):
    pdf=fitz.open(OUT/f'{NAME}.pdf')
    alltext='\n'.join(p.get_text() for p in pdf)
    issues=[];pages=[]
    for i,p in enumerate(pdf):
        body=p.get_text()
        assert '\ufffd' not in body, f'Invalid glyph page {i+1}'
        assert len(body)>80, f'Empty page {i+1}'
        spans=[s for b in p.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
        for s in spans:
            x0,y0,x1,y1=s['bbox']
            if x0<40 or x1>p.rect.width-39 or y0<27 or y1>p.rect.height-20:
                issues.append({'page':i+1,'text':s['text'],'box':s['bbox']})
        p.get_pixmap(matrix=fitz.Matrix(1,1)).save(QA/f'page_{i+1:03}.png')
        if re.search(r'Slide \d\d\.',body):pages.append(i+1)
    assert not issues, issues
    md=(OUT/f'{NAME}.md').read_text(encoding='utf-8')
    assert len(re.findall(r'^## Slide \d\d\.',md,re.M))==40
    assert len(re.findall(r'^### Nếu cô hỏi tiếp$',md,re.M))==40
    assert len(re.findall(r'^## A\d+\.',md,re.M))==17
    assert len(list(FIG.glob('*.png')))==10
    for s in slides:
        expected=s['notes'].replace('–','-').replace('—','-').replace('\u2011','-')
        assert expected in md, f"Lost original evidence slide {s['number']}"
    for term in ['OPTICS','CLOSET+','CloSpan','FPAM','LSA','LDA','Theta','Phi','Brier','support']:
        assert term.lower() in alltext.lower(), term
    imgs=[QA/f'page_{i+1:03}.png' for i in range(len(pdf))]
    for offset in range(0,len(imgs),12):
        sheet=PILImage.new('RGB',(1200,1600),'#DDE6E8')
        for j,f in enumerate(imgs[offset:offset+12]):
            im=PILImage.open(f).convert('RGB');im.thumbnail((286,386))
            x=(j%4)*300+(300-im.width)//2;y=(j//4)*530+10
            sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+8,y+390),str(offset+j+1),fill='black')
        sheet.save(QA/f'contact_{offset//12+1:02}.jpg')
    thumb=PILImage.new('RGB',(1600,5*440),'white')
    for j,f in enumerate(sorted(FIG.glob('*.png'))):
        im=PILImage.open(f).convert('RGB');im.thumbnail((780,410));thumb.paste(im,((j%2)*800,(j//2)*440))
    thumb.save(QA/'tat_ca_hinh.jpg')
    report={'pages':len(pdf),'slides':40,'foundation_lessons':17,'figures':10,'questions_with_answers':40,
            'all_original_slide_evidence_retained':True,'all_text_within_page':True,
            'pdf_sha256':hashlib.sha256((OUT/f'{NAME}.pdf').read_bytes()).hexdigest(),
            'rendered_pages':len(imgs),'sample_slide_pages':pages[:8]}
    (QA/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    manifest_path=BUILD/'document_manifest.json'
    manifest=json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {}
    manifest.update({'script_pages':len(pdf),'script_foundation_lessons':17,'script_figures':10,'script_slide_questions':40})
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    return len(pdf)

def build():
    make_figures();text,slides=assemble();render(text);return verify_and_render(slides)

if __name__=='__main__': build()
