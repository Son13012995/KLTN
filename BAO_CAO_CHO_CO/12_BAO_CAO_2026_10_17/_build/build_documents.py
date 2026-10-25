from pathlib import Path
import json, sys, re, html, textwrap
BUILD=Path(__file__).resolve().parent
OUT=BUILD.parent
ROOT=Path('D:/KLTN')
sys.path.insert(0,str(BUILD/'python_deps'))
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted, KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import fitz
from PIL import Image, ImageOps, ImageDraw

for name,file in [('Arial','arial.ttf'),('ArialB','arialbd.ttf'),('ArialI','ariali.ttf'),('Code','consola.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='ArialB',italic='ArialI',boldItalic='ArialB')
INK=colors.HexColor('#173440');TEAL=colors.HexColor('#107C83')
ST={
 'title':ParagraphStyle('title',fontName='ArialB',fontSize=24,leading=30,textColor=INK,spaceAfter=20),
 'h':ParagraphStyle('h',fontName='ArialB',fontSize=15,leading=20,textColor=TEAL,spaceBefore=10,spaceAfter=10,keepWithNext=True),
 'sub':ParagraphStyle('sub',fontName='ArialB',fontSize=11.4,leading=16,textColor=INK,spaceBefore=8,spaceAfter=5,keepWithNext=True),
 'body':ParagraphStyle('body',fontName='Arial',fontSize=10.5,leading=15.2,textColor=INK,spaceAfter=8),
 'small':ParagraphStyle('small',fontName='Arial',fontSize=8.4,leading=11.5,textColor=colors.HexColor('#526974'),spaceAfter=8,wordWrap='CJK'),
 'code':ParagraphStyle('code',fontName='Code',fontSize=7.7,leading=11,textColor=INK,backColor=colors.HexColor('#F0F5F6'),borderPadding=8,spaceBefore=5,spaceAfter=12),
}
SLIDES=json.loads((BUILD/'slides.json').read_text(encoding='utf-8'))
SOURCES=json.loads((BUILD/'sources.json').read_text(encoding='utf-8'))

def P(text,style='body'):
    text=text.replace('–','-').replace('—','-').replace('‑','-')
    return Paragraph(html.escape(text).replace('\n','<br/>'),ST[style])

class Book:
 def __init__(self,name,title):self.name=name;self.title=title;self.story=[];self.md=[]
 def page(self,title):
    if self.story:self.story.append(PageBreak());self.md.append('\n---\n')
    self.story.append(P(title,'title'));self.md.append('# '+title+'\n')
 def h(self,t):self.story.append(P(t,'h'));self.md.append('## '+t+'\n')
 def sub(self,t):self.story.append(P(t,'sub'));self.md.append('### '+t+'\n')
 def p(self,t,small=False):self.story.append(P(t,'small' if small else 'body'));self.md.append(t+'\n')
 def code(self,t):
    wrapped=[]
    for line in t.strip('\n').splitlines():
      wrapped.extend(textwrap.wrap(line,width=99,replace_whitespace=False,drop_whitespace=False,subsequent_indent='    ') or [''])
    self.story.append(Preformatted('\n'.join(wrapped),ST['code']));self.md.append('```\n'+t.strip('\n')+'\n```\n')
 def snippet(self,path,start,end):
    p=ROOT/path;lines=p.read_text(encoding='utf-8').splitlines()
    self.p(str(p).replace('\\','/')+f'  (dòng {start}-{end})',True)
    self.code('\n'.join(f'{i:3}  {lines[i-1]}' for i in range(start,end+1)))
 def build(self):
    p=OUT/(self.name+'.pdf')
    def footer(c,d):
      c.setStrokeColor(colors.HexColor('#D5E0E3'));c.line(48,44,A4[0]-48,44)
      c.setFont('Arial',8);c.setFillColor(colors.HexColor('#526974'))
      c.drawString(48,29,'Báo cáo 17/10/2026  |  '+self.title)
      c.drawRightString(A4[0]-48,29,str(d.page))
    doc=SimpleDocTemplate(str(p),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=44,bottomMargin=59,title=self.title,author='Báo cáo nghiên cứu Leeds Kitchen')
    doc.build(self.story,onFirstPage=footer,onLaterPages=footer)
    (OUT/(self.name+'.md')).write_text('\n'.join(self.md),encoding='utf-8')
    dest=BUILD/('pages_'+self.name);dest.mkdir(exist_ok=True)
    pdf=fitz.open(p)
    for i,page in enumerate(pdf):
      page.get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save(dest/f'{i+1:02}.png')
    print(self.name,len(pdf),'pages')
    # Contact sheets retain a view of every page for the first layout pass.
    files=sorted(dest.glob('*.png'))
    for k in range(0,len(files),6):
      tiles=[]
      for f in files[k:k+6]:
        im=Image.open(f).convert('RGB');im.thumbnail((397,562))
        tile=Image.new('RGB',(417,594),'#e7eded');tile.paste(im,((417-im.width)//2,8))
        ImageDraw.Draw(tile).text((12,575),f.stem,fill='black');tiles.append(tile)
      sheet=Image.new('RGB',(1251,1188),'white')
      for j,t in enumerate(tiles):sheet.paste(t,((j%3)*417,(j//3)*594))
      sheet.save(dest/f'contact_{k//6+1}.jpg')
    return len(pdf)

script=Book('SCRIPT_THUYET_TRINH_VA_GIAI_DAP','Script và giải đáp')
script.page('Lời trình bày và sổ tay giải đáp')
script.p('Báo cáo tiến độ ngày 17/10/2026. Tài liệu đi cùng bản trình chiếu 40 slide. Lời nói theo từng slide nằm ở phần đầu. Phần sau giải thích thuật ngữ, phép tính và các nội dung cần bảo vệ trước cô.')
script.h('Cách dùng')
script.p('Đọc câu chốt của mỗi slide trước khi tập lời nói. Khi thuyết trình, chọn phần giải thích phù hợp thời gian. Các đoạn script cung cấp đủ ý để triển khai. Thời lượng gợi ý là 30-40 phút trình bày và 8-12 phút demo, cần điều chỉnh theo lịch của cô.')
script.h('Mạch báo cáo')
for t in ['Slide 1-6: hai tài liệu LP-Mine và Rashidi.','Slide 7-11: thuật ngữ và phép đo khai phá mẫu.','Slide 12-16: Duckworth, dữ liệu và tái lập B1.','Slide 17-21: graphlet, histogram, V-measure và Brier.','Slide 22-26: các nhánh V1-V6 không đạt tiêu chí.','Slide 27-31: V7 và V8.','Slide 32-36: ba phần, DTW và phân đoạn thích nghi.','Slide 37-40: mốc cuối luận án và nghiên cứu tiếp theo.']:script.p(t)
script.h('Quy ước bằng chứng')
script.p('“Nguồn” là kết quả trong đúng PDF cô gửi. “Dự án” là kết quả có tệp và code. “Minh họa” là ví dụ giải thích, không phải phép đo Leeds. “Đề xuất” là công việc chưa thực hiện. Trang PDF được đếm từ trang đầu tệp, có thể khác số trang in trong luận án.')
script.p('V toàn tập, V tách ngày và Brier chấm các điều kiện khác nhau. Mỗi lần nêu số cần nói kèm đối tượng, thước đo, độ phủ và cách chia dữ liệu. Mốc D1 của Duckworth chưa được tái lập nguyên vẹn trong nhánh Online LDA hiện tại.')
for i in range(0,40,2):
    script.page(f'Lời nói cho slide {i+1:02}-{i+2:02}')
    for s in SLIDES[i:i+2]:
      script.h(f"{s['number']:02}. {s['title']}")
      script.p(s['notes'])
      script.p('Câu chốt: '+s['footer'])
      script.p('Căn cứ: '+', '.join(s['refs']),True)

script.page('Thuật ngữ: khai phá mẫu')
for title,body in [
 ('Sự kiện, chuỗi và chuỗi con','Một sự kiện giữ ký hiệu và thời điểm. Chuỗi giữ thứ tự các sự kiện. Chuỗi con có thể bỏ qua phần tử ở giữa. Đoạn liên tiếp yêu cầu các phần tử đứng sát nhau. CloSpan trong LP-Mine và bước mở rộng cặp liền kề của FPAM cần được diễn giải theo đúng từng cơ chế.'),
 ('Support và độ tin cậy của luật','Support là số đơn vị chứa mẫu chia tổng đơn vị. Luật B suy ra A dùng tỷ lệ s(A cùng B)/s(B). Ví dụ tự dựng: 6 ngày, 3 ngày có B, 2 ngày có cả A và B. Support chung là 2/6. Tỷ lệ có điều kiện là 2/3. Cần nói rõ mẫu số trước khi so số.'),
 ('Frequent, closed và maximal','Frequent nghĩa là support đạt ngưỡng. Closed nghĩa là không có mẫu lớn hơn chứa nó và giữ nguyên support. Maximal nghĩa là không có phần mở rộng còn frequent. Closed thường giữ nhiều thông tin tần suất hơn maximal.'),
 ('CLOSET+ và CloSpan','CLOSET+ khai phá tập mục đóng thường xuyên. CloSpan khai phá chuỗi đóng thường xuyên. Tên thuật toán đến từ paper. Mã tham chiếu LP-Mine trong dự án chưa được xác nhận tương đương hoàn toàn các cài đặt nguồn và cấu hình coreset.'),
 ('OPTICS','OPTICS tổ chức các điểm theo cấu trúc mật độ và khoảng cách tiếp cận. LP-Mine dùng nó để gom stay point thành địa điểm. Phát hiện stay point và gom stay point là hai bước khác nhau. Ngưỡng GPS không chuyển trực tiếp thành ngưỡng tương tác tay-vật thể.'),
 ('FPAM, HAM và AAM','FPAM tìm mẫu thường xuyên hoặc định kỳ. HAM đặt mẫu vào cây ngày, giờ, hoạt động, sự kiện. AAM theo dõi đổi giờ, thời lượng hoặc chuỗi. Phản hồi người dùng là một phần của hệ Rashidi. Dự án hiện có phân tích và demo khái niệm, chưa có toàn hệ chạy lại.')]:
 script.sub(title);script.p(body)
script.p('Căn cứ: LP PDF 4-8; R PDF 30-53, 89-96.',True)

script.page('Thuật ngữ: biểu diễn hoạt động')
for title,body in [
 ('QSR và Allen','QSR mô tả quan hệ định tính như mức gần-xa hoặc tiến gần-ra xa. Allen mô tả quan hệ thời gian giữa hai khoảng: hai khoảng liền nhau và không có bước trống là meets trong biểu diễn thời gian rời rạc của luận án; chồng lấn một phần là overlaps. Quan hệ định tính giảm độ nhạy với giá trị tọa độ cụ thể, đồng thời làm mất một phần chi tiết số.'),
 ('Graphlet và graphword','Graphlet là mẫu đồ thị cục bộ có nhãn. Từ vựng graphword gán mã cho các cấu trúc để đếm. Trong luận án, nút interval graph chứa bộ thực thể và QSR của một khoảng. QSRLib có cấu trúc activity graph riêng với nút thực thể, quan hệ không gian, quan hệ thời gian. Mã băm của mẫu không phải nhãn “pha trà” hoặc “rửa bát”.'),
 ('Histogram','Vector h có một ô cho mỗi graphword, h[j] là số lần graphword j xuất hiện. Ví dụ [3,1,2] chỉ minh họa. Graphlet giữ thời gian bên trong mẫu; histogram toàn clip cộng các lần xuất hiện nên mất vị trí của từng lần trong clip.'),
 ('TF-IDF và L2','Trong nhánh V7: x[i,j] = log(1+h[i,j]) × log(N/df[j]), rồi chia vector cho chuẩn L2. df[j] đếm số clip train có từ j. Chỉ giữ df ≥ 6. Khi chấm ngày riêng, mọi df và IDF phải fit trên bốn ngày train. Không lấy ngày test để cập nhật IDF.'),
 ('LSA và LDA','LSA dùng SVD trên bảng trọng số để có biểu diễn ít chiều. LDA mô hình hóa mỗi clip như hỗn hợp topic và mỗi topic như phân phối graphword. LDA Gibbs nguồn dùng số đếm nguyên. Topic là nhóm thống kê cần chấm và diễn giải, chưa tự là tên hoạt động.'),
 ('PCA, k-means và k-medoids','PCA giữ các hướng biến thiên lớn. K-means dùng tâm trung bình trong không gian vector. K-medoids chọn các mẫu thật làm đại diện và dùng ma trận khoảng cách, phù hợp khoảng cách DTW. Điểm của cả pipeline còn phụ thuộc biểu diễn và cách chuyển cụm sang dữ liệu giữ riêng.')]:
 script.sub(title);script.p(body)
script.p('Căn cứ: D PDF 83-85, 143-155; mã features.py, learning.py, pipeline.py và classical_sequence_study/core.py.',True)

script.page('V-measure: ý nghĩa và cách tính')
script.p('V-measure chấm mức phù hợp giữa nhãn hoạt động C và cụm K. Nó bất biến khi đổi mã cụm. Giá trị gần 1 biểu thị hai phân hoạch phù hợp cao. Nó không yêu cầu ánh xạ tên cụm trước khi tính.')
script.sub('Bảng đếm và entropy')
script.p('Lập n[c,k], số clip nhãn c nằm trong cụm k. Đặt N là tổng clip, n[c] và n[k] là tổng hàng và cột. Entropy đo độ bất định: H(C) = -Σc (n[c]/N) log(n[c]/N). Dùng cùng cơ số log ở mọi hạng. Ô có số đếm 0 đóng góp 0.')
script.p('H(C|K) = -Σc,k (n[c,k]/N) log(n[c,k]/n[k]). Nó còn lớn khi một cụm trộn nhiều nhãn. H(K|C) đổi vai trò c và k; nó còn lớn khi một nhãn bị chia ra nhiều cụm.')
script.sub('Homogeneity, completeness và V')
script.p('h = 1 - H(C|K)/H(C): độ thuần nhãn trong từng cụm. c = 1 - H(K|C)/H(K): mức gom đủ một nhãn vào cùng cụm. V = 2hc/(h+c). Khi entropy ở mẫu số bằng 0, thành phần tương ứng được quy ước là 1. Khi h+c=0, V=0.')
script.sub('Ví dụ tính từ bảng đếm tự dựng')
script.code('             Cum 1    Cum 2\nNhan A          2        0\nNhan B          1        1')
script.p('Với log cơ số 2: H(C)=1; H(K)=0,811278; H(C|K)=0,688722; H(K|C)=0,5. Suy ra h=0,311278; c=0,383689; V≈0,343711. Cụm 1 trộn A và B, nhãn B bị chia đôi nên cả hai thành phần cùng bị phạt.')
script.p('Một ví dụ riêng có h=0,8 và c=0,6 cho V≈0,685714. Cả hai ví dụ chỉ giải thích công thức. Số Leeds phải đọc từ assignments và nhãn thật.')
script.sub('ARI bổ sung một góc nhìn')
script.p('Adjusted Rand Index so các cặp clip có ở cùng nhóm hay không và hiệu chỉnh theo mức ngẫu nhiên với kích thước nhóm tương ứng. ARI và V không có cùng công thức. Ba phần với spectral có ARI toàn tập 0,51038 trong kết quả đã lưu.')
script.p('Căn cứ công thức và code chấm: classical_sequence_study/evaluate.py, các hàm scores và contingency_v.',True)

script.page('Toàn tập, ngày giữ riêng và bất định')
for title,body in [
 ('V toàn tập','Fit biểu diễn và bộ phân cụm trên 493 clip, rồi dùng 11 nhãn tham chiếu để chấm phân hoạch trên chính tập đó. Đây là đánh giá cấu trúc cụm trên tập quan sát. Nó chưa đo việc xử lý một ngày mới ngoài tập fit.'),
 ('V tách ngày','Mỗi lượt giữ riêng một ngày, fit trên bốn ngày còn lại, dự đoán cụm cho ngày giữ riêng và tính V trên ngày đó. Lặp đủ năm ngày. Lấy trung bình đều năm V theo ngày, rồi trung bình qua seed 501-505. Ngày ít clip và nhiều clip có cùng trọng số ở phép macro này.'),
 ('Cơ chế chuyển cụm','LDA và V7 trong bảng chung chuyển bằng 5 láng giềng train đã có mã cụm. Nó không phải posterior LDA trực tiếp trên clip mới hoặc phép mở rộng phổ Nyström. Histogram/DTW với medoids gán theo đại diện gần nhất. Vì vậy điểm ngày riêng phản ánh cả bộ biểu diễn, cụm train và cách chuyển.'),
 ('Nhãn và mã cụm','Mã cụm ở hai fold độc lập không có nghĩa chung. Không nối tùy ý mã cụm rồi tính một V toàn cục. Code nhãn lấy dòng thứ hai label.txt. Dòng đầu là recording; coi cả tệp là tên lớp sẽ làm sai bài toán 11 lớp.'),
 ('Seed và độ phủ','Seed điều khiển ngẫu nhiên khởi tạo. Nhiều seed giúp mô tả độ ổn định thuật toán trên cùng dữ liệu. Đổi seed không tạo dữ liệu mới. Coverage là số mẫu thực sự được chấm sau ngưỡng. V cao hơn với số clip ít hơn không đủ để nhận vượt nguồn.'),
 ('Bootstrap và khoảng 95%','Nhánh thích nghi lấy mẫu lại theo recording, giữ các mô hình đã fit. Khoảng chứa 0 của chênh lệch chưa xác nhận cải thiện. Khoảng này không bao trùm mọi bất định do thử nhiều thiết kế, đổi dữ liệu hoặc huấn luyện lại. Chưa có tập xác nhận ngoài Leeds.'),
 ('Ablation','Thay hoặc bỏ một thành phần có kiểm soát để tìm phần đóng góp. Chia đều cùng số đoạn kiểm tra vị trí ranh giới. Xáo chuỗi kiểm tra thông tin thứ tự. So hai pipeline khác nhiều thành phần chỉ cho kết luận về toàn pipeline.')]:
 script.sub(title);script.p(body)
script.p('Căn cứ: CL, AD và v7_pre2018_validation/pipeline.py. Mốc PCA32 tách ngày lịch sử chưa được tái kiểm chứng đầy đủ từ mã còn lại.',True)

script.page('Brier: phép đo dự báo trong V8')
script.p('Mỗi dự báo là vector p trên 15 vùng: 14 vật thể tự động và vùng none. Đích y trong tệp là tần suất vùng ở các bước tương lai hợp lệ, tổng bằng 1. Chỉ số chính là kỳ vọng của Brier so với nhãn one-hot ở từng bước tương lai.')
script.sub('Công thức trong code')
script.p('Nếu bước tương lai thật thuộc vùng r, Brier = Σj (p[j] - 1[j=r])². Lấy trung bình trên phân phối tương lai y cho B = Σj p[j]² - 2Σj p[j]y[j] + 1. Khoảng giá trị là 0 đến 2. Thấp hơn tốt hơn. Không có phép chia cho số lớp trong code này.')
script.p('Khoảng cách bình phương từ p tới histogram y là Σ(p-y)². Nó khác Brier đang dùng một lượng 1-Σy². Khi nhiều vùng xuất hiện trong chân trời, sai khác này thường khác 0. Không thay công thức rồi so với bảng cũ.')
script.sub('Một dòng dự báo thật')
script.p('Dòng vid6:16, seed 101, h16 trong predictions.jsonl.gz của v8_101: Σp²=0,4101831462; p·y=0,5009068610; Brier=0,4083694243. Giá trị lưu khớp phép tính. Khoảng cách bình phương tới y là 0,1036819243. Hai giá trị chênh 0,3046875.')
script.sub('Ví dụ one-hot tự dựng')
script.p('Với p=[0,8; 0,2] và vùng thật là vùng thứ hai: B=0,8²+(0,2-1)²=1,28. Dự báo đặt xác suất lớn vào vùng sai nên bị phạt nhiều. Ví dụ này không phải kết quả thực nghiệm.')
script.sub('Cách đọc bảng V8')
script.p('So cùng h16/grid, cùng mặt nạ đủ chân trời, cùng 81 recording, 147 clip và 2.397 cửa sổ chính. V8=0,35899. V8 frozen=0,36702. Cải thiện tương đối (0,36702-0,35899)/0,36702≈2,19%, dưới ngưỡng 5% đã khóa. V7 refit=0,33989; Online LDA=0,34455; decoder-only=0,35079.')
script.p('Căn cứ: V8; v8_predictive_structure/models.py:18; dòng dự báo được helper demo đọc trực tiếp. Brier dự báo vùng và V phân cụm hoạt động không dùng cùng thang đo.',True)

script.page('Thuật ngữ: đồ thị và phân đoạn')
for title,body in [
 ('Đồ thị V7','Mỗi clip là một nút. Nối khi ít nhất một đầu chọn đầu kia trong k láng giềng gần nhất. k=ceil(sqrt(N_train)); toàn tập là 23. Trọng số exp(-d²/(sigma_i sigma_j)) dùng sigma là khoảng cách tới láng giềng cuối. Đồ thị clip này khác đồ thị quan hệ bên trong một graphlet.'),
 ('Phân cụm phổ','Đặt A là ma trận kề, D là ma trận chéo tổng trọng số mỗi nút. Laplacian chuẩn hóa L=I-D^(-1/2) A D^(-1/2). Các vector riêng biểu diễn cấu trúc kết nối để phân nhóm. V7 lịch sử dùng cluster_qr. V7-2017 dùng k-means ở bước gán. Không gộp hai tên thành một cấu hình.'),
 ('Ba phần theo trung điểm','Lấy phần b=min(floor(((s+e)/2)/(T/3)),2). Mỗi graphlet occurrence vào một phần. Nối các histogram theo thứ tự đầu, giữa, cuối. T biết trước từ clip hoàn tất. Ba phần không có nhãn ngữ nghĩa.'),
 ('Cửa sổ có chồng lấn graphlet','Trong nhánh DTW, một graphlet trải qua nhiều cửa sổ được chia khối lượng theo tỷ lệ chồng lấn. Tổng khối lượng bằng 1 cho một lần xuất hiện. Ba phần theo trung điểm và ba nhóm cửa sổ dùng DTW là hai cách xử lý khác nhau.'),
 ('DTW','Chi phí cục bộ của hai vector graphlet là 1-cosine. D[i,j]=cost[i,j]+min(D[i-1,j],D[i,j-1],D[i-1,j-1]). Code chia tổng tối ưu cho n+m. DTW cho phép co giãn khi so hai chuỗi và giữ thứ tự. Nó không tự phát hiện ranh giới clip hay đặt tên giai đoạn.'),
 ('DP phân đoạn thích nghi','Tối ưu tổng bình phương lệch quanh trung bình mỗi đoạn cộng lambda(K-1). Lambda lấy thang nhiễu train nhân log số cửa sổ. Cửa sổ cơ sở 4 bước, tối thiểu 2 cửa sổ/đoạn trừ clip ngắn. Code thử mọi điểm cắt hợp lệ và truy ngược nghiệm, không cắt tỉa PELT.'),
 ('Uniform matched và fixed3','Uniform matched giữ số đoạn do DP chọn rồi đặt ranh giới đều. Fixed3 ghép cửa sổ thành ba nhóm đều. Chỉ đối chứng thứ nhất cô lập trực tiếp vị trí ranh giới khi số đoạn đã giữ cố định.')]:
 script.sub(title);script.p(body)
script.p('Căn cứ: pipeline.py; adaptive_common.py; adaptive_core.py; classical_sequence_study/core.py.',True)

script.page('Thuật ngữ: học và cập nhật theo thời gian')
for title,body in [
 ('Prequential và điểm cắt','Dự báo trước khi học từ kết quả của recording hiện tại. Khi recording kết thúc, mục tiêu của nó mới được dùng cho bước cập nhật hợp lệ. Hàm visible bỏ targets, counts, label, activity, full_histogram khỏi đầu vào dự báo.'),
 ('Decoder','Decoder chuyển trạng thái mô hình cùng vùng hiện tại và nhóm thời lượng sang phân phối vùng tương lai. Code tích lũy tần suất rồi làm trơn từ phân phối toàn cục, Markov và trạng thái. Decoder-only giữ bộ biểu diễn trạng thái rồi cập nhật thống kê dự báo.'),
 ('Gamma-GWR','Lõi biểu diễn bằng các prototype thích nghi và ngữ cảnh. V8 dùng QSR/PCA và bộ nhớ hữu hạn trong một bản thích nghi của ý tưởng. Nó không tái lập toàn hệ phân cấp thị giác của nguồn Gamma-GWR. Tách trạng thái không đồng nghĩa phát hiện một hoạt động mới có nhãn.'),
 ('Candidate, anchor và guard','Candidate là mô hình ứng viên. Anchor là dữ liệu dành để kiểm tra sự thay đổi sau cập nhật. Guard là điều kiện chấp nhận. Trong V8 này, 33 cập nhật được duyệt và 23 lần có tách trên 5 seed. Bản bỏ guard có kết quả giống bản đầy đủ, nên không có bằng chứng guard tạo lợi ích trong đợt chạy này.'),
 ('Online variational Bayes LDA','Biến phân xấp xỉ posterior topic; cập nhật thống kê theo minibatch bằng tốc độ học giảm dần. Bản V8 có K=12, alpha=1,5, eta=0,65, từ vựng cố định. D1 của Duckworth cho từ vựng và số topic phát triển, cuối cùng có 13 topic. Hai điều kiện chưa tương đương.'),
 ('Cập nhật cộng dồn','Khi thống kê là tổng các đóng góp độc lập đã quan sát, có thể thêm phần mới thay vì quét lại lịch sử. Nhánh incremental kiểm tra xác suất khớp trên 23.970 phân phối của hai đích và năm seed. Mức giảm khoảng 98% CPU áp dụng riêng bước cập nhật decoder trong phép đo đã lưu.')]:
 script.sub(title);script.p(body)
script.p('Căn cứ: V8, IN; models.py; runner.py; history_transition_study/incremental_v7.py.',True)

qa=[
 ('Phạm vi đóng góp đã có','Em đã có pipeline tái lập gần B1 LDA, các ablation giữ cả kết quả âm, V7 thay bộ phân nhóm, V8 chuyển sang dự báo và nghiên cứu biểu diễn thời gian. Em chưa nhận phát minh spectral clustering, DTW hoặc LDA. Đóng góp cần chốt theo mục tiêu khóa luận và mức xác nhận còn làm tiếp.'),
 ('Giới hạn tái lập Duckworth','B1 LDA gần nguồn: 0,62185/486 clip so với 0,63/487. LSA còn lệch độ phủ. Online LDA trong V8 là đối chứng thích nghi; chưa tái lập đầy đủ D1. Cần giữ riêng ba mức khẳng định này.'),
 ('So với kết quả cuối luận án','D1 VB LDA nguồn V=0,66 trên 493; batch LDA V=0,71 trên 486; SVM V=0,73 là có giám sát. Điều kiện SOMa và cách học khác B1 tự động. Em trình bày mốc cuối để đặt phạm vi, không lấy Brier V8 so lớn nhỏ trực tiếp với V=0,66.'),
 ('Lý do giữ LDA làm đối chứng','LDA có trong đúng luận án và được tái lập gần điều kiện mã công khai. Đối chứng mới còn có V7 và histogram-medoids. Khi giữ riêng ngày, histogram-medoids mạnh hơn các nhánh thời gian chính đã thử. Em không chỉ chọn đối chứng dễ vượt.'),
 ('Tính không giám sát','Hàm fit không nhận nhãn hoạt động. K=11 đã cho trước và người nghiên cứu đã xem nhiều kết quả trên Leeds. Vì vậy chưa gọi toàn quá trình lựa chọn thiết kế là hoàn toàn độc lập với nhãn hay dữ liệu mới.'),
 ('Hai điểm của V7','0,69794 thuộc V7 lịch sử dùng cluster_qr. 0,68112 thuộc V7-2017 dùng k-means trong giao thức seed 501-505. Chúng có cấu hình và phép so khác nhau. Điểm toàn cục bandwidth 0,70489 cũng cho thấy local scaling chưa được chứng minh cần thiết.'),
 ('Ý nghĩa của ba phần','Ba phần chỉ giữ vị trí tương đối trong clip. Chưa có nhãn để gọi chúng là chuẩn bị, thực hiện, kết thúc. Kết quả 0,71271 là V toàn tập. V tách ngày 0,59030 vẫn thấp hơn histogram-medoids 0,65796.'),
 ('Phân đoạn thích nghi chưa cải thiện','Cấu hình chính đạt 0,55813 tách ngày. Chia đều cùng số đoạn đạt 0,54974; khoảng 95% của chênh lệch chứa 0. Các cấu hình phạt phụ là độ nhạy đã thử, chưa thay thế được kết luận của cấu hình chính.'),
 ('Lợi ích riêng của thứ tự','Một pipeline có thời gian đạt điểm cao hơn chưa tự chứng minh thứ tự tạo lợi ích. Cần so cùng biểu diễn, cùng số đoạn và ngân sách, thêm đối chứng xáo hoặc bỏ thứ tự. Nhánh lịch sử đã có thử các đối chứng này; bằng chứng về lợi ích riêng của thứ tự chưa vững.'),
 ('Lý do V8 chưa đạt','V8 giảm Brier khoảng 2,19% so frozen, dưới ngưỡng 5% đã khóa. Nó còn kém decoder-only và no-split. Các lần tách thành công về thao tác code chưa xác nhận cải thiện dự báo.'),
 ('Diễn giải ngày mới','Năm fold giữ riêng ngày trong cùng Leeds Kitchen. Điều kiện này chưa đại diện người mới, bếp mới hoặc robot thật. Nhiều lần khảo sát cùng dữ liệu vẫn có thể làm kết luận lạc quan. Phép xác nhận tiếp theo cần được chốt trước.'),
 ('Mốc PCA32 còn thiếu kiểm chứng','Điểm toàn tập 0,68519 đã chạy lại khớp. Mốc tách ngày lịch sử 0,59581 thiếu script audit cũ. Tái chạy với adapter 5NN hiện còn cho 0,58012. Chưa xác định đầy đủ nguyên nhân, nên không dùng mốc lịch sử đó làm căn cứ chính.'),
 ('Rashidi và LP-Mine đã làm đến đâu','LP-Mine có pipeline tham chiếu và còn giới hạn cohort/cấu hình. Rashidi có đọc nguồn và demo khái niệm; chưa tái lập đủ FPAM/HAM/AAM. Các ý tưởng chuyển sang Leeds được ghi là đề xuất của dự án.'),
 ('Ý nghĩa mức giảm CPU','Khoảng 98% là giảm CPU riêng bước cập nhật thống kê decoder so với tính lại thống kê tương ứng. Xác suất dự báo được kiểm tra khớp. Chưa đo toàn bộ cảm biến, trích đặc trưng, phân nhóm, truyền thông và điều khiển robot.'),
 ('Hướng làm tiếp và tiêu chí dừng','Em ưu tiên kiểm tra ranh giới với cùng biểu diễn và bộ phân nhóm, so chia đều n đoạn với thích nghi, giữ ngày xác nhận riêng. Cần giữ đối chứng histogram-medoids và khóa tiêu chí trước. Nếu lợi ích không bền qua đối chứng và ngày riêng, kết luận âm sẽ được giữ nguyên.'),
 ('Ghép thời gian thành chuỗi dài','Chỉ ghép theo recording và thứ tự frame thực đã xác minh. Phải kiểm tra khoảng mất quan sát và các đoạn N/A. C1 trong luận án có cosine topic LDA 0,90; đó không phải accuracy 90%. Đề xuất ghép mới chưa có số đo mới.')]
for k in range(0,len(qa),4):
 script.page(f'Gợi ý trả lời cô {k//4+1}/4')
 for title,body in qa[k:k+4]:script.sub(title);script.p(body)
 script.p('Cách trả lời: nêu kết luận trước, chỉ bảng hoặc tệp tương ứng, rồi nói giới hạn cụ thể. Không đổi “chưa xác nhận” thành “chắc chắn vô ích”.',True)

for start,keys in enumerate([['LP','R','D','LDA','LSA','V1','V2','V3'],['V4','V5','V6','V7','CL','AD','V8','IN']]):
 script.page(f'Danh mục nguồn {start+1}/2')
 for key in keys:
  s=SOURCES[key];script.sub(key+' - '+s['title']);script.p(str(ROOT/s['path']).replace('\\','/'),True)
 script.p('Các mã ở dưới slide dẫn tới đúng tệp trên máy. Trang PDF dùng thứ tự trang trong tệp. Các kết quả dự án là hiện vật đã có tại thời điểm chuẩn bị báo cáo 16/10/2026.',True)

guide=Book('HUONG_DAN_TRINH_CHIEU_VA_CODE','Hướng dẫn demo và code')
guide.page('Hướng dẫn trình chiếu và demo code')
guide.p('Tài liệu dành cho bộ báo cáo ngày 17/10/2026 trong D:/KLTN. Mục tiêu là mở đúng bằng chứng, chạy ví dụ ngắn và giải thích phần code tương ứng. Các lệnh demo đọc dữ liệu và mô hình đã lưu; chúng không huấn luyện lại toàn bộ thí nghiệm.')
guide.h('Mở bộ trình chiếu')
guide.p('Mở BAO_CAO_TIEN_DO_17_10_2026.pptx bằng PowerPoint. Nhấn F5 để trình chiếu từ đầu, Shift+F5 để bắt đầu ở slide hiện tại. Esc trở về chế độ sửa. Trong Slide Show, bật Presenter View nếu có màn hình thứ hai để xem ghi chú. Mỗi slide đã chứa lời nói và căn cứ trong Notes.')
guide.p('Tại buổi báo cáo, giữ sẵn cửa sổ PowerPoint, PDF luận án và PowerShell. Chuyển qua bằng Alt+Tab. Khi đang trình chiếu, nhập số slide rồi Enter để nhảy nhanh tới phần cần giải thích.')
guide.h('Trình tự demo gợi ý, 8-12 phút')
for t in ['1. Slide 16 và 37: chỉ đúng Hình 6.13a, Bảng 7.1 và phạm vi tái lập.','2. Slide 17-18 và 32: mở graphlet của vid1, đếm và chia ba phần.','3. Slide 19-21: tính ví dụ V và tính Brier từ một dự báo thật.','4. Slide 33 và 36: in bảng kết quả cùng giao thức.','5. Slide 35: dùng mô hình thích nghi đã lưu để phân đoạn vid1.','6. Slide 38-40: chốt công việc tiếp theo và tiêu chí xác nhận.']:guide.p(t)
guide.h('Điều kiện chạy đã kiểm tra')
guide.p('Dùng Python của môi trường duckworth_reproduction đang có trên máy. Giữ nguyên thư mục D:/KLTN và các outputs/cache. Không cần cài thêm gói cho năm lệnh demo. Các lệnh này đã chạy thành công trong lần chuẩn bị báo cáo. Chạy lại mô hình đã lưu khác với tái huấn luyện toàn bộ nghiên cứu.')
guide.p('Các bản Markdown đi cùng PDF cho phép sao chép lệnh không bị xuống dòng khi đọc PDF. File demo_bao_cao.py nằm cạnh ba tài liệu chính.')

guide.page('Các lệnh chạy nhanh')
guide.p('Mở PowerShell. Khai báo hai biến một lần. Dấu & gọi chương trình từ đường dẫn trong biến.')
guide.code("$py = 'D:/KLTN/duckworth_reproduction/.venv/Scripts/python.exe'\n$demo = 'D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/demo_bao_cao.py'")
guide.sub('Bảng kết quả đã lưu')
guide.code('& $py $demo results')
guide.p('In V toàn tập và V tách ngày của bảy phương pháp. Phần sau in Brier h16/grid của các đối chứng chính. Đây là số từ evaluation.json, không phải một lần train mới.')
guide.sub('Graphlet và ba phần của clip thật')
guide.code('& $py $demo graphlet --clip vid1')
guide.p('Kết quả: vid1 có 316 bước quan sát, 470 lần graphlet xuất hiện. Graphword 8012149901953810548 có 12 lần, chia ba phần [2, 2, 8]. Kiểm tra cuối xác nhận tổng ba histogram bằng histogram gốc. Mã số này biểu diễn cấu trúc, chưa có tên hành vi.')
guide.sub('Brier từ dự báo thật')
guide.code('& $py $demo brier')
guide.p('Kết quả vid6:16, seed 101, horizon 16: Brier 0,40836942432941514. Giá trị tính lại trùng dòng lưu. Khoảng cách bình phương tới target_frequency là 0,10368192432941514 và không được dùng thay Brier.')
guide.sub('Ranh giới thích nghi của clip thật')
guide.code('& $py $demo segments --clip vid1')
guide.p('Dùng mô hình full/adaptive_501 đã lưu: 16 đoạn, penalty 0,1259423207419573, cụm dự đoán 8. ends_atomic tính bằng cửa sổ 4 bước: [2,12,18,20,31,33,44,46,50,56,60,63,66,74,76,79]. Mã cụm 8 chưa phải tên hành động.')
guide.sub('Ví dụ công thức tự dựng')
guide.code('& $py $demo metrics')
guide.p('In V=0,685714 khi h=0,8,c=0,6; Brier one-hot=1,28; support=0,5; tỷ lệ có điều kiện=2/3. Phần này có nhãn TOY EXAMPLES ONLY.')

guide.page('Dữ liệu đầu vào và QSR của Duckworth')
guide.p('Slide 12-14. Đầu vào của pipeline đã là skeleton, vị trí/hướng robot và tâm vật thể. Mỗi clip có quan sát theo frame. Code đưa tay từ hệ camera sang hệ bản đồ để so quan hệ với vật thể.')
guide.p('File nên mở: D:/KLTN/duckworth_reproduction/src/duckworth/observations.py. Các hàm load_clip, filter_camera và camera_to_map xử lý việc đọc clip, lọc tọa độ và đổi hệ tọa độ. features.py gọi QSRLib và gom histogram.')
guide.snippet('duckworth_reproduction/src/duckworth/features.py',41,63)
guide.p('Đọc đoạn cấu hình từ trên xuống: tập thực thể tham gia quan hệ, các ngưỡng khoảng cách, lựa chọn QTC, cấu hình tạo graphlet. Đơn vị khoảng cách là mét ở tọa độ tương ứng. Cấu hình source đã được giữ để so tái lập. Không đọc sơ đồ luận án rồi nhận mọi chi tiết thư viện đều tương đương.')
guide.p('Hình nguồn trong slide 12 là Hình 6.8, trang PDF 144. Ba hình QSR ở slide 13 lấy từ trang PDF 83-85 của luận án. Hình minh họa graphlet trên slide 17 giải thích interval graph, không phải giải mã một graphword cụ thể.')

guide.page('LSA, LDA và bảng so B1')
guide.p('Slide 15-16. Mở D:/KLTN/duckworth_reproduction/src/duckworth/learning.py để xem TF-IDF, SVD và chấm cụm. Gibbs LDA dùng số đếm nguyên trong file bên dưới.')
guide.snippet('duckworth_reproduction/run_lda_control.py',22,40)
guide.p('Code kiểm tra số đếm không âm và nguyên, lọc từ theo số clip chứa từ, khởi tạo Gibbs LDA bằng cấu hình rồi lấy argmax topic cho mỗi clip. Biến accepted giữ mặt nạ qua ngưỡng. Khi so số với nguồn cần dùng đúng mặt nạ này.')
guide.p('Cấu hình: D:/KLTN/duckworth_reproduction/configs/lda_control.json. Kết quả nguồn để so: Hình 6.13a, trang PDF 155. Tệp kiểm tra: D:/KLTN/duckworth_reproduction/outputs/lda_control/reproduction_review.json.')
guide.p('LSA có trung bình 433,3 clip được chấm trong chạy hiện tại, nguồn chấm 493. Vì vậy không trình bày 0,68951 như một cải tiến so 0,68 của nguồn. LDA seed 1 dùng 486 clip so 487 của nguồn, V 0,62185 so 0,63.')
guide.sub('Phạm vi lệnh huấn luyện gốc')
guide.p('Điểm vào là run_lda_control.py với tham số --workers. Nó ghi vào outputs/lda_control đã có. Không đưa lệnh train này vào demo tại buổi báo cáo. Nếu cần thực nghiệm mới, tạo thư mục kết quả phiên bản mới và kiểm tra cơ chế đăng ký trước khi chạy. Các lần train toàn bộ không được chạy lại trong bước chuẩn bị tài liệu này.')

guide.page('Nhãn, V-measure và giao thức ngày riêng')
guide.p('Slide 19-20. Phần fit chỉ nhận đặc trưng. Sau khi lưu các mô hình, phần evaluate đọc nhãn thật để chấm. Dòng thứ hai trong label.txt mới là hoạt động.')
guide.snippet('classical_sequence_study/evaluate.py',14,26)
guide.p('read_labels kiểm tra định dạng hai dòng và xác nhận đúng 11 nhãn. scores gọi V, ARI, homogeneity và completeness trên nhãn thật y và cụm p. Đây là nơi giải thích V không phụ thuộc tên mã cụm.')
guide.p('V toàn tập chấm phân hoạch trên cả 493 clip. V tách ngày chấm riêng từng ngày rồi lấy trung bình đều năm ngày, sau đó trung bình qua năm seed. Hai cột không dùng cùng bài toán suy luận.')
guide.snippet('v7_pre2018_validation/pipeline.py',211,222)
guide.p('predict biến đổi đặc trưng bằng keep/idf đã fit ở train, tìm láng giềng train và bỏ phiếu bằng mã cụm train. Số láng giềng được đọc từ cấu hình; giao thức hiện tại dùng 5. Không có nhãn hoạt động trong đoạn này. Đây là adapter dùng cho LDA/V7 trong bảng chung.')
guide.p('Để show số: chạy demo results rồi chỉ cột heldout_day. Không nối mã cụm từ các fold độc lập thành một phân hoạch chung.')

guide.page('V1-V6 và bộ phân nhóm V7')
guide.p('Slide 22-28. Mở D:/KLTN/duckworth_reproduction/RESULTS.md để xem lịch sử theo phiên bản, sau đó mở results.json của phiên bản cần đối chiếu. Tên thư mục chính xác có trong danh mục nguồn của script.')
guide.snippet('v7_pre2018_validation/pipeline.py',147,165)
guide.p('fit_weighting tính df và IDF trên train. transform dùng log1p và L2. graph lấy k láng giềng, dùng hợp hai hướng để tạo support, rồi đặt trọng số theo khoảng cách và sigma hai đầu. Thừa số chuẩn hóa chung cuối hàm không đổi mẫu láng giềng.')
guide.p('Phần train_model ngay sau đó gọi SpectralClustering với assign_labels="kmeans" cho V7-2017. Bản V7 lịch sử dùng cluster_qr, có kết quả khác. Đồ thị V7 có nút là clip; đồ thị graphlet bên trong một clip có nút quan hệ/thực thể theo biểu diễn nguồn.')
guide.p('Khi nói các thất bại: V1/V2 kiểm tra trọng số tin cậy; V3 thêm nền; V4/V5 thêm bốn pha và đồng thuận; V6 ghép đồ thị word/topic. Mỗi kết luận bám tiêu chí và đối chứng của phiên bản đó. Không dùng bảng tổng hợp các seed khác nhau để xếp hạng tuyệt đối V1-V8.')

guide.page('Brier, decoder và Online LDA trong V8')
guide.p('Slide 21, 29-31 và 37. Điểm vào cần show là công thức Brier và bộ lọc dữ liệu quan sát.')
guide.snippet('v8_predictive_structure/models.py',18,19)
guide.p('p là phân phối dự báo, y là tần suất vùng tương lai. Công thức lấy kỳ vọng Brier one-hot. visible loại các trường chứa mục tiêu tương lai hoặc thông tin toàn clip trước khi dự báo. Việc kiểm tra không chỉ dựa vào tên hàm; luồng runner cần dự báo trước rồi mới cập nhật khi recording kết thúc.')
guide.snippet('v8_predictive_structure/models.py',29,45)
guide.p('Decoder gom tần suất theo chân trời, vùng hiện tại, nhóm thời lượng và trạng thái. predict làm trơn từ phân phối toàn cục tới Markov rồi trạng thái. Decoder-only vì vậy là đối chứng cần thiết để tách giá trị cập nhật thống kê khỏi đổi cấu trúc biểu diễn.')
guide.p('OnlineVB bắt đầu tại dòng 48 cùng file. __init__ đặt K=12, alpha=1,5, eta=0,65. partial_fit cập nhật thống kê biến phân theo minibatch. K và vocabulary cố định trong bản này. D1 nguồn cho phép phát triển chúng nên chưa phải tái lập trọn D1.')
guide.p('Tệp show số: D:/KLTN/v8_predictive_structure/outputs/v2/evaluation.json. File dự báo thật: outputs/v2/final/v8_101/predictions.jsonl.gz. Helper brier đọc một dòng và tự assert sai lệch dưới 1e-12.')

guide.page('V8: ứng viên, tách và thời điểm học')
guide.p('Slide 29-30. Mở D:/KLTN/v8_predictive_structure/runner.py, tìm forecast, primary_loss, ContinualExperiment, update_completed_recording và gates. Mở models.py, tìm split và GammaGWR để lần theo phần cấu trúc.')
guide.p('Luồng cần giải thích: lấy phần nhìn thấy tại điểm cắt, dự báo vùng tương lai, lưu dự báo, hoàn tất recording, mở dữ liệu hợp lệ cho cập nhật. Ứng viên và mô hình hiện hành dự báo trên các recording tiếp theo để được so.')
guide.p('Sau mỗi năm recording đủ điều kiện có thể tạo ứng viên. Tách trạng thái dùng k-means hai nhóm trên ngữ cảnh đã quan sát. Cổng duyệt yêu cầu giảm Brier ít nhất 0,005 và lỗi anchor tăng không quá 0,01. 33 lần cập nhật được chấp nhận và 23 lần có tách là tổng của năm seed, không phải số lớp hoạt động mới.')
guide.p('Lịch h16/grid chính có 2.397 cửa sổ, 147 clip, 81 recording. Lịch sử và chân trời đều 16 bước quan sát, stride 8. Không đổi bước sang giây nếu chưa xử lý bất thường timestamp. Anchor/audit không được dùng như train.')
guide.sub('Chỗ đối chiếu giới hạn cuối luận án')
guide.p('Mở Bảng 7.1 ở trang PDF 173 của luận án Duckworth. Cột nguồn: VB LDA V 0,66 trên 493, batch LDA 0,71 trên 486, SVM 0,73. Sang models.py đọc K cố định và cấu hình OnlineVB. Kết luận cần nói là đã chạy một đối chứng Online LDA thích nghi cho bài toán V8, chưa tái lập đầy đủ D1.')
guide.sub('Bằng chứng âm cần giữ')
guide.p('Bản no_guard khớp V8 đầy đủ, chưa chứng minh guard hữu ích. Bản no_split đạt 0,35820, tốt hơn V8 0,35899 trong Brier. Các thao tác tách đã chạy được chưa đồng nghĩa cải thiện dự báo.')

guide.page('Ba phần và bảo toàn histogram')
guide.p('Slide 32-33. File phase_counts dựng vector ba phần từ cache interval của từng graphlet.')
guide.snippet('adaptive_graphlet_study/adaptive_common.py',27,42)
guide.p('Mỗi cache có frames và occurrences=(word,start,end). Lấy trung điểm để đặt vào phần 0,1,2. Cộng cả ba phần khôi phục counts ban đầu. assert_allclose là kiểm tra bảo toàn. Cuối cùng reshape nối ba histogram thành một vector.')
guide.p('Đây là chia offline vì cần frames toàn clip. Nó chưa dự báo ranh giới tương lai. Ranh giới một phần có thể cắt ngang một hành động ngữ nghĩa. Cách gán trung điểm làm mỗi occurrence được đếm đúng một lần.')
guide.code('& $py $demo graphlet --clip vid1')
guide.p('Chỉ vào dòng total 12 và thirds [2,2,8] của graphword nhiều nhất. Đọc “12 lần cấu trúc xuất hiện, tập trung ở phần cuối”. Chưa gán tên hoạt động cho mã băm.')
guide.sub('Kết quả và giới hạn')
guide.p('Ba phần spectral đạt V toàn tập 0,71271, tách ngày 0,59030. Các điểm này đã được tái tạo từ interval cache còn lại và chạy lại năm seed trên toàn tập cùng năm fold. So với histogram-medoids tách ngày 0,65796 để giữ đúng đối chứng mạnh.')

guide.page('DTW và phân đoạn n đoạn')
guide.p('Slide 34-36. Cửa sổ graphlet trong core.py chia khối lượng occurrence theo chồng lấn. DTW sau đây so hai chuỗi vector mà vẫn giữ thứ tự.')
guide.snippet('classical_sequence_study/core.py',111,120)
guide.p('Mỗi ô nhận chi phí cục bộ cộng min ba đường tới. Kết quả chia n+m. Code hiện tại không chuẩn hóa theo số bước của đường ghép tối ưu. So chuỗi bằng DTW và tìm ranh giới bằng DP là hai bài toán khác nhau.')
guide.snippet('adaptive_graphlet_study/adaptive_core.py',17,30)
guide.p('costs[0]=-penalty khiến tổng phạt là penalty nhân số đoạn trừ 1. dispersion dùng tổng bình phương lệch trong đoạn, tính nhanh qua Gram matrix. previous lưu điểm cắt tối ưu để truy ngược. Không có bước pruning PELT.')
guide.p('AdaptiveEncoder.fit tính thang nhiễu từ train. transform_clip dùng cửa sổ 4 bước, minimum=2, penalty=noise_scale×log(n). uniform_matched đổi ranh giới sang đều và giữ số đoạn. fixed3_dtw dùng ba nhóm cửa sổ. Sau đó pool, TF-IDF, DTW và k-medoids.')
guide.code('& $py $demo segments --clip vid1')
guide.p('16 đoạn của vid1 là kết quả mô hình full/adaptive_501 đã lưu. ends_atomic không phải giây hoặc tên giai đoạn. Điểm tốt/xấu phải đọc trên toàn bộ tập đánh giá, không suy ra từ một clip demo.')

guide.page('Hai tài liệu cô gửi và phần code đã có')
guide.sub('LP-Mine, slide 1-3 và 6-11')
guide.p('PDF: D:/KLTN/part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf. Đọc trang PDF 5-7 để xem tạo stay point, địa điểm, khai phá mẫu và gán thời gian. Trang 8-9 là đánh giá.')
guide.p('Code tham chiếu: D:/KLTN/lp_mine_reproduction/src/lpmine/geolife.py cho điểm dừng/cụm, mining.py cho support/mẫu và predictability, temporal.py cho khoảng thời gian. Mã nguồn dự án không được nhận là chính cài đặt CLOSET+/CloSpan của tác giả. Snapshot, cohort và chi tiết coreset vẫn là giới hạn tái lập.')
guide.sub('Rashidi, slide 4-5 và 9-11')
guide.p('PDF: D:/KLTN/part2/p_rashidi_120707.pdf. Trang PDF 30-41 cho FPAM, 45-53 cho HAM, 89-96 cho AAM, 125-139 cho các kịch bản đánh giá.')
guide.p('Code demo khái niệm: D:/KLTN/demonstrations/pattern_concepts.py. Đọc để minh họa cách đếm và mẫu. Không giới thiệu demo như bản chạy đầy đủ FPAM/HAM/AAM. Hệ nguồn còn có phản hồi người dùng và tự động hóa.')
guide.sub('Demo công thức đã kiểm tra')
guide.code('& $py $demo metrics')
guide.p('Support 2/4 và tỷ lệ điều kiện 2/3 là ví dụ tự dựng. Chúng giúp giải thích mẫu số. Kết quả LP-Mine khoảng 0,73 ở min support 0,1 là predictability tác giả báo cáo cho mẫu tuần tự, không phải accuracy của dự án.')
guide.sub('Nhánh cập nhật cộng dồn, slide 40')
guide.p('Mở D:/KLTN/history_transition_study/incremental_v7.py và online_v7.py. Kết quả nằm ở outputs/incremental_v1/evaluation.json. Các bản cập nhật cộng dồn giảm khoảng 98% CPU riêng cập nhật thống kê và xác suất khớp. Đây là hướng phụ đã có code, chưa là phép đo tốc độ robot.')

guide.page('Các tệp còn thiếu và cách báo cáo đúng')
guide.sub('Script audit thời gian cũ đã mất')
guide.p('Thư mục D:/KLTN/_audit/temporal_phases_20261014 không còn. Một số script evaluate/diagnose/verify của nhánh thích nghi vẫn tham chiếu hiện vật ở đó. Vì vậy không nhận rằng mọi lệnh full pipeline cũ đều chạy nguyên trạng.')
guide.p('Trong bước chuẩn bị báo cáo, ba phần spectral được tái tạo từ cache còn lại và chạy lại khớp. PCA32 toàn tập cũng khớp 0,68519. Mốc PCA32 tách ngày lịch sử 0,59581 chưa tái kiểm chứng được bằng code còn lại; thử adapter 5NN hiện tại cho 0,58012. Nguyên nhân khác biệt chưa được cô lập. Bảng slide không dùng mốc đó làm kết luận chính.')
guide.sub('Phạm vi đã kiểm tra cho các số báo cáo')
guide.p('Đã chấm lại 480 hiện vật assignments đã lưu của nhánh cổ điển/thích nghi bằng 11 nhãn đúng. Đã tính lại Brier trên 128.125 dòng dự báo lưu của các phương pháp chính được kiểm tra. Sai lệch của các phép tính này bằng 0. Kiểm tra này xác nhận phép chấm trên hiện vật, không thay thế việc tái huấn luyện tất cả mô hình.')
guide.sub('Tái kiểm tra riêng cho bộ báo cáo')
guide.p('Script phục hồi và đối chiếu nằm trong thư mục phụ _build/audit_evidence.py của bộ báo cáo. Nó ghi kết quả vào thư mục phụ này và dùng cache/mô hình nghiên cứu hiện có. Cần chạy bằng môi trường nghiên cứu, từ cấu trúc D:/KLTN đang giữ. Không cần chạy trong buổi trình bày.')
guide.code("& $py 'D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/_build/audit_evidence.py'")
guide.sub('Khi demo không mở được cache hoặc model')
guide.p('Kiểm tra đường dẫn Python đúng môi trường .venv, kiểm tra nguyên thư mục outputs và tên clip vid1. Nếu máy khác thiếu dữ liệu, dùng bảng số trong PDF và báo rõ đang xem kết quả đã lưu. Không tự tạo dữ liệu thay thế rồi trình bày như một lần chạy Leeds.')

guide.page('Bảng tra slide, code và bằng chứng')
maps=[
 ('1-11','lp_mine_reproduction/src/lpmine/geolife.py; mining.py; temporal.py; demonstrations/pattern_concepts.py','LP và R, trang PDF ghi dưới từng slide.'),
 ('12-16','duckworth_reproduction/src/duckworth/observations.py; features.py; learning.py; run_lda_control.py','outputs/lda_control/reproduction_review.json; outputs/author_2017/lsa_results.json.'),
 ('17-21','features.py; classical_sequence_study/evaluate.py; v8_predictive_structure/models.py','Cache occurrence; labels; predictions.jsonl.gz.'),
 ('22-26','duckworth_reproduction/RESULTS.md và các script phiên bản trong cùng thư mục','results.json V1-V6, đường dẫn đầy đủ trong sổ tay.'),
 ('27-28','v7_pre2018_validation/pipeline.py','V7 lịch sử và classical_sequence_study/outputs/v1/evaluation.json.'),
 ('29-31,37','v8_predictive_structure/models.py; runner.py; data.py','outputs/v2/evaluation.json; D PDF 173, Bảng 7.1.'),
 ('32-36','adaptive_graphlet_study/adaptive_common.py; adaptive_core.py; classical_sequence_study/core.py','adaptive_graphlet_study/outputs/v1/evaluation.json và model đã lưu.'),
 ('38-40','history_transition_study/incremental_v7.py; online_v7.py','Đề xuất phân đoạn/ghép mới chưa có số mới. Incremental có outputs/incremental_v1/evaluation.json.')]
for slides,code,evidence in maps:
 guide.sub('Slide '+slides);guide.p('Code dưới D:/KLTN/: '+code,True);guide.p('Bằng chứng: '+evidence,True)
guide.p('Khi giải thích code, chỉ dòng tính toán cốt lõi, mô tả đầu vào và đầu ra, rồi nối với bảng kết quả. Không cần đọc toàn bộ file trước cô.')

guide.page('Tra code các phiên bản V1-V7')
guide.p('Các đường dẫn dưới đây trỏ tới script đã có trong dự án. Mở file để xem cấu hình, worker, phép chấm và tệp kết quả mà script ghi. Đây là bảng tra phục vụ giải thích, không phải một lần huấn luyện mới.')
for version,file,explain in [
 ('V1','run_extension.py','Trích đặc trưng và so trọng số tin cậy, cân bằng, đồng thuận trên cùng cohort.'),
 ('V2','run_consensus_confirmation.py','model_worker chạy các khởi tạo mới. paired_interval và stratified_bootstrap phân tích chênh lệch so đối chứng.'),
 ('V3','run_background.py','model_worker so cấu hình nền và đối chứng cùng engine. Nhánh này có môi trường NumPy riêng được ghi trong README, không mặc định dùng môi trường demo.'),
 ('V4','run_temporal.py','feature_worker lưu occurrence theo thời gian; build_features dựng biểu diễn bốn pha; model_worker chạy đối chứng.'),
 ('V5','run_temporal_confirmation.py','main dùng đặc trưng V4 và cấu hình xác nhận để kiểm tra lại đồng thuận trên nhóm seed mới.'),
 ('V6','run_manifold.py','main dựng và so nhánh word, topic và hợp nhất. Nhánh word-only là tín hiệu dẫn sang V7.'),
 ('V7 lịch sử','run_manifold_confirmation.py','Xác nhận lựa chọn word-only đã công khai. Không đồng nhất script này với pipeline V7-2017 dùng ở bảng tách ngày.')]:
 guide.sub(version)
 guide.p('D:/KLTN/duckworth_reproduction/'+file,True)
 guide.p(explain)
guide.p('Tệp results.json cho từng phiên bản nằm trong danh mục nguồn của script thuyết trình. Khi đọc một kết luận, giữ cùng cấu hình, nhóm seed, mặt nạ clip và đối chứng được ghi ở phiên bản đó.')

if __name__=='__main__':
 from rewrite_script import build as build_study_script
 n=build_study_script();m=guide.build()
 (BUILD/'document_manifest.json').write_text(json.dumps({'script_pages':n,'guide_pages':m},indent=2),encoding='utf-8')
