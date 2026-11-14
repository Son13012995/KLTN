# Đợt kiểm tra và cải tiến cuối: số đoạn và chuyển ngày

Đọc [báo cáo kết luận ngày 18/10/2026](../archive/progress-reports/13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md) trước.

Ba đoạn + spectral vẫn tốt nhất trên toàn tập trong 37 cấu hình: V=0,71271. Biến thể Hellinger kết hợp toàn clip và ba đoạn đạt V tách ngày cao nhất là 0,67326, so với histogram cũ 0,65796; khoảng bất định của mức tăng chứa 0. Phương án chính đăng ký trước không thành công. Không thay đổi các kết luận này bằng cách chọn seed đẹp hoặc bỏ ngày 08/04.

## Thiết kế và nơi lưu bằng chứng

- `protocol.json`: 37 cấu hình, 5 seed, tiêu chí chính và 20 ứng viên cho lựa chọn lồng nhau, được khóa trước fit.
- `outputs/v1/registration.json`: hash mã huấn luyện và nguồn; không sửa mã đã khóa rồi dùng tiếp kết quả cũ.
- `outputs/v1/prepared.joblib`: histogram thưa và thông tin clip, không chứa nhãn hành vi. Mọi phép chia bảo toàn số lượng graphlet gốc. Các từ có trong bank toàn tập nhưng không có trong train đều bị loại khi fit từ vựng.
- `outputs/v1/splits.json`: full, 5 fold ngoài, 10 tập train ba ngày cho vòng trong. Một tập train vòng trong dùng chung cho hai hướng kiểm tra, nhưng mỗi hướng chỉ chấm ngày validation tương ứng, không dùng ngày test ngoài.
- `outputs/v1/models/<split>/<method>/`: mỗi nhóm chứa 5 mô hình cho seed 501–505, encoder train, vector train, cụm/medoid, phân hoạch train/test và hash. 422 nhóm, tổng cộng 2.110 fit.
- `outputs/v1/training_complete.json`: tất cả dự đoán được hoàn thành trước khi chấm nhãn trong đợt này.
- `outputs/v1/nested_selection.json`: 10 quyết định chọn theo nhãn validation bên trong, không chọn theo test ngoài.
- `outputs/v1/runs.csv`, `per_day.csv`, `inner_runs.csv`, `comparisons.csv`: toàn bộ kết quả.
- `outputs/v1/verification.json`: phát lại 2.110 mô hình và 379.610 phép gán; tái lập đúng các mốc cũ; tính V độc lập.
- `outputs/v1/geometry_diagnosis.json`, `supplement.json`: giải thích hình học và thành phần từng ngày; không phải thí nghiệm xác nhận mới.
- `assets/`: hình PNG và SVG dùng trong khóa luận.

`phase3` dùng trung điểm khoảng bao của graphlet, không phải tự tìm ba giai đoạn ngữ nghĩa. `mix25` là 25% thông tin thời gian, 75% toàn clip. `sqrt` thực hiện căn bậc hai sau chuẩn hóa L1 histogram nhân IDF; không phải chỉ thay `log1p` bằng căn trên số đếm chưa chuẩn hóa.

## Chạy lại

Từ `D:\KLTN`, dùng môi trường Python hiện có của dự án. Mã cũ và dữ liệu nguồn cần ở nguyên vị trí. Không cần cài thêm thư viện cho fit/chấm/kiểm chứng.

```powershell
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-09-23_tssc/test_core.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe -u research/2026-09-23_tssc/run.py --workers 3
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe -u research/2026-09-23_tssc/evaluate.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe -u research/2026-09-23_tssc/verify.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-09-23_tssc/diagnose_geometry.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-09-23_tssc/supplement.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-09-23_tssc/build_report.py
```

Lệnh fit kiểm tra hash rồi dùng lại kết quả đã có. Để tái lập mới từ đầu, sao chép nhánh này sang thư mục mới cùng cấp và giữ nguyên các nguồn lịch sử; không ghi đè kết quả v1. Đổi phương pháp phải tạo phiên bản mới, có thiết kế mới ghi rõ đã nhìn kết quả cũ.

Chỉ bước vẽ hình dùng thư viện được cài riêng vào `_plot_runtime`; không sửa môi trường train. Phiên bản nằm ở `outputs/v1/plot_environment.json`. Nếu chuyển máy và thiếu thư mục này, cài từ `requirements-plot.txt` bằng `pip install --target research/2026-09-23_tssc/_plot_runtime -r research/2026-09-23_tssc/requirements-plot.txt`.

## Dùng mô hình đã lưu trong dự án

`run.py` nạp `core.py` dưới tên `temporal_core` để tránh trùng tên các module lịch sử. Nạp `run` trước khi đọc joblib. `Encoder.fit(data, train_indices)` và `cluster(...)` không nhận nhãn; `predict(model, encoded_test, encoded_train)` so sánh từng clip mới với train, không sử dụng quan hệ test–test.

Mô hình lưu trong nhánh này làm việc với bank graphlet và cấu trúc `data` đã chuẩn bị. Chưa phải gói triển khai trực tiếp trên camera hoặc robot. Mọi kết quả dùng clip có ranh giới sẵn; việc nhận biết và đặt tên hành vi không thuộc API phân cụm này.

## Phạm vi kết luận

Ba đoạn là một siêu tham số có cơ sở thực nghiệm trong pipeline cụ thể, chưa phải số giai đoạn tự nhiên. Nhiều điểm tốt đã được kiểm tra trên cùng Leeds trước đây. Nested validation chỉ hạn chế việc chọn theo test trong lần chạy mới; không cung cấp một bộ kiểm chứng độc lập. Cần dữ liệu mới để xác nhận cải tiến mạnh hơn.
