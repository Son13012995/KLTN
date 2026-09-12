# Nghiên cứu chuỗi graphlet bằng phương pháp cổ điển

Báo cáo ngày 14/10/2026. Quan sát Leeds Kitchen được ghi tháng 4/2016.

**Kết luận: cấu hình chính chưa đạt các điều kiện cải tiến đã đăng ký.**

Đã triển khai và hoàn tất 270 lượt học/đánh giá: 7 phương pháp chính cùng 2 cấu hình kiểm tra cửa sổ × 5 seed × 6 giao thức (toàn tập và 5 ngày giữ riêng). Không sử dụng mạng nơ-ron. Kết quả được kiểm chứng từ mô hình và phân hoạch đã lưu; đây không phải kế hoạch chưa chạy.

Phát biểu “tốt hơn V7” chưa được hỗ trợ bởi khoảng chênh lệch toàn tập trong nghiên cứu này.

## Kết quả chính

Trung bình ± độ lệch chuẩn mẫu trên năm seed. V-measure nằm trong [0,1], không phải accuracy. Cột tách ngày là trung bình V-measure tính riêng trên năm ngày; mã cụm không bị gộp lẫn giữa các fold.

| Phương pháp | V toàn tập | ARI toàn tập | V tách ngày | ARI tách ngày |
|---|---:|---:|---:|---:|
| Duckworth / Gibbs LDA | 0.61491 ± 0.00570 | 0.41829 | 0.56575 ± 0.00947 | 0.37534 |
| V7–2017 / spectral | 0.68112 ± 0.00109 | 0.50184 | 0.58671 ± 0.00024 | 0.41372 |
| Histogram + k-medoids | 0.64492 ± 0.00306 | 0.46507 | 0.65796 ± 0.00159 | 0.50065 |
| Chuỗi graphlet + DTW (8 bước) | 0.58487 ± 0.00000 | 0.39525 | 0.60033 ± 0.00000 | 0.43271 |
| Chuỗi graphlet xáo thứ tự | 0.58206 ± 0.00593 | 0.38816 | 0.56969 ± 0.02134 | 0.41317 |
| Skeleton + DTW | 0.32284 ± 0.00000 | 0.19427 | 0.39733 ± 0.00611 | 0.22439 |
| Skeleton + vật thể + DTW | 0.54195 ± 0.00000 | 0.31490 | 0.54477 ± 0.00000 | 0.36190 |
| Chuỗi graphlet + DTW (4 bước) | 0.60086 ± 0.00000 | 0.40721 | 0.60375 ± 0.00000 | 0.43866 |
| Chuỗi graphlet + DTW (16 bước) | 0.55157 ± 0.00000 | 0.36267 | 0.57115 ± 0.00000 | 0.41323 |

Trong các cấu hình đã khóa, V7–2017 / spectral có V trung bình toàn tập cao nhất; Histogram + k-medoids cao nhất ở trung bình tách ngày. Đây là mô tả bảng, không tự chứng minh thắng có ý nghĩa thống kê mọi phương pháp.

Các điểm V7 ở đây thuộc nhánh V7–2017 với 5 seed mới, không phải số 0,69794 của V7 `cluster_qr` trước đó. Mọi hàng đều được tính lại trên cùng giao thức của đợt này.

## Chênh lệch của cấu hình chính

Chênh lệch = graphlet DTW 8 bước − đối chứng. Khoảng 95% từ 5.000 lần bootstrap lượt ghi hình, phân tầng theo ngày. Mỗi lần lấy lại mẫu tính lại V-measure theo từng seed rồi lấy trung bình seed. Đây là bất định có điều kiện trên mô hình đã học và cohort hiện có, không bao gồm việc học lại trong từng bootstrap.

| Phép đánh giá | Đối chứng | ΔV | Khoảng 95% |
|---|---|---:|---:|
| Toàn tập | Duckworth / Gibbs LDA | -0.03004 | [-0.06091; +0.00786] |
| Toàn tập | V7–2017 / spectral | -0.09626 | [-0.12340; -0.05676] |
| Toàn tập | Histogram + k-medoids | -0.06005 | [-0.08553; -0.02854] |
| Toàn tập | Chuỗi graphlet xáo thứ tự | +0.00281 | [-0.01502; +0.01946] |
| Tách ngày | Duckworth / Gibbs LDA | +0.03458 | [-0.01625; +0.11666] |
| Tách ngày | V7–2017 / spectral | +0.01362 | [-0.03521; +0.09470] |
| Tách ngày | Histogram + k-medoids | -0.05764 | [-0.08523; -0.02224] |
| Tách ngày | Chuỗi graphlet xáo thứ tự | +0.03064 | [-0.00516; +0.05714] |

Điều kiện chính: tăng ít nhất 0,01 so với LDA và histogram + k-medoids; cận dưới chênh lệch dương so với cả hai và bản xáo thứ tự. Không chuyển sang cửa sổ 4/16 hoặc chọn seed cao nhất để đổi kết luận.

- `gain_at_least_0.01_vs_lda`: chưa đạt.
- `gain_at_least_0.01_vs_histogram_medoids`: chưa đạt.
- `positive_lower_bound_vs_lda`: chưa đạt.
- `positive_lower_bound_vs_histogram_medoids`: chưa đạt.
- `positive_lower_bound_vs_graphlet_shuffled`: chưa đạt.

## Điều đã sửa so với thử nghiệm n-gram cũ

- Đọc đúng dòng tên hành vi: 11 lớp. Cách đọc cả tệp cũ tạo 402 nhãn giả; điểm cũ không dùng để kết luận.
- 165,848/197,737 cặp liền nhau sau sắp midpoint bằng thời điểm (83.87%). Không ép chúng thành n-gram theo thứ tự phá hòa.
- Graphlet đã chứa thời gian cục bộ. Phương án mới giữ vị trí tương đối giữa các cửa sổ; không nhận là thêm thời gian vào một biểu diễn hoàn toàn tĩnh.
- Cùng công thức nguồn log(1+count) × log(N/df); từ vựng/IDF dựa trên clip huấn luyện. Nhãn chỉ được đọc sau khi toàn bộ mô hình đã lưu.
- V4/V5/V7/V8, script cũ và điểm cũ được giữ nguyên; một ghi chú riêng đánh dấu kết quả n-gram không hợp lệ.

## Phương pháp và giao thức

- **Graphlet:** cửa sổ không chồng lấn 8 bước; giữ cửa sổ cuối ngắn. Mỗi occurrence góp tổng khối lượng 1, chia theo phần giao của khoảng thời gian. Xấp xỉ này phân bổ đều trên hull các episode, chưa khôi phục vị trí chi tiết của từng episode bên trong.
- **So khớp:** DTW không ràng buộc băng, bước ngang/dọc/chéo; tối thiểu tổng chi phí rồi chia cho tổng độ dài hai chuỗi. Cosine cho graphlet; hai vector rỗng có chi phí 0, chỉ một rỗng có chi phí 1. Không bỏ mẫu khó.
- **Skeleton:** sáu khớp so với thân, chia cho bề rộng vai tối thiểu 0,1 m; sai phân giữa bước quan sát; bản bổ sung có 28 khoảng cách từ hai bàn tay đến 14 tâm vật thể nguồn. Không gọi sai phân theo bước là vận tốc m/s. Median bù thiếu, trung bình và độ lệch chuẩn chỉ học từ frame train; thêm cờ thiếu; lấy trung bình trong cửa sổ. DTW dùng khoảng cách Euclidean chia căn số chiều.
- **Phân cụm:** PAM k-medoids K=11, 10 khởi tạo mỗi seed, tối đa 100 vòng swap; chọn bằng tổng khoảng cách huấn luyện không nhãn. Năm seed 501–505. Các mô hình k-medoids dùng cùng ngân sách. Đối chứng spectral dùng 20 khởi tạo k-means theo V7–2017; LDA dùng 1.000 vòng Gibbs, alpha 0,5, eta 0,03.
- **Xáo:** năm hoán vị độc lập gắn với seed mô hình và clip ID; xáo ở cả train/test, giữ từng vector cửa sổ. Phép thử kiểm tra thứ tự giữa cửa sổ, không loại bỏ thời gian bên trong graphlet.
- **Tách ngày:** học trên bốn ngày và gán clip của ngày còn lại, không cập nhật bằng test. K-medoids dùng medoid train gần nhất. LDA/V7 dùng adapter 5NN của nghiên cứu trước, không gọi là posterior LDA hay Nyström nguyên bản.
- **Nhãn và ngày:** metadata đọc dòng đầu của tệp nhãn; tên hành vi dòng hai chỉ được bộ chấm đọc. Một lượt ghi hình không xuất hiện ở cả train và test. K=11, biên clip và bản đồ vật thể nguồn là thông tin biết trước.

## Cụm tiêu biểu và trường hợp khó

Các ví dụ dưới đây dùng seed 501 đã cố định, không chọn seed đẹp nhất. Thành phần nhãn là phân tích sau huấn luyện, không phải độ chính xác của một bộ nhận dạng có giám sát.

| Cụm | Clip medoid | Số clip | Nhãn phổ biến nhất | Tỷ lệ trong cụm |
|---|---|---:|---|---:|
| 6 | vid262 | 60 | take_from_fridge | 36.7% |
| 3 | vid52 | 38 | washing_up | 50.0% |
| 1 | vid21 | 38 | printing_take_printout | 52.6% |
| 0 | vid5 | 43 | use_water_cooler | 58.1% |
| 5 | vid230 | 52 | throw_trash | 63.5% |
| 7 | vid307 | 64 | take_from_fridge | 68.8% |
| 8 | vid319 | 33 | printing_interface | 78.8% |
| 9 | vid374 | 62 | use_kettle | 79.0% |
| 4 | vid154 | 37 | washing_up | 81.1% |
| 2 | vid50 | 35 | take_tea_bag | 88.6% |
| 10 | vid412 | 31 | washing_up | 96.8% |

Danh sách clip và toàn bộ thành phần hành vi của mỗi cụm nằm trong `outputs/v1/cluster_examples.json`. Các cụm có tỷ lệ thấp là bằng chứng cần khảo sát, không được gán một tên hành vi duy nhất rồi coi là phân loại đúng.

## Chi phí và kiểm chứng

Khoảng cách được tính một lần rồi dùng lại cho các seed; thời gian fit dưới đây không bao gồm bước đó. Thời gian suy luận đo lại qua API thật, đã nạp mô hình và dữ liệu, gồm biến đổi đặc trưng và so với medoid; chưa gồm nhận skeleton hoặc trích QSR. Không suy ra tốc độ robot đầu-cuối.

| Phương pháp | Fit toàn tập trung bình (s), không gồm khoảng cách | Tệp mô hình trung bình (MiB) | Median predict (ms) | p95 (ms) |
|---|---:|---:|---:|---:|
| Duckworth / Gibbs LDA | 30.619 | 0.691 | 10.936 | 15.663 |
| V7–2017 / spectral | 0.176 | 0.931 | 10.118 | 15.308 |
| Histogram + k-medoids | 0.725 | 0.031 | 4.081 | 5.709 |
| Chuỗi graphlet + DTW (8 bước) | 0.608 | 0.253 | 4.283 | 7.610 |
| Chuỗi graphlet xáo thứ tự | 0.792 | 0.274 | 5.140 | 8.228 |
| Skeleton + DTW | 0.370 | 0.075 | 0.354 | 1.390 |
| Skeleton + vật thể + DTW | 0.404 | 0.106 | 0.397 | 1.917 |
| Chuỗi graphlet + DTW (4 bước) | 0.464 | 0.340 | 5.088 | 11.695 |
| Chuỗi graphlet + DTW (16 bước) | 0.420 | 0.159 | 4.179 | 7.516 |

Chi phí tạo ma trận khoảng cách toàn tập (mỗi hàng chỉ tính một lần):

| Nhóm khoảng cách | Thời gian (s) | Peak RSS tiến trình lấy mẫu (MiB) |
|---|---:|---:|
| Chuỗi graphlet + DTW (8 bước) (gồm 5 bản xáo) | 21.736 | 399.1 |
| Chuỗi graphlet + DTW (16 bước) | 7.584 | 341.9 |
| Chuỗi graphlet + DTW (4 bước) | 33.690 | 567.6 |
| Histogram + k-medoids | 2.013 | 311.6 |
| Skeleton + DTW | 7.295 | 368.7 |
| Skeleton + vật thể + DTW | 10.927 | 382.7 |

RSS bao gồm dữ liệu, thư viện và phần bộ nhớ có thể còn được giữ từ công việc trước của worker; không phải RAM riêng của mô hình. Đo lấy mẫu 50 ms có thể bỏ lỡ đỉnh ngắn. Tệp mô hình là dung lượng lưu trữ, không phải RAM. Các tác vụ chạy song song nên thời gian phụ thuộc tải máy.

- 493 clip, 210 lượt, 67,486 frame; kiểm tra lại byte dữ liệu skeleton/robot cho toàn bộ clip trước khi dùng cache.
- Đối chiếu mọi histogram ở ba độ rộng cửa sổ; sai số khối lượng lớn nhất 1.04e-12.
- Trích QSR mới từ dữ liệu gốc trên 6 clip đại diện năm ngày; khớp histogram và occurrence intervals.
- 270 mô hình được nạp lại; đối chiếu dự đoán qua API, preprocessing chỉ từ train và chỉ số bằng công thức độc lập. Sai số metric tối đa 7.22e-16.
- 15 kiểm thử bao gồm tích phân khoảng thời gian, thứ tự đồng thời, từ chưa gặp, thiếu quan sát, DTW so với quy hoạch động độc lập, PAM so với vét cạn và chia lượt không chồng lấn.
- Số giá trị skeleton thiếu trong đặc trưng thực tế theo quy tắc hiện tại: 0. Kiểm thử dữ liệu thiếu nhân tạo chỉ kiểm tra mã; chưa chứng minh khả năng chịu che khuất trong benchmark.
- Các mã kiểm tra nguồn và cấu hình nằm trong registration; hash từng mô hình/phân hoạch lưu trong fit.json; không sửa cấu hình sau khi xem nhãn.

## Quyết định nghiên cứu tiếp

Dừng việc coi cấu hình graphlet DTW hiện tại là một cải tiến đã thành công. Không thêm HMM/HSMM chỉ để tăng độ phức tạp hoặc chọn lại tham số từ điểm test. Nếu tiếp tục, trước hết cần xem hull graphlet và cách chia khối lượng có làm nhòe diễn biến hay không; mọi thiết kế thay thế phải được đăng ký như nghiên cứu thăm dò mới. Không suy rộng kết quả âm này thành việc mọi mô hình chuỗi đều vô ích.

Các nhánh HMM/HSMM, kiểm thử nhiễu có kiểm soát, dữ liệu thứ hai, phân đoạn liên tục và robot thật chưa được chạy trong nghiên cứu này; chúng là các bước tiếp nối có điều kiện trong kế hoạch.

## Giới hạn và bằng chứng

- Leeds đã được khảo sát nhiều lần: tách ngày trong lần fit này không biến dữ liệu thành external test hoàn toàn chưa xem. Danh tính người qua ngày chưa được xác minh.
- Bản đồ và 14 tâm vật thể nguồn dùng chung; chỉ vocab/IDF/scaler/cụm được học từ ngày train. Không khẳng định map được khám phá độc lập ở mỗi fold.
- Các clip đã có biên và K=11 biết trước; không có phát hiện số hành vi, phân đoạn liên tục hoặc suy luận nhân quả online.
- Không so trực tiếp số V-measure này với Brier của V8. Không gọi ghép DTW và k-medoids là phát minh thuật toán.
- [Protocol](protocol.json), [nguồn và đối chiếu](PRIOR_ART.md), [chi tiết lựa chọn thực thi](IMPLEMENTATION_NOTES.md), [hướng dẫn tái chạy](README.md).
- [Kết quả đầy đủ](outputs/v1/evaluation.json), [270 lượt](outputs/v1/runs.csv), [chênh lệch](outputs/v1/comparisons.csv), [kiểm chứng](outputs/v1/verification.json).
