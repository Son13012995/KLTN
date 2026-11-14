# Khảo sát riêng khả năng chuyển ngày của histogram

Nhánh này giữ lại 47 cấu hình histogram, 2.510 mô hình, đánh giá tách ngày và lựa chọn vòng trong. Không dùng nó thay thế nhiệm vụ giữ ba phân đoạn và nâng cả V toàn tập/V ngày.

Đối chứng Hellinger toàn clip đạt V ngày 0,67012; Hellinger + ba đoạn mềm từ vòng trước đạt 0,67326. Cấu hình `transfer_average_day` đạt 0,68413, nhưng chênh lệch so với 0,67326 có khoảng bootstrap 95% [-0,02866; +0,04557], chưa xác nhận cải thiện. Hai chính sách chọn vòng trong chỉ đạt 0,63965 và 0,64730.

Kết quả, dự đoán và kiểm tra 2.510 mô hình/448.630 lần gán ở `outputs/v1`; nguồn/giao thức có hash đóng băng. Các thay đổi gồm Hellinger, ngưỡng df, cân bằng ngày, IDF ngày, khoảng cách histogram, cách gán và các bộ phân cụm cổ điển. Mỗi fit chỉ dùng các ngày train, nhãn hành vi chỉ dùng đánh giá/lựa chọn vòng trong.

Nghiên cứu tiếp tục đúng mục tiêu ba đoạn tại [research/2026-10-11_hybrid-phase3](../research/2026-10-11_hybrid-phase3/README.md). Kết luận dùng cho khóa luận ở [báo cáo 14](../archive/progress-reports/14_BA_DOAN_KET_HOP_TACH_NGAY_2026_10_18.md).
