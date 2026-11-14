# V7–2017: kiểm chứng theo thời gian và mô phỏng vùng quan sát

Đây là thí nghiệm mới, tách khỏi V7 dùng QR. Không kế thừa điểm 0,69794. Nguồn dữ liệu duy nhất cho benchmark là 493 clip Leeds Kitchen gốc tại `../research/2026-09-07_duckworth-reproduction/raw/text`.

## Chạy lại

Từ thư mục này, dùng môi trường đã có của `research/2026-09-07_duckworth-reproduction`:

```powershell
..\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe -m unittest -v test_pipeline
..\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe pipeline.py all --workers 4
..\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe score.py
..\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe verify.py
..\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe build_demo.py
```

Lệnh đầu dùng dữ liệu nhỏ tạo tại chỗ cho một số unit test; những dữ liệu đó không được đưa vào benchmark. Kiểm chứng tích hợp dùng lại các quan sát Leeds thật.

`protocol.json` chốt cấu hình, seed, cách chia ngày, quy tắc vùng và fallback trước khi chấm. `outputs/v1/registration.json` lưu thời điểm UTC, hash code, cấu hình, nguồn và phiên bản môi trường. Pipeline từ chối chạy lại nếu các thành phần đã khóa thay đổi. Chạy lại cùng phiên bản dùng cache mô hình; muốn đo thời gian mới phải tạo bản nghiên cứu/output mới có đăng ký riêng, không sửa bằng chứng cũ.

## Bốn loại kết quả

1. `full_cohort_runs.csv`: phân cụm trên toàn bộ 493 clip; 5 phương pháp × 5 seed. Đây là transductive, không phải nhận dạng ngày chưa xem.
2. `temporal_runs.csv`: ba ngày test, hai nhánh cố định/cập nhật; chuyển giao bằng 5NN trên TF-IDF train, bỏ phiếu mã cụm. Không gọi adapter này là suy luận LDA hay Nyström nguyên bản.
3. `robot_predictions.csv`: dự báo vùng từ nửa đầu; ground truth hình học từ nửa sau; không dùng nhãn tên hoạt động.
4. `verification.json`: kiểm tra rò rỉ nhãn/tương lai, chia recording và tính lại số liệu. `evidence_manifest.json` định danh các bằng chứng bằng SHA-256.

## API học theo lô

`BatchLearner.fit(counts, clip_ids, region_distributions=None)`, `predict(counts)` và `update(counts, clip_ids, region_distributions=None)` không nhận nhãn hành vi. `update` nối dữ liệu đã hoàn thành rồi học lại từ đầu. Nó không phải tối ưu tăng dần từng frame. Histogram đầu vào dùng một chỉ mục graphword thống nhất; df/IDF và đặc trưng thực sự được giữ chỉ tính từ train.

Mô hình benchmark của từng mốc dùng thứ tự clip gốc được sắp số; API update giữ thứ tự đến của các lô. Cả hai đều là học lại toàn bộ quá khứ, nhưng đổi thứ tự dữ liệu có thể đổi kết quả khởi tạo k-means. Audit kiểm tra riêng tính lặp lại chính xác của cấu hình benchmark và tính hoạt động của API cập nhật.

Mỗi quyết định có `model_id`; mã cụm chỉ có nghĩa trong phiên bản đó. Không so sánh số ID cụm trực tiếp qua các lần học lại. Metric phân cụm được tính từng ngày rồi lấy trung bình có trọng số theo số clip.

## Phạm vi của robot mô phỏng

Vùng là vật thể gần một trong hai bàn tay nhất trong khoảng 0,5 m theo pose gốc trong hệ tọa độ bản đồ; độ sâu không dương được coi không hợp lệ. Không làm mượt quan sát dùng để chấm vùng. Đây là mục tiêu hình học có nhiễu, không chứng nhận chạm vật thể hoặc ngữ nghĩa hành động.

Graphlet nửa đầu được trích lại sau khi cắt, trước mọi bộ lọc. Biên clip/mốc giữa đã biết. Mỗi cụm học phân bố frame-vùng trung bình trên các nửa sau của clip TRAIN. Robot lấy vùng có xác suất lớn nhất. Đây là thống kê tương lai tự sinh từ quan sát train, không có nhãn hành vi do người gán. Vùng `none` chỉ được tính phủ ở những frame thật sự là `none`; không tự động được hưởng độ phủ 100%.

Với vector TF-IDF bằng 0, trả cụm -1; robot dùng phân bố chung của train. Không loại bỏ mẫu khó. Báo cáo tách độ trễ suy luận sau khi có graphlet khỏi thời gian trích graphlet và thời gian chờ quan sát nửa đầu.

## Giới hạn

K=11 đã biết; dữ liệu phân đoạn thủ công, bản đồ vật thể có sẵn, chỉ một môi trường và đã được khảo sát. Không xác nhận danh tính người giữa các ngày. Mô phỏng chỉ chọn vùng ưu tiên, chưa có mô hình camera/FOV, vật cản, hành động vật lý hoặc human-in-the-loop. Bootstrap theo recording chỉ mô tả bất định có điều kiện của những dữ liệu và mô hình này.

Nguồn chính thức trước 2018 được ghi ở `sources.json`; bài QR có xuất bản chính thức 2018/2019 nên bị loại khỏi ứng viên này. Các thư viện hiện đại là công cụ tính toán, không phải tuyên bố có phương pháp mới.
