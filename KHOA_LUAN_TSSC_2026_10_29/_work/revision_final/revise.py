from pathlib import Path
import json, re
from PIL import ImageFont
from docx import Document
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Pt
from pptx.opc.packuri import PackURI
from method import build as method
import tradeoff, data_visual

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[1]
SRC=PROJECT/'Trinh_chieu'/'KLTN_Hoc_khong_giam_sat.pptx'
OUT=SRC.with_stem(SRC.stem+'_ban_cuoi')
prs=Presentation(SRC)
orig={i:s for i,s in enumerate(prs.slides,1)}
rows={r['n']:r for r in json.loads((HERE.parent/'full_v3/content_polished.json').read_text(encoding='utf8'))}
PX=9525
INK='192D40'; BLUE='335E7C'; TEAL='307875'; PALE='E9F3F2'; MUTE='506579'; LIGHT='EDF3F8'; LINE='CBD7E1'
def rgb(s):return RGBColor.from_string(s)
def coords(*vs):return [int(v*PX) for v in vs]
def rect(sl,x,y,w,h,fill):
    sh=sl.shapes.add_shape(MSO_SHAPE.RECTANGLE,*coords(x,y,w,h))
    sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill);sh.line.fill.background()
    return sh
def font(size,bold):
    return ImageFont.truetype('C:/Windows/Fonts/arial'+('bd' if bold else '')+'.ttf',size*3)
def text(sl,val,x,y,w,h,sz=26,bold=False,color=INK,align=None):
    f=font(sz,bold); lines=[]
    for given in val.split('\n'):
        line=''
        for word in given.split():
            trial=(line+' '+word).strip()
            if line and f.getlength(trial)/3>w-5: lines.append(line);line=word
            else:line=trial
        lines.append(line)
    sh=sl.shapes.add_textbox(*coords(x,y,w,h));tf=sh.text_frame;tf.word_wrap=False
    tf.margin_top=tf.margin_bottom=tf.margin_left=tf.margin_right=0
    for i,line in enumerate(lines):
        p=tf.paragraphs[0] if not i else tf.add_paragraph()
        p.text=line;p.font.name='Arial';p.font.size=Pt(sz*.75);p.font.bold=bold;p.font.color.rgb=rgb(color)
        p.space_after=p.space_before=Pt(0);p.line_spacing=Pt(sz*.75*1.23)
        if align:p.alignment=align
    if len(lines)*sz*1.23>h+2:print('Check text',w,h,sz,val)
    return sh
def remove(sh):
    el=sh._element;el.getparent().remove(el)
def clear(sl):
    for sh in list(sl.shapes):remove(sh)
def bg(sl,c='FFFFFF'):
    sl.background.fill.solid();sl.background.fill.fore_color.rgb=rgb(c)
def header(sl,title,num,src=''):
    size=43
    while font(size,True).getlength(title)/3>1190:size-=1
    text(sl,title,44,43,1194,62,size,True)
    rect(sl,44,118,1190,1.4,LINE);rect(sl,44,116,94,5,TEAL)
    if src:text(sl,src,44,671,1106,32,16,False,MUTE)
    text(sl,num,1160,669,75,32,17,True,MUTE,PP_ALIGN.RIGHT)
def stripes(sl,pairs):
    row_h=min(138,480/len(pairs))
    top=145+(484-row_h*len(pairs))/2
    for i,(name,desc) in enumerate(pairs):
        y=top+i*row_h
        rect(sl,44,y,1190,1,LINE)
        text(sl,name,53,y+20,348,row_h-22,28,True,BLUE)
        text(sl,desc,422,y+20,795,row_h-22,27)
def note(sl,v,s):sl.notes_slide.notes_text_frame.text=v+'\n\n'+s
def compact_source(k):
    refs={4:'',8:'',9:'Bảng 2.1–2.2 của khóa luận.',18:'Duckworth [1], mục 2.3.1 của khóa luận.',19:'Duckworth [1], mục 2.3.1–2.3.2.',21:'Mô hình LDA [8]. Các tỷ lệ trong hình là giả định.',25:'Hình 3.1 và Bảng 3.1.',27:'Bảng 3.2 và Hình 3.2.',29:'Công thức (3.5).',30:'Công thức (3.6)–(3.8).',32:'Thuật toán 3.1. Đồ thị tám đỉnh dùng để minh họa.',33:'Hình 3.2. Ví dụ với ba graphword A, B, C.',34:'Công thức (3.10)–(3.13).',35:'Thuật toán 3.3.',41:'Leeds, Mobile robot observing kitchen activities. Hình 4.1, Bảng A.1.',43:'Rosenberg và Hirschberg [15]. Các chỉ số bổ sung theo [16–17].',44:'Bảng 4.4. Điểm trung bình qua năm lần chạy (hạt giống 501–505).',45:'Bảng 4.6. Điểm trung bình qua năm lần chạy trên 493 clip.',46:'Bảng 4.5 và Bảng B.1. Điểm trung bình qua năm lần chạy.',47:'Hình 4.3 và Bảng B.2.',36:'Công thức (3.16)–(3.17).',38:'Mục 3.5, công thức (3.18).',40:'Bảng 4.1–4.2.',42:'Bảng 4.3.'}
    if k in range(10,16):return rows[k]['source'].split(', ',1)[-1]+'.'
    if k in (28,31,37):return {28:'final_temporal_study/core.py, dòng 16–57 và 66–87.',31:'final_temporal_study/core.py, dòng 100–109. v7_pre2018_validation/pipeline.py, dòng 155–166.',37:'graph_topic_duration_study/gt_core.py, dòng 40–130.'}[k]
    return refs.get(k,'')
titles={4:'Động cơ nghiên cứu từ một quy tắc điều khiển theo giờ',8:'Bài toán phân nhóm clip tương tác người–vật thể',9:'Các hướng học hành vi từ dữ liệu quan sát',18:'Từ quỹ đạo bàn tay đến mẫu quan hệ định tính',19:'Graphword và biểu diễn số đếm toàn clip',21:'Phân phối clip–chủ đề và chủ đề–từ trong LDA',25:'Hai nhánh phương pháp dùng chung các lần xuất hiện graphword',26:'Tư thế người và tâm vật thể trong dữ liệu Leeds',27:'Gán mỗi lần xuất hiện vào một trong ba phân đoạn',29:'Trọng số TF-IDF của cặp graphword–phân đoạn',30:'Đồ thị tương đồng giữa các clip',32:'Phân cụm phổ trên đồ thị tương đồng',33:'Biểu diễn số đếm ghép của TriG-LDA',34:'Điều chuẩn đồ thị trong mô hình chủ đề',35:'Ước lượng tham số bằng thuật toán EM tổng quát',40:'Cấu hình thực nghiệm và điều kiện tái lập',41:'Phân bố 493 clip theo 11 lớp hành vi tham chiếu',42:'Hai phép lọc từ vựng trong TSSC và TriG-LDA',43:'Đánh giá phân hoạch trên toàn bộ tập quan sát',44:'Ba phân đoạn đạt V-measure cao nhất trong tám cấu hình',45:'Kết quả phân nhóm trên 493 clip',46:'Ảnh hưởng của biểu diễn, khởi tạo và hệ số điều chuẩn',47:'TriG-LDA đạt tiêu chí dừng ở vòng 580 trong cả năm lần chạy',49:'Giới hạn thực nghiệm và hướng phát triển',50:'Kết luận',28:'Mã hóa một lần xuất hiện vào cột từ–đoạn',31:'Thiết lập bộ phân cụm phổ',36:'Cập nhật một hàng phân phối chủ đề bằng phép chia đôi',37:'Hiện thực bước kỳ vọng và cập nhật tham số MAP',38:'Chi phí tính toán và điều kiện hội tụ',10:'Học tăng dần theo ngữ cảnh của Chua và cộng sự',11:'ActCLR học biểu diễn từ chuỗi khớp',12:'TW-FINCH phân nhóm khung hình theo đặc trưng và thời gian',13:'Học đồng thời biểu diễn và phân cụm bằng nhãn giả',14:'ASOT và vận tải tối ưu không cân bằng',15:'CLOT liên kết biểu diễn khung hình và đoạn',
'features':'Số đếm theo đoạn của hai clip có cùng số đếm toàn cục','protocol':'Gibbs LDA tái lập và mốc tham chiếu của Duckworth','trade':'Độ đồng nhất và độ đầy đủ của hai phân hoạch'}
custom={
8:[('Đầu vào','Mỗi clip có ranh giới xác định trước. Số cụm được đặt bằng 11, tương ứng với số lớp hành vi tham chiếu.'),('Bước học','Từ chuỗi quan hệ người–vật thể, mô hình gom các clip có biểu diễn tương đồng mà không dùng nhãn hành vi.'),('Câu hỏi nghiên cứu','Mức phù hợp giữa cụm và lớp hành vi thay đổi thế nào khi biểu diễn giữ lại vị trí xuất hiện của các tương tác?')],
9:[('Học tăng dần','Chua và cộng sự cập nhật mô hình khi có thêm quan sát về hoạt động và ngữ cảnh.'),('Học biểu diễn và phân đoạn','ActCLR khai thác chuyển động của khớp. TW-FINCH, ASOT và CLOT dùng thông tin thời gian để phân đoạn hoạt động.'),('Học từ tương tác','Duckworth mã hóa quan hệ người–vật thể thành mẫu cục bộ. Khóa luận kế thừa cách mã hóa này để phân nhóm các clip đã có ranh giới.')],
40:[('Phân cụm phổ','K = 11, bộ giải ARPACK. Mỗi lần chạy K-means dùng 20 khởi tạo.'),('Mô hình chủ đề','TriG-LDA khởi tạo 90% khối lượng theo cụm TSSC và chia đều 10% còn lại. Cấu hình mặc định dùng ρ = 1, tối đa 600 vòng MAP.'),('Điều kiện chạy','Năm hạt giống 501–505 trên cùng 493 clip. CPU Ryzen 5 6600H, RAM 16 GB, Python 3.12.10.')],
42:[('Từ vựng đầu vào','Toàn tập có 20.647 graphword trước khi lọc.'),('TSSC','Lọc theo từng cặp từ–đoạn. Một cặp được giữ nếu xuất hiện trong ít nhất sáu clip. TF-IDF được tính trên những cột còn lại.'),('TriG-LDA','Lọc theo graphword trên toàn clip. Có 2.875 từ đạt ngưỡng sáu clip. Ghép bốn khối đếm tạo ra 11.500 chiều.')],
43:[('Giao thức','Cả 493 clip cùng tham gia tạo biểu diễn, dựng đồ thị và học nhóm. Nhãn hành vi chỉ dùng để đối chiếu sau khi học.'),('Đồng nhất và đầy đủ','Độ đồng nhất h giảm khi một cụm chứa nhiều lớp. Độ đầy đủ c giảm khi các clip của cùng một lớp bị phân tán qua nhiều cụm.'),('Chỉ số tổng hợp','V-measure là trung bình điều hòa của h và c. ARI và AMI hiệu chỉnh mức phù hợp kỳ vọng do ngẫu nhiên.')],
49:[('Môi trường quan sát','Đánh giá hiện tại dùng dữ liệu khu bếp Leeds. Cần thu thêm dữ liệu từ người dùng và không gian khác để đánh giá khả năng khái quát.'),('Ranh giới clip và số cụm','Hai đại lượng này được cung cấp trước. Hướng tiếp theo là xác định điểm chuyển hoạt động và ước lượng số cụm từ dữ liệu.'),('Khả năng thích nghi','Để ứng dụng trong nhà thông minh, cần thử nghiệm cập nhật nhóm khi thói quen thay đổi và đánh giá tác động của quyết định điều khiển thiết bị.')],
50:[('Biểu diễn thời gian','Chia clip thành ba phần và đếm mẫu tương tác theo vị trí cho V-measure cao nhất trong tám cấu hình TSSC đã khảo sát.'),('Phân nhóm hành vi','Trên 493 clip Leeds, TSSC đạt V = 0,71271. Gibbs LDA tái lập trên cùng tập đạt 0,61491.'),('Mở rộng chủ đề','TriG-LDA bổ sung phân phối chủ đề cho từng clip và phân phối graphword cho từng chủ đề. Ở ρ = 1, V đạt 0,70806.')]}
main=[1,4,8,9,26,41,18,19,25,27,'features',29,30,32,33,21,34,35,43,44,'protocol','trade',46,49,50]
extra=[45,47,40,42,28,31,36,37,38,10,11,12,13,14,15]
order=main+extra
# Keep technical details accessible after the main talk.
new={}
for k in ('features','protocol','trade'):
    new[k]=prs.slides.add_slide(prs.slide_layouts[6]);clear(new[k]);bg(new[k])
slides={**orig,**new}
ids=prs.slides._sldIdLst
id_map={s.slide_id:el for s,el in zip(prs.slides,list(ids))}
keep_ids={k:slides[k].slide_id for k in order}
used=set(keep_ids.values())
for el in list(ids):
    ids.remove(el)
    if int(el.id) not in used:prs.part.drop_rel(el.rId)
for k in order:ids.append(id_map[keep_ids[k]])
src_new={'features':'Ví dụ giả định theo mục 3.3.1, công thức (3.1)–(3.3).','protocol':'Bảng 4.6–4.7. Duckworth [1], Hình 6.13(a).','trade':'Bảng 4.6. Điểm trung bình qua năm lần chạy trên 493 clip.'}
notes_new={'features':'A và B là hai graphword giả định. Hai clip có cùng số đếm toàn cục. Mã hóa cặp từ–đoạn giữ được sự khác nhau giữa hai đầu clip.','protocol':'Chỉ phép đối sánh giữa TSSC và Gibbs LDA tái lập sử dụng cùng 493 clip. Duckworth báo cáo tập con qua ngưỡng chấp nhận.','trade':'Độ đồng nhất đo mức tập trung của từng cụm vào một lớp. Độ đầy đủ đo mức quy tụ của một lớp vào cùng cụm.'}
for i,k in enumerate(order):
    sl=slides[k];bg(sl)
    if k==1:
        clear(sl);bg(sl,'F5F8FA')
        text(sl,'KHÓA LUẬN TỐT NGHIỆP',55,70,1100,45,21,True,TEAL)
        rect(sl,55,145,95,6,TEAL)
        text(sl,'Nghiên cứu kỹ thuật tự học không giám sát\nđể phân tích hành vi con người',55,200,1180,185,51,True)
        text(sl,'Phân nhóm clip tương tác người–vật thể trên bộ dữ liệu Leeds',57,444,1150,92,30,False,BLUE)
        rect(sl,55,555,1158,1.5,LINE)
        text(sl,'TSSC   /   Phân cụm phổ ba phân đoạn',57,589,600,64,22,True)
        text(sl,'TriG-LDA   /   Mô hình chủ đề điều chuẩn đồ thị',646,589,585,68,22,True)
        continue
    num=str(i+1).zfill(2) if i<len(main) else f'PL {i-len(main)+1:02d}'
    if isinstance(k,str):
        method(sl,k) if k!='trade' else tradeoff.build(sl)
        header(sl,titles[k],num,src_new[k]);note(sl,notes_new[k],src_new[k]);continue
    if k in custom or k==26 or 10<=k<=15:
        clear(sl)
        if k==8:data_visual.problem(sl)
        elif k==26:data_visual.build(sl)
        else:stripes(sl,custom[k] if k in custom else [(b['heading'],b['body']) for b in rows[k]['blocks']])
    else:
        for sh in list(sl.shapes):
            yp=round(sh.top/PX); v=sh.text if sh.has_text_frame else ''
            if yp in (35,116,164,674) or v.startswith(('Dòng m =','Tình huống minh họa','Minh họa các bước mã hóa','Ví dụ giả định ·','Minh họa thang đo cục bộ','Ví dụ tính toán minh họa','Từ vựng minh họa A','Ví dụ minh họa ·','Bóc tách thay đổi')):
                remove(sh);continue
            sh.top-=round(85*PX)
            if k in (41,44,47) and sh.has_chart:
                sh.top=round(157*PX);sh.height=round(444*PX)
                if k==44:
                    chart=sh.chart
                    for series in chart.series:series.smooth=False
                    chart.category_axis.axis_title.text_frame.text='Số phân đoạn m'
                    chart.value_axis.minimum_scale=0.64;chart.value_axis.maximum_scale=0.74;chart.value_axis.major_unit=0.02
                    chart.category_axis.tick_labels.font.size=Pt(14)
                    chart.value_axis.tick_labels.font.size=Pt(14)
                    for para in chart.category_axis.axis_title.text_frame.paragraphs:
                        para.font.name='Arial';para.font.size=Pt(16)
            if k==29 and v.startswith('Các vector khác không'):
                x,y,w,h=(t/PX for t in (sh.left,sh.top,sh.width,sh.height)); remove(sh)
                text(sl,'Đưa mỗi vectơ có độ dài dương về độ dài 1. Giữ nguyên vectơ 0.',x,y,w,h,24)
            if k==44 and (v.startswith('Xu hướng quan sát') or v.startswith('Tăng số đoạn') or v.startswith('Phạm vi kết luận') or v.startswith('Khảo sát S')):
                remove(sh)
            if k in (45,46) and sh.has_table:sh.top=round(158*PX)
            if k==46 and v.startswith('Giữ ρ ='):remove(sh)
        if k==4:text(sl,'Trong tình huống giả định này, lịch tắt đèn và điều hòa vẫn giữ nguyên khi người ở chuyển sang làm việc tại nhà.',47,562,1182,70,24,False,MUTE)
        if k==29:text(sl,'D là số clip. Với cột j, h là số lần xuất hiện trong clip đang xét, còn df là số clip có ít nhất một lần xuất hiện ở cột đó.',44,547,1189,97,24,False,BLUE)
        if k==34:text(sl,'Ma trận L là Laplacian chưa chuẩn hóa. Hạng phạt tăng theo trọng số cạnh và bình phương khoảng cách giữa hai phân phối chủ đề.',44,548,1189,97,24,False,BLUE)
        if k==18:text(sl,'Các khoảng quan hệ cùng thứ tự xuất hiện tạo thành một mẫu đồ thị cục bộ (graphlet).',45,578,1180,72,25,False,BLUE)
        if k==19:text(sl,'Mỗi graphword là một mã cho các graphlet tương đương về cấu trúc. Histogram ghi số lần mỗi mã xuất hiện trong clip.',45,565,1185,80,25,False,BLUE)
        if k==25:text(sl,'TSSC cung cấp phân hoạch để khởi tạo TriG-LDA và đồ thị để điều chuẩn phân phối chủ đề.',44,570,1180,80,25,False,BLUE)
        if k==27:text(sl,'Với clip dài 12 bước, trung điểm tương đối t = (s + e) / 24. Hai mốc chia đoạn là 1/3 và 2/3.',44,580,1190,73,25,False,BLUE)
        if k==30:text(sl,'Mỗi đỉnh là một clip. Với 493 clip, bán kính σ của mỗi đỉnh bằng khoảng cách tới láng giềng thứ 23.',44,558,1189,85,25,False,BLUE)
        if k==32:text(sl,'U gồm các vectơ riêng ứng với những trị riêng nhỏ nhất của Laplacian chuẩn hóa. Mỗi hàng của Y là tọa độ phổ của một clip.',44,572,1188,72,25,False,BLUE)
        if k==33:text(sl,'Mỗi lần xuất hiện đóng góp một lần vào khối toàn clip và một lần vào khối phân đoạn chứa trung điểm.',44,575,1189,78,25,False,BLUE)
        if k==44:
            text(sl,'0,68112 → 0,71271',904,205,332,99,33,True,TEAL)
            text(sl,'V-measure khi tăng từ một lên ba phân đoạn.',904,289,329,150,25)
            text(sl,'Số phân đoạn được khảo sát và lựa chọn trên cùng tập 493 clip.',904,432,330,170,25,False,MUTE)
        if k==46:text(sl,'Với biểu diễn ghép và khởi tạo phổ, V tăng từ 0,65920 (ρ = 0) lên 0,70806 (ρ = 1), rồi giảm còn 0,62504 (ρ = 10).',44,540,1188,90,25,False,BLUE)
    source=compact_source(k)
    if k==8:source=''
    if k==26:source='Đại học Leeds, Mobile robot observing kitchen activities (DOI 10.5518/86).'
    header(sl,titles[k],num,source)
    if k in custom:note(sl,'\n\n'.join(a+'. '+b for a,b in custom[k]),rows[k]['source'])
    if k==26:note(sl,'Hình dựng từ tọa độ quan sát của Leeds. Nhãn hành vi chỉ dùng để mô tả clip sau khi chọn ví dụ. Dữ liệu đầu vào sử dụng 14 tâm vật thể học tự động.',source)
# Keep references usable in both the projected PDF and the editable deck.
refs={}
for para in Document(PROJECT/'Pre_final.docx').paragraphs:
    matched=re.match(r'^\[(\d+)\] (.*)',para.text)
    if matched:refs[int(matched.group(1))]=matched.group(2)
author={1:'P. Duckworth (2017)',2:'S.-L. Chua và cộng sự (2022)',3:'S. Sarfraz và cộng sự (2021)',4:'S. Kumar và cộng sự (2022)',5:'M. Xu và S. Gould (2024)',6:'E. Bueno-Benito và M. Dimiccoli (2025)',7:'L. Lin và cộng sự (2023)',8:'D. M. Blei và cộng sự (2003)',14:'P. Duckworth và cộng sự (2016)',15:'A. Rosenberg và J. Hirschberg (2007)',16:'L. Hubert và P. Arabie (1985)',17:'N. X. Vinh và cộng sự (2010)'}
forix=[([1,2,3,4,5,6,7],'Tài liệu tham khảo về phân tích hoạt động'),([8,14,15,16,17],'Tài liệu tham khảo về LDA, dữ liệu và đánh giá')]
for j,(nums,ttl) in enumerate(forix):
    sl=prs.slides.add_slide(prs.slide_layouts[6]);clear(sl);bg(sl)
    sl.part.partname=PackURI(f'/ppt/slides/slide{201+j}.xml')
    gap=72 if j==0 else 90
    for pos,n in enumerate(nums):
        y=143+pos*gap
        citation=refs[n];pub=re.search('‘(.+?)’',citation).group(1).rstrip(',')
        rect(sl,44,y,1190,1,LINE)
        text(sl,'['+str(n)+']',46,y+13,53,40,20,True,TEAL)
        text(sl,author[n],107,y+12,400,60,22,True,BLUE)
        titlebox=text(sl,pub,525,y+11,708,gap-9,22)
        links=re.findall(r'https?://\S+',citation)
        if links:
            for para in titlebox.text_frame.paragraphs:
                for run in para.runs: run.hyperlink.address=links[-1]
    header(sl,ttl,'PL '+str(len(extra)+j+1),'Số thứ tự tài liệu theo danh mục của khóa luận.')
    note(sl,'\n\n'.join(refs[n] for n in nums),'Danh mục tài liệu tham khảo của khóa luận.')
prs.core_properties.title=rows[1]['title']
prs.save(OUT)
print(len(order),'slides;',len(main),'main.',OUT)




