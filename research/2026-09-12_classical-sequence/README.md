# Chuỗi graphlet cổ điển — Leeds Kitchen

Triển khai kế hoạch ngày 14/10/2026: không mạng nơ-ron; graphlet theo cửa sổ → DTW → PAM k-medoids, đối chứng LDA/V7–2017/histogram và skeleton có/không có vật thể. Đọc `BAO_CAO_NGHIEN_CUU.md` sau khi chạy xong để biết kết quả; kết quả âm vẫn là hoàn thành thực nghiệm.

**Đã hoàn tất 270 lượt, 15 kiểm thử và kiểm chứng độc lập toàn bộ 270 mô hình. Cấu hình chính chưa đạt tiêu chí cải tiến.** V-measure toàn tập: graphlet DTW 0,58487, histogram + k-medoids 0,64492, V7–2017 0,68112. Trung bình tách ngày tương ứng 0,60033, 0,65796, 0,58671; chênh graphlet DTW so với V7 ở tách ngày chưa có cận dưới dương. [Đọc báo cáo đầy đủ](BAO_CAO_NGHIEN_CUU.md).

## Chạy lại

Dùng Python của dự án Duckworth và thư mục runtime riêng. Môi trường Duckworth không bị thay đổi:

```powershell
Set-Location D:\KLTN\research/2026-09-12_classical-sequence
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe -m pip install --target .\_runtime --no-deps numba==0.68.0 llvmlite==0.50.0 psutil==7.2.2
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe -m unittest -v test_study
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe study.py all --workers 3
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe evaluate.py
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe verify.py
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe report.py
```

`run.ps1` chạy các bước trên, trừ cài runtime. Các lượt đã lưu được kiểm tra hash và tái sử dụng; không coi thời gian của cache là thời gian huấn luyện mới. Registration từ chối mã/cấu hình/nguồn đã đổi. Muốn đo lại từ đầu: sao chép các tệp `.py`, `.json`, `.md`, `.ps1` và `_runtime` sang thư mục ngang cấp mới, **không chép `outputs` hoặc `__pycache__`**, rồi chạy tại đó; giữ hai thư mục nguồn `research/2026-09-07_duckworth-reproduction` và `research/2026-09-28_spectral-validation` bên cạnh. Đây là dự án phụ thuộc dữ liệu/code nguồn trong workspace, không tự nhận là gói đứng độc lập.

## Các giai đoạn

- `study.py prepare`: kiểm tra byte skeleton/robot của 493 clip so với cache QSR; đọc lại skeleton; tái tạo cửa sổ 4/8/16 và kiểm tra tổng khối lượng; chỉ đọc recording ở dòng đầu, không đọc tên hành vi để huấn luyện.
- `study.py distances`: chuẩn hóa theo train riêng từng fold; tạo khoảng cách DTW, cosine, 5 bản xáo; có cache theo split và seed xáo. Có tính cả test–test để thuận tiện lưu ma trận, nhưng fit chỉ nhận train–train, predict chỉ nhận test–medoid train.
- `study.py train`: 270 lượt không nhãn; lưu mô hình, phân hoạch và đại diện cụm trước khi tạo dấu hoàn thành.
- `evaluate.py`: yêu cầu đủ 270 lượt; đọc dòng thứ hai làm nhãn; chấm toàn tập và từng ngày; bootstrap theo lượt, không coi seed là dữ liệu độc lập.
- `verify.py`: trích QSR mới 6 clip thật, đối chiếu tích phân frame độc lập, nạp tất cả mô hình, gọi API dự đoán, kiểm tra chỉ số và hash nguồn/lịch sử.
- `report.py`: chỉ tạo báo cáo khi kiểm chứng đã qua; không tự chỉnh cấu hình để cải thiện điểm.

## API dùng tiếp

`core.SequenceLearner(method='graphlet_dtw', seed=501, window=8).fit(data, train_indices)` không nhận nhãn. `predict(data, indices)` trả mã cụm dựa trên medoid train; biến đổi từ vựng/scaler cố định. `data` là cấu trúc từ `outputs/v1/prepared.joblib`: histogram nguồn, cửa sổ sparse theo độ rộng, đặc trưng skeleton frame và metadata clip/recording/day. Mẫu mới dùng cùng chỉ mục graphword nguồn; từ không có trong train bị bỏ và vector rỗng vẫn được xử lý. Với skeleton, median/scaler và cờ thiếu cố định theo train.

`fit` thông thường tự tính khoảng cách train. `_distance` là đường nội bộ của runner để dùng ma trận đã kiểm chứng; không đưa nó vào API tích hợp bên ngoài. `joblib.dump/load` lưu/nạp mô hình; chỉ nạp artifact nội bộ đáng tin cậy. LDA/V7 dùng adapter hiện có từ `research/2026-09-28_spectral-validation`, không nhận là suy luận posterior LDA hoặc Nyström.

## Bằng chứng và phạm vi

- `protocol.json` khóa phương pháp, độ rộng, seed, tiêu chí trước khi huấn luyện.
- `outputs/v1/registration.json` ghi hash mã/nguồn và phiên bản Python/thư viện.
- `source_manifest.json`, `preparation.json`: kiểm tra nguồn, 493 clip, frame, từ vựng và sai số khối lượng.
- `models/<split>/<method>_<seed>/`: mô hình, phân hoạch và `fit.json` chứa hash/thời gian/đại diện; không có nhãn hành vi trong dữ liệu fit.
- `runs.csv`, `evaluation.json`, `comparisons.csv`: toàn bộ số liệu, không chỉ seed tốt nhất.
- `verification.json`, `delivery_manifest.json`: kiểm chứng độc lập và định danh bàn giao.
- `archive/`: kế hoạch/script n-gram cũ được giữ lại; kết quả cũ bị lỗi nhãn và không dùng làm bằng chứng.

K=11, clip phân đoạn, bản đồ vật thể chung; dữ liệu hồi cứu. Thời lượng là số bước quan sát, không phải giây. Không dùng neural frameworks; Numba chỉ tăng tốc vòng lặp CPU. Không có mô phỏng robot, suy luận online, HMM/HSMM, kiểm thử nhiễu hoặc dataset thứ hai trong đợt đầu. Việc xem xét các nhánh sau phụ thuộc tín hiệu của kết quả này.
