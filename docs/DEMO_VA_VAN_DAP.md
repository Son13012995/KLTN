# Kịch bản demo và vấn đáp

Chạy tại gốc repository bằng Python 3.12 trong `.venv-thesis`.

1. `python src/run_thesis.py check`: chỉ môi trường và hash; chỉ ra manifest có 0 fit mới.
2. `python src/run_thesis.py scores`: chấm lại dự đoán lưu; phân biệt replay và huấn luyện.
3. `python src/run_thesis.py train --model tssc-controls --seed 501`: học mới Gibbs/TSSC/PAM trên toàn tập.
4. `python src/run_thesis.py train --model trig-lda --seed 501`: học mới TriG-LDA từ đặc trưng chuẩn bị sẵn; không gọi là xử lý lại dữ liệu thô.
5. Mở `fresh_runs.csv`, `fit.json` và `run_manifest.json`; giải thích seed, số fit và kết quả.

## Các điểm phải giải thích được

- Ranh giới clip và K=11 là đầu vào; nhãn hành vi chỉ phục vụ chấm điểm, không đi vào bước học.
- Dữ liệu dùng 14 tâm vật thể học tự động; vì sao khác 12 vật thể SOMa.
- Cách `memberships` và `phase_row` mã hóa vị trí thời gian, xử lý biên clip.
- Vì sao mã dùng `log1p(count)`, cách lọc df và chuẩn hóa biểu diễn.
- Cách đồ thị tự hiệu chỉnh được dựng; thư viện làm gì trong phân cụm phổ.
- Khởi tạo Theta, Phi, bước EM và điều kiện dừng TriG-LDA.
- TSSC cho nhãn cụm; TriG-LDA bổ sung phân phối chủ đề.
- V-measure khác accuracy; đánh giá toàn tập chưa chứng minh tổng quát hóa.
- 0,63 trên 487 clip có ngưỡng của Duckworth khác đối chứng Gibbs tái lập 493 clip.

Luyện sửa nhỏ trên nhánh/bản thử: xuất thêm metadata nguồn, kiểm tra seed sai, đổi seed qua CLI. Sau mỗi thay đổi, chạy kiểm tra và giải thích tác động. Kết quả lưu/video dự phòng phải được giới thiệu đúng là bản ghi trước.
