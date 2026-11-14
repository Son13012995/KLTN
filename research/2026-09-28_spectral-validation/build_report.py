"""Produce the Vietnamese report and slide content from verified measured results."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak

ROOT=Path(__file__).resolve().parent;OUT=ROOT/'outputs/v1'
DEST=ROOT.parents[1]/'archive/progress-reports/08_V7_2017'
def read(p):return _layout_json.loads(Path(p).read_text(encoding='utf-8'))
def f(v,n=5):return f'{v:.{n}f}'.replace('.',',')
def percent(v):return f'{100*v:.1f}%'.replace('.',',')
def ms(d):return f(d['mean'])+' ± '+f(d['sd'])
NAMES={'v7_2017':'V7-2017','spectral_global':'Spectral toàn cục','lda':'LDA (Gibbs)',
       'tfidf_kmeans':'TF-IDF + k-means','pca32_kmeans':'PCA32 + k-means',
       'train_prior':'Vùng phổ biến của train','current_region':'Vùng hiện tại'}

def main():
    s=read(OUT/'summary.json');verification=read(OUT/'verification.json');assert verification['passed']
    cfg=read(ROOT/'protocol.json');refs=read(ROOT/'sources.json');days=read(OUT/'temporal_runs.json')
    robot_days=read(OUT/'robot_day_runs.json');DEST.mkdir(parents=True,exist_ok=True)
    full=s['full_cohort'];v=full['v7_2017']['v_measure']['mean'];gain=v-full['lda']['v_measure']['mean']
    robot=s['robot'];ru=robot['v7_2017/updated'];rf=robot['v7_2017/frozen'];rc=robot['current_region/updated'];rp=robot['train_prior/updated'];pca=robot['pca32_kmeans/updated']
    benefit=ru['suffix_frame_coverage']['mean']-rc['suffix_frame_coverage']['mean']
    update=ru['suffix_frame_coverage']['mean']-rf['suffix_frame_coverage']['mean']
    robot_conclusion=('Có lợi ích so với vùng hiện tại trong phép đo này.' if benefit>0 else 'Chưa có lợi ích so với đối chứng vùng hiện tại.')
    update_conclusion=('Cập nhật tăng độ phủ trung bình trong phép đo này.' if update>0 else 'Cập nhật chưa tăng độ phủ trung bình trong phép đo này.')
    decision='Đề nghị chốt phạm vi hệ thống và kết quả thực nghiệm; giới hạn tuyên bố cải tiến theo từng phép đo.'
    coverage_statement='Đã có chuỗi học không nhãn, học lại theo lô và quyết định quan sát có thể chạy lại.'
    status_rows=[['Tiêu chí','Bằng chứng đạt được','Giới hạn'],
      ['Không giám sát','Nhãn hành vi bị chặn khi fit/predict/update','K = 11 đã biết; dữ liệu từng được xem'],
      ['Tự học','Học lại từ 321 lên 357 và 388 clip','Học lại theo lô; không tối ưu online'],
      ['Phục vụ robot','Dự báo vùng từ phần đầu, đo trên 172 clip',robot_conclusion],
      ['Đóng góp','So sánh 5 phương pháp × 5 seed','Kế thừa thuật toán; chưa chứng minh tính mới toàn cầu']]
    pages=[]
    def page(title):
        data={'title':title,'items':[]};pages.append(data);return data['items']
    def para(items,text):items.append(('p',text))
    def table(items,rows,widths=None):items.append(('table',rows,widths))
    a=page('V7-2017: bằng chứng để chốt phạm vi khóa luận')
    para(a,'Báo cáo bổ sung ngày 11/10/2026 | Dữ liệu Leeds Kitchen | Kiểm chứng hồi cứu trên quan sát robot thật')
    para(a,'Tên đề tài: “Nghiên cứu tự học không giám sát hành vi con người phục vụ cho môi trường robot thông minh.”')
    para(a,coverage_statement+' '+decision)
    table(a,[['Kết quả chính','Số đo thực tế'],
       ['Phân cụm V7-2017, cùng 493 clip',ms(full['v7_2017']['v_measure'])+' V-measure'],
       ['Chênh so với LDA cùng 5 seed',('+' if gain>=0 else '')+f(gain)+' V-measure'],
       ['Robot cập nhật: đúng vùng / phủ frame',percent(ru['modal_region_accuracy']['mean'])+' / '+percent(ru['suffix_frame_coverage']['mean'])],
       ['Đối chứng vùng hiện tại: đúng / phủ',percent(rc['modal_region_accuracy']['mean'])+' / '+percent(rc['suffix_frame_coverage']['mean'])]], [.57,.43])
    table(a,status_rows,[.19,.39,.42])
    para(a,'V7-2017 là biến thể thay gán cụm QR bằng k-means. Điểm lịch sử 0,69794 của V7 dùng QR không được gán cho biến thể mới. Các con số ± là độ lệch chuẩn mẫu giữa 5 seed, không phải bất định trên người dùng mới.')
    a=page('Phương pháp và nguồn trước năm 2018')
    para(a,'Pose/robot → quan hệ QDC/QTC/TPCC → histogram QSR graphlets → log(1+count) × log(N/df) → chuẩn hóa L2 → đồ thị kNN → phân cụm phổ + k-means. Nhãn hoạt động chỉ vào bước chấm sau khi đã lưu mô hình và dự đoán.')
    table(a,[['Thành phần','Thiết lập đã khóa'],['Phân cụm','K = 11; df ≥ 6; k = ceil(sqrt(N_train)); 5 seed 101–105'],
       ['Gán cụm','k-means; n_init = 20; ARPACK; eigen_tol = 0'],
       ['Đối chứng LDA','11 topic; 1.000 vòng Gibbs; alpha 0,5; eta 0,03; chấm tất cả clip'],
       ['Suy luận mẫu mới','5NN trên TF-IDF train, bỏ phiếu mã cụm; cùng adapter cho các phương pháp'],
       ['Cập nhật','Học lại toàn bộ các ngày đã hoàn thành; không đưa ngày test vào trước khi dự đoán']],[.25,.75])
    table(a,[['Kỹ thuật','Nguồn chính thức','Năm'],
       ['QSR graphlets và nền tảng robot','Duckworth, luận án Leeds [S2]','2017'],
       ['Phổ + k-means','Ng, Jordan & Weiss, NIPS [S3]','2001'],
       ['Bandwidth cục bộ','Zelnik-Manor & Perona, NIPS [S4]','2004'],
       ['Đồ thị kNN; Laplacian','von Luxburg, Statistics and Computing [S5]','2007'],
       ['LDA / láng giềng','Blei et al. [S6] / Cover & Hart [S7]','2003 / 1967'],
       ['PCA ngẫu nhiên / k-means++','Halko et al. [S8] / Arthur et al. [S10]','2011 / 2007']],[.32,.52,.16])
    para(a,'Tiền lệ gần: Sridhar, Cohn & Hogg 2010 đã kết hợp quan hệ định tính và spectral clustering [S9]. Duckworth 2017 đã có học tăng dần ở chương 7 [S2]. Vì vậy đóng góp là tích hợp, tái lập và kiểm chứng có đối chứng trong phạm vi này; chưa phải thuật toán mới hoặc giải quyết toàn bộ khoảng trống của nguồn.')
    para(a,'Phiên bản thư viện hiện tại là công cụ tính toán. Kỹ thuật QR bị loại khỏi ứng viên chính vì bài xuất bản chính thức năm 2018/2019. Biến thể dùng bandwidth toàn cục được giữ làm đối chứng, không đổi thành kết quả chính sau khi xem điểm.')
    a=page('Kết quả phân cụm trên toàn bộ 493 clip')
    table(a,[['Phương pháp','V-measure ± SD','ARI ± SD','Fit (giây)']]+[[NAMES[m],ms(full[m]['v_measure']),ms(full[m]['ari']),f(full[m]['fit_seconds']['mean'],2)] for m in cfg['methods']],[.29,.27,.27,.17])
    para(a,'Tất cả hàng dùng cùng 493 clip, 5 seed 101–105; độ phủ phân cụm 100% cho cả 5 phương pháp, không loại mẫu theo độ tự tin. LDA là từng fit Gibbs, không đồng nhất với đối chứng đồng thuận 40 fit trong báo cáo V7 cũ. V-measure và ARI đo chất lượng phân cụm, không phải accuracy nhận dạng.')
    para(a,f'V7-2017 chênh {f(gain)} V so với LDA; chênh {f(v-full["pca32_kmeans"]["v_measure"]["mean"])} so với PCA32 + k-means; chênh {f(v-full["spectral_global"]["v_measure"]["mean"])} so với bandwidth toàn cục. Không chọn seed tốt nhất làm đại diện.')
    para(a,'Đây là phân cụm transductive: toàn bộ clip tham gia xây đồ thị. Thử nghiệm không tự chứng minh khả năng nhận dạng người mới, ngày mới hoặc tự xác định số hành vi.')
    ex=s['execution'];prep=ex['preparation']
    table(a,[['Dấu vết thực nghiệm','Giá trị'],['Dữ liệu nguồn','493 clip; 67.486 cặp frame pose/robot; 5 ngày'],
       ['Đặc trưng nửa đầu mới',f"{prep['prefix_frames']:,} frame; {prep['prefix_words']:,} graphword thô"],
       ['Mô hình lưu trên đĩa',str(ex['models'])+' mô hình; gồm full-clip và prefix'],
       ['Trích prefix toàn bộ',f(prep['wall_seconds_this_invocation'],2)+' giây với 4 worker'],
       ['Huấn luyện toàn bộ',f(ex['training']['wall_seconds_this_invocation'],2)+' giây với 4 worker'],
       ['Clip ngắn hơn cửa sổ pose',str(s['dataset']['prefix_shorter_than_pose_filter'])+' / 493; giữ zero-padding của bộ lọc nguồn']],[.44,.56])
    para(a,'Thời gian fit gồm học trọng số và mô hình từ histogram; không gồm thu thập quan sát hoặc trích QSR. Các fit chạy đồng thời nên thời gian từng fit chịu tải máy; không dùng bảng này để khẳng định tốc độ robot thời gian thực. Mọi quan sát benchmark là dữ liệu thật; dữ liệu nhỏ tạo tại chỗ chỉ dùng cho unit test.')
    a=page('Kiểm chứng cập nhật theo thứ tự ngày')
    table(a,[['Ngày test (2016)','Train cố định','Train cập nhật','Test'],['07/04','321','321','36'],['08/04','321','357','31'],['11/04','321','388','105']],[.28,.24,.26,.22])
    para(a,'Train ban đầu: 05–06/04. Mỗi ngày được dự đoán xong mới trở thành dữ liệu cập nhật. Nhãn hành vi không vào việc học; kiểm tra không trùng recording giữa train/test. Có tổng cộng 172 clip test, '+str(s['dataset']['test_recordings'])+' recording.')
    temporal=s['temporal_weighted']
    table(a,[['Phương pháp','V cố định','V cập nhật','Chênh']]+[[NAMES[m],f(temporal[m+'/frozen']['v_measure']['mean']),f(temporal[m+'/updated']['v_measure']['mean']),f(temporal[m+'/updated']['v_measure']['mean']-temporal[m+'/frozen']['v_measure']['mean'])] for m in cfg['methods']],[.34,.22,.22,.22])
    dayrows=[['Ngày test','V7 cố định','V7 cập nhật','PCA cập nhật']]
    for day in cfg['test_days']:
        vals=[]
        for method,branch in [('v7_2017','frozen'),('v7_2017','updated'),('pca32_kmeans','updated')]:
            rr=[r['v_measure'] for r in days if r['day']==day and r['method']==method and r['branch']==branch]
            vals.append(f(sum(rr)/len(rr)))
        dayrows.append([day[8:10]+'/'+day[5:7]]+vals)
    table(a,dayrows,[.25,.25,.25,.25])
    para(a,'Các điểm gộp là trung bình V từng ngày có trọng số theo số clip, rồi trung bình seed. Không gộp mã cụm giữa các mô hình khác nhau. 5NN chuyển giao cấu trúc cụm đã học; đây không phải phép suy luận nguyên bản của LDA hoặc mở rộng Nyström của spectral clustering.')
    para(a,'Cơ chế cập nhật học lại từ đầu, không phải tối ưu tăng dần. Việc mô hình thay đổi chưa đồng nghĩa điểm tốt hơn. Ba ngày test thuộc cùng môi trường đã được khảo sát; không xem 15 tổ hợp ngày/seed như 15 bộ dữ liệu độc lập.')
    a=page('Robot sử dụng tri thức: chọn vùng quan sát')
    para(a,'Đầu vào là nửa đầu clip. Mỗi cụm prefix học phân bố vùng ở nửa sau của các clip TRAIN, tính từ tọa độ bàn tay và vật thể. Vùng gần nhất trong 0,5 m là một chỉ báo hình học; ngoài phạm vi này là “none”. Không có tên hoạt động do người gán trong quyết định.')
    keys=[('v7_2017/updated','V7-2017 cập nhật'),('v7_2017/frozen','V7-2017 cố định'),('pca32_kmeans/updated','PCA cập nhật'),('train_prior/updated','Vùng phổ biến train'),('current_region/updated','Vùng hiện tại')]
    table(a,[['Chính sách','Đúng vùng','Phủ frame','Phủ khi đổi vùng']]+[[label,percent(robot[k]['modal_region_accuracy']['mean']),percent(robot[k]['suffix_frame_coverage']['mean']),percent(s['robot_changed'][k]['suffix_frame_coverage']['mean'])] for k,label in keys],[.36,.20,.20,.24])
    para(a,f"Có {s['dataset']['changed_test_clips']} / 172 clip đổi vùng so với frame cuối phần đầu; {s['dataset']['none_modal_test_clips']} clip có vùng chủ đạo là none. Độ phủ là trung bình tỷ lệ frame đúng vùng trong từng clip; chọn none chỉ được điểm trên frame thực sự none. Không loại mẫu dự phòng.")
    para(a,'Ở seed 101, V7 cập nhật chọn none ở 148/172 clip. Có 3/172 clip (1,7%) không có đặc trưng prefix hợp lệ và dùng phân bố vùng chung của train. V7 cố định, V7 cập nhật và PCA cho cùng quyết định vùng trong phép đo này; các mô hình cụm vẫn khác nhau.')
    para(a,robot_conclusion+' '+update_conclusion)
    intervals=s['robot_paired_recording_bootstrap'];cirows=[['Chênh độ phủ của V7 cập nhật','Ước lượng','Khoảng 95%']]
    for key,label in [('vs_v7_2017/frozen','So với V7 cố định'),('vs_train_prior/updated','So với vùng phổ biến'),('vs_current_region/updated','So với vùng hiện tại'),('vs_pca32_kmeans/updated','So với PCA cập nhật')]:
        d=intervals[key]['frame_coverage'];cirows.append([label,percent(d['difference']),f"[{percent(d['lower'])}; {percent(d['upper'])}]"])
    table(a,cirows,[.48,.20,.32])
    para(a,'Chênh lệch trong bảng trên tính bằng điểm phần trăm. Khoảng bootstrap 2.000 lần lấy mẫu theo recording, sau khi lấy trung bình seed trên từng clip. Đây là bất định có điều kiện của các mô hình và ngày đang xét; còn phụ thuộc chung người/môi trường và việc lựa chọn nghiên cứu trước đó.')
    para(a,f"Độ trễ suy luận V7 sau khi có histogram: median {f(s['latency']['v7_2017']['median_ms'],2)} ms, p95 {f(s['latency']['v7_2017']['p95_ms'],2)} ms. Chưa gồm chờ nửa đầu clip và trích QSR; không suy ra FPS camera hoặc điều khiển thực.")
    a=page('Kiểm chứng, giới hạn và nội dung đề nghị cô chốt')
    table(a,[['Kiểm tra','Kết quả'],['Đủ và duy nhất dự đoán',str(verification['checks']['complete_unique_predictions'])+' dòng, không thiếu clip/seed/nhánh'],
       ['Nhãn trong học và quyết định','Chặn đọc nhãn; fit/predict/update trên dữ liệu thật vẫn hoạt động'],
       ['Không nhìn trước tương lai','Thay suffix của 3 clip; prefix graphlet giữ nguyên'],
       ['Thời gian và recording','Không dùng ngày tương lai; không trùng recording train/test'],
       ['Ngày test đầu tiên','Nhánh cố định và cập nhật cho cùng dự đoán'],
       ['Chấm độc lập','Tính lại V/ARI, quyết định vùng và độ phủ từ dữ liệu đã lưu']],[.40,.60])
    para(a,'Giới hạn cần nói trước: clip phân đoạn thủ công và mốc 50% đã biết; K = 11; bản đồ 14 vật thể có sẵn; duy nhất môi trường Leeds; không xác nhận cross-subject. Độ gần tay-vật thể là proxy nhiễu. Robot mô phỏng không có camera/FOV, che khuất, phản hồi người hoặc hành động vật lý. Thêm mô phỏng chưa tự chứng minh lợi ích robot nếu thua đối chứng đơn giản.')
    para(a,decision+' Có thể trình bày “đã hoàn thành hệ thống kiểm chứng trong phạm vi dữ liệu và mô phỏng này”; mức cải tiến, khả năng ứng dụng thực và yêu cầu tốt nghiệp phải được kết luận riêng từ bằng chứng và góp ý của cô.')
    para(a,'Bộ bàn giao: báo cáo này; 10 slide; DEMO_QUAN_SAT.html chạy ngoại tuyến; bảng CSV; code, cấu hình, model và hash bằng chứng trong research/2026-09-28_spectral-validation. Cách tái chạy chi tiết ở README của thư mục nghiên cứu. Seed minh họa là 101; demo cung cấp cả ca thành công và thất bại, cùng toàn bộ 172 clip test.')
    para(a,'Nguồn tra cứu (chi tiết và đường dẫn bấm được trong bản Markdown):')
    for r in refs:para(a,f"[{r['id']}] {r['reference']}.")
    # Keep a reusable Markdown companion, with links to the exact evidence.
    md=[]
    for pg in pages:
        md.append('# '+pg['title']+'\n')
        for item in pg['items']:
            if item[0]=='p':md.append(item[1]+'\n')
            else:
                rr=item[1];md.append('| '+' | '.join(rr[0])+' |');md.append('| '+' | '.join(['---']*len(rr[0]))+' |')
                md.extend('| '+' | '.join(row)+' |' for row in rr[1:]);md.append('')
    md.append('## Nguồn và bằng chứng\n')
    md.extend(f"- [{r['id']}: {r['reference']}]({r['url']}) — {r['use']}" for r in refs)
    md.extend(['','- [Bảng phân cụm](../../research/2026-09-28_spectral-validation/outputs/v1/full_cohort_runs.csv)',
      '- [Bảng theo ngày](../../research/2026-09-28_spectral-validation/outputs/v1/temporal_runs.csv)',
      '- [Quyết định robot](../../research/2026-09-28_spectral-validation/outputs/v1/robot_predictions.csv)',
      '- [Kiểm chứng](../../research/2026-09-28_spectral-validation/outputs/v1/verification.json)',
      '- [Code và hướng dẫn tái chạy](../../research/2026-09-28_spectral-validation/README.md)'])
    (DEST/'BAO_CAO_V7_2017.md').write_text('\n'.join(md),encoding='utf-8')
    pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'));pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))
    styles={'body':ParagraphStyle('body',fontName='Arial',fontSize=10.2,leading=14,spaceAfter=7,textColor=colors.HexColor('#253e4b')),
       'title':ParagraphStyle('title',fontName='ArialBold',fontSize=19,leading=24,spaceAfter=14,textColor=colors.HexColor('#123b51')),
       'cell':ParagraphStyle('cell',fontName='Arial',fontSize=9.1,leading=12,textColor=colors.HexColor('#243d49')),
       'small':ParagraphStyle('small',fontName='Arial',fontSize=8.0,leading=10,spaceAfter=3)}
    width,height=A4;content_width=width-84;story=[]
    for pi,pg in enumerate(pages):
        if pi:story.append(PageBreak())
        story.append(Paragraph(escape(pg['title']),styles['title']))
        for item in pg['items']:
            if item[0]=='p':story.append(Paragraph(escape(item[1]),styles['small'] if pi==5 and item[1].startswith('[S') else styles['body']))
            else:
                rr=item[1];w=item[2] or [1/len(rr[0])]*len(rr[0]);tab=Table([[Paragraph(escape(str(c)),styles['cell']) for c in row] for row in rr],colWidths=[content_width*x for x in w],repeatRows=1,hAlign='LEFT')
                tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8e7')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.8,colors.HexColor('#49726c')),('LINEBELOW',(0,1),(-1,-1),.25,colors.HexColor('#c7d2d3')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]));story.extend([tab,Spacer(1,12)])
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#bccbce'));canvas.line(42,35,width-42,35)
        canvas.setFont('Arial',8);canvas.setFillColor(colors.HexColor('#4c6570'));canvas.drawString(42,22,'KLTN | V7-2017 | 11/10/2026 | Bằng chứng thực nghiệm')
        canvas.drawRightString(width-42,22,str(doc.page))
    SimpleDocTemplate(str(DEST/'BAO_CAO_V7_2017.pdf'),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=40,bottomMargin=47,title='V7-2017 - Báo cáo kiểm chứng',author='KLTN').build(story,onFirstPage=footer,onLaterPages=footer)
    # Single source of truth for the editable presentation.
    slide_data={'summary':s,'status_rows':status_rows,'full_rows':pages[2]['items'][0][1],
        'temporal_day_rows':dayrows,'robot_keys':keys,'robot_conclusion':robot_conclusion,
        'update_conclusion':update_conclusion,'decision':decision,'coverage_statement':coverage_statement,
        'sources':refs,'verification':verification}
    (ROOT/'slide_data.json').write_text(json.dumps(slide_data,ensure_ascii=False,indent=2),encoding='utf-8')
    qa=f'''# Kịch bản báo cáo 7–10 phút và trả lời câu hỏi

## Mở đầu, khoảng 45 giây
Em đã hoàn thành chuỗi quan sát thật, học không nhãn, cập nhật theo lô và mô phỏng robot chọn vùng quan sát. Phiên bản báo cáo là V7-2017, thay QR bằng k-means để đáp ứng mốc kỹ thuật đã xuất bản trước 2018. Em xin chốt phạm vi và đóng góp theo bằng chứng, không nhận là thuật toán mới hoàn toàn.

## Phần phương pháp, khoảng 2 phút
Giải thích từng bước graphlet, TF-IDF, đồ thị, phân cụm. Số cụm 11 và bản đồ vật thể là thông tin đã có. Học không giám sát nghĩa là nhãn tên hành vi không vào fit, không có nghĩa toàn bộ tri thức đầu vào đều được tự tìm.

## Phần kết quả, khoảng 3 phút
V7-2017 đạt V-measure {ms(full['v7_2017']['v_measure'])}. Chênh so với LDA là {f(gain)}. V-measure không phải accuracy. Bảng thứ hai đánh giá ngày tiếp theo, không đưa ngày test vào train. Robot cập nhật đúng vùng {percent(ru['modal_region_accuracy']['mean'])}, phủ {percent(ru['suffix_frame_coverage']['mean'])}; đối chứng vùng hiện tại phủ {percent(rc['suffix_frame_coverage']['mean'])}. {robot_conclusion} {update_conclusion}

## Demo, khoảng 2 phút
Mở DEMO_QUAN_SAT.html. Giữ seed 101. Phát một ca thành công và một ca thất bại; dừng tại mốc 50% để chỉ ra quyết định đã có trước khi xem phần sau. Chuyển giữa mô hình cố định/cập nhật và đối chứng vùng hiện tại. Đọc bảng toàn bộ 172 clip, không lấy clip minh họa thay benchmark.

## Cô hỏi: Phần nào là đóng góp của em?
Tái lập dữ liệu/biểu diễn, thay và đánh giá bộ phân nhóm trong cùng điều kiện, bổ sung giao thức theo thời gian và chính sách quan sát có đo lường, cùng bộ bằng chứng có thể chạy lại. Các thành phần thuật toán đều được ghi nguồn.

## Cô hỏi: Có mới hơn Duckworth không?
Em chưa chứng minh tính mới toàn cầu. Duckworth đã có cập nhật trực tuyến; Sridhar 2010 đã có quan hệ định tính cộng spectral clustering. Em không dùng những điểm đó làm tuyên bố khoảng trống chưa ai giải quyết.

## Cô hỏi: V7-2017 có tốt hơn V7 cũ không?
Đây là biến thể khác để tuân thủ mốc xuất bản. V7 cũ có 0,69794 V; biến thể mới có {f(v)} trung bình. Em giữ riêng cả hai, không đổi tên rồi dùng lại điểm.

## Cô hỏi: Có thực sự tự học không?
Có học mô hình từ dữ liệu không nhãn và tự học lại sau mỗi lô hoàn thành. Em đã kiểm tra fit/predict/update khi chặn đọc nhãn. Đây chưa phải tối ưu tăng dần từng frame, và mô hình thay đổi không đảm bảo điểm sẽ tăng.

## Cô hỏi: Robot dùng kết quả ở đâu?
Mẫu hành vi phần đầu quyết định vùng ưu tiên quan sát ở phần sau. Đầu ra là mã vùng và phân bố dự báo; chưa điều khiển robot vật lý. {robot_conclusion}

## Cô hỏi: Vì sao biết điểm giữa clip?
Dữ liệu gốc đã phân đoạn thủ công; đây là giả định của thí nghiệm. Hệ thống chưa tự phân đoạn video liên tục. Kết luận chỉ áp dụng khi có các đoạn quan sát tương ứng.

## Chốt
{decision} Nếu cô yêu cầu hiệu quả robot vượt đối chứng hiện tại hoặc tổng quát sang người/môi trường mới, phần đó cần bằng chứng bổ sung; không coi kết quả mô phỏng này là đã đáp ứng thay thế.
'''
    (DEST/'KICH_BAN_VA_QA.md').write_text(qa,encoding='utf-8')
    print(str(DEST/'BAO_CAO_V7_2017.pdf'))

if __name__=='__main__':main()
