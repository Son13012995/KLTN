# Bàn giao mô hình để chạy demo

Bản ngày 15/11/2026 gồm **140 mô hình**: 104 tệp đã kiểm kê trước đây và 36 mô hình xuất riêng. Kiểm tra trên thư mục độc lập cho thấy gói cũ chưa đủ cho chế độ `query`. Bản mới bổ sung đúng các mô hình trong `graph_topic_duration_study/outputs/export/manifest.json`.

## Tệp cần nhận

- Mã nguồn nhánh `thesis-delivery-2026-11-13`, có bộ cài `tools/install_delivery_artifacts.py` và manifest mới.
- `KLTN_ARTIFACTS_2026_11_15.zip`: 413.220.607 byte, khoảng 394 MiB.
- SHA-256: `362ec4209973553ac642eeb8960b3113905e84709e0d6e24a64c24a43248384f`.

Gói hiện nằm ở `C:/KLTN/KLTN_ARTIFACTS_2026_11_15.zip`. Có thể bàn giao qua thiết bị lưu trữ hoặc kênh được chủ dự án cho phép. Phương án GitHub Release đã chuẩn bị nhưng **chưa xuất bản**: thao tác tải gói trước đó bị kiểm duyệt tự động từ chối vì chưa có phê duyệt rõ payload. Chưa có link tải hoạt động.

Repository là private. Người chấm cần quyền đọc nếu nhận qua Release; việc chủ sở hữu tải được chưa chứng minh tài khoản người chấm truy cập được. Không đổi repository sang public để xử lý quyền tải.

## Cài đặt

Trong thư mục mã nguồn, sau khi tạo môi trường theo README:

```powershell
.\.venv-thesis\Scripts\python.exe tools/install_delivery_artifacts.py --archive "C:/DUONG_DAN/KLTN_ARTIFACTS_2026_11_15.zip" --check-only
.\.venv-thesis\Scripts\python.exe tools/install_delivery_artifacts.py --archive "C:/DUONG_DAN/KLTN_ARTIFACTS_2026_11_15.zip"
.\.venv-thesis\Scripts\python.exe tools/verify_delivery_data.py
.\.venv-thesis\Scripts\python.exe src/run_thesis.py check
.\.venv-thesis\Scripts\python.exe src/run_thesis.py scores
```

Thay `C:/DUONG_DAN` bằng nơi lưu ZIP. Bộ cài kiểm hash cả gói, danh sách và hash từng tệp trước khi ghi. Tệp sẵn có cùng hash được giữ nguyên; tệp khác nội dung khiến lệnh dừng. Bộ cài không nạp hoặc thực thi mô hình joblib. Chỉ chạy mô hình sau khi xác minh đúng gói của dự án.

`ARTIFACT_MANIFEST.csv` mô tả 140 mô hình mới. `DATA_MANIFEST.csv` vẫn giữ 375 dòng kiểm kê cũ; không thay hash gốc. Bộ cài vẫn nhận gói 104 mô hình bằng hash, nhưng gói đó không đủ cho `query`.

## Nguồn và phạm vi

Các mô hình thuộc các nghiên cứu có sẵn trong dự án. Dữ liệu nền được dẫn tới Duckworth, Alomari và Cohn, *Mobile robot observing kitchen activities – University of Leeds*, DOI [10.5518/86](https://doi.org/10.5518/86); hồ sơ nguồn công bố CC BY 4.0. Gói không chứa video thô. Giữ trích dẫn dữ liệu và nguồn phương pháp khi sử dụng lại.

Mô hình các nghiên cứu khác được giữ để tái lập hồ sơ mã nguồn; báo cáo hiện chỉ trình bày đánh giá toàn tập. Kiểm tra `query` thuộc hồ sơ suy luận đã có, không đưa vào báo cáo như một kết quả nghiên cứu mới.

## Bằng chứng kiểm tra

`docs/evidence/artifact_delivery/` lưu lần chạy trên thư mục độc lập, gồm cả lỗi thiếu mô hình của gói cũ và kết quả sau bổ sung. Đây là kiểm tra từ ZIP cục bộ với môi trường Python đã cài độc lập trước đó; chưa phải người chấm tải từ Internet trên máy khác.
