# Không dùng kết quả cũ này để kết luận nghiên cứu

Kiểm tra ngày 14/10/2026 xác nhận `run_sequence_study.py` đọc cả tệp `label.txt` làm nhãn: 402 giá trị gồm recording + tên hành vi, trong khi nhãn đúng ở dòng thứ hai có 11 lớp. Hai nhánh TF-IDF cũng khác công thức; n-gram xếp graphlet theo midpoint phụ thuộc thứ tự phá hòa; GRU không phù hợp yêu cầu không dùng mạng nơ-ron và kết quả đã lưu là null.

Giữ nguyên tệp cũ làm bằng chứng lịch sử, không sửa số điểm hoặc gọi chúng là kết quả của nghiên cứu mới. Mã/thực nghiệm thay thế: `D:/KLTN/research/2026-09-12_classical-sequence`. Bản sao kế hoạch và script cũ ở thư mục `archive` của nghiên cứu mới.
