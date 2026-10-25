from pathlib import Path
import json
ROOT=Path('D:/KLTN'); BUILD=Path(__file__).parent
def load(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def fmt(x): return f'{x:.5f}'.replace('.',',')
A=load('adaptive_graphlet_study/outputs/v1/evaluation.json')
C=load('classical_sequence_study/outputs/v1/evaluation.json')
B={r['method']:r for r in load('v8_predictive_structure/outputs/v2/evaluation.json')['aggregate']}
V7=load('duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/results.json')
def val(method,cohort='full'):return A['summary'][method][cohort]['v_measure']['mean']
sources={
 'LP':{'path':'part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf','title':'Ye và cộng sự, Mining Individual Life Pattern Based on Location History, 2009'},
 'R':{'path':'part2/p_rashidi_120707.pdf','title':'Parisa Rashidi, Smart Home Adaptation Based on Explicit and Implicit User Feedback, 2007'},
 'D':{'path':'part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf','title':'Paul Duckworth, Unsupervised Human Activity Analysis for Intelligent Mobile Robots, 2017'},
 'LDA':{'path':'duckworth_reproduction/outputs/lda_control/reproduction_review.json','title':'Kiểm chứng tái lập B1 Gibbs LDA'},
 'LSA':{'path':'duckworth_reproduction/outputs/author_2017/lsa_results.json','title':'Kết quả tái lập LSA và độ phủ'},
 'V1':{'path':'duckworth_reproduction/outputs/reliability_scale_consensus_v1/results.json','title':'V1 trọng số và cân bằng'},
 'V2':{'path':'duckworth_reproduction/outputs/reliability_consensus_confirmation_v2/results.json','title':'V2 xác nhận trọng số tin cậy'},
 'V3':{'path':'duckworth_reproduction/outputs/foreground_background_v3/results.json','title':'V3 chủ đề nền'},
 'V4':{'path':'duckworth_reproduction/outputs/global_temporal_graphlets_v4/results.json','title':'V4 thông tin bốn pha'},
 'V5':{'path':'duckworth_reproduction/outputs/temporal_consensus_confirmation_v5/results.json','title':'V5 đồng thuận bốn pha'},
 'V6':{'path':'duckworth_reproduction/outputs/word_topic_manifold_v6/results.json','title':'V6 hợp nhất đồ thị'},
 'V7':{'path':'duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/results.json','title':'V7 lịch sử'},
 'CL':{'path':'classical_sequence_study/outputs/v1/evaluation.json','title':'Chuỗi cổ điển và đối chứng cùng giao thức'},
 'AD':{'path':'adaptive_graphlet_study/outputs/v1/evaluation.json','title':'Phân đoạn thích nghi và các đối chứng'},
 'V8':{'path':'v8_predictive_structure/outputs/v2/evaluation.json','title':'V8 dự báo và ablation'},
 'IN':{'path':'history_transition_study/outputs/incremental_v1/evaluation.json','title':'Cập nhật cộng dồn thống kê'},
 'CHECK':{'path':'BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/_build/evidence_audit.json','title':'Đối chiếu trực tiếp phục vụ báo cáo 16/10/2026'},
}
slides=[]
def add(title,kind,body,notes,refs,footer='',**kw):
 slides.append(dict(number=len(slides)+1,title=title,kind=kind,body=body,notes=notes,refs=refs,footer=footer,**kw))

add('Hai hướng khai phá quy luật hành vi','opening',
 ['LP-Mine 2009\nLịch sử vị trí GPS','Rashidi 2007\nSự kiện trong nhà thông minh'],
 'Thưa cô, em báo cáo quá trình đọc tài liệu, tái lập và thử các hướng cải tiến. Em bắt đầu bằng hai tài liệu cô gửi về khai phá chuỗi. LP-Mine tìm quy luật ghé địa điểm từ GPS. Luận văn Rashidi tìm chuỗi sự kiện thiết bị và tổ chức tự động hóa trong nhà. Đơn vị đầu vào của hai tài liệu khác nhau. Em dùng chúng để học cách tạo sự kiện, giữ thứ tự và kiểm tra sự lặp lại. Phần sau trình bày Duckworth, các phiên bản V1 đến V8 và thí nghiệm chia đoạn. Các con số mang nhãn nguồn là kết quả tác giả. Các con số thực nghiệm đi kèm tệp kết quả của dự án.',
 ['LP PDF 1, 5–8','R PDF 4, 30–41'], 'Báo cáo tiến độ ngày 17/10/2026',subtitle='Từ dữ liệu có thời gian đến mẫu lặp')

add('LP-Mine tạo chuỗi địa điểm từ GPS','process',
 ['GPS','Điểm dừng','Cụm địa điểm','Chuỗi theo ngày'],
 'Đầu vào là kinh độ, vĩ độ và thời điểm. Thuật toán phát hiện một lần dừng khi người ở trong phạm vi 200 mét quá 30 phút theo thiết lập thực nghiệm của bài. OPTICS gom những lần dừng gần nhau thành một địa điểm. Sau đó mỗi lần ghé giữ mã địa điểm, giờ đến và giờ rời. Temporal sampling chọn loại ngày. Temporal partition chia lịch sử thành ngày, tuần hoặc tháng. Support được đếm theo các đơn vị này. Các ngưỡng khoảng cách thuộc dữ liệu GPS của bài. Muốn áp dụng vào bếp cần định nghĩa sự kiện tương tác theo loại cảm biến đang có.',
 ['LP PDF 5–6, 8'], 'Ngưỡng nguồn: 200 m, trên 30 phút',detail='OPTICS gom các lần dừng cùng nơi')

add('LP-Mine khai phá mẫu có và không thứ tự','compare',
 ['CLOSET+\nTập địa điểm cùng xuất hiện\nA ∧ B','CloSpan\nChuỗi địa điểm theo thứ tự\nA rồi B'],
 'Bài dùng CLOSET+ để khai phá tập mục thường xuyên đóng. CloSpan khai phá chuỗi con thường xuyên đóng. Trong nhánh chuỗi, một nơi khác có thể xen giữa A và B khi thứ tự A trước B vẫn đúng. Sau khi có mẫu địa điểm, tác giả bổ sung khoảng giờ đến và thời lượng. Bài tìm một hộp các khoảng thời gian bao phủ đủ số lần xuất hiện. Đại lượng được bài gọi là volume là tổng độ dài các cạnh của hộp. Bản triển khai LP-Mine trong dự án dùng một lời giải tham chiếu cho phần này. Em chưa xác nhận được cohort và toàn bộ cấu hình coreset của tác giả, nên chưa nhận tái lập thành công Hình 8.',
 ['LP PDF 4, 6–7'], 'Ví dụ A, B chỉ minh họa cú pháp',detail='Gắn thêm giờ đến và thời lượng')

add('FPAM mở rộng chuỗi sự kiện lặp','process',
 ['Cặp liền kề','Đếm và lưu vị trí','Mở rộng trái hoặc phải','Giữ mẫu đạt điều kiện'],
 'Rashidi biểu diễn một sự kiện bằng thiết bị, trạng thái và thời điểm. FPAM bắt đầu với cửa sổ hai sự kiện liền kề. Bảng băm lưu số lần xuất hiện và vị trí của mỗi chuỗi. Thuật toán kiểm tra tính thường xuyên và tính định kỳ rồi mở rộng các ứng viên sang trái hoặc phải. Vị trí đã lưu giúp tìm phần mở rộng mà không quét lại toàn bộ log ở mỗi vòng. Quá trình dừng khi không còn mẫu phù hợp. FPAM cũng lưu giờ bắt đầu và thời lượng. Sự kiện cảm biến chen vào có thể ảnh hưởng việc phát hiện chuỗi. Em mới có ví dụ giải thích khái niệm trong code, chưa có bản FPAM đầy đủ.',
 ['R PDF 30–41'], 'FPAM: Frequent and Periodic Activity Miner',detail='Dữ liệu: thiết bị, trạng thái, thời điểm')

add('HAM tổ chức mẫu và AAM theo dõi thay đổi','compare',
 ['HAM\nNgày và giờ\nMẫu hoạt động\nTrạng thái sự kiện','AAM\nĐổi giờ hoặc thời lượng\nĐổi chuỗi sự kiện\nNgười dùng duyệt thay đổi'],
 'HAM nhận các mẫu FPAM và đặt chúng trong cây theo ngày, khoảng giờ và hoạt động. Nó biểu diễn thống kê giờ bắt đầu, thời lượng và các trạng thái của chuỗi. Luận văn có dùng nhiều phân bố Gaussian cho những chế độ thời gian khác nhau. AAM nhận một mẫu cần theo dõi. Khi cấu trúc giữ nguyên, nó tìm lại các lần xuất hiện bằng máy trạng thái hữu hạn và tính lại thuộc tính thời gian. Khi cấu trúc đổi, nó tìm ứng viên quanh khoảng giờ bắt đầu cũ. Hệ còn dùng phản hồi người ở. Vì vậy phạm vi không giám sát nằm ở khâu tìm mẫu; toàn hệ CASAS có thêm phản hồi và quyết định tự động hóa.',
 ['R PDF 45–53, 89–96'], 'HAM và AAM là các khâu riêng sau khai phá')

add('Tư duy có thể chuyển sang đề tài','table',[],
 'Hai tài liệu giúp em chốt ba nguyên tắc. Trước hết phải xác định một đơn vị sự kiện có ý nghĩa đối với dữ liệu. Tiếp theo cần giữ các yếu tố thời gian mà bài toán thực sự sử dụng. Cuối cùng phải đo lợi ích trên tập đánh giá đúng với mục tiêu. Với LP-Mine, dự án đã có pipeline chạy GeoLife và lời giải thời gian tham chiếu. Snapshot và cohort năm 2009 chưa được xác minh đầy đủ. Với Rashidi, dự án đã phân tích nguồn và viết ví dụ tính toán. FPAM, HAM và AAM đầy đủ chưa được thực nghiệm lại. Các ý tưởng chuyển sang Leeds là định hướng nghiên cứu của em, không phải kết quả hai tác giả đã chứng minh trên Leeds.',
 ['LP PDF 5–8','R PDF 129–139'], 'Áp dụng tư duy tạo sự kiện và kiểm chứng thời gian',
 table=[['Nguồn','Phần có thể kế thừa','Trạng thái dự án'],['LP-Mine','Đơn vị quan sát và thứ tự','Pipeline tham chiếu'],['Rashidi','Chu kỳ và thay đổi mẫu','Đọc nguồn, demo khái niệm']])

add('Support đếm theo đơn vị quan sát','formula',
 ['Đơn vị có thể là ngày, tuần hoặc tháng','Mỗi đơn vị chứa mẫu được đếm một lần'],
 'Support cho biết tỷ lệ đơn vị quan sát chứa một mẫu. Gọi D là tập ngày và M là mẫu. Ta đếm số ngày chứa M rồi chia tổng số ngày. Ví dụ tự dựng có bốn ngày và mẫu A rồi B xuất hiện trong hai ngày. Support bằng 2 chia 4, tức 0,5. Nếu một ngày có mười lần xuất hiện, ngày ấy vẫn chỉ đóng góp một vào tử số của định nghĩa này. Việc thay ngày bằng tuần làm thay đổi mẫu số và ý nghĩa của phép đo. Đây là thước đo mức lặp của mẫu, không trực tiếp chấm nhãn hoạt động đúng hay sai.',
 ['LP PDF 4, 6'], 'Ví dụ minh họa: 2 trong 4 ngày, support = 0,5',
 formula=r's(M)=\frac{\#\{d\in D:M\subseteq d\}}{|D|}')

add('Luật có điều kiện và mẫu đóng','compare',
 ['Luật B suy ra A\ns(A ∧ B) / s(B)\nMẫu số chỉ gồm ngày có B','Mẫu đóng\nKhông có mẫu mở rộng\ngiữ nguyên support'],
 'Một luật có điều kiện thay đổi tập được xét. Trong ví dụ minh họa sáu ngày, B xuất hiện trong ba ngày và A cùng B xuất hiện trong hai ngày. Support của A cùng B trên toàn tập là 2/6. Độ tin cậy của luật B suy ra A là 2/3. Paper gọi tỷ lệ thứ hai là support của luật. Khi giải thích, em nói rõ mẫu số để tránh lẫn. Mẫu đóng là mẫu không có mẫu lớn hơn chứa nó với cùng support. Mẫu tối đại là mẫu không có phần mở rộng nào còn thường xuyên. Hai khái niệm khác nhau. Closed giúp giảm số mẫu trả về mà vẫn giữ thông tin tần suất tương ứng.',
 ['LP PDF 4, 6'], 'Ví dụ minh họa: support 2/6, tỷ lệ điều kiện 2/3')

add('Giờ đến thời lượng và chu kỳ','time_terms',
 ['Giờ đến: mốc bắt đầu','Thời lượng: kết thúc trừ bắt đầu','Chu kỳ: khoảng giữa hai lần lặp'],
 'Ba đại lượng này không thay thế nhau. Giờ đến mô tả khi một lần xảy ra bắt đầu. Thời lượng mô tả nó kéo dài bao lâu. Chu kỳ mô tả khoảng cách giữa hai lần xuất hiện của cùng mẫu. Trong hình minh họa, một sự kiện bắt đầu lúc 7 giờ và kết thúc lúc 7 giờ 10. Thời lượng là 10 phút. Nếu ngày sau nó lại bắt đầu lúc 7 giờ, chu kỳ giữa hai lần bắt đầu là 24 giờ. LP-Mine giữ giờ đến và thời lượng cho địa điểm. FPAM còn theo dõi chu kỳ lặp. Với Leeds, các nhánh mới đang dùng thứ tự bước quan sát. Dữ liệu timestamp có bất thường nên em không đổi một cửa sổ 16 bước thành 16 giây.',
 ['LP PDF 4, 6','R PDF 34–39'], 'Ví dụ thời gian tự dựng, không phải log thực nghiệm')

add('Hai cách chấm mức lặp của mẫu','formula2',
 ['LP-Mine: độ gần giữa support ngày lẻ và ngày chẵn','FPAM: điểm nén theo số giờ log'],
 'LP-Mine so support s ở tập ngày lẻ và tỷ lệ khớp m ở tập ngày chẵn. Chỉ số pred bằng một trừ chênh lệch tuyệt đối chia giá trị lớn hơn. Với s bằng 0,5 và m bằng 0,4, ví dụ cho pred bằng 0,8. Mốc khoảng 0,73 ở support 0,1 là tác giả báo cáo cho mẫu tuần tự. Nó không phải accuracy nhận dạng hành vi. Trong FPAM, điểm dùng độ dài mẫu nhân số lần xuất hiện rồi chia số giờ log. Mẫu còn cần điều kiện cutoff hoặc tần suất trên trung bình. Luận văn có chỗ nhập nhằng giữa phần lời và công thức về chu kỳ. Em giữ giới hạn đó trong sổ tay, không tự sửa công thức rồi nhận là kết quả nguồn.',
 ['LP PDF 8','R PDF 33–38'], 'Các chỉ số trả lời những mục tiêu khác nhau',
 formula=r'\mathrm{pred}(M)=1-\frac{|s-m|}{\max(s,m)}',formula2=r'\mathrm{score}(a)=\frac{|a|f_a}{|\Delta t_h|}')

add('Phạm vi bằng chứng của hai tài liệu','table',[],
 'LP-Mine đánh giá độ ổn định tần suất giữa ngày lẻ và chẵn. Nghiên cứu cảm nhận dùng năm người có log dài nhất. Rashidi thử FPAM trên dữ liệu tổng hợp và một kịch bản ngắn trong phòng lab. AAM cũng có các kịch bản thay đổi được kiểm soát. Những phép thử này hỗ trợ tính khả thi trong điều kiện tác giả đã làm. Một mẫu lặp chưa tự có tên hành vi đúng. Một kịch bản phòng lab chưa xác nhận mọi thói quen ngoài đời. Phần dự án cần kế thừa là thiết kế đối chứng tương ứng với câu hỏi. Từ đây em chuyển sang Duckworth vì nguồn này có dữ liệu tư thế, vật thể và quan sát robot phù hợp trực tiếp hơn với đề tài.',
 ['LP PDF 8–9','R PDF 125–139'], 'Mẫu lặp cần thêm bằng chứng để diễn giải thành hành vi',
 table=[['Nguồn','Phép đánh giá','Kết luận trong phạm vi'],['LP-Mine','Ngày lẻ và ngày chẵn','Độ ổn định tần suất'],['Rashidi','Dữ liệu sinh và kịch bản lab','Phát hiện mẫu và thay đổi']])

add('Duckworth học lớp hoạt động từ quan sát robot','dataset',
 ['493 clip','11 nhãn tham chiếu','5 ngày ghi hình','14 tâm vật thể tự động'],
 'Nhánh em tái lập là B1 trong luận án năm 2017. Đầu vào đã có skeleton, tư thế robot và tâm vật thể. Dự án nhận các dữ liệu này, không huấn luyện bộ trích tư thế từ video RGB. Bộ dữ liệu có 493 clip hoạt động, 67.486 bước skeleton và 210 lượt ghi hình gốc. Các clip đã có ranh giới. Thuật toán tạo biểu diễn và phân cụm trước khi dùng nhãn để chấm. K bằng 11 là giả định được cung cấp trong thực nghiệm. Việc mô hình không nhận nhãn lúc fit không xóa ảnh hưởng của quá trình người nghiên cứu đã xem kết quả nhiều lần trên cùng Leeds.',
 ['D PDF 143–155','LDA','CL'], 'Clip đã phân đoạn, K = 11 được cho trước')

add('Quan hệ định tính gắn người với vật thể','relations',
 ['QDC\nKhoảng cách theo mức','QTC\nTiến gần và ra xa','TPCC\nCấu hình khớp tương đối'],
 'QDC đổi khoảng cách giữa tay và vật thể thành các mức. Trong nhánh code nguồn hiện tại có các ngưỡng 0,25, 0,5, 1 và 10 mét với các nhãn tương ứng. QTC-B mô tả xu hướng biến đổi khoảng cách qua hai thời điểm. Giá trị 0 không đủ để kết luận cơ thể hoàn toàn đứng yên. TPCC dùng đầu và thân làm hệ tham chiếu để biểu diễn khớp khác trong mặt phẳng ảnh. Mã công khai dùng thêm đầu gối so với mô tả một số đoạn trong luận án. Em giữ cấu hình ở nơi gọi mã nguồn và công khai khác biệt. Các quan hệ tạo ngữ cảnh tương tác cho quá trình học nhóm.',
 ['D PDF 82–89, 147–148','LDA'], 'Tọa độ số được đổi thành quan hệ có ý nghĩa hình học')

add('Quan hệ nối thành mô tả cục bộ','process',
 ['Chuỗi QSR','Khoảng quan hệ','Đồ thị khoảng','Mẫu graphlet'],
 'Các giá trị QSR giống nhau liên tiếp được nén thành một khoảng. Quan hệ Allen biểu diễn việc các khoảng tiếp giáp hoặc chồng lấn. Từ đồ thị đó, luận án trích những đường đi nhỏ có giới hạn độ dài và số bộ thực thể. Mỗi mẫu chứa thông tin quan hệ và thời gian cục bộ. Các mẫu có thể chồng lấn lên nhau. Bản cài QSRLib tạo graphlet và mã nhận dạng để đếm. Cần phân biệt phần định nghĩa đường đi trong luận án với cách tổ chức đồ thị trong thư viện. Tính tương đương toàn bộ từ vựng chưa được xác minh tuyệt đối. Dự án đã kiểm tra gần điều kiện mã công khai và giữ lại sai khác từ vựng.',
 ['D PDF 91–101','LDA'], 'Graphlet đã giữ thứ tự thời gian cục bộ')

add('LSA và LDA học từ bảng đếm graphlet','compare',
 ['LSA\nTF–IDF\nPhân rã SVD\nGán theo thành phần','LDA\nSố đếm nguyên\nChủ đề ẩn\nSuy luận Gibbs'],
 'Trong LSA, bảng đếm được đổi trọng số bằng log-TF và log-IDF. SVD rút ra các hướng ít chiều và mã công khai gán bằng argmax có dấu trên U kèm ngưỡng. Trong LDA, mỗi clip có một phân phối chủ đề theta; mỗi chủ đề có một phân phối từ phi. Gibbs sampling cập nhật chủ đề của từng token theo số đếm chủ đề trong clip và số đếm từ trong chủ đề. Cấu hình nguồn đã kiểm tra là 11 chủ đề, 1.000 vòng, alpha 0,5 và eta 0,03. LDA dùng số đếm nguyên, không dùng TF–IDF làm token. Các hướng khả thi là thay cách phân cụm, thêm vị trí thời gian, hoặc học cập nhật. Chúng đã trở thành các nhánh thực nghiệm phía sau.',
 ['D PDF 108–125','LDA'], 'Thay bộ học, thêm thời gian và cập nhật là các hướng khảo sát')

add('B1 tái lập gần nguồn và còn lệch độ phủ','table',[],
 'Bảng này so đúng nhánh vật thể tự động của Hình 6.13a. LDA nguồn đạt V 0,63 trên 487 clip qua ngưỡng. Seed 1 của dự án đạt 0,62185 trên 486 clip. Đây là tái lập gần đúng điều kiện mã công khai. LSA nguồn đạt 0,68 trên 493 clip. Chạy lại LSA qua mười seed cho trung bình 0,68951 trên trung bình 433,3 clip, dao động 432 đến 434. Chấm toàn bộ phân nhóm của LSA cho trung bình khoảng 0,64295. Vì độ phủ khác nhau, em không nhận LSA đã vượt nguồn. Từ vựng trước và sau lọc còn lệch lần lượt cộng 10 và trừ 1 từ. Bảng so cải tiến phía sau chấm cùng toàn bộ 493 clip.',
 ['D PDF 155','LDA','LSA'], 'LSA còn vướng số clip được chấm',
 table=[['B1 vật thể tự động','Nguồn','Dự án'],['LDA','0,63 / 487 clip','0,62185 / 486 clip'],['LSA','0,68 / 493 clip','0,68951 / 433,3 clip¹']],
 small='¹ Trung bình 10 seed, độ phủ 432–434 clip')

add('Graphlet là mẫu đồ thị có nhãn','graph',
 ['Nút: khoảng quan hệ của các thực thể','Cạnh: quan hệ thời gian Allen','Mã mẫu: cấu trúc và nhãn'],
 'Trong định nghĩa interval graph của luận án, một nút giữ thực thể và giá trị quan hệ của một khoảng. Cạnh có hướng giữ quan hệ Allen, chẳng hạn meets hoặc overlaps. Một đường đi con tạo mô tả cục bộ. Trong QSRLib, đồ thị hoạt động còn biểu diễn tường minh các loại nút thực thể, quan hệ không gian và quan hệ thời gian. Graphlet được mã hóa để các cấu trúc cùng dạng đóng góp vào cùng ô từ vựng. Mã băm không phải nhãn hành vi. Sơ đồ ở đây chỉ minh họa ý nghĩa một mẫu near tiếp giáp touch của cùng cặp tay và vật thể. Nó không phải graphlet thật được gán nghĩa bằng nhãn của clip.',
 ['D PDF 96–101','LDA'], 'Sơ đồ khái niệm theo interval graph của luận án')

add('Histogram đếm mẫu trong từng clip','histogram',
 ['Một cột tương ứng một loại graphlet','Một hàng tương ứng một clip','Tổng thể không giữ vị trí từng lần xuất hiện'],
 'Histogram là vector số đếm. Nếu ba loại graphlet xuất hiện lần lượt ba, một và hai lần thì clip có vector minh họa [3,1,2]. Các số này chỉ phục vụ tính tay. Trong pipeline nguồn, từ xuất hiện ở ít hơn sáu clip bị lọc. Với LSA hoặc V7, trọng số là log(1+c) nhân log(N/df), rồi chuẩn hóa L2 ở V7. N và df lấy từ train trong phép tách ngày. Graphlet vẫn mang thời gian cục bộ. Khi cộng tất cả lần xuất hiện vào histogram toàn clip, vị trí đầu, giữa, cuối và tổ chức giữa các lần xuất hiện không còn tường minh. Đây là lý do thử thêm biểu diễn theo pha hoặc chuỗi cửa sổ.',
 ['D PDF 99–107','CL'], 'Biểu đồ dùng số minh họa 3, 1, 2',
 formula=r'x_j=\log(1+c_j)\log\!\left(\frac{N}{df_j}\right)')

add('V-measure đo chất lượng phân nhóm','vmeasure',
 ['h: mỗi cụm ít lẫn nhãn','c: mỗi nhãn ít bị chia vụn','V cao khi cả h và c cao'],
 'Gọi Y là nhãn tham chiếu và Z là cụm mô hình. Homogeneity h bằng 1 trừ entropy còn lại của Y khi biết Z, chia entropy ban đầu của Y. Completeness c đổi vai trò Y và Z. V là trung bình điều hòa của h và c. Với h bằng 0,8 và c bằng 0,6, ví dụ có V xấp xỉ 0,686. Mỗi clip thành một cụm thường làm h cao và c thấp. Gộp mọi clip vào một cụm thường làm c cao và h thấp. V bằng 0,71 là điểm phân hoạch, không phải 71 phần trăm clip nhận dạng đúng. Tên hay số thứ tự cụm không ảnh hưởng phép chấm. Các trường hợp entropy bằng 0 được thư viện xử lý theo quy ước định nghĩa.',
 ['D PDF 149–155','CL'], 'Y là nhãn tham chiếu, Z là cụm',
 formula=r'h=1-\frac{H(Y\mid Z)}{H(Y)},\quad c=1-\frac{H(Z\mid Y)}{H(Z)},\quad V=\frac{2hc}{h+c}')

add('V toàn tập và V tách ngày khác giao thức','day_split',
 ['Toàn tập: fit và chấm 493 clip','Tách ngày: học 4 ngày, chấm ngày còn lại','Trung bình đều 5 ngày và 5 seed'],
 'V toàn tập chấm phân hoạch được học từ toàn bộ 493 clip. V tách ngày học bốn ngày, giữ riêng ngày thứ năm và lặp đủ năm fold. Mỗi seed có năm giá trị V của năm ngày. Lấy trung bình đều các ngày rồi trung bình năm seed. Không gộp mã cụm của năm mô hình thành một phân hoạch vì các mã không có danh tính chung. Trong giao thức hiện tại, LDA và V7 chuyển cụm sang clip mới bằng bộ gán 5 láng giềng trên histogram đã cố định trọng số train. Đây không phải suy luận posterior LDA hoặc Nyström thuần gốc. K-medoids gán theo medoid train gần nhất. Toàn bộ lượt ghi hình nằm về một phía của phép chia. Hai cột trả lời hai mục tiêu khác nhau nên không lấy hiệu trực tiếp để kết luận nguyên nhân.',
 ['CL','AD'], 'Mỗi fold học từ vựng và trọng số từ train',
 formula=r'V_{\mathrm{day}}=\frac{1}{5}\sum_{d=1}^{5} V(Y_d,\widehat Z_d)')

add('Brier chấm xác suất vùng tương lai','brier',
 ['15 vùng: 14 vật thể và none','Đo lỗi xác suất, thấp hơn tốt hơn','Miền giá trị 0 đến 2'],
 'V8 dự báo một phân phối xác suất p trên 15 vùng hình học. Với mỗi bước tương lai, nhãn đích là one-hot, nghĩa là vùng thật nhận 1 và vùng khác nhận 0. Brier là tổng bình phương sai số theo vùng. Trung bình qua các bước tương lai cho công thức tổng p bình phương trừ hai lần tích p với tần suất đích y, cộng 1. y ở đây là phân phối tần suất tương lai. Không thay công thức bằng khoảng cách bình phương giữa p và histogram y vì phần hằng số sẽ khác. Code chấm trung bình các cửa sổ trong từng lượt ghi hình, sau đó trung bình các lượt. none là một vùng hợp lệ. unknown được loại riêng. Brier thấp không tự bảo đảm quyết định chọn vật thể có accuracy cao.',
 ['V8'], 'Chỉ số chính: h16/grid, trung bình theo lượt ghi hình',
 formula=r'B=\frac{1}{T}\sum_{t=1}^{T}\sum_{k=1}^{15}(p_k-\mathbf{1}[z_t=k])^2',
 formula2=r'B=\sum_k p_k^2-2\sum_k p_k y_k+1')

add('V1 và V2 chưa xác nhận lợi ích trọng số','table',[],
 'V1 thử trọng số tin cậy từ khớp và xương, cân bằng các nhóm graphlet, rồi đồng thuận nhiều lần LDA. Cấu hình chính kết hợp trọng số và cân bằng cho trung bình V 0,58716, thấp hơn nguồn 0,61334 trên cùng 493 clip và các seed 0 đến 9. Nhánh chỉ trọng số có tín hiệu tốt ở kết quả đồng thuận thăm dò. V2 giữ nhánh đó và kiểm tra bốn nhóm seed mới từ 10 đến 49. Chênh lệch trung bình so với đồng thuận nguồn là âm 0,01419. Ba trong bốn nhóm giảm điểm. Tín hiệu ban đầu không được xác nhận. Các seed mới vẫn sử dụng dữ liệu Leeds cũ. Kết luận này nói về cấu hình đã thử, không phủ định mọi phương pháp trọng số tin cậy.',
 ['V1','V2'], 'Cùng 493 clip, từng phiên bản có nhóm seed riêng',
 table=[['Phiên bản','Kết quả chính','Kết luận'],['V1','0,58716 so với 0,61334','Giảm V'],['V2','ΔV = −0,01419','Không xác nhận']])

add('V3 thêm chủ đề nền làm giảm điểm','table',[],
 'V3 đặt giả thuyết rằng những quan hệ tĩnh phổ biến có thể che tín hiệu hoạt động. Mô hình thêm một chủ đề nền và 11 chủ đề hoạt động. Prior nền được tạo từ tần suất và độ phổ biến từ trong corpus. Cấu hình chính đạt 0,55675. Đối chứng cùng engine với 11 chủ đề đạt 0,62236. Đối chứng nền đều cũng cao hơn cấu hình chính. Các graphword nổi bật của nền phần lớn chứa Away và QTC 0,0. Điều này xác nhận mô hình có học phần quan hệ tĩnh thường gặp. Nó chưa chứng minh quan hệ đó vô ích. Danh tính vật thể vẫn có thể chứa thông tin hoạt động. Nguyên nhân chính của việc giảm điểm chưa được cô lập bằng thực nghiệm.',
 ['V3'], 'Seed 50–59, chấm đủ 493 clip',
 table=[['Thiết lập','V trung bình'],['Đối chứng cùng engine, 11 topic','0,62236'],['Nền đều','0,58724'],['Nền theo mức phổ biến','0,55675']])

add('V4 bổ sung bốn pha thời gian','table',[],
 'V4 giữ graphlet nguồn và bổ sung vị trí xuất hiện trong bốn phần của clip. Một phần thông tin tĩnh vẫn được giữ. Phép phân bổ số đếm nguyên bảo toàn tổng token và lề từng graphword. V4 cũng điều chỉnh eta để giữ tổng khối lượng prior khi từ vựng mở rộng. Cấu hình chính đạt 0,61785, đối chứng nguồn đạt 0,61246 và bản xáo đạt 0,60346. Mức tăng trung bình so với nguồn là khoảng 0,00540. Khoảng bất định của chênh lệch chứa 0, tiêu chí cải tiến không đạt. Nhánh thời gian đã xuất hiện từ V4. Kết quả ba phần ở giai đoạn sau là một thiết kế và bộ học khác, không phải lần đầu dự án xét thời gian.',
 ['V4'], 'Thời gian đã được thử từ V4',
 table=[['Thiết lập','V trung bình'],['Nguồn','0,61246'],['Bốn pha và phần tĩnh','0,61785'],['Đối chứng xáo','0,60346']])

add('V5 kiểm tra lại đồng thuận theo pha','table',[],
 'Đồng thuận trên seed phát triển của V4 có điểm tăng. V5 khóa cách biểu diễn và kiểm tra bốn nhóm seed mới, mỗi nhóm gồm mười lần LDA cho từng phương pháp. Điểm trung bình đồng thuận nguồn là 0,64047, bản thời gian thật là 0,64749 và bản xáo là 0,64230. Chênh so với nguồn chỉ khoảng 0,00702. Các khoảng bất định so với nguồn và so với xáo đều chứa 0. Vì vậy sáu tiêu chí tăng điểm đặt trước đều không đạt. Không chọn riêng nhóm seed tốt để thay kết luận. Xáo pha ở nhánh này đồng thời làm đổi liên hệ vị trí, thời lượng và cách làm tròn token. Đây là đối chứng có giới hạn, không phải phép chứng minh nhân quả thuần túy về thứ tự.',
 ['V5'], 'Seed 70–109, 4 nhóm đồng thuận',
 table=[['Thiết lập','V trung bình'],['Đồng thuận nguồn','0,64047'],['Đồng thuận pha thật','0,64749'],['Đồng thuận pha xáo','0,64230']])

add('V6 hợp nhất đồ thị chưa hơn nhánh đơn','table',[],
 'V6 xây một đồ thị từ graphword và một đồ thị từ phân phối topic LDA đã đồng thuận. Cấu hình chính trộn hai đồ thị với trọng số bằng nhau rồi phân cụm phổ. Nó đạt 0,66325, cao hơn đồng thuận nguồn 0,65789 một mức nhỏ. Nhánh chỉ dùng đồ thị graphword đạt 0,69794. Phần hợp nhất thấp hơn nhánh đơn khoảng 0,03469 và không đạt tiêu chí. Từ tín hiệu của ablation này, V7 chọn đồ thị graphword với các tham số giữ nguyên để kiểm tra tiếp. Đây là lựa chọn sau khi quan sát kết quả V6 và được công khai. Nó không biến V6 thành một thí nghiệm thành công. Dữ liệu vẫn là bộ đã khảo sát.',
 ['V6'], 'V7 tiếp nối tín hiệu của ablation graphword',
 table=[['Thiết lập','V'],['Đồng thuận LDA','0,65789'],['Hợp nhất word và topic','0,66325'],['Chỉ đồ thị graphword','0,69794']])

add('V7 thay bước phân nhóm graphlet','spectral',
 ['TF–IDF và chuẩn hóa L2','Đồ thị láng giềng có trọng số','Phân cụm phổ'],
 'V7 giữ graphlet nguồn và đổi bộ phân nhóm. Mỗi clip trở thành một nút trong đồ thị láng giềng. Số láng giềng là ceil căn bậc hai số clip train, nên với 493 clip là 23. Trọng số cạnh dùng khoảng cách giữa hai vector, chia theo thang khoảng cách cục bộ của hai nút. Ma trận kề đối xứng lấy hợp hai danh sách láng giềng. Phân cụm phổ sử dụng các vector riêng của Laplacian chuẩn hóa rồi gán cụm. V7 lịch sử dùng cluster_qr và đạt 0,69794. V7–2017 dùng bước gán k-means phù hợp khung kỹ thuật cổ điển đã chọn. Phân cụm phổ và local scaling là các thành phần đã có. Dự án không nhận phát minh thuật toán phân cụm mới.',
 ['V7','CL'], 'V7 lịch sử dùng cluster_qr, V7–2017 dùng k-means',
 formula=r'W_{ij}=\exp\!\left(-\frac{d_{ij}^2}{\sigma_i\sigma_j}\right)')

add('V7 cải thiện so với LDA trong phép so tương ứng','table',[],
 'V7 lịch sử so với bốn nhóm đồng thuận LDA mới cho trung bình nguồn 0,62514 và V7 là 0,69794. Khoảng chênh theo nhóm nằm phía dương trong giao thức đó. Đối chứng dùng bandwidth toàn cục còn đạt 0,70489, nên local scaling chưa được chứng minh là cần thiết. Trong bảng mới dùng seed 501 đến 505, V7–2017 đạt 0,68112 trên toàn tập. PCA32 đạt 0,68519 ở cùng bảng toàn tập và chạy lại trong lần chuẩn bị báo cáo đã khớp. Em không ghép điểm của V7 cũ và V7–2017 như cùng một thuật toán. Mốc PCA tách ngày trong bảng lịch sử thiếu script kiểm tra đã bị dọn. Nó được ghi riêng trong hướng dẫn và không làm căn cứ chính của kết luận tách ngày.',
 ['V7','AD','CHECK'], 'Các hàng thuộc hai phép so, không gộp thành một bảng xếp hạng',
 table=[['Phép so','Đối chứng','V7'],['Lịch sử, 4 nhóm seed','LDA đồng thuận 0,62514','0,69794'],['Toàn tập, seed 501–505','PCA32 0,68519','0,68112']])

add('V8 chuyển sang dự báo vùng tương lai','forecast',
 ['Quan sát 16 bước','Dự báo 16 bước tiếp theo','Học khi lượt ghi hình đã hoàn tất'],
 'V8 giải một mục tiêu khác với phân cụm clip. Tại mỗi điểm cắt, mô hình dùng lịch sử 16 bước, stride 8, để dự báo phân phối các vùng tương tác trong 16 bước sau. Mục tiêu chính có 2.397 cửa sổ từ 147 clip và 81 lượt ghi hình. Các phương pháp dùng cùng mặt nạ đủ chân trời. Ngày 05/04 dùng phát triển, ngày 06/04 dùng chọn đối chứng. Các ngày 07, 08 và 11/04 dùng đánh giá dự báo trước khi học từng lượt. Anchor và audit được tách khỏi train theo lượt ghi hình. Các ngày đó là năm 2016 trong bộ Leeds. Việc chuẩn bị báo cáo diễn ra tháng 10/2026. Timestamp bất thường khiến chân trời được diễn giải bằng bước quan sát.',
 ['V8'], 'Đánh giá hồi cứu trên Leeds, chưa thử robot thật')

add('V8 thử cập nhật và tách trạng thái','process',
 ['Cập nhật ứng viên','Chọn trạng thái lỗi cao','Tách bằng k-means 2','Dự báo và duyệt'],
 'Biểu diễn V8 dùng QSR và PCA32 cùng lõi Gamma-GWR có ngữ cảnh. Sau mỗi năm lượt đủ điều kiện, hệ có thể tạo một ứng viên cập nhật. Trạng thái có lỗi cao và đủ dữ liệu được thử tách bằng k-means hai nhóm trên ngữ cảnh đã quan sát. Mỗi nhánh cần đủ mẫu. Ứng viên và mô hình hiện hành dự báo song song trên năm lượt tiếp theo. Cổng duyệt yêu cầu Brier giảm ít nhất 0,005 và lỗi anchor tăng không quá 0,01. Có 33 cập nhật được duyệt, trong đó 23 lần có tách trạng thái, cộng trên năm seed. Đây là số lần cập nhật, không phải 23 loại hành vi mới. Bản bỏ guard cho kết quả giống bản đầy đủ trong đợt này vì guard không loại thêm ứng viên.',
 ['V8'], '33 cập nhật được duyệt, gồm 23 lần tách trên 5 seed')

add('V8 chưa vượt các đối chứng chính','chart',[],
 'Brier thấp hơn tốt hơn. V8 đầy đủ đạt 0,35899. V8 cố định là 0,36702, nên cải thiện tương đối khoảng 2,19 phần trăm, dưới mục tiêu 5 phần trăm đã khóa. V7 học lại đạt 0,33989 và chỉ cập nhật decoder đạt 0,35079. V8 không tách đạt 0,35820. Như vậy việc tách trạng thái chưa thể hiện giá trị bổ sung so với các ablation phù hợp. V7 học lại có ngân sách lịch sử khác V8, nên em dùng thêm decoder-only và no-split để phân tích cơ chế. Online LDA là một đối chứng thích nghi có kết quả 0,34455 trong cùng bài toán Brier. Không chuyển các điểm Brier này sang V-measure hoặc tỷ lệ chính xác. Kết luận V8 chưa đạt giữ nguyên theo thiết kế đã khóa.',
 ['V8'], 'h16/grid, 5 seed, cùng 81 lượt đủ điều kiện',
 chart={'categories':['V7 học lại','Online LDA','Decoder','V8 đầy đủ','V8 cố định'],
 'series':[{'name':'Brier','values':[B[k]['brier'] for k in ['v7_refit','online_lda','decoder_only','v8','v8_frozen']]}],'max':0.5,'unit':'Brier, thấp hơn tốt hơn'})

add('Ba đoạn giữ vị trí đầu giữa cuối','thirds',
 ['Chia clip thành ba phần bằng nhau','Gán graphlet theo trung điểm khoảng xuất hiện','Nối ba histogram thành một vector'],
 'Cách chia ba phần dùng toàn bộ độ dài clip T. Với graphlet xuất hiện từ s đến e, lấy trung điểm (s+e)/2 và chia cho T/3 để xác định phần 0, 1 hoặc 2. Mỗi lần xuất hiện chỉ vào một phần. Nối ba histogram theo đúng vị trí và áp dụng TF–IDF, phân cụm phổ. Tổng ba histogram phải khôi phục histogram nguồn. Đây là phép chia hình học theo thời gian tương đối. Chưa có nhãn giai đoạn để xác nhận ba phần là chuẩn bị, thao tác và thu hồi. Cách làm cần biết độ dài clip, nên thuộc phân tích offline. Trong đợt chuẩn bị này em tái tạo histogram từ interval cache còn có và chạy lại đủ sáu phép chia, năm seed. Hai điểm báo cáo khớp kết quả đã lưu.',
 ['AD','CHECK'], 'Ba phần bằng nhau chưa có nhãn giai đoạn ngữ nghĩa',
 formula=r'b=\min\!\left(\left\lfloor\frac{(s+e)/2}{T/3}\right\rfloor,2\right)')

add('Ba đoạn nổi bật trên toàn tập','table',[],
 'Trong cùng giao thức chấm, ba đoạn với spectral đạt V toàn tập 0,71271. V7–2017 đạt 0,68112. Khi giữ riêng ngày, ba đoạn đạt 0,59030 và V7–2017 đạt 0,58671. Histogram với k-medoids đạt 0,65796 ở cột tách ngày. Các cột được tính bằng cách khác nhau đã giải thích. Không thể lấy mức giảm giữa hai cột rồi quy hết cho ranh giới chia đoạn. Chẩn đoán cũ ghi nhận đặc trưng theo pha thưa hơn và độ phủ từ vựng test thấp hơn. Nó còn có ảnh hưởng khác biệt dữ liệu giữa ngày và cơ chế chuyển cụm. Chưa có thí nghiệm cô lập đầy đủ từng nguyên nhân. Điểm 0,71271 là kết quả của bản ba phần, ARI tương ứng là 0,51038.',
 ['CL','AD','CHECK'], 'Trung bình 5 seed, mỗi ngày giữ riêng ở cột phải',
 table=[['Phương pháp','V toàn tập','V tách ngày'],['LDA tái lập',fmt(val('lda')),fmt(val('lda','heldout_day_macro'))],['V7–2017',fmt(val('v7_2017')),fmt(val('v7_2017','heldout_day_macro'))],['Ba phần và spectral',fmt(val('phase3_spectral')),fmt(val('phase3_spectral','heldout_day_macro'))],['Histogram và medoids',fmt(val('histogram_medoids')),fmt(val('histogram_medoids','heldout_day_macro'))]])

add('DTW ghép chuỗi có tốc độ khác nhau','dtw',
 ['Đường ghép giữ thứ tự','Cho phép lặp bước khi so chuỗi','DTW không tự tìm ranh giới'],
 'DTW so các phần tử hai chuỗi bằng một ma trận chi phí cục bộ. Với graphlet, chi phí là một trừ cosine của hai vector. Quy hoạch động chọn đường đi tổng chi phí thấp nhất với ba bước: chéo, dọc hoặc ngang. Code hiện tại chia tổng tối ưu cho n cộng m. Đây không phải chia theo độ dài đường đi tối ưu và cũng không có mô hình thời lượng riêng. Nhánh chuỗi cổ điển đã thử 270 lượt. Skeleton trực tiếp có V toàn tập 0,32284. Thêm khoảng cách đến vật thể đạt 0,54195. Chuỗi graphlet cửa sổ 8 với DTW đạt 0,58487 toàn tập và 0,60033 tách ngày. Chưa vượt histogram với k-medoids. Các giá trị này thuộc cấu hình đã thử.',
 ['CL'], 'Graphlet cửa sổ 8: V toàn tập 0,58487, tách ngày 0,60033',
 formula=r'D_{i,j}=c_{i,j}+\min(D_{i-1,j},D_{i,j-1},D_{i-1,j-1})')

add('Phân đoạn thích nghi chọn số đoạn riêng','adaptive',
 ['Cửa sổ cơ sở 4 bước','Tối ưu độ phân tán và phạt thêm đoạn','Cộng histogram, DTW, k-medoids'],
 'Nhánh thích nghi tạo histogram cho các cửa sổ bốn bước. Mỗi lần graphlet đóng góp khối lượng theo tỷ lệ chồng lấn với từng cửa sổ, nên tổng khối lượng được bảo toàn. Sau TF–IDF, quy hoạch động tìm các ranh giới để giảm tổng độ phân tán trong đoạn và phạt thêm đoạn. Mức phạt lấy thang biến động từ train nhân log độ dài chuỗi cửa sổ. Mỗi đoạn thường cần ít nhất hai cửa sổ cơ sở, trừ clip ngắn. Đây là DP chính xác, không dùng cắt tỉa PELT. Trong cấu hình chính toàn tập, số đoạn dao động từ 1 đến 56 và trung vị là 6. Những đoạn này ổn định theo biểu diễn. Chúng chưa có tên hành động ngữ nghĩa. Sau chia đoạn, DTW so chuỗi và k-medoids phân nhóm.',
 ['AD'], 'Số đoạn toàn tập: 1–56, trung vị 6',
 formula=r'\min_{\mathcal{S}}\sum_{S\in\mathcal{S}}\sum_{t\in S}\|x_t-\bar{x}_S\|^2+\lambda(|\mathcal{S}|-1)')

add('Chia thích nghi chưa đạt tiêu chí cải tiến','table',[],
 'Cấu hình thích nghi chính đạt V tách ngày 0,55813. Đối chứng chia đều cùng số đoạn đạt 0,54974. Chênh lệch 0,00839 có khoảng 95 phần trăm từ âm 0,01656 đến dương 0,03135. Chưa xác nhận vị trí ranh giới thích nghi có lợi. Histogram và medoids đạt 0,65796, còn graphlet cửa sổ 8 với DTW đạt 0,60033. Cấu hình chính thấp hơn cả hai. Ba nhóm cửa sổ đều với DTW đạt 0,59212. Hai mức phạt phụ chỉ là phép thử độ nhạy và không thay cấu hình chính. Tổng 210 mô hình thích nghi đã lưu. Khoảng bất định dùng bootstrap theo lượt ghi hình và giữ mô hình cố định. Kết quả chưa bao gồm bất định do chọn cấu hình qua nhiều vòng khảo sát.',
 ['AD'], 'ΔV thích nghi so với chia đều: +0,00839, khoảng 95% chứa 0',
 table=[['Phương pháp','V toàn tập','V tách ngày'],['Chia thích nghi',fmt(val('adaptive')),fmt(val('adaptive','heldout_day_macro'))],['Chia đều cùng số đoạn',fmt(val('uniform_matched')),fmt(val('uniform_matched','heldout_day_macro'))],['Ba nhóm cửa sổ và DTW',fmt(val('fixed3_dtw')),fmt(val('fixed3_dtw','heldout_day_macro'))],['Histogram và medoids',fmt(val('histogram_medoids')),fmt(val('histogram_medoids','heldout_day_macro'))]])

add('Mốc cuối luận án và Online LDA đã chạy','compare',
 ['Duckworth D1\nVB LDA: V = 0,66\n493 quan sát, 12 vật thể SOMa\nLDA batch 0,71, SVM 0,73','Đối chứng trong V8\nOnline LDA: Brier = 0,34455\nK = 12, từ vựng cố định\n14 vật thể tự động'],
 'Phải so với phần cuối luận án, ngoài B1. Bảng 7.1 của Duckworth chấm học tăng dần bằng V-measure: VB LDA đạt 0,66 trên 493 quan sát, LDA batch đạt 0,71 trên 486 quan sát và SVM có giám sát đạt 0,73. Luận án dùng các vật thể SOMa, khởi tạo rồi mở rộng từ vựng và số topic, cuối cùng có 13 topic. Trong dự án, Online LDA của V8 đã chạy với alpha 1,5, eta 0,65, K cố định 12 và từ vựng cố định trên 14 vật thể tự động. Điểm 0,34455 là Brier dự báo vùng, thấp hơn V8 0,35899 trong cùng giao thức. Đây là đối chứng thích nghi từ phương pháp nguồn. Nó chưa tái lập nguyên vẹn D1 và chưa chứng minh vượt mốc V 0,66. Các điểm V và Brier không so thứ tự trực tiếp.',
 ['D PDF 172–175','V8'], 'Online LDA trong V8 chưa tái lập nguyên vẹn điều kiện D1')

add('Hướng tiếp theo kiểm tra cách đặt ranh giới','proposal',
 ['Giữ cùng biểu diễn và bộ phân cụm','So chia đều n đoạn với chia thích nghi','Chấm ngày mới và độ ổn định ranh giới'],
 'Đây là đề xuất tiếp theo, chưa có kết quả mới. Em đề xuất khóa một giao thức có cùng đặc trưng, phép đo khoảng cách và bộ phân cụm để cô lập ảnh hưởng ranh giới. Nhánh chia đều có thể khảo sát n bằng 2, 3, 4, 6 trong một tập phát triển đã tách. Nhánh thích nghi phải so thêm chia đều cùng số đoạn. Có thể kiểm tra độ nhạy khi co giãn tốc độ hoặc nhiễu nhẹ, đồng thời báo mức thay đổi của số đoạn và điểm phân cụm. Một tập clip nhỏ được gán ranh giới bằng người có thể giúp kiểm tra ý nghĩa đoạn. Việc này cần được thực hiện và lưu như một phần nghiên cứu mới. Các ngưỡng và tiêu chí dừng cần khóa trước phép xác nhận tiếp theo.',
 ['AD','D PDF 180–181'], 'Đề xuất chưa thực hiện, không có số đo mới')

add('Ghép thời gian cần giữ ranh giới lượt ghi hình','proposal',
 ['Giữ thứ tự thật trong cùng lượt','So quá khứ có thứ tự và bỏ thứ tự','Tách dự báo chuyển vùng khỏi phân cụm clip'],
 'Luận án đã có C1 ghép clip thành quan sát nhiều hoạt động. Cosine topic trung bình 0,90 của LDA ở C1 là độ tương đồng topic, không phải accuracy 90 phần trăm. Trong dự án, các nhánh sau V8 đã so lịch sử giữ thứ tự, bỏ thứ tự, xáo thứ tự và chỉ hiện tại. Chưa có bằng chứng đủ vững về phần lợi ích riêng của thứ tự. Bước tiếp theo em đề xuất ghép theo recording và thứ tự frame thực đã kiểm tra, giữ ranh giới quan sát và không nối tùy ý hai clip khác ngày. Muốn học chuyển giữa hoạt động phải kiểm tra khoảng mất quan sát và phần N/A bị loại khỏi bộ segmented. Có thể bắt đầu bằng một đích rõ: vật thể khác đầu tiên sau điểm cắt. Không dùng thông tin độ dài clip tương lai ở đầu vào dự báo.',
 ['D PDF 162–170, 180–181','V8','IN'], 'Phép ghép mới cần xác minh phần dữ liệu bị cắt và khoảng trống')

add('Ưu tiên một mục tiêu và một phép xác nhận','closing',
 ['Mục tiêu chính: khả năng dùng ở ngày mới','Hướng ưu tiên: ranh giới và biểu diễn thời gian','Đối chứng giữ lại: LDA, V7, histogram và medoids'],
 'Kết quả hiện có gồm tái lập gần đúng B1 LDA, các kết quả âm V1 đến V6, cải thiện toàn tập của V7, benchmark V8 và các phép chia đoạn. Ba phần có tín hiệu trên toàn tập. Histogram với medoids là đối chứng mạnh khi giữ riêng ngày. V8 và chia thích nghi chưa đạt tiêu chí đã khóa. Em đề xuất ưu tiên nghiên cứu biểu diễn thời gian gắn với mục tiêu dùng trên ngày mới và một phép xác nhận được chốt trước. Nếu phạm vi khóa luận chuyển sang chi phí cập nhật, nhánh cộng dồn thống kê đã có bằng chứng cụ thể: giảm khoảng 98 phần trăm CPU riêng bước cập nhật so với tính lại cùng thống kê, xác suất khớp. Nó chưa phải hệ robot nhanh hơn 98 phần trăm. Quyết định buổi báo cáo cần chốt mục tiêu chính, dữ liệu xác nhận và mức đóng góp cần đạt.',
 ['CL','AD','V8','IN'], 'Cập nhật cộng dồn là hướng phụ đã có bằng chứng về chi phí')

assert len(slides)==40
assert not any('?' in s['title'] or any('?' in t for t in s['body']) for s in slides)
for s in slides:
 s['section'] = ('Hai tài liệu nguồn' if s['number']<=6 else 'Thuật ngữ khai phá' if s['number']<=11 else 'Duckworth và tái lập' if s['number']<=16 else 'Biểu diễn và thước đo' if s['number']<=21 else 'Các thử nghiệm V1 đến V6' if s['number']<=26 else 'V7 và V8' if s['number']<=31 else 'Phân đoạn và DTW' if s['number']<=36 else 'Đối chiếu và hướng tiếp theo')
(BUILD/'slides.json').write_text(json.dumps(slides,ensure_ascii=False,indent=2),encoding='utf-8')
(BUILD/'sources.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf-8')
print('Prepared',len(slides),'slides')


