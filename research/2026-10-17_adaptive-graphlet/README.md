# Chia đoạn graphlet thích nghi

Nhánh này kiểm tra trước vì sao mô hình ba phần giảm điểm khi gặp ngày chưa học, rồi thử để từng clip tự có số đoạn khác nhau. Chỉ dùng phương pháp cổ điển, giữ nguyên QSR nguồn.

- Đọc kết quả và giải thích: [BAO_CAO.md](BAO_CAO.md).
- Giải thích DTW bằng ví dụ: [DTW_GIAI_THICH.md](DTW_GIAI_THICH.md).
- Kết quả từng lần chạy: [outputs/v1/runs.csv](outputs/v1/runs.csv).
- Phân tích ngày mới: [outputs/v1/diagnosis.json](outputs/v1/diagnosis.json).

## Cách hoạt động

Cửa sổ cơ sở 4 bước quan sát → phát hiện chỗ biểu diễn thay đổi → gộp thành các đoạn dài ngắn khác nhau → histogram từng đoạn → DTW → k-medoids.

Ranh giới chỉ được chọn tại các mép cửa sổ cơ sở. Dùng quy hoạch động chính xác cho mục tiêu độ phân tán trong đoạn cộng mức phạt số đoạn; không dùng bước cắt tỉa PELT. Đây là cách tìm điểm thay đổi cổ điển, không phải thuật toán mới. Mức phạt dựa vào biến động giữa cửa sổ của **train**, có thêm hệ số log độ dài clip. Không ép mọi clip có ba đoạn. Các nguyên tắc này thuộc khung phát hiện điểm thay đổi đã có: [Truong, Oudre & Vayatis](https://arxiv.org/abs/1801.00718).

Giữ nguyên năm seed 501–505, K=11, 10 lần khởi tạo k-medoids mỗi seed. Đánh giá toàn tập và đúng năm phép giữ riêng ngày của nhánh trước. Đối chứng mới gồm chia đều cùng số đoạn, xáo thứ tự, ba đoạn cố định + DTW và ba phần nối vector + k-medoids. Hai mức phạt phụ chỉ là kiểm tra độ nhạy; không thay cấu hình chính sau khi xem điểm.

## Chạy lại

Trong `D:\KLTN\research/2026-10-17_adaptive-graphlet`, dùng Python của dự án hiện có:

```powershell
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe -m unittest -v test_adaptive
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe diagnose.py
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe run.py --workers 2
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe evaluate.py
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe verify_adaptive.py
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe report.py
```

Không cần cài thêm thư viện. Dùng lại runtime và dữ liệu đã kiểm chứng của `research/2026-09-12_classical-sequence`. Chẩn đoán là phân tích thăm dò riêng; mọi mô hình thích nghi và phân hoạch được lưu trước bước chấm nhãn của thí nghiệm mới. Cấu hình, mã và nguồn được khóa bằng hash; chạy lại sẽ kiểm tra và dùng lại các mô hình đã lưu. Muốn thay phương pháp phải tạo phiên bản mới, giữ kết quả hiện tại.

## Giao diện và tệp lưu

`AdaptiveLearner(method='adaptive', seed=501).fit(data, train_indices)` không nhận nhãn. `predict(data, indices)` trả số cụm bằng cách so với các clip đại diện đã học; từ vựng, IDF và mức phạt giữ cố định. Dữ liệu mẫu mới cần cùng cấu trúc `counts`, `windows[4]`, `metadata`; từ ngoài từ vựng train bị loại, clip vẫn được giữ. Nhánh `phase3_medoids` còn cần `phase3`.

- `protocol.json`: thiết kế khóa trước khi chấm.
- `outputs/v1/models/<split>/<method>_<seed>/`: mô hình, phân hoạch, clip đại diện và thông tin từng lượt.
- `outputs/v1/distances/<split>/<method>/segments.json`: số đoạn và vị trí cắt từng clip. `ends_atomic` đếm cửa sổ 4 bước; không phải giây.
- `outputs/v1/evaluation.json`, `comparisons.csv`: điểm và khoảng bất định.
- `outputs/v1/verification.json`: kết quả kiểm chứng.

Dữ liệu Leeds đã được khảo sát nhiều lần. Đây là kiểm tra tiếp theo trên clip phân đoạn sẵn, chưa phải nhận biết giai đoạn có tên, phát hiện hành vi liên tục hay thử robot thật.
