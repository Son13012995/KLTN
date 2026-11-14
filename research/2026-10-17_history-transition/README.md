# Kiểm tra lịch sử có ích cho dự báo vật thể mới hay không

Phần nghiên cứu này tiếp nối kết quả âm của V8. Không ghi đè V7/V8, không sửa điểm cũ, không coi phương pháp hồi quy trên lịch sử là một thuật toán mới.

Định nghĩa và tiêu chí được lưu trong `protocol.json`; dấu thời gian và mã kiểm tra trước khi chạy nằm ở `outputs/v1/registration.json`. Chọn cấu hình trên 06/04 được lưu riêng tại `outputs/v1/selection.json`. Leeds đã được nghiên cứu nhiều lần, nên đánh giá 07, 08 và 11/04 luôn được gọi là hồi cứu.

## Hai câu hỏi khác nhau

- Bài toán V8 cũ: các vùng chiếm bao nhiêu tỷ lệ trong 16 quan sát tiếp theo?
- Phép thử này: vật thể khác đầu tiên được tiếp cận ổn định trong 16 quan sát tiếp theo là gì, hoặc không có sự kiện như vậy?

“Ổn định” được khóa là ba quan sát liên tiếp. Ví dụ hiện tại là A, tương lai `B B A C C C ...` thì mục tiêu là C. Nếu B xuất hiện ba lần liên tiếp trước C, mục tiêu là B. Nếu hiện tại không ở gần vật thể nào, lấy vật thể đầu tiên đáp ứng điều kiện. Khi thiếu đủ phần tương lai, loại mẫu thay vì coi là không chuyển vùng. “Vật thể mới” là khác vùng hiện tại, không có nghĩa chưa từng xuất hiện trong dữ liệu.

Các mã vật thể là tâm cụm hình học do nguồn Leeds cung cấp. Gần một tâm trong bán kính 0,5 m là quy tắc hình học, không bảo đảm có tiếp xúc vật lý. Không tự gán tên cốc, bồn rửa hoặc hành vi pha trà.

Đầu ra có 15 khả năng: 14 mã vật thể và `no_new_object_within_horizon`. Khả năng cuối không đồng nghĩa `none` của quan sát hiện tại. Brier mới chấm một biến cố one-hot, Brier cũ lấy trung bình qua các frame tương lai; hai con số không được so trực tiếp.

## Những mô hình thực sự được chạy

| Tên | Đầu vào và cách học | Mục đích |
|---|---|---|
| region_dwell | Mã vùng hiện tại, số bước đã ở vùng đó, các khoảng thời gian lưu lại | Kiểm tra sức mạnh của thông tin đơn giản |
| region_bag | Thêm tỷ lệ các vùng trong 16 quan sát đã qua, bỏ thứ tự | Phân biệt có thêm thông tin quá khứ với có thêm thứ tự |
| region_order | Thêm chuỗi 16 mã vùng theo thứ tự | Kiểm tra lợi ích của thứ tự vùng |
| region_shuffled | Cùng số chiều với region_order, xáo 15 quan sát trước, giữ quan sát hiện tại | Đối chứng có sức chứa tương tự, xáo trong cả học và suy luận |
| qsr_current | Vùng/thời gian lưu lại và quan hệ định tính, tư thế tại thời điểm hiện tại | Kiểm tra liệu hình học giàu hơn đã đủ hữu ích |
| qsr_bag | Thêm trung bình QSR/tư thế của 16 quan sát | Thông tin quá khứ không giữ thứ tự |
| qsr_order | Thêm bốn nhóm thời gian liên tiếp, mỗi nhóm là trung bình bốn quan sát | Kiểm tra diễn biến QSR theo thời gian |
| qsr_shuffled | Xáo các đặc trưng QSR quá khứ trước khi chia bốn nhóm | Kiểm tra thứ tự với cùng số chiều |

Tám cách biểu diễn trên dùng cùng hồi quy logistic đa lớp có điều chuẩn L2. Hệ số điều chuẩn được chọn bằng Brier tự tạo trên 06/04, không bằng nhãn hành vi. `fixed` giữ nguyên mô hình; `refit` học lại từ bộ nhớ giới hạn sau mỗi năm lượt ghi hình đã dự báo xong. Mỗi lượt lưu tối đa 16 cửa sổ, tổng tối đa 2.048. Trọng số học cân bằng lượt ghi hình; không cân bằng lớp sự kiện. QSR hiện tại đã chứa bộ lọc nhân quả ngắn và sai phân, nên không được gọi nó là tư thế tức thời hoàn toàn không có lịch sử.

Các đối chứng bổ sung: luôn không chuyển vùng; phân phối phổ biến; Markov vùng–thời gian lưu lại; V7 cố định; V7 học lại; Gamma-GWR chỉ cập nhật bộ giải mã (`decoder_only`). Bộ giải mã của tất cả các mô hình này được học lại với mục tiêu sự kiện mới. V7 vẫn dùng graphlet của clip hoàn tất để học cụm và graphlet của phần clip đã quan sát để dự báo. V7 học lại dùng lịch sử tăng dần như benchmark trước; không giả vờ rằng nó có cùng ngân sách bộ nhớ với các mô hình còn lại.

Không gian đặc trưng, bảng thống kê hay cụm ẩn không nhận nhãn hành vi. Tuy vậy tầng dự báo được huấn luyện với mục tiêu hình học từ tương lai đã hoàn tất, nên thuật ngữ chính xác là **tự giám sát bằng dự báo**. Đây chưa phải hệ thống tự học trực tiếp toàn bộ từ video thô.

## Chạy lại

Môi trường hiện có: `D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe`. Cần bộ dữ liệu/cache gốc trong dự án bên cạnh. Thư viện và cách tạo nguồn được ghi ở dự án V8 và `research/2026-09-07_duckworth-reproduction/source_manifest.json`.

```powershell
Set-Location D:\KLTN\research/2026-10-17_history-transition
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe -m unittest test_study -v
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe study.py development --workers 3
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe study.py final --workers 3
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe evaluate.py
```

Lệnh chạy tiếp tái sử dụng kết quả đã hoàn tất. Để chạy độc lập từ đầu, chép các tệp nguồn `.py`, `protocol.json` và README sang một thư mục mới ngang cấp, không chép `outputs`, rồi dùng các lệnh tương ứng tại thư mục mới. Các đường dẫn dữ liệu vẫn trỏ vào nguồn gốc; không nhân bản hay thay đổi dữ liệu.

`predictions.jsonl.gz` lưu phân phối, mục tiêu, mã cửa sổ/lượt ghi hình, phiên bản và mốc dữ liệu đã học. Điểm được tính lại từ đó. `model.pkl` là mô hình cuối, không phải checkpoint chứa đủ bộ nhớ và con trỏ để nối tiếp stream; kiểm tra pickle hiện tại chỉ bảo đảm suy luận sau lưu/nạp nhất quán. Việc chạy lại từ đầu có thể tái tạo toàn bộ stream. Chỉ nạp pickle nội bộ đáng tin cậy.

Thời gian khởi tạo trong bảng bao gồm nạp cache; thời gian dự báo không gồm thu nhận skeleton hoặc trích QSR/graphlet. Số byte tệp mô hình không phải RAM. Không suy ra độ trễ đầu-cuối trên robot thật từ các số này.

`audit_time_encoding.py` chỉ chẩn đoán cách ghi timestamp gốc; không đổi giao thức đã khóa hoặc tự quy đổi 16 bước thành số giây.

## Các nghiên cứu tiếp nối đã hoàn tất ngày 13/10/2026

Đây là các phép thử thăm dò tiếp nối, giữ nguyên tập dữ liệu hồi cứu; không gọi chúng là các tập kiểm tra mới độc lập. Cấu hình và mã từng đợt được đóng dấu trong `registration.json` trước khi chạy đợt đó. Không sửa các tệp mã đã khóa để làm đẹp kết quả.

| Đợt | Mã / cấu hình | Thư mục kết quả | Nội dung |
|---|---|---|---|
| Tuyến tính | study.py / protocol.json | outputs/v1 | 22 phương pháp, H16/H32, 5 seed; chọn tham số ở ngày 06/04 |
| Phi tuyến | nonlinear_probe.py / nonlinear_protocol.json | outputs/nonlinear_v1 | Extra-Trees 128 cây, 8 cách biểu diễn lịch sử; chọn lá 4/16/64 ở ngày phát triển |
| Tách thành phần V7 | v7_update_ablation.py / v7_update_protocol.json | outputs/v7_update_v1 | Giữ/xây lại cụm × lịch sử tăng dần/bộ nhớ giới hạn, hai mục tiêu, 5 seed |
| Cộng dồn thống kê V7 | incremental_v7.py / incremental_decoder_protocol.json | outputs/incremental_v1 | Kiểm chứng xác suất trùng bản giữ cụm tính lại giải mã; đo CPU cùng tiến trình |

```powershell
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe nonlinear_probe.py development --workers 3
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe nonlinear_probe.py final --workers 3
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe nonlinear_probe.py evaluate
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe v7_update_ablation.py development --workers 3
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe v7_update_ablation.py final --workers 3
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe v7_update_ablation.py evaluate
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe incremental_v7.py run --workers 3
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe incremental_v7.py evaluate
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe -m unittest test_online_v7 -v
& D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe verify_saved_models.py
```

Chạy theo thứ tự trên sau đợt tuyến tính. Mỗi `evaluation.json` lấy lại điểm từ xác suất đã lưu. Để chạy từ đầu, sao chép **tất cả tệp .py và .json ở gốc thư mục nghiên cứu** sang thư mục ngang cấp mới, không sao chép `outputs`; giữ nguyên cấu trúc các dự án dữ liệu bên cạnh. Thời gian có thể thay đổi theo máy và tải hệ thống; không dùng số thời gian lưu sẵn như số vừa đo trên máy khác.

Kết luận thực nghiệm: thông tin quá khứ có ích, nhưng chưa chứng minh phần thứ tự tốt hơn trung bình/histogram hoặc xáo thứ tự. Cập nhật cộng dồn thống kê cho xác suất giống hệt đối chứng **V7 giữ cụm**, CPU cập nhật giảm 98,43% / 98,21% trên hai mục tiêu. Đó không phải mức tăng tốc toàn hệ thống, không phải độ chính xác vượt V7 xây lại cả cụm, và phép cộng thống kê đủ không phải một thuật toán mới.

## Giao diện mô hình dùng tiếp được

`online_v7.py` cung cấp `OnlineV7(fitted_model, seed, target, last_training_recording)` với target `occupancy` hoặc `new_event`. `fitted_model` phải đã được khởi tạo bằng đúng dữ liệu được phép và đúng mục tiêu tương ứng. Không tự chuyển một bộ giải mã occupancy thành bộ giải mã sự kiện bằng đổi tên target.

- `predict(observations, horizon=16)`: chỉ đọc `id`, `histogram`, `current`, `duration`. Histogram phải là graphlet nhân quả của phần clip đã đến. Đầu ra ghi xác suất, cụm, phiên bản, mốc lượt huấn luyện và chân trời. Hàm này không tự trích đặc trưng từ video.
- `update_completed_recording(samples, recording=None)`: gọi **sau khi đã dự báo xong toàn bộ lượt**; mỗi mẫu có `recording` cùng định danh lượt và `targets` của phần tương lai đã hoàn tất. Chọn tối đa 16 cửa sổ mỗi lượt bằng cùng chính sách xác định; sau 5 lượt, gán cụm phần mới và cộng bảng thống kê. Bộ chờ tối đa 80 cửa sổ. Truyền `recording` khi lượt không có cửa sổ đủ điều kiện. Hàm từ chối trộn lượt, trùng lượt và thứ tự lượt không tăng theo mã nguồn đã sắp xếp thời gian.
- `snapshot(path)` / `OnlineV7.restore_trusted(path)`: giữ cả bộ chờ, bộ đếm và mốc đã học để chạy tiếp giữa đợt. Chỉ nạp snapshot nội bộ đáng tin cậy. Khác các `model.pkl` của benchmark đầu, đây là checkpoint của toàn giao diện cập nhật.

Kiểm tra trên dữ liệu Leeds thật bao gồm lưu sau 3 lượt rồi học tiếp 2 lượt, đối chiếu với chạy liền mạch và tính lại giải mã từ lịch sử, thay nhãn/tương lai không làm đổi dự báo, từ chối lượt sai và xử lý đợt không có dữ liệu hợp lệ. Bộ mã hóa và từ vựng vẫn cố định, nên mô hình này chưa tự phát hiện cụm hành vi mới.

## Báo cáo, nguồn và kiểm tra bàn giao

- Báo cáo: `../archive/progress-reports/10_HUONG_SAU_V8/BAO_CAO_HUONG_SAU_V8.md`; bản tương tác ở `report-app` cùng thư mục.
- `PRIOR_ART.md`: đối chiếu tài liệu, phần kế thừa và giới hạn tính mới.
- `outputs/v1/results.csv`, `comparisons.csv`, `stratified.csv`, `recording_metrics.json`: kết quả hai chân trời, các lát cắt và dữ liệu theo lượt.
- Các `evaluation.json` của ba đợt sau: kết quả từng mục tiêu, mức quên, thời gian và kiểm chứng; `summary.json`/nhật ký từng lần chạy giữ kết quả từng seed.
- `delivery_manifest.json`: mã kiểm tra của nguồn và kết quả bàn giao, xác minh các mã nghiên cứu đã khóa/V8 cũ vẫn nguyên vẹn; không thay cho registration trước benchmark.
- Báo cáo không nhận RAM tiến trình benchmark là RAM mô hình. CAD-120 và robot vật lý chưa có kết quả đã kiểm chứng. Ngày 07/08/11 là các ngày dữ liệu tháng 4/2016; ngày tổng hợp báo cáo là tháng 10/2026.
