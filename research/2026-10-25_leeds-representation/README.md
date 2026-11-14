# Thực nghiệm biểu diễn robot và pose trên Leeds Kitchen

Ngày 11/10/2026. Nối tiếp Duckworth 2017 trên **đúng dữ liệu gốc Leeds Kitchen DOI 10.5518/86**. Không có dữ liệu quan sát nhân tạo. Cấu hình trong `protocol.json` được ghi trước lượt chạy mới. Đây là đánh giá hồi cứu trên dataset đã được nghiên cứu trước, không phải external test chưa từng xem.

## Kết quả đã chạy và kiểm chứng

- Trích xuất mới cả 493 clip, 67.486 cặp frame pose/robot: mọi histogram khớp bản lưu; 340,356 giây, bốn worker. Đối chiếu mạng: toàn bộ directory ZIP khớp, tải mới 15 file thuộc năm ngày và khớp từng byte với bản địa phương.
- 125 lượt đánh giá: 25 cấu hình/seed trên toàn tập; 100 cấu hình/seed ở năm fold tách ngày. Có 65 model neural thực sự được huấn luyện 100 epoch, 125 model k-means và 300 bộ phân loại probe.
- Phân cụm toàn tập: V-measure TF-IDF 0,68043 ± 0,01060; PCA32 0,68817 ± 0,01364; AE32 0,68202 ± 0,01165; contrastive32 0,36469 ± 0,04729. Trung bình ± SD mẫu trên năm seed.
- Linear probe tách ngày, gộp 493 dự đoán ngoài fold trước khi tính metric: macro-F1 lần lượt 0,75716; 0,77840; 0,75534; 0,69719. Encoder học không nhãn; **probe có sử dụng nhãn train**.
- Low-label frozen probe dùng ceil(10% số mẫu từng lớp train), không fine-tune encoder: AE32 0,69013 ± 0,02852 macro-F1, TF-IDF 0,56869 ± 0,01938. Chưa xác nhận ngoài dataset này.
- V7 cũ đạt 0,69794 trên toàn tập; hơn trung bình k-means TF-IDF 0,01751 và PCA32 0,00977. Không dùng mức tăng so với LDA để khẳng định vượt mọi baseline đơn giản.

## Thực chất thuật toán

Đầu vào là histogram graphlet từ QDC/QTC/TPCC của pose, chuyển động robot và quan hệ với đồ vật; đây không phải mạng học trực tiếp chuỗi keypoint. Lọc df>=6 và IDF chỉ học từ ngày train ở từng fold. TF-IDF chuẩn hóa L2; PCA32; hoặc MLP đầu vào -> 128 ReLU -> 32. AE dùng decoder đối xứng và MSE. Nhánh tương phản dùng hai view mask 10% chiều, projection head và NT-Xent, temperature 0,2. Đây là **thích nghi thử nghiệm lấy cảm hứng từ học tương phản**, không phải mã gốc hay tái lập SimCLR/CrosSCLR.

Giữ nguyên 100 epoch, AdamW lr=0,001, weight decay=0,0001, batch=128, seed 101..105. K-means K=11, n_init=20. Linear probe là StandardScaler fit train rồi logistic regression C=1, class_weight=balanced; kNN k=5, cosine. 10% nhãn được lấy theo từng lớp, seed và fold giống nhau giữa mọi representation. Không chọn checkpoint, hyperparameter hay seed bằng test score.

## Chạy lại

Từ `D:\KLTN\research/2026-10-25_leeds-representation`:

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_study
.\.venv\Scripts\python.exe run_study.py --output outputs/replay_v1
.\.venv\Scripts\python.exe verify_and_summarize.py
```

Verifier hiện kiểm tra **bản benchmark_v1 đã đóng băng**. Lệnh replay ghi mới, không thay bản đó. `rebuild_original.py` và `verify_remote_source.py` tái kiểm dữ liệu nguồn; rebuild từ chối ghi đè một lượt đã hoàn tất. `verify_remote_source.py` cập nhật riêng biên bản đối chiếu mạng. Không chạy lại để thay thế số đo đã báo cáo mà không ghi phiên bản mới.

Môi trường đang dùng Python 3.12.14; `.venv` mới có PyTorch CPU và một file `.pth` tham chiếu các gói khoa học trong `../research/2026-09-07_duckworth-reproduction/.venv/Lib/site-packages`. Môi trường nguồn không bị sửa. Có thể dựng môi trường riêng từ `requirements.lock`, dùng thêm index chính thức `https://download.pytorch.org/whl/cpu` cho wheel `torch==2.14.1+cpu`. Thư mục này cần dữ liệu/code QSR của `../research/2026-09-07_duckworth-reproduction`; không tuyên bố là gói độc lập khỏi dữ liệu nguồn.

CPU Ryzen 5 6600H, 6 core/12 logical, RAM vật lý 16.312.639.488 byte. GPU RTX2050 không dùng trong benchmark mới. `torch.set_num_threads(2)` là cấu hình ngoài; trong fit dùng `threadpool_limits(1)`. Số thread hiệu lực từng backend không được ghi trong lượt chính; chẩn đoán sau đó cho 1 hoặc 2 tùy thứ tự import, vì vậy không khẳng định chính xác một luồng cho toàn bộ backend. Thời gian là phép đo trên máy này, không phải benchmark GPU hay FPS robot trực tuyến. Một phần thời gian chạy trùng với rebuild, nên không dùng để so tốc độ phần cứng độc lập.

## Bằng chứng

- `outputs/original_rebuild/audit.json`: rehash, reparse nhãn và rebuild toàn bộ histogram; `features.npz` là ma trận mới từ raw.
- `outputs/remote_source_check.json`: directory hash, ETag, checksum 15 file tải mới.
- `outputs/benchmark_v1/plan.json`, `splits.json`: cấu hình, code hash và clip IDs train/test.
- `outputs/benchmark_v1/summary.json`, `all_runs.csv`, `results.json`: toàn bộ metric, mean/SD, từng fold/seed và timing.
- `outputs/benchmark_v1/verification.json`: tính lại V/ARI/F1 bằng công thức độc lập; kiểm tra 65 checkpoint, 125 model k-means, 300 probe và preprocessing theo train.
- `outputs/benchmark_v1/artifact_hashes.json`: hash 1.035 file model, loss, embedding và dự đoán.
- Mỗi `outputs/benchmark_v1/<ngày>/<method>_seed<seed>/` chứa checkpoint, loss history, embedding, model và prediction thật.
- `outputs/study_tests.log`: bốn kiểm thử về leakage vocabulary, vector chưa thấy, NT-Xent và masking.
- `outputs/neural_replay/verification.json`: một lượt AE mới 100 epoch, seed 101, khớp chính xác toàn bộ loss và embedding; không tuyên bố chạy lại cả 65 encoder.
- `../_audit/research_20261011/fresh_replay/results.json`: fit mới LDA/V7 cũ; kết quả khớp bản lưu.
- `../archive/progress-reports/06_BAO_CAO_SO_BO_2026_10_11.md` và `.pdf`: báo cáo cho giảng viên.

Nhãn hoạt động dùng để chấm phân cụm và fit probe, không dùng để fit encoder/k-means. Số nhóm K=11, chia clip thủ công và các quan hệ định tính theo nguồn vẫn là giả định của benchmark. Bản đồ và vị trí 14 vật thể theo nguồn dùng chung giữa các fold, không học lại từ riêng ngày train. Không có xác nhận danh tính người, continuous segmentation, robot online, anomaly detection, masked pose Transformer, cross-site transfer hay bản tái lập CrosSCLR. Không suy diễn thất bại của cấu hình tương phản này thành thất bại của SSL nói chung.
