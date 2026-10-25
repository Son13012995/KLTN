# Bàn giao đợt thực nghiệm tiếp nối V8

Hoàn thiện: 14/10/2026. Phạm vi là hoàn tất đợt đang làm để kiểm tra kết quả trước khi chọn hướng nghiên cứu tiếp theo.

## Tệp để đọc

- `BAO_CAO_HUONG_SAU_V8.html`: bản tương tác mở độc lập, có đầy đủ số liệu nhúng; không cần duy trì dịch vụ localhost.
- `BAO_CAO_HUONG_SAU_V8.md`: bản nội dung và bảng số liệu dạng văn bản, thuận tiện sửa hoặc đưa vào báo cáo cho cô.
- Trang xem trước: http://127.0.0.1:4182/?view=1 (dịch vụ chỉ lắng nghe trên máy này).
- Mã, cấu hình, dữ liệu dự báo, nhật ký và hướng dẫn chạy lại: `D:\KLTN\history_transition_study\README.md`.
- Mã kiểm tra bàn giao và môi trường: `D:\KLTN\history_transition_study\delivery_manifest.json`.

## Kết quả cần phân biệt

| Phương pháp | Brier tỷ lệ vùng H16 | Brier vật thể mới H16 |
|---|---:|---:|
| V7 xây lại cả cụm và giải mã, lịch sử tăng dần | 0.33989 | 0.30495 |
| V7 giữ cụm, tính lại giải mã từ lịch sử | 0.34087 | 0.30885 |
| V7 giữ cụm, cộng dồn thống kê mới | 0.34087 | 0.30885 |

Mỗi cột là một mục tiêu khác nhau; không dùng độ lớn giữa hai cột để kết luận cải thiện. Bản cộng dồn bằng bản giữ cụm tính lại giải mã trên 23.970 phân phối đã so, giảm CPU cập nhật 98,43% / 98,21% trong phép đo cặp. Nó chưa tốt hơn V7 xây lại cả cụm về Brier. Đây là tối ưu triển khai bằng toán học thống kê đã biết, chưa phải một thuật toán mới.

Thông tin quá khứ có ích trong các phép thử, nhưng thành phần giữ thứ tự chưa chứng minh được lợi ích riêng so với bỏ/xáo thứ tự. Kết quả Extra-Trees cũng chưa hỗ trợ tiếp tục tuyên bố tách trạng thái V8 là cải tiến thành công. Các mô hình dự báo vẫn có hạn chế lớn khi chuyển xác suất thành lựa chọn quan sát cho robot; báo cáo nêu rõ các mẫu số khác nhau.

## Kiểm tra đã hoàn tất

- Bốn nghiên cứu đã có kết quả cho năm seed 101–105; dự báo đã được chấm lại trong từng đợt, cùng mặt nạ mẫu trong từng mục tiêu.
- Bốn kiểm tra giao diện OnlineV7 đạt, gồm lưu giữa đợt rồi chạy tiếp, không đưa mục tiêu/nhãn vào suy luận, từ chối lượt sai và đợt rỗng.
- 185 mô hình của đợt tuyến tính/đối chứng đã nạp trong tiến trình kiểm tra riêng, xác suất audit khớp.
- 13 đối chiếu mã nguồn/cấu hình đã khóa đạt; mã V8 cũ, kết quả cũ, kê khai cache và tập chia không đổi. Kiểm tra bàn giao ban đầu trỏ nhầm kê khai cache sang kê khai tải dữ liệu; đã sửa đúng đường dẫn theo registration, không sửa tệp dữ liệu để ép khớp.
- Báo cáo có sáu bảng, 54 hàng kết quả; đã kiểm tra hàng/cột trên trang, nguồn định nghĩa và xem dữ liệu của bảng cập nhật. Bố cục 1024 px chứa đủ cột; màn hình hẹp có cuộn ngang hoạt động. Bản HTML độc lập xuất từ đúng gói đã kiểm tra, trạng thái nội dung `complete`.
- Đã kiểm tra hình ảnh đại diện, sửa định dạng nền bảng khi xuất ảnh, ghi ảnh xem trước và xác nhận không có lỗi console tại thời điểm kiểm tra. Chưa kiểm tra chức năng in thành PDF.

## Giới hạn kết luận

Leeds là đánh giá hồi cứu. Chưa có benchmark CAD-120 đã xác minh nguồn gốc, thử robot vật lý hoặc bằng chứng về thuật toán mới vượt các đối chứng. Dung lượng mô hình lưu trên đĩa không phải RAM tiến trình; mức giảm CPU chỉ áp dụng bước cập nhật được đo. Hoàn tất bàn giao đợt này không đồng nghĩa hoàn tất đóng góp phương pháp của khóa luận.
