# L2 tâm cụm + ba cửa sổ Gaussian

Đã thực hiện và kiểm tra riêng từng thay đổi. Kết luận trên 30 seed:

| Phương án | V toàn tập | V tách ngày |
|---|---:|---:|
| Hellinger + ba đoạn mềm tuyến tính, gán bằng medoid | 0,66903 | 0,67068 |
| Cùng các cụm trên, gán bằng tâm đã L2 | 0,66903 | 0,68687 |
| Hellinger + Gaussian hẹp, gán bằng tâm đã L2 | 0,66207 | 0,68408 |

Chuẩn hóa riêng tâm toàn clip của `phase3_global_average` không giúp: V ngày 0,60659 → 0,60409. Gaussian chưa vượt cửa sổ tuyến tính sau chuẩn hóa. Khoảng bootstrap của mức tăng tuyến tính + L2 so với medoid vẫn chứa 0, nên chưa gọi là cải thiện giữa ngày đã được xác nhận. Cấu hình Gaussian được thử đúng yêu cầu, không thay nó bằng nội suy tuyến tính rồi gọi là Gaussian.

Đọc [báo cáo đầy đủ](../archive/progress-reports/15_L2_TAM_CUM_GAUSSIAN_2026_10_20.md), [đồ thị độ ổn định](assets/stability_and_days.png), [ba cửa sổ Gaussian](assets/gaussian_windows.png).

## Triển khai

- `sg_core.py`: Gaussian tại tâm 1/6, 1/2, 5/6; σ=1/12, 1/6, 1/3; softmax Gaussian bảo toàn khối lượng. Tâm có trọng số bằng nhau giữa các ngày train; lưu cả tâm chưa L2 và có L2.
- `sg_common.py`: giao thức cố định trước khi fit, các đối chứng, hai giả thuyết chính và quy tắc chọn ứng viên kiểm tra thêm seed.
- `run.py`: 14 cấu hình học × 16 split × 5 seed = 1.120 fit; 5 cách gán từ cùng cụm = 5.600 biến thể gán.
- `evaluate.py`: chấm nhãn sau khi lưu toàn bộ fit, bootstrap theo lượt ghi hình, đối chứng hiệu ứng chuẩn hóa/cửa sổ, hai chính sách lựa chọn vòng trong.
- `robustness.py`: giữ nguyên tham số, thêm 25 seed cho 5 cấu hình học, 750 fit. Kết quả tổng hợp dùng 30 seed gồm cả 5 seed đầu.
- `verify.py`, `verify_robustness.py`: tạo lại biểu diễn/tâm, kiểm tra train-only, singleton/batch, chấm V độc lập và quyết định vòng trong.
- `sg_model.py`: API `SoftCentroidModel.fit/predict`, không nhận nhãn hành vi.
- `outputs/export`: 90 mô hình kiểm chứng của 3 biến thể × 6 cohort × 5 seed. Gaussian không được tự động chọn làm phương pháp chính.

Mọi nguồn huấn luyện và đầu vào có hash đóng băng. Dữ liệu gốc, mô hình và báo cáo lịch sử không bị sửa. Các ma trận dựa trên nguồn QSR, 493 clip/210 lượt ghi hình/5 ngày; số cụm K=11 và ranh giới clip đã biết. Đây chưa phải pipeline nhận video liên tục.

Gaussian có đuôi dương ở tất cả phần thời gian. Cấu hình Gaussian và các đối chứng tương ứng dùng df≥6 và IDF chung chỉ fit trên train; không đếm các đuôi rất nhỏ thành df riêng từng phần. Dòng `hard_legacy_spectral` giữ nguyên encoder cũ để tái lập chính xác. Không gọi toàn bộ khác biệt so với nó là hiệu ứng Gaussian.

## Xem và kiểm chứng kết quả hiện có

```powershell
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/verify_delivery.py
```

Kết quả chính: `outputs/v1/evaluation.json`, `outputs/robustness/evaluation.json`. Số liệu nguyên thủy từng seed/ngày ở `outputs/v1/runs.csv` và `rows` trong JSON độ bền. Các file `registration.json`, `training_complete.json`, `fit.json` và `verification.json` lưu dấu vết kiểm tra.

## Tái lập nghiên cứu

Từ `D:\KLTN`, dùng Python của dự án. Mô-đun chung nạp runtime lịch sử tại `research/2026-09-12_classical-sequence/_runtime`; các thư mục nghiên cứu trước vẫn là phụ thuộc trong cùng workspace.

```powershell
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/test_core.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/run.py --workers 3
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/evaluate.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/verify.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/robustness.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/verify_robustness.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/export_models.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/build_report.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_soft-gaussian-centroid/verify_delivery.py
```

Fit đã có sẽ được dùng lại nếu hash còn nguyên. Chấm lại tạo dấu thời gian/hash mới và có thể làm thí nghiệm sau từ chối đầu vào khác đăng ký. Muốn tái lập toàn chuỗi từ đầu hoặc sửa phương pháp, dùng thư mục output phiên bản mới; không xóa bằng chứng hiện có để bỏ qua kiểm tra. Để xem kết quả hiện tại, không cần chạy lại toàn chuỗi.

## Dùng mô hình

```python
import sys
sys.path.insert(0, "D:/KLTN/research/2026-10-11_soft-gaussian-centroid")
import sg_common as common
from sg_model import SoftCentroidModel

data = common.data()
split = next(s for s in common.read(common.OUT / "splits.json")
             if s["name"] == "2016-04-08")

# Thử đúng đề xuất Gaussian + L2:
model = SoftCentroidModel(
    profile="gauss_narrow_mix_medoids", transfer="feature_l2", seed=501
).fit(data, split["train"])
predictions = model.predict(data, split["test"])

# Biến thể cho điểm trung bình tốt hơn sau kiểm tra 30 seed:
linear = SoftCentroidModel(
    profile="linear_mix_medoids", transfer="feature_l2", seed=501
).fit(data, split["train"])
```

Đầu vào gồm các histogram `counts`, `hard3`, `soft3`, `gauss_narrow/medium/wide` theo đúng thứ tự từ QSR và metadata ngày. `labels_` là cụm train, `predict` gán clip mới vào cụm đã học; không dùng `predict(train)` thay điểm phân hoạch toàn tập. Mô hình giữ lại ngày 08/04 nằm ở `outputs/export/<profile>__<transfer>/2016-04-08/model_501.joblib`; nạp bằng `joblib.load` sau khi import `sg_common` và `sg_model`. Không dùng mô hình `full` để báo cáo tách ngày.

Chuẩn hóa tâm không phải fit lại toàn bộ spherical k-means hay hỗn hợp vMF. Điểm 0,69555 là thăm dò năm seed đầu; trung bình Gaussian của 30 seed là 0,68408. Không chọn riêng khởi tạo thuận lợi hoặc diễn giải V thành accuracy.
