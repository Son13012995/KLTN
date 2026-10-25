# Bộ báo cáo V7–2017 tối 11/10/2026

1. Trình chiếu `TRINH_BAY_V7_2017.pptx` (10 slide).
2. Gửi/đọc `BAO_CAO_V7_2017.pdf` (6 trang); bản Markdown chứa đường dẫn nguồn.
3. Mở `DEMO_QUAN_SAT.html` bằng Chrome hoặc Edge: file chạy ngoại tuyến, không cần cài đặt. Bấm “Ví dụ thành công” hoặc “Ví dụ thất bại”, đến mốc 50% rồi phát phần sau. Demo phát lại dự đoán đã lưu, không huấn luyện lại trong trình duyệt.
4. Nếu không mở được demo, dùng `DEMO_THANH_CONG.jpg`, `DEMO_THAT_BAI.jpg` và slide 8.
5. Tập trình bày theo `KICH_BAN_VA_QA.md`, khoảng 7–10 phút.

## Những con số phải nhớ

| Phép đo | Kết quả | Điều được phép kết luận |
| --- | --- | --- |
| V-measure trên 493 clip | V7–2017 0,68146; LDA 0,61921; PCA 0,68817 | Cao hơn LDA trong cùng phép đo; chưa cao nhất |
| V-measure ngày tiếp theo | Cố định 0,59215; cập nhật 0,58680 | Học lại được, nhưng cập nhật chưa làm điểm tăng |
| Độ phủ frame tương lai | V7 54,4%; vùng hiện tại 69,9% | Có sử dụng đầu ra học được; chưa chứng minh lợi ích robot |
| Kiểm chứng | 175 mô hình; 17.200 dự đoán; tất cả kiểm tra bắt buộc đạt | Có bằng chứng có thể truy lại |

V-measure không phải tỷ lệ nhận dạng đúng. Điểm 0,69794 của V7 dùng QR là kết quả khác. Các phép đo là kiểm chứng hồi cứu tại cùng môi trường, không phải xác nhận trên người/môi trường mới.

## Đề nghị nói với cô

“Em đề nghị chốt phạm vi hệ thống và phần đóng góp thực nghiệm: học không nhãn, tự học lại theo lô và mô phỏng robot chọn vùng quan sát. Kết quả phân cụm cao hơn LDA trong điều kiện đã đo; cập nhật chưa làm điểm tăng và chính sách quan sát còn thua đối chứng vùng hiện tại. Em xin cô đánh giá phạm vi này có phù hợp yêu cầu khóa luận, và phần nào cần bổ sung.”

## Hồ sơ số liệu và tái chạy

`BANG_SO_LIEU` chứa số liệu từng seed/ngày, dự đoán từng clip và bảng trung bình ± độ lệch chuẩn. `robot_changed_summary.csv` tách 42 clip đổi vùng; nhóm này được xác định bằng kết quả hình học nửa sau để phân tích, không dùng làm tiêu chí chọn dữ liệu lúc dự đoán.

`KIEM_CHUNG` chứa cấu hình, nguồn, chia train/test, kết quả kiểm tra và tóm tắt số liệu. `MA_NGUON_NGHIEN_CUU.zip` chứa code nghiên cứu, không chứa dữ liệu gốc hay toàn bộ mô hình.

Code và toàn bộ mô hình/dự đoán đã lưu tại `D:/KLTN/v7_pre2018_validation`; dữ liệu nguồn tại `D:/KLTN/duckworth_reproduction`. Hướng dẫn trong `HUONG_DAN_TAI_CHAY.md` phải chạy từ thư mục code nghiên cứu, không phải thư mục báo cáo. Gói này chưa phải môi trường tái lập độc lập trên máy khác; phiên bản thư viện và đường dẫn nguồn được ghi trong registration.json.

Toàn bộ tài liệu cũ và dữ liệu nguồn được giữ nguyên. `DELIVERY_MANIFEST.json` lưu SHA-256 các file bàn giao; không dùng manifest như bằng chứng rằng giả thuyết nghiên cứu đã thành công.
