import json
import csv
from pathlib import Path

root = Path('C:/KLTN/KLTN')
out = root / 'KHOA_LUAN_TSSC_2026_10_29/_work/full_ppt'
slides = []

def slide(n, title, lead, blocks, notes, kind='columns', **extra):
    slides.append(dict(n=n, title=title, lead=lead,
                       blocks=[dict(heading=a, body=b) for a,b in blocks],
                       notes=notes, source=extra.pop('source', f'Pre_final.docx, Chương 4, slide {n}'),
                       kind=kind, **extra))

slide(31, 'Thiết lập thực nghiệm và tham số',
      'Mỗi cấu hình được đánh giá trên cùng 493 clip với năm hạt giống 501–505.',
      [('Phân cụm TSSC', 'Ba đoạn theo trung điểm, TF-IDF và L2. ARPACK tìm biểu diễn phổ, K-means có 20 khởi tạo.'),
       ('Học TriG-LDA', 'K = 11, khởi tạo 90% theo cụm TSSC và 10% đều. MAP chạy 40–600 vòng, mặc định ρ = 1.'),
       ('Môi trường', 'Ryzen 5 6600H, RAM 16 GB, Python 3.12.10. Các bước học chạy trên CPU.')],
      'Thiết lập này cho biết kết quả được tạo trong điều kiện nào. Máy thực nghiệm có 6 nhân và 12 luồng logic, chạy Windows 11 Home. Các phiên bản trong Bảng 4.1 gồm NumPy 2.3.5, SciPy 1.18.1, scikit-learn 1.9.1, Numba 0.68.0 và lda 3.0.2. Numba tăng tốc các vòng lặp số học. Với TriG-LDA, α = 1,5 và β = 1 + 0,03/4 cho biểu diễn ghép. Hệ số ρ được khảo sát ở 0, 0,1, 1 và 10. Mỗi bước M dùng ba lượt quét hàng Gauss–Seidel. Gibbs LDA chạy 1.000 lượt quét, với α = 0,5 và η = 0,03 chia số kênh. Hai mươi khởi tạo K-means nằm bên trong một lần phân cụm, còn năm seed là các lần chạy để báo cáo trung bình và độ lệch chuẩn.',
      source='Pre_final.docx, §4.1, Bảng 4.1–4.2')

counts = [('Thao tác máy in',35),('Dùng máy nước',26),('Hâm thức ăn',19),('Lấy bản in',24),('Lấy túi trà',35),('Dùng ấm nước',70),('Lấy khăn giấy',45),('Bỏ rác',65),('Lấy đồ từ tủ lạnh',81),('Rửa đồ',82),('Mở cửa đôi',11)]
slide(32, 'Tập dữ liệu Leeds và đơn vị đánh giá',
      '493 clip thuộc 11 lớp hành vi, được rút từ 210 bản ghi trong 5 đợt thu thập.',
      [('Độ lệch phân bố', 'Rửa đồ có 82 clip, lấy đồ từ tủ lạnh có 81 clip. Mở cửa đôi chỉ có 11 clip.'),
       ('Vai trò của nhãn', 'Nhãn hành vi tham chiếu dùng để chấm phân hoạch sau bước học. Các clip là đơn vị được gom nhóm.')],
      'Bộ dữ liệu Mobile robot observing kitchen activities do Đại học Leeds công bố được thu bằng robot di động trong khu bếp và không gian sinh hoạt chung. Dữ liệu cung cấp tọa độ khớp xương người ước lượng, vị trí robot, vật thể và các đoạn hoạt động có nhãn tham chiếu. Cần phân biệt 210 bản ghi nguồn với 493 clip được chấm. Năm đợt thu thập mô tả nguồn quan sát. Biểu đồ cộng toàn bộ clip theo lớp, đúng với Phụ lục A. Số lượng giữa các lớp khác nhau đáng kể, từ 11 đến 82 clip. Vì vậy, khi xem chất lượng cụm cần chú ý cả việc trộn nhiều lớp và việc chia nhỏ một lớp. Nhãn tham chiếu chỉ xuất hiện khi tính các chỉ số. Nguồn dữ liệu trong tài liệu là DOI 10.5518/86.',
      kind='chart', chart={'type':'bar','categories':[x[0] for x in counts],'series':[{'name':'Số clip','values':[x[1] for x in counts]}]},
      caption='Phân bố 493 clip theo 11 lớp tham chiếu. Số liệu từ Bảng A.1, tương ứng Hình 4.1.',
      source='Pre_final.docx, §4.2.1, Hình 4.1, Bảng A.1; Duckworth và cộng sự [14], doi.org/10.5518/86')

slide(33, 'Từ dữ liệu quan sát đến ma trận thực nghiệm',
      'Hai nhánh sử dụng thông tin thời gian với các biểu diễn và kích thước khác nhau.',
      [('Ngữ cảnh vật thể', '14 tâm cụm được học tự động từ đám mây điểm. Các quan hệ người–vật thể được mã hóa thành graphword.'),
       ('Nhánh TSSC', 'Số đếm từ–đoạn được biến đổi sublinear TF-IDF và chuẩn hóa L2 để dựng đồ thị clip.'),
       ('Nhánh TriG-LDA', '20.647 graphword ban đầu → 2.875 từ giữ lại khi DF ≥ 6 → số đếm ghép 4 × 2.875 = 11.500 chiều.')],
      'Các graphword bắt nguồn từ quan hệ định tính giữa bộ phận cơ thể và vật thể. Mỗi lần xuất hiện có khoảng thời gian để xác định trung điểm tương đối và gán vào đoạn đầu, giữa hoặc cuối. Số 2.875 là từ vựng được giữ lại ở nhánh chủ đề khi một từ xuất hiện trong ít nhất sáu clip. Ghép một kênh toàn clip với ba kênh thời gian tạo ra 11.500 chiều của TriG-LDA. Kích thước đó gắn với biểu diễn đếm ghép của mô hình chủ đề. TSSC dùng các cột từ–đoạn có trọng số TF-IDF và chuẩn hóa L2 để đo tương đồng. Cùng đồ thị này được dùng trong hai nhánh, với Laplacian chuẩn hóa cho phân cụm phổ và Laplacian chưa chuẩn hóa cho số hạng phạt MAP. Bộ vật thể gồm 14 tâm học tự động theo nguồn Duckworth.',
      kind='flow', source='Pre_final.docx, §4.2, Bảng 4.3, §3.2–3.4')

slide(34, 'Giao thức đánh giá trên toàn tập',
      'Biểu diễn, đồ thị và phân hoạch được học trên toàn bộ 493 clip, sau đó đối chiếu với nhãn tham chiếu.',
      [('Đầu vào biết trước', 'Ranh giới clip, dữ liệu quan hệ và số cụm K = 11 được cung cấp cho quy trình.'),
       ('Bước học', 'Các clip cùng tham gia lọc từ, tạo đặc trưng, dựng đồ thị và ước lượng cụm hoặc chủ đề.'),
       ('Chấm kết quả', 'Năm seed 501–505 được chấm bằng cùng tập nhãn. Điểm báo cáo là trung bình và SD qua năm lần chạy.')],
      'Phép đánh giá này trả lời khả năng tổ chức chính tập quan sát đã có thành các nhóm tương ứng với nhãn tham chiếu. Tính không giám sát nằm ở việc nhãn hành vi không đi vào lọc từ, tính TF-IDF, dựng đồ thị hay ước lượng phân hoạch. Số cụm bằng 11 vẫn là điều kiện được biết trước. Ranh giới clip cũng đã được cung cấp. Mỗi phương pháp trong đối chứng nội bộ được chấm trên cùng 493 clip, nhờ đó có thể so trực tiếp các điểm trong Bảng 4.6. Trung bình qua năm seed phản ánh kết quả của tập khởi tạo được khảo sát, còn SD cho biết mức biến thiên theo seed. Khi chuyển sang ứng dụng ở dữ liệu mới hoặc một môi trường khác, cần một phép kiểm chứng độc lập với tập dùng để chọn cấu hình.',
      kind='flow', source='Pre_final.docx, §1.2.2–1.2.3, §4.1.2, §4.3–4.4')

slide(35, 'Các thước đo chất lượng phân cụm',
      'V-measure kết hợp độ thuần của cụm và mức tập trung của từng lớp tham chiếu.',
      [('Homogeneity', 'Một cụm gồm các clip thuộc cùng một lớp thì có độ đồng nhất cao. Trộn nhiều lớp trong cụm làm chỉ số giảm.'),
       ('Completeness', 'Một lớp có các clip tập trung trong một cụm thì có độ đầy đủ cao. Chia một lớp thành nhiều cụm làm chỉ số giảm.'),
       ('ARI và AMI', 'ARI đối chiếu các cặp clip, AMI đo thông tin chung giữa hai phân hoạch. Cả hai hiệu chỉnh mức phù hợp ngẫu nhiên.')],
      'Gọi C là lớp tham chiếu và Z là mã cụm. Homogeneity bằng 1 − H(C|Z)/H(C), còn completeness bằng 1 − H(Z|C)/H(Z). V-measure là trung bình điều hòa 2hc/(h+c), nên chỉ cao khi cả hai thành phần đều tốt. Ví dụ, một cụm chứa cả rửa đồ và lấy đồ từ tủ lạnh có thể làm giảm homogeneity. Nếu mọi clip rửa đồ bị chia thành nhiều cụm thuần, homogeneity có thể vẫn cao nhưng completeness sẽ thấp. ARI xét quan hệ cùng hoặc khác cụm giữa các cặp clip. AMI bổ sung góc nhìn thông tin và cùng hiệu chỉnh theo kỳ vọng ngẫu nhiên. Mọi chỉ số đều bất biến khi đổi số hiệu cụm. V có miền từ 0 đến 1, ARI và AMI có thể âm khi thấp hơn kỳ vọng ngẫu nhiên.',
      equations=['h = 1 − H(C|Z) / H(C)', 'c = 1 − H(Z|C) / H(Z)', 'V = 2hc / (h + c)'],
      source='Pre_final.docx, §4.3.1, biểu thức 4.1–4.5; Rosenberg và Hirschberg [15], Hubert và Arabie [16], Vinh và cộng sự [17]')

seg=[0.68112,0.68024,0.71271,0.68239,0.69706,0.67924,0.66669,0.65847]
slide(36, 'Ba đoạn đạt V cao nhất trong dải khảo sát',
      'TSSC với S = 3 đạt V = 0,71271, tăng 0,03160 so với biểu diễn một đoạn.',
      [('Diễn biến', 'Điểm V dao động khi tăng số đoạn. Cấu hình năm đoạn cải thiện so với bốn đoạn, sau đó giảm ở sáu đến tám đoạn.'),
       ('Phạm vi lựa chọn', 'Ba đoạn là lựa chọn được hỗ trợ bởi khảo sát S = 1…8 trên chính tập 493 clip này.')],
      'Để kiểm tra vai trò của vị trí tương đối trong clip, khảo sát giữ quy trình phân cụm phổ và thay số đoạn từ một đến tám. Một đoạn gộp toàn bộ clip, nên mất thông tin vị trí đầu, giữa và cuối. Ba đoạn đạt giá trị cao nhất trong tám cấu hình được xét. Tuy nhiên, đồ thị không tạo thành đường tăng đơn điệu. Chia càng nhiều đoạn làm tăng số cột tiềm năng và phân tán số lần xuất hiện vào các ô nhỏ hơn. Vì vậy, độ chi tiết thời gian có thể đi kèm biểu diễn thưa hơn. Bằng chứng hiện tại hỗ trợ cấu hình ba đoạn cho tập quan sát này. Việc chọn số đoạn dựa trên chính tập được chấm cần được tính đến khi diễn giải khả năng khái quát. Ở dữ liệu mới, cần cố định thiết lập rồi đánh giá tiếp.',
      kind='chart',chart={'type':'line','categories':[str(i) for i in range(1,9)],'series':[{'name':'V-measure','values':seg}]},
      caption='V-measure của TSSC theo số phân đoạn S, trên toàn bộ 493 clip. Dữ liệu từ Bảng 4.4.',
      source='Pre_final.docx, §4.4.1, Bảng 4.4, Hình 4.2')

metric_rows=[
 ['Gibbs LDA cơ sở','0,60748','0,62261','0,61491','0,41829','0,59463'],
 ['Gibbs ba đoạn, ngẫu nhiên','0,61156','0,63926','0,62509','0,46551','0,60511'],
 ['Gibbs ba đoạn, phổ','0,63163','0,61955','0,62553','0,41373','0,60608'],
 ['Gibbs ghép, ngẫu nhiên','0,62448','0,65325','0,63843','0,48746','0,61920'],
 ['Gibbs ghép, phổ','0,63614','0,65720','0,64649','0,47471','0,62761'],
 ['TSSC','0,72682','0,69914','0,71271','0,51038','0,69795'],
 ['TriG-LDA, ρ = 1','0,66609','0,75567','0,70806','0,47228','0,69255'],
 ['TriG-LDA, ρ = 0','0,66253','0,65590','0,65920','0,46464','0,64149']]
slide(37, 'Đối chứng Gibbs trên cùng 493 clip',
      'TSSC đạt V = 0,71271, tăng 0,09780 so với Gibbs LDA cơ sở tái lập.',
      [('Đầu ra chính', 'TSSC có V, homogeneity, ARI và AMI cao nhất trong bảng.'),
       ('Mở rộng chủ đề', 'TriG-LDA với ρ = 1 có completeness cao nhất, bằng 0,75567.')],
      'Bảng này giữ nguyên tám phương pháp và đủ năm chỉ số của Bảng 4.6. Mỗi điểm là trung bình trên năm seed 501–505. So với Gibbs cơ sở có V bằng 0,61491, TSSC tăng 0,09780 điểm, tương đương 15,91% khi tính theo điểm cơ sở. TSSC cũng cao nhất về homogeneity, ARI và AMI trong các cấu hình được trình bày. TriG-LDA đạt V gần TSSC nhưng có sự đánh đổi giữa hai thành phần. Homogeneity giảm từ 0,72682 xuống 0,66609, trong khi completeness tăng từ 0,69914 lên 0,75567. Vì vậy, khóa luận dùng TSSC làm đầu ra phân nhóm chính. TriG-LDA cung cấp thêm ma trận clip–chủ đề và chủ đề–từ để phân tích quan hệ. Các giá trị ở đây được so trong cùng giao thức 493 clip, có thể tính chênh lệch trực tiếp.',
      kind='table',table={'headers':['Phương pháp','h','c','V','ARI','AMI'],'rows':metric_rows},
      caption='Chất lượng phân cụm trên toàn bộ 493 clip, trung bình năm seed 501–505. h và c lần lượt là homogeneity và completeness.',
      source='Pre_final.docx, §4.4.2, Bảng 4.6, Hình 4.4')

ablation=[['Toàn clip','Ngẫu nhiên','0','0,61198'],['Ba đoạn','Ngẫu nhiên','0','0,62899'],['Ba đoạn','Phổ','0','0,65425'],['Ghép','Ngẫu nhiên','0','0,62180'],['Ghép','Ngẫu nhiên','1','0,70282'],['Ghép','Phổ','0','0,65920'],['Ghép','Phổ','0,1','0,66940'],['Ghép','Phổ','1','0,70806'],['Ghép','Phổ','10','0,62504']]
slide(38, 'Bóc tách các thành phần của mô hình MAP',
      'Lợi ích phụ thuộc cách kết hợp biểu diễn, khởi tạo và cường độ điều chuẩn đồ thị.',
      [('Giữ ρ = 0, khởi tạo ngẫu nhiên', 'Toàn clip → ba đoạn làm V tăng 0,01701.'),
       ('Giữ biểu diễn ghép và khởi tạo phổ', 'ρ = 1 đạt 0,70806. Tăng ρ lên 10 làm V giảm còn 0,62504.')],
      'Bảng giữ đủ chín cấu hình MAP trong Bảng 4.5. Khi giữ khởi tạo ngẫu nhiên và bỏ phạt đồ thị, đổi từ toàn clip sang ba đoạn làm V tăng từ 0,61198 lên 0,62899. Với biểu diễn ghép ở ρ bằng 0, thay ngẫu nhiên bằng phổ làm V tăng từ 0,62180 lên 0,65920. Khi tiếp tục giữ biểu diễn ghép và khởi tạo phổ, mức phạt 0,1 cho V bằng 0,66940, mức 1 đạt 0,70806 và mức 10 giảm còn 0,62504. Có thể đọc từng cặp như một đối chiếu có điều kiện, vì các thành phần tác động cùng nhau. Kết quả không hỗ trợ quan niệm tăng mức điều chuẩn luôn làm chất lượng tốt hơn. Phụ lục B lưu thêm độ lệch chuẩn và các biến thể phân bổ khoảng xuất hiện để tra cứu khi thảo luận kỹ thuật.',
      kind='table',table={'headers':['Biểu diễn','Khởi tạo','ρ','V-measure'],'rows':ablation},
      caption='Phân tích bóc tách mô hình MAP trên 493 clip, trung bình năm seed. “Ghép” gồm một kênh toàn clip và ba đoạn.',
      source='Pre_final.docx, §4.4.1, Bảng 4.5, Bảng B.1')

traces=list(csv.DictReader((root/'thesis_protocol/results/replay_20261025_051654_409615/objective_traces.csv').open(encoding='utf-8-sig')))
trace=[r for r in traces if r['profile']=='map_joint_spectral_r1']
slide(39, 'Độ ổn định của quá trình tối ưu',
      'Cả năm seed đạt tiêu chí dừng MAP tại vòng 580 trong ngân sách tối đa 600 vòng.',
      [('Quỹ đạo mục tiêu', 'Seed 501 đạt 96,09% tổng mức tăng trong 50 vòng đầu và 98,07% ở vòng 200.'),
       ('Ngưỡng dừng', 'Biến thiên tương đối J < 10⁻⁷ và thay đổi lớn nhất của Θ < 10⁻⁴ trong ba vòng liên tiếp.'),
       ('Chất lượng cụm', 'TSSC có SD của V bằng 0,00000 qua năm seed. Quan hệ cùng cụm giữ nguyên trong năm lần chạy.')],
      'Đường cong biểu diễn mục tiêu MAP của TriG-LDA cho seed 501, từ −2.328.508,37 lên −2.225.412,39. Phần lớn mức tăng xuất hiện sớm nên đường cong trông gần phẳng từ khoảng 150 đến 200 vòng trên thang hiển thị. Hồ sơ dừng định lượng vẫn cần đến vòng 580 để đồng thời thỏa hai ngưỡng trong ba vòng liên tiếp. Bảng B.2 ghi cả năm seed đạt điều kiện này. Các ngưỡng mô tả trạng thái dừng của mục tiêu và tham số, trong khi chất lượng nhóm được chấm riêng bằng nhãn tham chiếu. Tương tự, SD bằng không của TSSC phản ánh ổn định trong năm seed được xét. Kiểm tra quan hệ cùng cụm cho thấy phân hoạch không đổi dù số hiệu cụm có thể hoán vị. Các bằng chứng này chưa xác lập nghiệm tối ưu toàn cục của bài toán MAP.',
      kind='chart',chart={'type':'line','categories':[r['iteration'] for r in trace],'xValues':[int(r['iteration']) for r in trace],'series':[{'name':'Mục tiêu MAP J','values':[float(r['objective']) for r in trace]}]},
      caption='Mục tiêu MAP theo vòng lặp, seed 501, TriG-LDA ρ = 1 trên toàn tập. Hồ sơ năm seed đạt ngưỡng tại vòng 580.',
      source='Pre_final.docx, §4.3.2, §4.4.1, Hình 4.3, Bảng B.2; objective_traces.csv, profile map_joint_spectral_r1')

slide(40, 'Mốc Duckworth và điều kiện chọn clip',
      'Mốc 0,63 của tài liệu gốc đi kèm 487 clip được chấp nhận sau ngưỡng xác suất chủ đề 0,3.',
      [('Nguồn vật thể', 'Nhánh 14 vật thể học tự động là tham chiếu tương ứng với nguồn ngữ cảnh của khóa luận.'),
       ('Cách sử dụng mốc', 'Bảng này đối chiếu điều kiện tài liệu. Chênh lệch trực tiếp của TSSC được tính với Gibbs tái lập ở slide 37.')],
      'Duckworth báo cáo V bằng 0,63 cho nhánh sử dụng 14 vật thể học tự động, với 487 clip vượt ngưỡng xác suất chủ đề 0,3. Nhánh sử dụng 12 vật thể SOMa chú giải thủ công có V bằng 0,71 trên 486 clip. Hai hàng giúp người nghe phân biệt nguồn thông tin đầu vào. Khóa luận kế thừa hướng vật thể học tự động. Phép chấm hiện tại dùng đủ 493 clip, trong khi số clip và quy tắc chấp nhận của tài liệu gốc khác. Vì thế, khi đọc mốc 0,63 cạnh kết quả TSSC, cần giữ cả điều kiện chọn clip. Bằng chứng cải thiện trong cùng điều kiện nằm ở Bảng 4.6, nơi Gibbs LDA cơ sở tái lập và TSSC cùng được chấm trên 493 clip. Mốc SOMa chỉ phục vụ giải thích sự khác biệt trong thiết lập vật thể.',
      kind='table', table={'headers':['Thiết lập tài liệu Duckworth','Clip được phân loại','V-measure'],'rows':[['14 vật thể học tự động','487','0,63'],['12 vật thể SOMa chú giải thủ công','486','0,71']]},
      caption='Mốc LDA theo nguồn thông tin vật thể trong luận án Duckworth. Số clip qua bước chấp nhận khác giao thức 493 clip hiện tại.',
      source='Pre_final.docx, §4.4.2, Bảng 4.7; Duckworth [1], luận án 2017, Hình 6.13(a–b)')

slide(41, 'Đối chiếu bảng kết quả với mã thực nghiệm',
      'Một điểm ở Bảng 4.4 có thể được lần theo từ tệp kết quả về giao thức chạy.',
      [('Điểm chạy', 'CHAY_THUC_NGHIEM.py mở quy trình trong thesis_protocol/runner.py. Chế độ mặc định đọc kết quả đã lưu.'),
       ('Khi học mới', 'fresh_segments tạo đặc trưng, đồ thị và cụm theo số đoạn m. Nhánh full dùng trực tiếp nhãn cụm đã học.'),
       ('Đối chiếu', 'segments_1_to_8.csv có m = 3, full_v = 0,7127118189, khớp V = 0,71271 ở Bảng 4.4.')],
      'Điểm vào của dự án là CHAY_THUC_NGHIEM.py. Giá trị RUN_SECTION mặc định là quick, do đó thao tác mở và chạy tệp chủ yếu đối chiếu kết quả đã lưu. Học mới được điều khiển riêng bằng tùy chọn --fresh. Ở nhánh fresh_segments, mã dựng Encoder, biến đổi đặc trưng, tạo spectral_geometry rồi gọi cluster cho từng seed. Khi split mang tên full, mã lấy model["labels"] để chấm. Nhãn tham chiếu được truyền vào hàm score sau bước học. Ví dụ có thể mở CSV của đợt replay_20261025_051654_409615 và đọc đúng hai cột m, full_v. Hàng ba đoạn cho điểm 0,7127118189, làm tròn năm chữ số thành 0,71271 trong khóa luận. Đoạn mã trên slide là trích rút từ nhánh toàn tập, với dấu ba chấm bỏ các thao tác lưu tệp và in tiến độ.',
      kind='code',code='geometry = self.c.t.spectral_geometry(x)\nmodel = self.c.t.cluster(x, spec, seed, geometry)\n# Nhánh split["name"] == "full"\npred = model["labels"]\n...\nself.score(self.labels[split["test"]], pred)',
      caption='Trích rút nhánh học trên toàn tập trong fresh_segments. Nhãn tham chiếu xuất hiện ở bước chấm.',
      source='Pre_final.docx, §4.4.1, Bảng 4.4; CHAY_THUC_NGHIEM.py; thesis_protocol/runner.py, fresh_segments, score; segments_1_to_8.csv')

slide(42, 'Kết quả trả lời được câu hỏi nào?',
      'Vị trí thời gian giúp phân cụm trong tập quan sát, còn mô hình chủ đề tạo một cách xem bổ sung về quan hệ.',
      [('Giữ vị trí trong clip', 'Ba đoạn đạt V cao nhất trong dải S = 1…8. TSSC vượt Gibbs tái lập trong cùng giao thức 493 clip.'),
       ('Phân tích bằng chủ đề', 'TriG-LDA cho completeness cao hơn TSSC và cung cấp Θ, Φ. ARI giữa phân hoạch cuối và TSSC ban đầu là 0,52276.'),
       ('Giới hạn giải thích', 'Sự thay đổi phép gán gắn với cả biểu diễn, mục tiêu và tiên nghiệm. Chất lượng diễn giải chủ đề cần kiểm chứng qua clip đại diện.')],
      'Câu hỏi thứ nhất là liệu bổ sung vị trí tương đối vào graphword có giúp tổ chức clip tốt hơn. Khảo sát số đoạn và đối chứng Gibbs cung cấp hai bằng chứng bổ sung trên tập hiện tại. Câu hỏi thứ hai là mô hình chủ đề có bổ sung điều gì ngoài một nhãn cụm. Ma trận Θ mô tả mức tham gia chủ đề của mỗi clip, còn Φ xếp các graphword đặc trưng trong chủ đề. Sau MAP, ARI giữa phân hoạch chủ đề trội và phân hoạch TSSC là 0,52276, cho thấy các phép gán đã thay đổi. Completeness tăng đi cùng homogeneity giảm. Các thí nghiệm chưa tách riêng ảnh hưởng của tiên nghiệm khỏi biến đổi biểu diễn và mục tiêu. Vì vậy, mức đổi chất lượng không được quy hoàn toàn cho Dirichlet. Khả năng truy xuất graphword tạo điều kiện diễn giải, còn ý nghĩa ngữ nghĩa cần được kiểm chứng bằng quan sát.',
      source='Pre_final.docx, §4.5–4.6, Bảng 4.4–4.6')

slide(43, 'Giới hạn và ý nghĩa ứng dụng',
      'Kết quả hỗ trợ tổng hợp các mẫu tương tác trong tập clip quan sát của cùng một không gian.',
      [('Biểu diễn thời gian', 'Các lần xuất hiện trong cùng một đoạn vẫn được cộng gộp, nên thứ tự bên trong đoạn chưa được giữ đầy đủ.'),
       ('Điều kiện đầu vào', 'Ranh giới clip và K = 11 có trước. Khả năng áp dụng còn phụ thuộc dữ liệu vật thể và bối cảnh bố trí phòng.'),
       ('Dịch vụ phân tích', 'Cụm TSSC giúp tổ chức clip để xem lại. Graphword nổi bật của TriG-LDA cần được nối với clip để người dùng kiểm tra ý nghĩa.')],
      'Các giới hạn này chi phối trực tiếp cách dùng kết quả. Ba đoạn lưu vị trí thô theo đầu, giữa và cuối clip, nhưng các sự kiện trong cùng một đoạn được cộng gộp. Khi hai hành vi có các quan hệ giống nhau nhưng thứ tự bên trong đoạn khác nhau, biểu diễn có thể còn mơ hồ. Nguồn quan sát hiện thuộc một không gian, trong khi bố trí vật thể và thói quen có thể thay đổi ở môi trường khác. Ranh giới clip và số cụm được cấp sẵn cũng làm nhiệm vụ hiện tại khác với một dịch vụ phát hiện hành vi liên tục từ luồng robot. Trong kịch bản Chương 1, kết quả có thể hỗ trợ nhóm và xem lại những mẫu tương tác lặp lại. Bước tiếp theo cần dữ liệu thu độc lập và đánh giá bằng clip đại diện trước khi suy rộng sang vận hành dịch vụ.',
      source='Pre_final.docx, §1.2.3, §4.5')

slide(44, 'Tổng kết đóng góp của khóa luận',
      'Khóa luận xây dựng phương pháp phân cụm TSSC và mở rộng phân tích chủ đề TriG-LDA từ quan hệ người–vật thể.',
      [('TSSC', 'Vị trí tương đối của graphword được mã hóa thành ba đoạn. TF-IDF và đồ thị thích nghi cục bộ dẫn đến phân hoạch phổ.'),
       ('TriG-LDA', 'Số đếm toàn clip ghép ba đoạn được đưa vào mô hình chủ đề có điều chuẩn đồ thị để ước lượng Θ và Φ.'),
       ('Bằng chứng', 'Đối chứng 493 clip hỗ trợ TSSC làm đầu ra chính. Các giả định về ranh giới clip và số cụm xác định phạm vi kết luận.')],
      'Đóng góp được nối lại với bài toán mở đầu là tổ chức các đoạn quan sát hành vi khi bước học không có nhãn hành vi. TSSC kết hợp ba lựa chọn cụ thể. Mỗi lần xuất hiện được gán vào một đoạn theo trung điểm tương đối, các cột từ–đoạn được biến đổi TF-IDF, và phân hoạch được tìm trong không gian phổ của đồ thị. Mở rộng TriG-LDA giữ số đếm nguyên ghép để học các phân phối chủ đề có điều chuẩn từ cùng đồ thị. Hai đầu ra phục vụ việc nhóm clip và xem xét các mẫu quan hệ đặc trưng. Bằng chứng chất lượng tập trung ở slide 36–39, với đối chứng nội bộ trên cùng 493 clip. Phạm vi đã đạt là phân cụm toàn tập trong một không gian với K và ranh giới clip được cung cấp. Các hướng sau cần giảm những phụ thuộc này và kiểm chứng khả năng diễn giải.',
      source='Pre_final.docx, §5.1')

slide(45, 'Bốn hướng nghiên cứu tiếp theo',
      'Mỗi hướng mở rộng giải quyết một điều kiện hoặc giới hạn còn lại của quy trình hiện tại.',
      [('Nhiều môi trường', 'Thu thêm không gian và người dùng. Tách môi trường chọn cấu hình với môi trường dùng để đánh giá.'),
       ('Phân đoạn thích nghi', 'So ba đoạn cố định với cách chia tại chuyển tiếp quan hệ để kiểm tra vai trò thứ tự chi tiết.'),
       ('Chọn số cụm', 'Khảo sát cấu trúc đồ thị và độ ổn định để chọn K, đồng thời kiểm tra khả năng giữ nhóm ít gặp.'),
       ('Kiểm chứng diễn giải', 'Truy ngược graphword nổi bật trong Φ về quan hệ người–vật thể và các clip đại diện.')],
      'Hướng thứ nhất mở rộng dữ liệu về phòng, vật thể và cách thực hiện hoạt động. Giữ riêng dữ liệu chọn cấu hình giúp kiểm tra mức phụ thuộc của phương pháp vào ngữ cảnh. Hướng thứ hai đánh giá cách chia theo các điểm chuyển tiếp của quan hệ để biết khi nào ba đoạn cố định là đủ và khi nào cần giữ thứ tự chi tiết. Hướng thứ ba giảm phụ thuộc vào số cụm đã biết bằng tiêu chí đồ thị hoặc độ ổn định. Cách chọn K cần được kiểm tra cả chất lượng chung và khả năng giữ nhóm ít gặp. Hướng thứ tư nối các graphword có xác suất cao trong Φ về quan hệ người–vật thể và clip đại diện. Người dùng có thể kiểm tra mô tả nhóm dựa trên quan sát thực tế. Bốn hướng này là công việc nghiên cứu tiếp theo được nêu trong Chương 5.',
      source='Pre_final.docx, §5.2')

slide(46, 'Trao đổi với giảng viên',
      'Hai vấn đề cần trao đổi để định hướng bước kiểm chứng tiếp theo.',
      [('Vì sao ba đoạn phù hợp?', 'Cần thêm loại dữ liệu hoặc phép đối chiếu nào để xác định vai trò của vị trí tương đối và chuyển tiếp quan hệ?'),
       ('Khi nào chủ đề có ý nghĩa?', 'Cần chọn và đối chiếu clip đại diện như thế nào để kiểm tra các graphword nổi bật của TriG-LDA?'),
       ('Mở lại khi thảo luận', 'Slide 18 về gán đoạn, slide 36 về khảo sát số đoạn, slide 38–39 về MAP và slide 45 về hướng tiếp theo.')],
      'Phần báo cáo đã đi từ bài toán trong không gian sinh hoạt chung đến cơ chế biểu diễn thời gian, thực thi bằng mã và các kết quả trên toàn tập. Hai câu hỏi cuối gắn trực tiếp với giới hạn của bằng chứng. Với TSSC, có thể thảo luận liệu cần thêm môi trường độc lập hay phân tích chuyển tiếp để hiểu vì sao ba đoạn đạt kết quả cao nhất trên tập Leeds. Với TriG-LDA, có thể trao đổi cách chọn clip đại diện và đối chiếu graphword để kiểm chứng ý nghĩa của từng chủ đề. Nếu cần quay lại chi tiết, slide 18 chứa ví dụ trung điểm, slide 36 chứa khảo sát một đến tám đoạn, còn slide 38–39 cho thấy tác động của điều chuẩn và trạng thái dừng. Các số liệu bổ sung nằm trong Phụ lục B của khóa luận.',
      source='Pre_final.docx, §3.3, §4.4–4.5, §5.2, Phụ lục B')

out.mkdir(exist_ok=True)
(out/'results.json').write_text(json.dumps(slides,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Written {len(slides)} slides, {sum(len(s["notes"].split()) for s in slides)} note words')
