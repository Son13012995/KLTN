# Tóm tắt kết quả nghiên cứu

## Tài liệu và phương pháp được chọn

Em chỉ so sánh ba tài liệu cô gửi: luận văn Duckworth 2017
**Unsupervised Human Activity Analysis for Intelligent Mobile Robots**,
**p_rashidi_120707.pdf** của Rashidi và **Mining Individual Life Pattern Based on
Location History**. Việc lựa chọn không chỉ dựa vào tên đề tài hay loại cảm biến,
mà dựa vào cơ chế thuật toán, những thử nghiệm thực tế đã có, khả năng lấy đúng
dữ liệu gốc và khả năng kiểm chứng một cải tiến.

**Mức độ thực hiện cần phân biệt:** em đã khảo sát cả ba tài liệu, chạy pipeline
LP-Mine ở mức thử nghiệm và tái lập gần đúng một nhánh Duckworth. Với Rashidi,
mới đối chiếu thuật toán và kiểm tra một ví dụ chu kỳ nhân tạo; chưa chạy đầy đủ
FPAM/HAM/AAM. Vì vậy, em không báo cáo rằng đã tái lập cả ba phương pháp rồi mới
chọn phương pháp có điểm cao nhất. Hồ sơ hiện tại cũng không phải một thí nghiệm
so sánh ba thuật toán trên cùng benchmark được đăng ký trước.

## Căn cứ so sánh và lựa chọn

### 1. LP-Mine: đã chạy, nhưng chưa kiểm chứng được đúng kết quả gốc

Quy trình là GPS -> stay points -> nhóm địa điểm bằng OPTICS -> chuỗi theo ngày
-> khai phá mẫu đóng -> bổ sung giờ đến và thời lượng lưu trú. Điểm mạnh là tìm
thói quen dài hạn và giảm mẫu dư thừa, không chỉ phân nhóm vị trí GPS.

Em đã xây dựng mã chạy trên GeoLife 1.3, kiểm tra miner bằng liệt kê độc lập,
chạy phần thời gian trên 41 người ở tám ngưỡng support, và kiểm tra độ nhạy bước
rectangle/coreset. Ở support 0,1, có 39 người tạo được 164 pattern: predictability
chỉ dùng ký hiệu là **0,7419**, nhưng có arrival/duration là **0,2541**. Vì Hình 8
nguồn có điều kiện thời gian và báo khoảng **0,73**, không thể lấy điểm ký hiệu
gần 0,73 làm bằng chứng tái lập thành công. Bộ giải rectangle tham chiếu cũng
chưa phải đúng thuật toán coreset của tác giả.

Các vướng mắc chính là chưa xác nhận đúng cohort năm 2009 trong bản GeoLife 1.3,
chưa phục hồi epsilon/coreset và một số quy ước thời gian. Thử lọc pattern ổn định
bằng CV cũng không tốt hơn giữ cùng số pattern có support cao nhất; độ phủ ngày
còn giảm. Đây không phải bằng chứng LP-Mine kém hơn Duckworth, nhưng cho thấy
hướng này chưa qua được yêu cầu **đúng dữ liệu, đúng protocol, rồi mới cải tiến**.
Chuyển GPS sang cảm biến trong nhà còn cần một bước thích nghi miền, không giải
quyết được việc tái lập kết quả gốc.

### 2. Rashidi 2007: sát hành vi trong nhà, nhưng bằng chứng thực nghiệm còn thiếu

FPAM tìm chuỗi sự kiện thường xuyên và có chu kỳ từ thiết bị/trạng thái/thời
gian; HAM tổ chức mẫu thành mô hình phân cấp có thông tin thời gian; AAM thích
nghi với thay đổi và phản hồi. Đây là hướng phù hợp nếu nghiên cứu thói quen và
tự động hóa nhà thông minh, không nên loại chỉ vì không dùng camera robot.

Em đã đối chiếu định dạng sự kiện, cách mở rộng cửa sổ, tiêu chí tần suất và
gom chu kỳ. Ví dụ hiện có kiểm tra các khoảng lặp **24,1; 23,8; 24,1 giờ** trong
dung sai một giờ. Tuy nhiên, ví dụ này chỉ minh họa dung sai, **không phải chạy
FPAM**, cũng chưa kiểm chứng HAM/AAM. Các thực nghiệm nguồn dùng dữ liệu SAG
mô phỏng một tháng và log kịch bản lặp trong phòng thí nghiệm WSU. Chưa lấy được
đúng dữ liệu sinh và log đó; thay bằng bộ CASAS khác không đáp ứng yêu cầu cùng
dữ liệu gốc.

Về khả năng cải tiến, thích nghi theo thời gian, phản hồi và phát hiện thay đổi
đã có trong phương pháp nguồn, nên chỉ thêm drift detection không đủ là đóng góp
mới. Hướng này vẫn có tiềm năng, nhưng hiện cần phục hồi dữ liệu và triển khai
baseline đầy đủ trước khi có thể chấm cải tiến. Em chưa có căn cứ nói nó chạy
chậm hơn hoặc có chất lượng thấp hơn hai hướng còn lại.

### 3. Duckworth: kiểm tra được từ quan sát gốc đến kết quả phân nhóm

Duckworth dùng quan hệ định tính QDC/QTC/TPCC từ tư thế, chuyển động và tương tác
người-đồ vật, tạo đồ thị khoảng thời gian, graphlets và histogram, rồi học nhóm
hoạt động bằng k-means/LSA/LDA. So với chuỗi địa điểm hay thiết bị bật/tắt, đầu
vào này trực tiếp biểu diễn tương tác mà robot trong nhà quan sát được.

Điểm quyết định là đã lấy được **đúng Leeds Kitchen và mã tham chiếu chương 6.2**:
kiểm tra được 493 clip, ngày ghi, số lớp, 67.486 frame tư thế/robot và từng bước
biến đổi tọa độ, lọc, tạo graphlet, học và chấm. Rủi ro Python 2/ROS và sai khác
tham số có thể kiểm tra bằng mã nguồn, thay vì phải tự đoán dữ liệu thực nghiệm.
Khi chạy, nhánh LSA ban đầu chưa đạt điều kiện số clip; nhánh Gibbs LDA sau đó
tái lập gần nguồn như phần dưới. Không che kết quả LSA chưa đạt.

Về cải tiến, histogram chưa giữ đầy đủ thứ tự thời gian toàn cục; độ tin cậy của
quan sát và thuật toán phân nhóm cũng là những thành phần có thể thay đổi riêng
trong khi giữ nguyên dữ liệu. Như vậy có thể dựng baseline, đối chứng và ablation
để kiểm tra lợi ích thật, thay vì đồng thời đổi dữ liệu lẫn bài toán.

**Kết luận lựa chọn:** Duckworth đáp ứng tốt nhất tổ hợp bốn yêu cầu hiện tại:
quan sát liên quan trực tiếp đến robot, xác minh được benchmark gốc, kiểm tra
được quy trình và mốc kết quả, và tách được phần cải tiến để chấm trên cùng dữ
liệu. Đây là lựa chọn theo **khả năng hoàn thành quy trình nghiên cứu có kiểm
chứng**, không phải kết luận Duckworth có accuracy cao nhất trong ba tài liệu.
Các chỉ số V-measure, khôi phục mẫu cảm biến và predictability GPS không thể
xếp hạng trực tiếp. LP-Mine từng là lựa chọn tạm thời; các kiểm tra trên bộc lộ
vướng mắc tái lập. Không dùng kết quả cải tiến Duckworth về sau để kể lại thành
bằng chứng đã tồn tại trước quyết định ban đầu.

### Nhánh được chọn trong Duckworth

Em chọn quy trình **QSR graphlets + Gibbs LDA**, chương 6.2, thí nghiệm B1 của
đúng luận văn Duckworth cô gửi. Quan sát tư thế người và vị trí đồ vật được chuyển
thành quan hệ định tính QDC/QTC/TPCC, đồ thị khoảng thời gian và histogram graphlet,
sau đó học các nhóm hoạt động không dùng nhãn hành vi để fit.
LDA được chọn làm baseline vì biểu diễn hỗn hợp hoạt động và hỗ trợ kiểm tra
đồng thuận giữa các lần học; không phải vì LDA tốt hơn LSA. Trong bảng nguồn,
V-measure của LSA là 0,68, cao hơn LDA 0,63. Lựa chọn nhánh baseline này và lựa
chọn Duckworth trong ba tài liệu là hai quyết định riêng.

## Kiểm nghiệm phương pháp gốc

Benchmark là **Leeds Kitchen**, DOI **10.5518/86**, gồm 493 clip hoạt động, 11 lớp
tham chiếu và 67.486 frame tư thế người kèm quan sát robot. Đã lấy đúng dữ liệu
pose/robot và 14 vị trí đồ vật theo điều kiện mã nguồn tác giả; không thay bằng GPS
hay bộ dữ liệu nhà thông minh khác.

Với seed 1 và tham số LDA của tác giả, kết quả là **V-measure 0,62185 trên 486 clip
đạt ngưỡng**, gần nguồn **0,63 trên 487 clip**. Homogeneity là 0,61402 so với 0,62;
completeness 0,62988 so với 0,63. Đây là tái lập gần đúng điều kiện mã công khai,
không phải khẳng định tái tạo từng bit: từ vựng còn lệch +10 từ thô và -1 từ lọc;
môi trường Python 2/ROS nguyên bản chưa được chạy. Nhánh LSA ban đầu chưa đạt
điều kiện về số clip và được giữ nguyên là kết quả chưa tái lập thành công.

## Cải tiến và kết quả

Các hướng trọng số độ tin cậy, cân bằng graphlet, topic nền và bổ sung pha thời
gian đã thử nhưng không được xác nhận là tốt hơn. Kết hợp đồ thị graphlet với
topic LDA cũng thất bại. Nhánh graphlet đơn lẻ cho tín hiệu tốt, nên em công khai
chọn nó cho phép kiểm chứng tiếp theo, giữ nguyên tham số, không đổi paper.

**Cải tiến quy trình:** giữ nguyên quan sát và QSR graphlets; thay bước phân nhóm
LDA cuối cùng bằng đồ thị k-lân cận của các clip, chuẩn hóa log-TF/log-IDF theo
nguồn, kernel theo khoảng cách lân cận và phân cụm phổ trên Laplacian chuẩn hóa.
k=ceil(sqrt(493))=23 và số nhóm 11 được khóa trước khi kiểm chứng. Đây là thay đổi
thuật toán phân nhóm, không chỉ sửa parser hay đổi seed. Phân cụm phổ là kỹ thuật
đã có, nên em không nhận đây là thuật toán mới trên toàn thế giới.

So sánh trên **cùng toàn bộ 493 clip**, không loại clip khó theo từng model:

| Phương pháp | V-measure |
| --- | ---: |
| LDA gốc, trung bình 40 fit mới | 0,62015 |
| LDA đồng thuận, bốn nhóm 10 seed mới | 0,62514 |
| Phương pháp đồ thị được đăng ký làm chính | **0,69794** |

Mức tăng so với LDA đồng thuận là **0,07280 V-measure**, khoảng tin cậy ghép cặp
95% **[0,04371; 0,10190]**; bootstrap có điều kiện trên bộ dữ liệu này cũng nằm
trên 0. Cả bốn nhóm xác nhận đều tốt hơn. Có đối chứng đồ thị xáo trộn và kiểm tra
độc lập toàn bộ model, đồ thị, phép phân cụm và cách chấm. V-measure không phải
tỷ lệ nhận dạng đúng. Đối chứng bandwidth toàn cục còn đạt 0,70489, nên chưa thể
kết luận bandwidth cục bộ là thành phần tạo ra lợi ích; không lấy kết quả tốt
nhất đó để thay phương pháp chính sau khi đã chấm.

## Mã nguồn và giới hạn

Thư mục `duckworth_reproduction` có dữ liệu, thư viện QSR được cấp phép, dependencies
được khóa phiên bản, pipeline, tests, kết quả và kiểm tra nguồn gốc. Đã chạy lại
phương pháp gốc và cải tiến trong thư mục di chuyển, không phụ thuộc ROS hay thư
mục mã tác giả bên cạnh. 95 kiểm thử chạy chung thành công; đã xuất 11 nhóm và
26 graphlet tiêu biểu có thể kiểm tra, không dùng nhãn để tạo tên hoạt động.

Kết quả đáp ứng yêu cầu tái lập gần nguồn và cải thiện trên benchmark gốc trong
phạm vi phân cụm không giám sát. Chưa kiểm chứng trên người/ngày mới, chưa tự
phát hiện số lớp hay tự chia hoạt động từ luồng liên tục, chưa triển khai robot
trực tuyến. Clip đã được chia sẵn và K=11 là giả định giữ theo thí nghiệm nguồn.
Chi tiết bằng chứng, các thử nghiệm thất bại và giới hạn có trong `RESULTS.md`,
`MANIFOLD_EXTENSION.md` và `COMPLETION_AUDIT.md`.
