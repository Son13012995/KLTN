# Kết quả chia đoạn graphlet thích nghi — 14/10/2026

**Đã hoàn tất 210 mô hình mới, đối chiếu các mô hình cũ, 10 kiểm thử và kiểm chứng độc lập. Không dùng mạng nơ-ron.**

## 1. Vì sao điểm ngày mới thấp?

Bản ba phần vẫn biết chia clip mới: dùng đúng một công thức chia đều đầu–giữa–cuối. Công thức không cần học lại theo ngày. Điều chưa được chứng minh là các mốc chia đều có trùng giai đoạn hành vi thực hay không; dataset không có nhãn giai đoạn để kiểm tra trực tiếp.

| Phép kiểm tra chẩn đoán | Histogram tĩnh + spectral | Ba phần + spectral |
|---|---:|---:|
| Giữ nguyên lượt ghi hình, trộn ngày; số clip train/test khớp phép tách ngày | 0.71302 | 0.72638 |
| Giữ riêng cả ngày, mô hình chưa học ngày đó | 0.58671 | 0.59030 |
| Phần khối lượng graphlet test bị lọc do không đủ mẫu train | 19.7% | 26.9% |

Giữ riêng cả ngày khó hơn rõ trong phép kiểm tra này, phù hợp với ảnh hưởng của khác biệt dữ liệu giữa ngày. Tuy vậy tập clip được chấm ở hai phép chia khác nhau, nên không coi đây là phép cô lập nhân quả hoàn hảo. Mã luôn giữ cả lượt ghi hình trong một bên để tránh rò rỉ giữa clip cùng lượt.

Riêng các từ không xuất hiện trong train chiếm trung bình 10.4% khối lượng của bản ba phần, so với 7.1% của bản tĩnh. Thêm vị trí đầu/giữa/cuối làm biểu diễn cụ thể và thưa hơn; đây là một giới hạn đo được, chưa chứng minh nó giải thích toàn bộ mức giảm.

Cũng không được trừ trực tiếp 0,71271 toàn tập cho 0.59030 tách ngày rồi quy toàn bộ chênh lệch cho mô hình. Nếu chấm phân hoạch toàn tập riêng trên từng ngày rồi trung bình đều, mốc tham khảo là 0.67519. Mốc này đã nhìn các clip kiểm tra khi fit, chỉ dùng giải thích sự khác nhau trong cách tổng hợp, không phải điểm tổng quát hóa.

Kiểm tra phụ cho thấy bộ gán 5NN khớp khoảng 89.5% phân hoạch train khi loại hàng xóm cùng lượt ghi hình. Nếu dùng phân hoạch học từ toàn tập làm tham khảo có chủ ý, 5NN đạt V 0.68340 trên các ngày riêng. Phép phụ này có nhìn dữ liệu test và không được đưa vào bảng kết quả chính; nó cho thấy chưa thể đổ hết mức giảm cho riêng cơ chế 5NN.

**Kết luận chẩn đoán:** chưa có căn cứ nói máy không biết chia đoạn ngày mới. Khác biệt theo ngày, từ vựng thưa và việc các cụm được học lại từ ít ngày hơn đều cần xét. Sai lệch ranh giới ngữ nghĩa vẫn là giả thuyết, chưa được xác nhận.

## 2. Đã triển khai gì?

Histogram QSR trong cửa sổ cơ sở 4 bước quan sát → tìm điểm thay đổi bằng quy hoạch động có mức phạt số đoạn → cộng histogram trong mỗi đoạn → DTW → k-medoids. Quy tắc tìm điểm đổi học mức biến động tham chiếu từ train; từng clip mới tự xác định số đoạn từ quan sát của nó.

Trên toàn tập, số đoạn từ 1 đến 56, trung vị 6, trung bình 8.34. Đây là đoạn ổn định về biểu diễn, chưa có tên ngữ nghĩa như chuẩn bị/thao tác/thu hồi.

Giữ K=11, seed 501–505 và 10 lần khởi tạo mỗi seed. Các cửa sổ rỗng và clip ngắn được giữ. Tổng histogram các đoạn phải khôi phục histogram nguồn. Không đổi cấu hình chính sau khi xem điểm. Tìm điểm đổi là phương pháp cổ điển; bản này dùng quy hoạch động chính xác, không dùng tối ưu cắt tỉa PELT.

## 3. Kết quả cùng giao thức

V-measure càng cao càng tốt. Cột tách ngày là trung bình đều năm ngày, mỗi ngày chưa tham gia fit trong fold tương ứng. Mỗi số là trung bình năm seed.

| Phương pháp | V toàn tập | V tách ngày | ARI tách ngày |
|---|---:|---:|---:|
| LDA/Duckworth tái lập | 0.61491 | 0.56575 | 0.37534 |
| V7–2017 | 0.68112 | 0.58671 | 0.41372 |
| PCA32 + k-means | 0.68519 | 0.59581 | 0.41894 |
| Ba phần cố định + spectral | 0.71271 | 0.59030 | 0.40039 |
| Ba phần cố định + k-medoids | 0.63777 | 0.55583 | 0.37675 |
| Histogram toàn clip + k-medoids | 0.64492 | 0.65796 | 0.50065 |
| Cửa sổ 8 cố định + DTW | 0.58487 | 0.60033 | 0.43271 |
| Chia thích nghi + DTW (cấu hình chính) | 0.56280 | 0.55813 | 0.37656 |
| Chia đều, cùng số đoạn với thích nghi | 0.56220 | 0.54974 | 0.36669 |
| Thích nghi nhưng xáo thứ tự đoạn | 0.51433 | 0.57742 | 0.39065 |
| Ba nhóm cửa sổ bằng nhau + DTW | 0.66171 | 0.59212 | 0.40072 |
| Thích nghi, mức phạt ×0,5 | 0.57297 | 0.59245 | 0.42188 |
| Thích nghi, mức phạt ×2 | 0.55087 | 0.55939 | 0.37773 |

Hai mức phạt ×0,5 và ×2 chỉ là độ nhạy; không dùng mức có điểm cao nhất để thay kết quả chính. Ba phần + k-medoids giữ cách nối histogram như báo cáo ba phần, thay bộ phân cụm để kiểm tra ảnh hưởng của thuật toán. Ba nhóm cửa sổ + DTW dùng cùng phép cộng khối lượng và DTW như nhánh thích nghi, ranh giới nằm trên lưới 4 bước.

## 4. Mức cải thiện có rõ không?

| Cấu hình chính trừ đối chứng, tại ngày chưa học | Chênh V | Khoảng 95% |
|---|---:|---:|
| So với Histogram toàn clip + k-medoids | -0.09984 | [-0.14223; -0.04872] |
| So với Cửa sổ 8 cố định + DTW | -0.04220 | [-0.08385; -0.00632] |
| So với Chia đều, cùng số đoạn với thích nghi | +0.00839 | [-0.01656; +0.03135] |
| So với Thích nghi nhưng xáo thứ tự đoạn | -0.01929 | [-0.04410; +0.00603] |
| So với Ba phần cố định + spectral | -0.03217 | [-0.08258; +0.05458] |
| So với Ba phần cố định + k-medoids | +0.00230 | [-0.03807; +0.08021] |
| So với Ba nhóm cửa sổ bằng nhau + DTW | -0.03399 | [-0.07525; +0.04280] |

**Chưa đạt toàn bộ tiêu chí cải tiến đã khóa cho cấu hình chính.**

Tiêu chí yêu cầu tăng ít nhất 0,01 V so với histogram + k-medoids và DTW cửa sổ 8, đồng thời cận dưới chênh lệch dương so với hai đối chứng này, chia đều cùng số đoạn và xáo thứ tự. Không xem việc tăng điểm so với một đối chứng yếu hơn là đủ.

Khoảng bất định dùng 5.000 lần lấy mẫu lại theo lượt ghi hình, phân tầng ngày và giữ cố định mô hình. Chưa bao gồm bất định học lại, chọn cấu hình qua nhiều thí nghiệm hay chuyển sang bếp/người khác. Đây là dữ liệu đã được khảo sát nhiều lần.

## 5. DTW hiểu đơn giản

**DTW = Dynamic Time Warping:** ghép hai chuỗi theo đúng thứ tự dù một chuỗi làm nhanh hơn hoặc có nhiều đoạn hơn. Ví dụ “với → chạm → rút” có thể ghép với “với → với → chạm → chạm → rút”. DTW không tự chia đoạn và không phải mạng nơ-ron.

Đọc ví dụ và giới hạn tại [DTW_GIAI_THICH.md](DTW_GIAI_THICH.md).

## 6. Kiểm chứng và nơi lưu

Đã nạp lại 210 mô hình, kiểm tra 630 dự đoán qua API; sai số metric tính độc lập tối đa 9.44e-16, sai số bảo toàn histogram 9.95e-14. Kiểm tra từ vựng/IDF theo train và số đoạn của đối chứng khớp từng clip. Các tệp đăng ký của nghiên cứu trước giữ nguyên.

- [Bảng từng lượt chạy](outputs/v1/runs.csv).
- [Chẩn đoán theo từng ngày](outputs/v1/diagnosis.json).
- [Điểm và khoảng bất định](outputs/v1/evaluation.json).
- [Bằng chứng kiểm chứng](outputs/v1/verification.json).
- [Hướng dẫn chạy lại và API](README.md).

Mô hình, phân hoạch và clip đại diện ở `outputs/v1/models`; vị trí cắt từng clip ở `outputs/v1/distances/<split>/<method>/segments.json`. Tệp cấu hình và mã được định danh trước khi fit.

## Nguồn phương pháp

- [Truong, Oudre & Vayatis — phát hiện điểm thay đổi ngoại tuyến](https://arxiv.org/abs/1801.00718).
- [Müller — Dynamic Time Warping](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C3/C3S2_DTWbasic.html).
