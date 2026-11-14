"""Build source-backed Vietnamese preliminary report from verified experiment files."""
import json,re,html
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER,TA_LEFT
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether

ROOT=Path(__file__).resolve().parents[1]
STUDY=ROOT/'research/2026-10-25_leeds-representation'
OUT=ROOT/'archive/progress-reports'
S=json.loads((STUDY/'outputs/benchmark_v1/summary.json').read_text(encoding='utf-8'))
V=json.loads((STUDY/'outputs/benchmark_v1/verification.json').read_text())
R=json.loads((STUDY/'outputs/benchmark_v1/results.json').read_text())
B=json.loads((STUDY/'outputs/original_rebuild/audit.json').read_text())
N=json.loads((STUDY/'outputs/remote_source_check.json').read_text())
OLD=json.loads((ROOT/'_audit/research_20261011/fresh_replay/results.json').read_text())
V7=json.loads((ROOT/'research/2026-09-07_duckworth-reproduction/outputs/graphlet_manifold_confirmation_v7/results.json').read_text())
assert V['all_125_run_metrics_independently_recomputed'] and B['all_counts_exact'] and len(N['checks'])==15
def f(x,d=5):return f'{x:.{d}f}'.replace('.',',')
def ms(x,d=5):return f(x['mean'],d)+' ± '+f(x['sd'],d)
names={'tfidf':'TF-IDF','pca32':'PCA32','ae32':'Autoencoder32','contrastive32':'Tương phản32','contrastive_noaug32':'Tương phản không mask'}
pages=[]
def page(title):
    blocks=[('h1',title)];pages.append(blocks);return blocks
def p(blocks,text):blocks.append(('p',text))
def h(blocks,text):blocks.append(('h2',text))
def table(blocks,headers,rows,widths=None):blocks.append(('table',headers,rows,widths))

a=page('Báo cáo sơ bộ kết quả thực nghiệm hành vi con người từ robot và pose')
p(a,'Ngày cập nhật 11/10/2026 | Nguồn chính Duckworth 2017 và Leeds Kitchen | Báo cáo gửi giảng viên hướng dẫn')
h(a,'Kết luận chính')
p(a,'Đã nghiên cứu đúng một phần hướng tài liệu: học không giám sát từ quan hệ không gian và pose, biểu diễn graphlet, giảm chiều và phân cụm. Trong đợt này đã bổ sung autoencoder, học tương phản và đánh giá giữ riêng từng ngày. Chưa thực nghiệm toàn bộ danh mục phương pháp trong tài liệu tổng quan.')
p(a,'Tái lập gần đúng nhánh QSR graphlets + Gibbs LDA: V-measure 0,62185 trên 486 clip được chấp nhận, so với 0,63 trên 487 clip trong nguồn. V7 đạt 0,69794 trên toàn bộ 493 clip. Đây là chất lượng phân cụm; không được gọi các số này là accuracy.')
p(a,'Đối chứng mới cho thấy PCA + k-means đạt trung bình 0,68817 V-measure, gần V7. Trong linear probe tách ngày, PCA đạt macro-F1 0,77840; TF-IDF 0,75716; autoencoder 0,75534; tương phản 0,69719. Chưa có bằng chứng cho thấy cấu hình tương phản đang thử cải thiện đề tài. Autoencoder có tín hiệu tốt hơn khi dùng ít nhãn cho probe.')
h(a,'Dữ liệu thật và phạm vi đã kiểm tra')
table(a,['Thành phần','Giá trị đã kiểm tra'],[
 ['Nguồn','Leeds Kitchen, DOI 10.5518/86; bản segmented_dataset.zip'],
 ['Tập đánh giá','493 clip đã chia thủ công; 11 lớp tham chiếu; 5 ngày'],
 ['Quan sát','67.486 frame skeleton và 67.486 frame robot tương ứng'],
 ['ID recording phân biệt',str(S['recordings'])+' ID recording trong 493 clip; không đồng nghĩa số người'],
 ['Graphlet','20.647 từ thô; 2.875 từ sau df ≥ 6; 198.230 token thô'],
 ['Kiểm tra mới','Trích xuất lại toàn bộ histogram; tất cả khớp bản lưu'],
 ['Đối chiếu mạng','Directory ZIP khớp; tải mới 15 file ở 5 ngày, khớp từng byte']],[.31,.69])
p(a,'Dữ liệu được ghi trong tháng 4/2016; ngày 11/10/2026 là ngày chạy và tổng hợp báo cáo. Không tạo quan sát tổng hợp để thay thế dữ liệu gốc. Thông tin nguồn và giấy phép CC BY 4.0 được đối chiếu tại kho University of Leeds [S1].')

a=page('Kết quả tái lập và các hướng đã thử trước đây')
h(a,'Đối chiếu nhánh gốc')
table(a,['Điều kiện','Số clip chấm','V-measure','H / C'],[
 ['Nguồn LDA Hình 6.13a','487','0,63000','0,62000 / 0,63000'],
 ['LDA seed 1 chạy lại','486',f(OLD['baseline_source_threshold']['v_measure']),'0,61402 / 0,62988'],
 ['Cùng LDA nhưng chấm tất cả','493',f(OLD['baseline_all_493']['v_measure']),'0,60954 / 0,62589'],
 ['V7 chạy lại','493',f(OLD['improved_all_493']['v_measure']),'0,71725 / 0,67965']],[.44,.14,.17,.25])
p(a,'Nguồn: luận văn Duckworth, trang PDF 155 / trang in 131, Hình 6.13a [S2]. Ngưỡng topic > 0,3 giải thích việc chỉ chấm một phần clip. Không trừ 0,69794 của 493 clip cho 0,63 của 487 clip để trình bày như một so sánh có kiểm soát.')
p(a,'Cấu hình LDA: 11 topic, 1.000 vòng Gibbs, alpha = 0,5, eta = 0,03, df ≥ 6, seed chính 1. Tiền xử lý nguồn dùng 14 vật thể; median pose 11 frame và median QSR 5 frame. Mã nguồn và cấu hình đầy đủ được giữ trong research/2026-09-07_duckworth-reproduction/configs.')
p(a,'Đây là tái lập gần đúng điều kiện mã công khai, không phải tái lập từng bit của tác giả. Từ vựng còn lệch so với nguồn: 20.647 thay cho 20.637 từ thô; 2.875 thay cho 2.876 từ lọc. Python 2/ROS nguyên bản chưa được dựng lại. LSA cũ có trung bình V khoảng 0,6895 nhưng chỉ chấm 432 đến 434 clip; chẩn đoán chấm toàn bộ đạt 0,64295. Vì khác độ phủ nên chưa tuyên bố tái lập LSA thành công.')
h(a,'Giữ lại cả kết quả âm')
table(a,['Phiên bản','Kết quả chính trên cohort gốc','Kết luận'],[
 ['V1 độ tin cậy và cân bằng','0,58716 so với LDA 0,61334','Không cải thiện'],
 ['V2 đồng thuận độ tin cậy','Chênh trung bình -0,01419','Không xác nhận'],
 ['V3 topic nền','0,55675 so với 0,61366; control cùng engine 0,62236','Không cải thiện'],
 ['V4 pha thời gian','0,61785 so với 0,61246; CI chênh chứa 0','Không xác nhận'],
 ['V5 đồng thuận thời gian','0,64749 so với 0,64047; CI chênh chứa 0','Không xác nhận'],
 ['V6 kết hợp hai đồ thị','0,66325 so với 0,65789; thấp hơn word-only 0,69794','Không đạt tiêu chí'],
 ['V7 đồ thị graphlet','0,69794 so với LDA đồng thuận 0,62514','Tăng trên cùng cohort']],[.24,.55,.21])
p(a,'Những con số trên là các thực nghiệm lịch sử đã lưu, không phải mọi fit đều được chạy lại trong đợt này. Đợt này chạy mới baseline seed 1 và V7, khớp phân phối/partition lưu; trích xuất lại toàn bộ graphlet. Các hồ sơ V1 đến V7 và kiểm chứng độc lập trước đây vẫn được giữ nguyên [E1, E2].')

a=page('Phương pháp V7 và mức độ bằng chứng')
p(a,'V7 giữ nguyên QSR graphlets của Duckworth. Từ pose và tọa độ robot, nguồn tạo các quan hệ QDC/QTC/TPCC với đồ vật, đồ thị khoảng thời gian rồi histogram graphlet. V7 thay bước phân nhóm cuối bằng đồ thị lân cận và phân cụm phổ; không thay dữ liệu quan sát hoặc gọi phân cụm phổ là một thuật toán mới trên thế giới.')
table(a,['Bước','Cấu hình'],[
 ['Trọng số','log(1 + count) × log(N / df), df ≥ 6, chuẩn hóa L2'],
 ['Đồ thị','Hợp đối xứng của k lân cận, k = ceil(sqrt(493)) = 23'],
 ['Trọng số cạnh','exp(-d² / (sigma_i × sigma_j)); sigma theo lân cận thứ k'],
 ['Phân cụm','SpectralClustering, Laplacian chuẩn hóa, cluster_qr, K = 11'],
 ['Nhãn','Chỉ dùng để chấm; K = 11 được biết từ thiết kế nguồn']],[.25,.75])
h(a,'Bốn nhóm seed xác nhận trước đây')
table(a,['Seed LDA','LDA đồng thuận','V7','Chênh V'],[
 ['120 đến 129','0,63729','0,69794','+0,06065'],
 ['130 đến 139','0,60039','0,69794','+0,09755'],
 ['140 đến 149','0,64048','0,69794','+0,05746'],
 ['150 đến 159','0,62240','0,69794','+0,07554'],
 ['Trung bình','0,62514','0,69794','+0,07280']],[.28,.27,.22,.23])
p(a,'Khoảng t ghép cặp 95% theo bốn nhóm seed: [0,04371; 0,10190]. Bootstrap có điều kiện trên cohort: [0,03872; 0,09571]. Đây không phải khoảng tin cậy về khả năng tổng quát sang người hoặc ngày mới; seed lặp lại không tạo thêm dữ liệu độc lập. V7 được chọn sau tín hiệu word-only ở V6, và sự lựa chọn này đã được công khai.')
p(a,'Ablation bandwidth toàn cục đạt 0,70489, cao hơn V7 cục bộ. Vì vậy chưa chứng minh bandwidth cục bộ cần thiết hoặc tối ưu. Đối chứng đồ thị xáo trộn có V trung bình 0,04399. Lợi ích được xác nhận trước đây là so với LDA trên cùng cohort, không phải vượt mọi thuật toán đơn giản.')
p(a,'Đối chứng mới trong báo cáo này thu hẹp diễn giải: V7 chỉ cao hơn trung bình TF-IDF + k-means khoảng 0,01751 và PCA32 + k-means khoảng 0,00977. Một seed PCA đạt 0,70012, cao hơn V7; không chọn seed này làm kết quả chính. Chưa có đánh giá V7 trực tiếp trên ngày chưa tham gia xây dựng đồ thị.')

a=page('Thiết kế thực nghiệm bổ sung ngày 11 tháng 10')
p(a,'Mục tiêu là tách ảnh hưởng của biểu diễn và kiểm tra theo ngày đúng tinh thần tài liệu tổng quan. Cùng một histogram QSR được đưa vào TF-IDF, PCA32, autoencoder32 hoặc encoder tương phản32. Đây là học trên graphlet sinh từ pose, không phải encoder trực tiếp chuỗi skeleton theo thời gian.')
table(a,['Thành phần','Cấu hình khóa trước lượt chạy đầy đủ'],[
 ['Mạng encoder','D → 128 → 32, ReLU giữa hai lớp; không nhãn hành vi'],
 ['Autoencoder','Decoder 32 → 128 → D; loss MSE tái tạo đầu vào'],
 ['Tương phản','Hai view mask 10% chiều; projection head; NT-Xent, tau = 0,2'],
 ['Huấn luyện','100 epoch, batch 128, AdamW, lr 0,001, weight decay 0,0001'],
 ['Seed và phân cụm','101 đến 105; k-means K = 11, n_init = 20'],
 ['Frozen linear probe','StandardScaler train; logistic regression C = 1; cân bằng trọng số lớp'],
 ['Probe bổ sung','5NN cosine; linear probe dùng ceil(10% nhãn từng lớp train)'],
 ['Checkpoint','Epoch cuối; không chọn best seed, epoch hay tham số bằng test']],[.27,.73])
h(a,'Tách ngày và chống rò rỉ dữ liệu')
table(a,['Ngày giữ riêng','Train','Test','Từ vựng train','Lớp test'],[
 [r['date'],str(r['train_n']),str(r['test_n']),str(r['words']),str(r['test_classes'])]
 for r in S['fold_info'] if r['date']!='full'],[.3,.13,.13,.25,.19])
p(a,'Mỗi fold fit lại df, IDF, PCA và encoder chỉ trên bốn ngày train; k-means dự đoán clip của ngày còn lại. Probe dùng nhãn train; nhãn test chỉ để tính metric. Đã kiểm tra không có clip, ngày hay ID recording trùng giữa train/test. Mỗi clip có đúng một dự đoán ngoài fold cho từng method/seed/probe.')
p(a,'Bản đồ và vị trí 14 vật thể cố định theo nguồn được dùng chung, không ước lượng lại từ ngày train. Vì vậy phép thử kiểm tra ngày khác trong cùng môi trường đã biết, không kiểm tra khả năng dựng bản đồ hoặc học vật thể ở một môi trường hoàn toàn mới.')
p(a,'Tổng cộng 125 lượt đánh giá, 65 encoder neural thật, 125 model k-means, 300 probe. Nhánh không mask được chạy như ablation toàn cohort. “10%” có làm tròn theo lớp nên thực tế dùng 37 đến 52 nhãn mỗi fold, khoảng 11,0% đến 11,8% train. Đây là frozen probe ít nhãn, không phải fine-tuning ít nhãn.')
p(a,'Dataset và nhãn đã được xem ở các nghiên cứu trước. Do đó giao thức mới là kiểm tra hồi cứu có tách ngày, không phải tập external chưa từng xem. Không xác nhận được danh tính người giữa các ngày; không gọi đây là cross-subject. Leave-one-day-out cũng không đồng nghĩa chỉ dùng quá khứ để dự đoán tương lai.')

a=page('Kết quả phân cụm và thời gian đo thực tế')
p(a,'Các hàng mới dưới đây chấm cùng 493 clip, không loại mẫu khó. Giá trị là trung bình ± độ lệch chuẩn mẫu qua năm seed. V-measure tương đương NMI dạng trung bình số học và không phải tỷ lệ dự đoán đúng; ARI điều chỉnh sự trùng hợp ngẫu nhiên.')
table(a,['Biểu diễn + k-means','V-measure','ARI'],[
 [names[m],ms(S['full_cohort'][m]['v_measure']),ms(S['full_cohort'][m]['ari'])]
 for m in names],[.36,.32,.32])
p(a,'V7 cũ: V = 0,69794, chấm cùng cohort nhưng dùng phân cụm phổ. PCA và autoencoder không tạo cải thiện lớn so với TF-IDF + k-means trong cấu hình này. Tương phản có kết quả âm rõ ở phép phân cụm toàn tập; loại bỏ mask còn giảm trung bình từ 0,36469 xuống 0,32801. Không diễn giải ablation này thành bằng chứng chắc chắn về cơ chế nhân quả hoặc ưu thế tổng quát của augmentation.')
p(a,'Silhouette trung bình trong từng không gian embedding: TF-IDF 0,06914; PCA 0,22276; AE 0,22097; tương phản 0,08464. Các không gian và khoảng cách đã đổi, nên không dùng silhouette giữa các hàng như một phép xếp hạng chung về độ đúng ngữ nghĩa.')
h(a,'Thời gian chạy được ghi từ đồng hồ thực')
table(a,['Phép đo','Giây','Phạm vi'],[
 ['Rebuild graphlet toàn bộ',f(B['wall_seconds'],2),'4 worker; 493 clip từ raw pose/robot'],
 ['LDA seed 1 chạy lại',f(OLD['baseline_fit_seconds'],3),'Một lượt; gồm kiểm tra khớp bản lưu'],
 ['V7 chạy lại',f(OLD['improved_fit_seconds'],3),'Một lượt; từ graphlet đã có'],
 ['PCA toàn cohort',ms(S['full_cohort']['pca32']['fit_seconds'],3),'5 seed; fit biến đổi và lưu model'],
 ['AE toàn cohort',ms(S['full_cohort']['ae32']['fit_seconds'],3),'5 seed; 100 epoch và lưu checkpoint'],
 ['Tương phản toàn cohort',ms(S['full_cohort']['contrastive32']['fit_seconds'],3),'5 seed; 100 epoch và lưu checkpoint'],
 ['Toàn benchmark bổ sung',f(R['wall_seconds'],2),'125 lượt, k-means, probes và lưu kết quả']],[.34,.22,.44])
p(a,'Máy đo: AMD Ryzen 5 6600H, 6 core / 12 luồng logic, RAM vật lý 16.312.639.488 byte; Windows, Python 3.12.14, PyTorch 2.14.1+cpu. Benchmark chạy CPU; cấu hình PyTorch 2 luồng, threadpool_limits(1) trong khối fit; không ghi số luồng hiệu lực từng backend khi chạy. Một phần chạy đồng thời với rebuild; đây không phải so tốc độ phần cứng có cách ly tải. Thời gian encoder không gồm trích xuất QSR, k-means hoặc probe; không suy ra FPS robot từ các số này.')

a=page('Kết quả biểu diễn khi giữ riêng từng ngày')
p(a,'Ở mỗi seed, gộp 493 dự đoán ngoài fold rồi mới tính accuracy, macro-F1 và balanced accuracy. Sau đó lấy mean ± SD qua seed. Encoder học không nhãn; bộ linear probe và 5NN có sử dụng nhãn train, nên các điểm nhận dạng sau đây không phải chất lượng của bộ nhận dạng hoàn toàn không giám sát.')
table(a,['Biểu diễn','Accuracy','Macro-F1','Balanced acc.'],[
 [names[m],ms(x['linear']['accuracy'],4),ms(x['linear']['macro_f1'],4),ms(x['linear']['balanced_accuracy'],4)]
 for m,x in S['heldout_pooled'].items()],[.25,.25,.25,.25])
p(a,'PCA đạt điểm gộp cao nhất trong bốn cấu hình linear probe: macro-F1 0,77840 so với TF-IDF 0,75716, chênh +0,02124. AE gần TF-IDF ở probe đủ nhãn; tương phản thấp hơn. Đây là kết quả của cấu hình cố định đang thử, không phải kết luận tối ưu sau tìm kiếm hyperparameter.')
h(a,'Probe ít nhãn và probe lân cận')
table(a,['Biểu diễn','Macro-F1 ít nhãn','Macro-F1 5NN'],[
 [names[m],ms(x['linear_10pct']['macro_f1']),ms(x['knn']['macro_f1'])]
 for m,x in S['heldout_pooled'].items()],[.32,.34,.34])
p(a,'Với khoảng 10% nhãn train theo lớp, AE đạt macro-F1 0,69013 so với TF-IDF 0,56869, chênh +0,12144. Đây là tín hiệu đáng theo dõi về biểu diễn nén khi ít nhãn. Chưa được xác nhận bằng một dataset hoặc đợt ghi mới; không biến chênh lệch này thành tuyên bố cải tiến đã tổng quát hóa.')
p(a,'Các representation dùng cùng tập nhãn ít mẫu cho mỗi fold và seed. Encoder không được fine-tune bằng các nhãn này. Không có so sánh ngân sách tìm hyperparameter giữa các model; thời gian huấn luyện và độ phức tạp của các representation khác nhau.')
h(a,'Cách hiểu độ lệch chuẩn')
p(a,'SD ở các bảng là dao động giữa seed trên cùng dữ liệu, không phải khoảng tin cậy của tổng thể người dùng. TF-IDF với linear probe và 5NN cho cùng dự đoán ở năm seed, nên SD bằng 0 là hành vi xác định của phép tính, không có nghĩa dữ liệu hoặc kết luận không còn bất định.')
p(a,'Tất cả lớp xuất hiện trong test đều có trong train của fold tương ứng. Không có clip biến thành vector toàn 0 sau lọc. Macro-F1 từng ngày lấy trung bình trên các lớp thật sự xuất hiện trong ngày đó; metric gộp chứa đủ 11 lớp. Một ngày có 3 lớp và một ngày có 11 lớp không phải hai bài kiểm tra khó như nhau.')

a=page('Sự khác nhau giữa các ngày và giới hạn kết luận')
table(a,['Ngày test','TF-IDF','PCA32','AE32','Tương phản'],[
 [day]+[f(next(r['linear_macro_f1']['mean'] for r in S['per_day'] if r['day']==day and r['method']==m),4)
         for m in ['tfidf','pca32','ae32','contrastive32']]
 for day in sorted(set(r['day'] for r in S['per_day']))],[.26,.185,.185,.185,.185])
p(a,'Bảng là macro-F1 của linear probe, trung bình qua seed. PCA tốt hơn TF-IDF ở bốn ngày nhưng giảm ở ngày 05/04: 0,73629 so với 0,84470. Vì vậy điểm gộp tốt hơn chưa chứng minh lợi ích đồng đều giữa các ngày. Ngày 08/04 chỉ có 31 clip và 3 lớp; không nên nhấn mạnh riêng điểm cao của ngày này.')
table(a,['So với TF-IDF','Chênh F1 bình quân ngày','Khoảng bootstrap ngày 95%'],[
 [names[m],f(v['mean_day_macro_f1_difference']),
  '['+f(v['exploratory_day_bootstrap_95'][0])+'; '+f(v['exploratory_day_bootstrap_95'][1])+']']
 for m,v in S['paired_day_differences'].items()],[.3,.3,.4])
p(a,'Khoảng trên lấy mẫu lại 5 ngày sau khi đã lấy trung bình seed, 10.000 lần. Chỉ là phân tích bất định thăm dò: số ngày ít, các fold dùng tập train chồng nhau và dataset đã được xem. PCA/AE có khoảng chứa 0, nên không tuyên bố tăng ổn định theo ngày. Không dùng 25 cặp seed/ngày như 25 nhóm độc lập để làm hẹp khoảng.')
p(a,'Tỷ lệ token test bị loại do không đạt df train thay đổi từ khoảng 21% đến 45%; ngày 08/04 cao nhất. Phần này gồm cả từ hiếm và từ không có trong train, không được gọi toàn bộ là từ mới. Đó là một dấu hiệu thay đổi phân phối graphlet cần theo dõi, chưa chứng minh nguyên nhân của một mức điểm cụ thể.')
h(a,'Những điều chưa đạt')
p(a,'Chưa xác nhận tổng quát theo người hoặc môi trường mới; chưa đánh giá trực tiếp V7 theo ngày ngoài đồ thị; chưa tự tìm K; chưa tách hành động từ video liên tục; chưa chạy robot online; chưa kiểm thử anomaly, độ trễ, false alarms, calibration hoặc privacy attack. Chưa tái lập VideoMAE, CrosSCLR, TS2Vec hay TS-TCC; không chuyển kết quả của chúng trên benchmark khác sang Leeds.')
p(a,'Nhánh tương phản hiện phân biệt từng clip bằng mask graphword. Nó có thể đẩy xa hai clip cùng hoạt động hoặc dựa vào đặc trưng riêng của recording; đây chỉ là giả thuyết giải thích kết quả âm. Cần đối chứng chuyên biệt và pose encoder theo thời gian mới kiểm tra được, không được báo cáo giả thuyết như phát hiện đã chứng minh.')
h(a,'Hướng phát triển có căn cứ')
p(a,'Giữ TF-IDF/PCA làm baseline mạnh. Nếu tiếp tục SSL, ưu tiên encoder chuỗi pose có thông tin thời gian và quan hệ đồ vật, augmentation có ý nghĩa hình học, chọn cấu hình bằng train/validation theo recording hoặc ngày, rồi đánh giá trên dữ liệu chưa dùng để lựa chọn. Nếu ưu tiên ít nhãn, xác nhận lại tín hiệu của AE trên đợt ghi mới trước khi công bố cải tiến.')

a=page('Bằng chứng tái lập nguồn tham khảo và nội dung trình bày')
h(a,'Các phép kiểm chứng trong đợt này')
p(a,'Tính lại độc lập V-measure từ entropy bảng chéo, ARI từ số cặp và F1 từ TP/FP/FN cho toàn bộ 125 lượt. Tái dự đoán từ 125 model k-means và 300 probe; kiểm tra forward của 65 checkpoint neural; xác minh vocabulary, IDF và scaler chỉ fit train. 1.035 file đầu ra có SHA-256. Bốn test mới qua; 12 test manifold nguồn qua khi chạy trong thư mục dự án đúng. Lần gọi test ban đầu từ thư mục cha bị lỗi import và đã được giữ log; không tính là lỗi mô hình.')
h(a,'Hồ sơ có thể kiểm tra trực tiếp trong dự án')
table(a,['Mã','Tệp hoặc thư mục và vai trò'],[
 ['E1','research/2026-09-07_duckworth-reproduction/RESULTS.md; EXTENSION.md; BACKGROUND_EXTENSION.md; TEMPORAL_EXTENSION.md; MANIFOLD_EXTENSION.md: toàn bộ V1 đến V7'],
 ['E2','_audit/research_20261011/fresh_replay/results.json: fit mới LDA và V7, số đo thời gian'],
 ['E3','research/2026-10-25_leeds-representation/outputs/original_rebuild/audit.json và features.npz: rebuild từ dữ liệu thật'],
 ['E4','research/2026-10-25_leeds-representation/outputs/remote_source_check.json: dữ liệu tải mới từ kho gốc'],
 ['E5','research/2026-10-25_leeds-representation/outputs/benchmark_v1/: plan, splits, all_runs.csv, summary, verification, artifact_hashes và model từng lượt'],
 ['E6','research/2026-10-25_leeds-representation/README.md; protocol.json; requirements.lock; run_study.py; verify_and_summarize.py: cấu hình và lệnh tái chạy']],[.09,.91])
p(a,'Các đường dẫn trên tính từ D:\\KLTN. Bản Markdown đi kèm chứa bảng và liên kết thuận tiện để tra cứu. Gói benchmark mới cần thư mục dữ liệu/code Duckworth bên cạnh. Môi trường mới tham chiếu dependency khoa học nguồn qua .pth; không tuyên bố chạy độc lập khi thiếu dependency hoặc dữ liệu này.')
h(a,'Nguồn chính')
p(a,'[S1] University of Leeds, Mobile robot observing kitchen activities, DOI 10.5518/86. https://archive.researchdata.leeds.ac.uk/235/ (đối chiếu ngày 11/10/2026).')
p(a,'[S2] Paul Duckworth, Unsupervised Human Activity Analysis for Intelligent Mobile Robots, 2017; chương 6.2, Bảng 6.4 và Hình 6.13a. PDF gốc được giữ trong references/notes/2026-09-18_part1. Mã tác giả: https://github.com/PDuckworth/thesis_repo ; commit 1269d134fdf398f0755265e06aedf67bbcd9148d.')
p(a,'[S3] Chen và cộng sự, A Simple Framework for Contrastive Learning of Visual Representations, 2020. https://arxiv.org/abs/2002.05709 . Chỉ dùng làm nền tảng objective/view/projection head; không nhận là tái lập thực nghiệm SimCLR.')
p(a,'[S4] scikit-learn, LeaveOneGroupOut và v_measure_score. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.LeaveOneGroupOut.html ; https://scikit-learn.org/stable/modules/generated/sklearn.metrics.v_measure_score.html .')
h(a,'Cách báo cáo ngắn với cô')
p(a,'Em đã lấy đúng dữ liệu pose/robot Leeds Kitchen, tái lập gần đúng nhánh LDA và kiểm tra lại cải tiến phân cụm V7. Em bổ sung baseline PCA, autoencoder, tương phản và đánh giá tách ngày. Kết quả hiện cho thấy baseline đơn giản rất cạnh tranh; cấu hình tương phản chưa hiệu quả, còn autoencoder có tín hiệu tốt khi ít nhãn. Em chưa khẳng định mô hình nhận dạng người mới hay chạy robot trực tuyến, và sẽ lấy các giới hạn này làm tiêu chí cho thực nghiệm tiếp theo.')

# Markdown is the editable, source-backed companion.
md=[]
for i,blocks in enumerate(pages):
    for block in blocks:
        if block[0]=='h1':md.append(('# ' if i==0 else '## ')+block[1])
        elif block[0]=='h2':md.append('### '+block[1])
        elif block[0]=='p':md.append(block[1])
        else:
            _,heads,rows,widths=block
            md.append('| '+' | '.join(heads)+' |\n| '+' | '.join('---' for _ in heads)+' |\n'+
                      '\n'.join('| '+' | '.join(str(c).replace('|','/') for c in row)+' |' for row in rows))
md.extend(['## Tra cứu nhanh',
 '[Kết quả từng lượt](../research/2026-10-25_leeds-representation/outputs/benchmark_v1/all_runs.csv)',
 '[Tóm tắt máy đọc được](../research/2026-10-25_leeds-representation/outputs/benchmark_v1/summary.json)',
 '[Biên bản kiểm chứng](../research/2026-10-25_leeds-representation/outputs/benchmark_v1/verification.json)',
 '[Mã và hướng dẫn tái chạy](../research/2026-10-25_leeds-representation/README.md)',
 '[Kết quả LP-Mine lịch sử](../research/2026-09-18_lp-mine-reproduction/RESULTS.md)',
 '[So sánh Duckworth LP-Mine Rashidi trước đây](../research/2026-09-07_duckworth-reproduction/TOM_TAT_CHO_CO.md)',
 'LP-Mine chưa tái lập Hình 8 đúng nguồn: GeoLife 1.3 chưa xác nhận cùng cohort 2009; predictability có thời gian 0,2541 ở support 0,1 không thể thay bằng score chỉ ký hiệu 0,7419 để nhận là khớp 0,73. Rashidi mới phân tích và demo chu kỳ; chưa tái lập FPAM/HAM/AAM. Hai nhánh này không được tính vào benchmark robot mới và không được xếp hạng trực tiếp bằng V-measure.'])
OUT.mkdir(exist_ok=True)
stem=OUT/'06_BAO_CAO_SO_BO_2026_10_11'
stem.with_suffix('.md').write_text('\n\n'.join(md)+'\n',encoding='utf-8')

pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold','C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Italic','C:/Windows/Fonts/ariali.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial-Italic')
style=ParagraphStyle('Body',fontName='Arial',fontSize=10.1,leading=14.4,spaceAfter=7,textColor=colors.HexColor('#19212B'))
head=ParagraphStyle('Head',parent=style,fontName='Arial-Bold',fontSize=16,leading=20,spaceAfter=14,textColor=colors.black)
sub=ParagraphStyle('Sub',parent=style,fontName='Arial-Bold',fontSize=11.6,leading=16,spaceBefore=7,spaceAfter=6,textColor=colors.black)
cell=ParagraphStyle('Cell',parent=style,fontSize=9.0,leading=12.5,spaceAfter=0,wordWrap='CJK')
cellhead=ParagraphStyle('CellHead',parent=cell,fontName='Arial-Bold',textColor=colors.white)
story=[];width=A4[0]-36*mm
for i,blocks in enumerate(pages):
    if i:story.append(PageBreak())
    for b in blocks:
        if b[0] in ('h1','h2','p'):
            story.append(Paragraph(html.escape(b[1]),{'h1':head,'h2':sub,'p':style}[b[0]]))
        else:
            _,headers,rows,widths=b
            data=[[Paragraph(html.escape(str(c)),cellhead) for c in headers]]+[
                 [Paragraph(html.escape(str(c)),cell) for c in row] for row in rows]
            t=Table(data,colWidths=[width*x for x in (widths or [1/len(headers)]*len(headers))],repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#23435B')),
              ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F1F5F7')]),
              ('GRID',(0,0),(-1,-1),.4,colors.HexColor('#CED6DC')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
              ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
              ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
            story.extend([t,Spacer(1,9)])

def footer(canvas,doc):
    canvas.setFont('Arial',8)
    canvas.setFillColor(colors.HexColor('#52616D'))
    canvas.drawString(18*mm,12*mm,'Leeds Kitchen | Báo cáo sơ bộ 11/10/2026')
    canvas.drawRightString(A4[0]-18*mm,12*mm,str(doc.page))

doc=SimpleDocTemplate(str(stem.with_suffix('.pdf')),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,
                     topMargin=17*mm,bottomMargin=21*mm,title='Báo cáo sơ bộ kết quả thực nghiệm Leeds Kitchen',
                     author='Hồ sơ nghiên cứu KLTN')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(stem.with_suffix('.pdf'))
print(stem.with_suffix('.md'))
