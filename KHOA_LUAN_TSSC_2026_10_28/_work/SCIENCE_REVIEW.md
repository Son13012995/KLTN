# Kiểm chứng khoa học bản sửa theo hướng TSSC

Ngày kiểm tra: 28/10/2026. Phạm vi: nguồn Chương 1–5, phần mở đầu, phụ lục được dựng trong bản sửa TSSC và các kết quả/mã nguồn thực nghiệm có liên quan. Báo cáo này ghi lại bằng chứng đã kiểm tra; không thay thế lượt kiểm tra hình thức trên bản render cuối.

## 1. Nguồn ngữ cảnh vật thể và phạm vi không giám sát

- Đã đọc `C:\KLTN\KLTN\duckworth_reproduction\scripts\download_objects.py`, đặc biệt dòng 11 và 24–41. Chương trình lấy tâm các cụm từ `point_cloud_object_clusters.zip`, giữ đúng 14 ID được lựa chọn theo mã tác giả; không đọc nhãn hành vi để chọn vật thể.
- Đã đối chiếu `C:\KLTN\KLTN\duckworth_reproduction\raw\objects.json`: dòng 2 ghi URL nguồn; dòng 93 ghi nguồn lựa chọn là mã tác giả, không phải nhãn hành vi của dự án.
- `C:\KLTN\KLTN\duckworth_reproduction\configs\author_2017.json` liệt kê 14 ID vật thể, bộ khớp và tham số mã hóa kế thừa. Dự án không dùng bộ 12 vị trí vật thể SOMa chú giải thủ công và không tự học lại bộ phát hiện vật thể từ ảnh thô trong các lần huấn luyện benchmark này.
- `C:\KLTN\KLTN\duckworth_reproduction\BENCHMARK_PROTOCOL.md:28–31` xác định rõ nhãn hành vi chỉ dùng để chấm, số cụm nguồn K = 11 được giữ trước và clip đã phân đoạn thủ công. Do đó, phát biểu được chứng minh là **bước học nhóm hành vi không sử dụng nhãn hành vi**, trên các đầu vào và số cụm đã có. Không có bằng chứng cho hệ thống cảm nhận–phân đoạn–chọn số cụm hoàn toàn tự động từ đầu đến cuối.

## 2. Đối chiếu trực tiếp tài liệu Duckworth

Đã đọc PDF cục bộ `C:\KLTN\KLTN\part1\20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf`, PDF trang 154–155, tương ứng trang in 130–131.

- Hình 6.13(a): nhánh 14 vật thể học tự động; LDA có V = 0,63 và 487 clip được phân loại.
- Hình 6.13(b): nhánh 12 vật thể SOMa chú giải thủ công; LDA có V = 0,71 và 486 clip được phân loại.
- Phần văn bản ở hai trang này quy định chỉ chấp nhận chủ đề trội có xác suất **lớn hơn 0,3**; số clip được chấm vì vậy có thể nhỏ hơn 493.
- TSSC chấm đủ 493 clip. Mốc 0,63 phù hợp làm tham chiếu tài liệu của nhánh vật thể tự động, nhưng chênh lệch với mốc này không phải phép đo cải thiện trên cùng tập chấm và cùng quy tắc chấp nhận.
- Phép đối sánh cùng giao thức trong bản sửa sử dụng Gibbs LDA tái lập trên 493 clip. TSSC có V = 0,7127118188938824, Gibbs cơ sở có V = 0,6149076304946218; chênh lệch là 0,09780418839926053, tương đương khoảng 15,91% so với điểm cơ sở.

## 3. Tính lại bảng đối sánh từ dự đoán đã lưu

Đã nạp metadata từ `C:\KLTN\KLTN\graph_topic_duration_study\outputs\v1\prepared.joblib`. Nhãn tham chiếu được đọc theo đúng thứ tự metadata từ dòng thứ hai của các tệp `duckworth_reproduction\raw\text\<clip_id>\label.txt`, tương ứng cách đọc tại `thesis_protocol\runner.py:142`.

Với mỗi phương pháp trong bảng dưới và từng seed 501–505, đã nạp `train_clusters` từ:

`C:\KLTN\KLTN\thesis_protocol\results\fresh_20261025_124951_791989\models\full\<method>\<seed>\assignments.npz`

Đã tính lại homogeneity, completeness, V-measure, ARI và AMI bằng scikit-learn, rồi lấy trung bình năm seed. Tổng cộng kiểm tra 40 bộ dự đoán, 200 điểm từng lần chạy và 40 giá trị trung bình. Toàn bộ 40 giá trị trung bình làm tròn năm chữ số khớp `_work\table_4_6_metrics.json`.

| Phương pháp | h | c | V | ARI | AMI |
|---|---|---|---|---|---|
| Gibbs LDA cơ sở | 0,60748 | 0,62261 | 0,61491 | 0,41829 | 0,59463 |
| Gibbs ba đoạn, ngẫu nhiên | 0,61156 | 0,63926 | 0,62509 | 0,46551 | 0,60511 |
| Gibbs ba đoạn, khởi tạo phổ | 0,63163 | 0,61955 | 0,62553 | 0,41373 | 0,60608 |
| Gibbs ghép, ngẫu nhiên | 0,62448 | 0,65325 | 0,63843 | 0,48746 | 0,61920 |
| Gibbs ghép, khởi tạo phổ | 0,63614 | 0,65720 | 0,64649 | 0,47471 | 0,62761 |
| TSSC | 0,72682 | 0,69914 | 0,71271 | 0,51038 | 0,69795 |
| TriG-LDA, ρ = 1 | 0,66609 | 0,75567 | 0,70806 | 0,47228 | 0,69255 |
| TriG-LDA, ρ = 0 | 0,66253 | 0,65590 | 0,65920 | 0,46464 | 0,64149 |

Trong phạm vi tám phương pháp của bảng, TSSC có h, V, ARI và AMI cao nhất; TriG-LDA với ρ = 1 có c cao nhất. Các nhận xét này không mở rộng thành khẳng định tốt nhất trên mọi cấu hình hoặc mọi bộ dữ liệu.

## 4. Kiểm tra độ ổn định của phân hoạch TSSC

Đã so sánh trực tiếp năm vector `train_clusters` của TSSC. Ngoài phép kiểm tra nhãn bằng nhau, đã lập ma trận đồng cụm 493 × 493 cho từng seed, với phần tử (i,j) bằng một khi hai clip được xếp cùng cụm.

Năm ma trận đồng cụm giống nhau. Các vector nhãn từ seed 502–505 có thể khác seed 501 do hoán vị số hiệu cụm. Vì vậy, có bằng chứng trực tiếp rằng phân hoạch không đổi trong năm lần chạy 501–505. Kết luận này không chỉ dựa vào SD điểm V bằng không và không phải bảo đảm ổn định với mọi khởi tạo hoặc dữ liệu khác.

## 5. Kiểm tra thuật toán phổ so với mã thực nghiệm

- `C:\KLTN\KLTN\final_temporal_study\core.py:17–23`: gán đoạn theo trung điểm tương đối, với m đoạn.
- Cùng tệp, dòng 41–58 và 62–81: lọc tần suất tài liệu trên cột từ–đoạn, dùng log(1 + số đếm), IDF log(D/df), sau đó chuẩn hóa L2.
- `C:\KLTN\KLTN\v7_pre2018_validation\pipeline.py:155–165`: đồ thị lân cận đối xứng theo hợp, bán kính cục bộ và trọng số exp(−khoảng cách²/(σ_i σ_j)); chia cho bậc có trọng số trung bình.
- `C:\KLTN\KLTN\final_temporal_study\core.py:100–106`: gọi SpectralClustering với n_components = K, ARPACK, assign_labels = kmeans và **n_init = 20**.
- Đã đọc hiện thực thư viện tại `.venv-thesis\Lib\site-packages\sklearn\cluster\_spectral.py:747–755`: giữ vector riêng đầu tiên qua `drop_first=False`.
- Đã đọc `.venv-thesis\Lib\site-packages\sklearn\manifold\_spectral_embedding.py:378–381`: tọa độ riêng được chia cho căn bậc đỉnh. Mô tả Y = Dδ^(-1/2)U trong Chương 3 phù hợp với hiện thực; không có bước đưa từng hàng U về chuẩn một.
- Phân biệt Laplacian L = Dδ − W dùng trong phạt MAP với Lsym dùng trong phân cụm phổ là đúng. Chuẩn hóa W bằng một hằng số dương không đổi Lsym nhưng xác định thang đo của phạt MAP.

## 6. Kiểm tra phạm vi diễn giải và yêu cầu sửa

Đã đọc đầy đủ phần mở đầu, Chương 1–5 và `appendices_v2.py`, đối chiếu với `FEEDBACK_TSSC.txt`.

- TSSC là đầu ra phân nhóm chính xuyên suốt; TriG-LDA là nhánh bổ sung mô hình chủ đề.
- Không còn trình bày V tách ngày, suy luận ngày mới hoặc quy trình train/test tách ngày trong phần được dựng vào Word. Phụ lục A chỉ còn phân bố dữ liệu theo ngày, không phải đánh giá chuyển ngày.
- Chương 3 không chứa các giá trị D = 493, K = 11, ngưỡng df = 6 hoặc V = 2.875 của bộ dữ liệu thực nghiệm; dùng tham số tổng quát. Các con số cụ thể nằm ở Chương 4.
- Đã khôi phục định nghĩa P, A, B, M cho ARI và các ký hiệu Dδ, L, Lsym. Các bảng Chương 4 đánh số liên tục 4.1–4.7.
- Nhận xét về m = 3 được giới hạn trong dải m = 1…8 trên tập đã đánh giá, không tuyên bố tối ưu phổ quát. Số đoạn được lựa chọn từ khảo sát trên cùng tập quan sát; kết quả không được mô tả như đánh giá độc lập trên dữ liệu chưa dùng để chọn thiết lập.
- Không quy riêng chênh lệch h/c cho α = 1,5; bản sửa nêu rõ thí nghiệm chưa tách ảnh hưởng của tiên nghiệm khỏi biểu diễn và mục tiêu.
- Phân biệt đường mục tiêu gần phẳng ở khoảng 150–200 vòng với việc đạt tiêu chí dừng định lượng ở vòng 580.
- Không sử dụng con số 45,16% trung điểm vì lượt kiểm tra này chưa xác minh thống kê đó.

Lượt đọc phát hiện ba điểm và root đã sửa: n_init 10 thành 20 ở Bảng 4.2; bỏ tính từ “toàn diện” ở câu giới thiệu bảng đối sánh; đổi “hai khía cạnh độc lập” thành “hai khía cạnh bổ sung” khi mô tả h và c. Đã đọc lại các dòng sửa trong `chuong4.md` và xác nhận.

## 7. Kiểm tra ký hiệu trong DOCX trước render cuối

Đã kiểm tra OOXML của `KHOA_LUAN_TSSC_BAN_SUA.docx` được ghi trong `build_manifest.json`. Không phát hiện dấu `$` hoặc lệnh LaTeX thô trong các đoạn chữ `w:t`; không còn lệnh chứa dấu gạch chéo ngược chưa chuyển đổi trong các đối tượng toán `m:t`. Không còn các chuỗi lỗi `Theta`, `lambda`, `nu_lo`, `tínhđầyđủ` trong phần văn bản Word.

Đã mở hình `figures\scenario.png` và xác nhận hộp xử lý có cả TSSC và TriG-LDA. Script hình hiện hành dựng biểu đồ 11 lớp cho Hình 4.1, các hình số đoạn và đối sánh chỉ có điểm toàn tập. Lượt này chưa thay thế kiểm tra trực quan mọi trang của bản render cuối; root đang thực hiện bước đó.
