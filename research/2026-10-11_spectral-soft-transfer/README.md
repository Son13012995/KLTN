# Ghép cụm Spectral với tâm Hellinger ba đoạn mềm

Đã triển khai và kiểm chứng kế hoạch giữ nguyên cụm `hard_legacy_spectral`, đổi không gian gán clip mới; đồng thời thử làm mềm TF nhưng giữ mask/IDF riêng từng đoạn từ đếm cứng.

| Phương án | V toàn tập, 30 seed | V tách ngày, 30 seed |
|---|---:|---:|
| Spectral cũ, tâm toàn clip chưa chuẩn hóa | 0.71271 | 0.60659 |
| Cùng cụm, Hellinger ghép 25% mềm + L2 | 0.71271 | 0.60662 |
| Cùng cụm, Hellinger ghép 25% mềm + γ=0,5 | 0.71271 | 0.61431 |
| TF mềm 25%, IDF cứng df6, gán ghép + γ=0,5 | 0.69422 | 0.61530 |
| TF mềm 50%, IDF cứng df6, gán ghép + L2 | 0.69573 | 0.61359 |
| Đối chứng PAM + Hellinger mềm + L2, báo cáo 15 | 0.66903 | 0.68687 |

**Không đạt kỳ vọng V ngày 0,66–0,68 khi giữ cụm Spectral.** Giảm chấn γ=0,5 có mức tăng nhỏ +0,00772 so với tâm toàn clip, nhưng khoảng bootstrap 95% [−0,00062; +0,01614] chứa 0. Làm mềm TF chưa nâng V toàn tập. Các kết quả này là nghiên cứu hồi cứu trên cùng năm ngày.

Điểm nghẽn cụ thể: khi giữ lại ngày 08/04, cả 30 seed Spectral đều gộp 20 clip giao diện in và 14 clip lấy bản in của train vào cùng một cụm. Đổi tâm không tạo ra hai cụm đại diện riêng cho chúng; V ngày 08/04 vẫn 0,27186. PAM tạo phân hoạch khác nên kết quả của bộ gán không tự chuyển sang Spectral.

Đọc [báo cáo 16 đầy đủ](../archive/progress-reports/16_GHEP_SPECTRAL_TAM_MEM_2026_10_20.md), [hình kết quả](assets/transfer_results.png), [kết quả số](outputs/v1/evaluation.json), [kiểm chứng](outputs/v1/verification.json), [chẩn đoán ngày 08/04](outputs/v1/april8_diagnostic.json).

## Phạm vi thí nghiệm

- 43 cấu hình: nhánh giữ cụm có λ=0/0,25/0,5/1 và γ=0/0,5/1, thêm đối chứng 5NN; sáu cấu hình học thay đổi có năm cách gán.
- Nhánh học thay đổi: cứng df5; TF mềm 25%/50% × df5/df6; Gaussian σ=1/6 với mask/IDF cứng df6.
- 780 fit Spectral mới và 230 fit được dùng lại có kiểm tra hash; 6.890 biến thể gán theo split/seed. Không tính những cách gán chung cụm thành fit độc lập.
- Vòng đầu: 16 split × 5 seed. Nhánh giữ cụm và hai mức TF mềm df6 có 30 seed cho full và năm ngày ngoài; các nhánh còn lại chỉ có 5 seed.
- Chọn cấu hình vòng trong bằng bốn ngày train; nhãn ngày ngoài không dùng để lựa chọn. Nhãn được mở sau khi hoàn thành các fit cố định.
- 1.202.920 lần gán được phát lại; 230 phân hoạch giữ nguyên trùng chính xác; 18 fit mới qua API được tái hiện; 24 mô hình seed 501 được xuất và nạp lại. Sai số V tính độc lập tối đa 6,7×10⁻¹⁶.

## Công thức và mã

Ở bước fit: `mask, IDF = fit_idf(hard3[train])`, sau đó `raw=(1−α)hard3+α soft3` (hoặc Gaussian ở đối chứng riêng), rồi `L2(log1p(float32(raw[:,mask])) × IDF)`. α=0, df6 tái hiện chính xác encoder cũ. Giữ cả mask và IDF từ train cứng khi α thay đổi.

Ở bước gán: fit một encoder độc lập từ train, dùng Hellinger toàn clip `g` và mềm tuyến tính `h` với IDF chung toàn clip. `z=L2([√(1−λ)g; √λh])`. Tâm theo **nhãn Spectral**, trọng số mỗi mẫu tỷ lệ nghịch số clip của ngày train, sau đó chuẩn hóa trọng số bên trong mỗi cụm. Gán `argmax zᵀμ_k / ||μ_k||^γ`.

Từ vựng chung ở **bước gán** không thay từ vựng riêng từng đoạn ở **bước fit**. Full V luôn dùng `labels_`, không dùng `predict(train)`.

| Tệp | Vai trò |
|---|---|
| `st_common.py` | Giao thức cố định, danh sách cấu hình, nguồn và hash |
| `st_core.py` | Encoder IDF cứng, gán giảm chấn, API `SpectralSoftTransfer` |
| `st_run.py` | Fit hoặc tái dùng đúng mô hình cũ, lưu đầy đủ |
| `st_evaluate.py` | V/ARI/AMI, chọn vòng trong, bootstrap theo lượt ghi hình |
| `st_verify.py` | Tính lại độc lập tâm, IDF, V, lựa chọn vòng trong và xuất mô hình |
| `st_diagnostics.py` | Chẩn đoán gộp hai hành vi in sau khi chấm |
| `st_report.py` | Dựng báo cáo và biểu đồ từ số liệu đã kiểm chứng |
| `st_delivery.py` | Kiểm tra nguồn, bằng chứng, mô hình xuất và liên kết tài liệu |

## Dùng mô hình

Từ Python của dự án, nạp thư mục nghiên cứu trước. Runtime huấn luyện lịch sử do mô-đun chung thiết lập; không dùng runtime vẽ biểu đồ để fit.

```python
import sys
sys.path.insert(0, "D:/KLTN/research/2026-10-11_spectral-soft-transfer")
import st_common as common
from st_core import SpectralSoftTransfer
from threadpoolctl import threadpool_limits

data = common.data()
split = next(s for s in common.read(common.OUT / "splits.json")
             if s["name"] == "2016-04-08")

with threadpool_limits(limits=1):
    # Phép ghép chính của kế hoạch: lambda=.25, gamma=1.
    model = SpectralSoftTransfer(
        profile="preserve", transfer="mix25_g100", seed=501
    ).fit(data, split["train"])
    clusters_train = model.labels_
    clusters_new_day = model.predict(data, split["test"])

    # Biến thể giảm chấn có điểm quan sát tốt hơn:
    damped = SpectralSoftTransfer(
        profile="preserve", transfer="mix25_g50", seed=501
    ).fit(data, split["train"])
```

`fit/predict` không nhận nhãn hành vi. Đầu vào là histogram QSR với cột theo đúng từ điển chuẩn bị của nghiên cứu, cùng metadata ngày. Đây chưa phải bộ nhận video liên tục hoặc mô hình tự xác định ranh giới hoạt động.

Có thể nạp mô hình đã kiểm chứng:

```python
import joblib
model = joblib.load(
    "D:/KLTN/research/2026-10-11_spectral-soft-transfer/outputs/export/"
    "preserve__mix25_g50/2016-04-08/model_501.joblib"
)
with threadpool_limits(limits=1):
    prediction = model.predict(data, split["test"])
```

[Danh mục xuất](outputs/export/manifest.json) chứa bốn biến thể × sáu cohort × seed 501. Các mô hình và khởi tạo còn lại nằm ở `outputs/v1/models/<split>/<profile>/<seed_start>/model.joblib`, mỗi gói có năm seed. Hàm `st_core.package(artifact, transfer, member)` lấy một thành viên để dùng. Mô hình `full` fit tất cả ngày, không dùng nó để chấm tách ngày.

## Xem và tái lập

Kiểm tra nhanh bộ kết quả hiện có:

```powershell
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_spectral-soft-transfer/st_delivery.py
```

Thứ tự chạy từ đầu, dùng phiên bản output riêng nếu thay mã/giao thức:

```powershell
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_spectral-soft-transfer/st_test.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_spectral-soft-transfer/st_run.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_spectral-soft-transfer/st_evaluate.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_spectral-soft-transfer/st_verify.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_spectral-soft-transfer/st_diagnostics.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_spectral-soft-transfer/st_report.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-11_spectral-soft-transfer/st_delivery.py
```

Thư mục nghiên cứu trước và dữ liệu đã chuẩn bị là phụ thuộc trong cùng workspace. Fit đã có được dùng lại nếu hash còn khớp. Chạy lại phần chấm/kiểm chứng có thể thay dấu thời gian và hash dẫn xuất, nên cần cập nhật các bước phụ thuộc tương ứng. Không sửa nguồn đã đóng băng hoặc xóa bằng chứng để vượt kiểm tra hash. Các nghiên cứu lịch sử không bị thay đổi.
