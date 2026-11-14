# T-LDA: khởi tạo Spectral, đồ thị và duration

Đã hoàn thành kiểm chứng ngày 21/10/2026. Chưa có ứng viên T-LDA được kiểm tra bổ sung vượt mốc Spectral toàn tập 0.71271. Nhánh được kiểm tra thêm có V ngày cao nhất: `map_joint_spectral`, V ngày 0.62489, V toàn tập 0.65920, trung bình 10 seed.

[Báo cáo đầy đủ](../archive/progress-reports/17_TLDA_DO_THI_DURATION_2026_10_21.md) · [Mô hình và công thức](METHODS.md) · [ΔV và khoảng bootstrap](COMPARISONS.md)

| Mã mô hình | V toàn tập, 5 seed | V ngày, 5 seed | V toàn tập, 10 seed | V ngày, 10 seed |
|---|---|---|---|---|
| `source_gibbs` | 0.61491 | 0.56575 | — | — |
| `spectral_native` | 0.71271 | 0.59030 | 0.71271 | 0.59061 |
| `spectral_global_mean` | 0.71271 | 0.60634 | 0.71271 | 0.60573 |
| `pam_l2` | 0.66903 | 0.68942 | 0.66903 | 0.69029 |
| `gibbs_joint_random` | 0.63843 | 0.59778 | 0.63180 | 0.59909 |
| `gibbs_joint_spectral` | 0.64649 | 0.55465 | 0.64433 | 0.54347 |
| `map_joint_spectral` | 0.65920 | 0.62425 | 0.65920 | 0.62489 |
| `map_joint_spectral_r1` | 0.70806 | 0.61467 | 0.70806 | 0.61503 |
| `map_overlap_spectral_r1` | 0.69856 | 0.58727 | 0.69856 | 0.58784 |
| `map_duration_spectral_r1` | 0.69802 | 0.60023 | 0.69802 | 0.60005 |

Đợt đầu 20 cấu hình trên 5 seed; nhóm bổ sung dùng tổng 10 seed. Mô hình MAP warm có cùng phân hoạch khởi tạo được dùng lại phép tối ưu xác định, có ghi rõ số lần tối ưu thực. Toàn tập chấm `labels_ = argmax(theta_)` sau fit; `predict(train)` là phép fold-in khác và không được thay vào điểm toàn tập.

Ưu tiên V tách ngày: MAP tốt nhất vẫn dưới PAM + L2 (0.69029, cùng 10 seed); lựa chọn MAP lồng đạt 0.55938. Warm-start Gibbs làm V ngày giảm so với random, còn hiệu quả duration chưa chắc chắn. Hai hướng đã được triển khai và kiểm chứng; chưa vượt đối chứng tốt nhất. Xem phần diễn giải và chẩn đoán ngày 08/04 trong báo cáo trước khi chọn kết quả để viết khóa luận.

## Mã và dữ liệu

- [gt_core.py](gt_core.py): bộ học MAP, Gibbs có khởi tạo hợp lệ và lớp `GraphTemporalLDA`.
- [gt_prepare.py](gt_prepare.py): overlap/duration từ interval inclusive; [gt_integrity.py](gt_integrity.py): dựng lại độc lập và chấm audit hội tụ.
- [gt_run.py](gt_run.py): chạy/resume cấu hình đã đóng băng; [gt_evaluate.py](gt_evaluate.py): tách bước đọc nhãn và chấm điểm.
- [gt_resume.py](gt_resume.py): thực thi tương đương, dùng lại suy luận query khi tham số MAP giống từng bit; [bằng chứng tương đương](outputs/v1/execution_equivalence.json).
- [gt_verify.py](gt_verify.py): kiểm tra số học, phát lại dự đoán và lựa chọn lồng; [gt_export.py](gt_export.py): xuất và nạp lại mô hình.
- [gt_test.py](gt_test.py): chín kiểm thử lõi, gồm nghiệm simplex so SLSQP và tổng biên Gibbs.
- [registration.json](outputs/v1/registration.json), [robustness_plan.json](outputs/v1/robustness_plan.json), [xác minh cuối](outputs/v1/confirmation_verification.json), [manifest xuất](outputs/export/manifest.json).

Dữ liệu chuẩn bị có `counts`, `hard3`, `overlap`, `duration`, `sqrt_duration`, hai đối chứng shuffle, `words`, `metadata`; mọi cột theo cùng từ điển gốc. Đầu vào API là các ma trận này với chỉ số clip. Từ vựng dùng df>=6 trên train. Nhánh Gibbs chỉ nhận số đếm nguyên; các trọng số thực nằm trong MAP weighted likelihood. Chưa phải API nhận video thô hoặc suy luận online.

## Chạy lại từ thư mục D:/KLTN

```powershell
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_test.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_run.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_evaluate.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_run.py --extra
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_evaluate.py --extra
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_verify.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_verify.py --extra
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_integrity.py preparation
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_convergence.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_integrity.py convergence
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_export.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_diagnostics.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_report.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_delivery.py
```

Các script huấn luyện kiểm tra hash và dùng lại artifact hoàn tất. Muốn đổi thuật toán/cấu hình phải tạo phiên bản thí nghiệm mới, không sửa file đã đóng băng rồi ghi đè kết quả. Runtime số học được nạp giống các nghiên cứu trước; script biểu đồ chạy ở process riêng.

## Nạp mô hình hoặc fit mới

```python
import sys
sys.path.insert(0, 'D:/KLTN/research/2026-10-05_trig-lda')
import gt_common as c
from gt_core import GraphTemporalLDA
import joblib

data = c.data()
split = c.read(c.OUT / 'splits.json')[1]  # giữ lại ngày 05/04
model = joblib.load(c.ROOT / 'outputs/export/map_joint_spectral_r1/2016-04-05/model_501.joblib')
theta_new = model.transform(data, split['test'])
clusters_new = theta_new.argmax(axis=1)
# Θ_train và Φ là tham số xác suất đã học, không phải nhãn Spectral sao chép.
theta_train, phi = model.theta_, model.phi_
# Tùy chọn fit mới với cùng cấu hình:
# fresh = GraphTemporalLDA('map_joint_spectral_r1', seed=501).fit(data, split['train'])
```

Seed mới không thay thế ngày kiểm tra mới. Năm ngày này đã được khảo sát nhiều lần; kết luận nên giữ ở mức bằng chứng thực nghiệm hồi cứu. MAP dùng prior khác Gibbs; đọc [METHODS](METHODS.md) trước khi mô tả thuật toán trong khóa luận.
