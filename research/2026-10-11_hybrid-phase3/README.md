# Ba phân đoạn + thông tin toàn clip: nghiên cứu chuyển ngày

Kết luận đã kiểm tra: chưa có phương án nâng bền vững cả V toàn tập và V tách ngày. Biến thể `phase3_global_average` giữ nguyên cụm ba đoạn, V toàn tập 0,71271, V tách ngày 0,60634 so với 0,59030. Khi kiểm tra 30 seed, hai điểm ngày trung bình là 0,60659 và 0,59078; khoảng bootstrap của mức tăng vẫn chứa 0.

`coassociation0.5_ridge_labels` từng đạt 0,71184 / 0,68451, nhưng năm nhóm khởi tạo mới chỉ đạt V ngày 0,59992–0,60677. Thư mục `frozen_candidate` là bằng chứng kiểm tra một ứng viên **đã thất bại độ bền**, không phải mô hình đã được chọn để triển khai. Không lấy seed có điểm cao nhất làm kết quả cuối.

Đọc [báo cáo đầy đủ](../archive/progress-reports/14_BA_DOAN_KET_HOP_TACH_NGAY_2026_10_18.md), [hai mục tiêu và độ nhạy khởi tạo](assets/joint_and_stability.png), [kết quả từng ngày](assets/per_day.png). Căn cứ chọn ba đoạn nằm trong [báo cáo 13](../archive/progress-reports/13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md).

## Dữ liệu và giao thức

- 493 clip, 210 lượt ghi hình, 5 ngày; số cụm K=11, số phần thời gian m=3 là hai tham số khác nhau.
- Nguồn biểu diễn: `../research/2026-09-23_tssc/outputs/v1/prepared.joblib`, từ histogram/occurrence QSR hiện có. Không sửa nguồn dữ liệu hoặc mô hình cũ.
- 16 phép chia: toàn tập; 5 ngày ngoài; 10 cặp ngày giữ lại cho vòng trong. Mỗi vòng trong học trên ba ngày, chỉ chấm ngày validation được phép dùng.
- V ngày là trung bình đều từng ngày, sau khi trung bình seed. Không gộp các mã cụm khác mô hình rồi tính một V chung.
- Tất cả fit cụm và gán mã cụm không dùng nhãn hành vi. Nhãn dùng chấm và chọn siêu tham số vòng trong; toàn bộ nghiên cứu là hồi cứu trên năm ngày đã khảo sát nhiều lần.
- Bootstrap lấy mẫu lại theo lượt ghi hình, phân tầng theo ngày, giữ nguyên các mô hình đã fit. Nó không thay thế kiểm tra huấn luyện lại hay tập ngày mới độc lập.

## Nguồn và kết quả

| Vị trí | Nội dung |
|---|---|
| `protocol.json`, `outputs/v1/registration.json` | 44 cấu hình vòng 1, nguồn đóng băng trước fit |
| `hybrid_core.py`, `run.py` | Hai bộ mã hóa, đồ thị, Nyström, các cách gán ngày mới |
| `outputs/v1` | 3.520 mô hình cuối, 720 fit PAM phụ trợ, đánh giá và kiểm chứng |
| `ensemble.py`, `outputs/ensemble_v2` | 15 cấu hình kết hợp phân hoạch, 240 mô hình; tổng hợp cả 59 cấu hình |
| `selected_model.py`, `outputs/frozen_candidate` | Ứng viên đồng thuận cố định và kết quả kiểm tra độ bền thất bại |
| `ablation.py`, `outputs/ablation` | Bỏ từng biểu diễn trong bước tạo cụm/gán clip; 42 mô hình dùng lại các thành viên |
| `stability_audit.py` | So sánh hai cách gán của ba đoạn trên 30 seed, không tìm thêm tham số |
| `phase3_average_model.py` | API biến thể bảo toàn cụm ba đoạn |
| `outputs/phase3_average_export` | 30 mô hình xuất đã kiểm chứng, gồm 5 mô hình toàn tập và 5×5 mô hình tách ngày |
| `assets` | Hình PNG và SVG dùng cho báo cáo |

Các `registration.json` ghi hash nguồn/giao thức; `fit.json` ghi hash mô hình/dự đoán. Chạy lại sau khi đổi nguồn đã đóng băng sẽ báo lỗi thay vì âm thầm ghi đè kết quả. Sửa phương pháp cần một phiên bản thí nghiệm mới. Các file đánh giá cũng ghi hash và thời điểm đọc nhãn.

## Tái lập trong môi trường hiện có

Từ `D:\KLTN`, dùng Python của dự án. Các mô-đun chung tự chọn thư viện lịch sử tại `research/2026-09-12_classical-sequence/_runtime`; không thay phiên bản thư viện của các thí nghiệm cũ. Mã phụ thuộc vào các thư mục nghiên cứu trước đó trong cùng repository, không phải một package độc lập.

```powershell
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/test_core.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/run.py --workers 3
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/evaluate.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/verify.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/test_ensemble.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/ensemble.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/evaluate_ensemble.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/verify_ensemble.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/finalize_candidate.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/ablation.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/stability_audit.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/export_phase3_average.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/build_report.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_hybrid-phase3/verify_delivery.py
```

`run.py` và `ensemble.py` dùng lại các fit còn nguyên hash. Các bước chấm/tổng hợp tạo lại kết quả và dấu thời gian; nếu đổi hash đầu vào đã được đăng ký ở thí nghiệm kế tiếp, cần phiên bản output mới. Không chạy lại toàn chuỗi chỉ để xem số liệu: dùng các JSON/CSV đã lưu và `verify_delivery.py`.

## Dùng biến thể ba đoạn + gán histogram

```python
import sys
sys.path.insert(0, 'D:/KLTN/research/2026-10-11_hybrid-phase3')
import hybrid_common as common  # Chọn đúng runtime và các mô-đun của artifact
from phase3_average_model import Phase3AverageModel
import joblib

data = common.data()
splits = common.read(common.OUT / 'splits.json')
split = next(s for s in splits if s['name'] == '2016-04-08')

model = joblib.load(common.ROOT / 'outputs/phase3_average_export/2016-04-08/model_501.joblib')
predictions = model.predict(data, split['test'])

# Hoặc fit mới, không truyền nhãn hành vi:
model = Phase3AverageModel(seed=501).fit(data, split['train'])
predictions = model.predict(data, split['test'])
```

`labels_` là cụm train; `predict` gán clip vào những cụm đó. Không dùng mô hình toàn tập để báo cáo heldout-day. Đầu vào là các ma trận `counts`, `hard3` theo cùng thứ tự từ QSR và metadata ngày; chưa phải API nhận video thô. Hệ thống vẫn cần ranh giới clip và pipeline QSR đã có.

Nếu chỉ khảo sát toàn tập, mô hình toàn tập nằm ở `outputs/phase3_average_export/full/model_501.joblib`. Dùng `labels_` để chấm phân hoạch toàn tập như giao thức gốc; không tráo nó với điểm phân loại lại chính train bằng `predict`.

## Cách báo cáo học thuật

Giữ 3 đoạn là lựa chọn thực nghiệm trong dải 1–8, không gọi là ba giai đoạn ngữ nghĩa đã được chứng minh. Biến thể gán histogram là đóng góp nhỏ về kết hợp biểu diễn cho chuyển cụm. Các mức 0,68451 và 0,68917 chỉ là điểm khảo sát với khởi tạo ban đầu; không phải ưu thế bền vững. Không quy đổi V thành phần trăm nhận diện đúng. Xem báo cáo để biết khoảng bất định, lựa chọn lồng nhau và các nghiên cứu nền trước 2018.
