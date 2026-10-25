# Kịch bản báo cáo 7–10 phút và trả lời câu hỏi

## Mở đầu, khoảng 45 giây
Em đã hoàn thành chuỗi quan sát thật, học không nhãn, cập nhật theo lô và mô phỏng robot chọn vùng quan sát. Phiên bản báo cáo là V7-2017, thay QR bằng k-means để đáp ứng mốc kỹ thuật đã xuất bản trước 2018. Em xin chốt phạm vi và đóng góp theo bằng chứng, không nhận là thuật toán mới hoàn toàn.

## Phần phương pháp, khoảng 2 phút
Giải thích từng bước graphlet, TF-IDF, đồ thị, phân cụm. Số cụm 11 và bản đồ vật thể là thông tin đã có. Học không giám sát nghĩa là nhãn tên hành vi không vào fit, không có nghĩa toàn bộ tri thức đầu vào đều được tự tìm.

## Phần kết quả, khoảng 3 phút
V7-2017 đạt V-measure 0,68146 ± 0,00000. Chênh so với LDA là 0,06224. V-measure không phải accuracy. Bảng thứ hai đánh giá ngày tiếp theo, không đưa ngày test vào train. Robot cập nhật đúng vùng 55,2%, phủ 54,4%; đối chứng vùng hiện tại phủ 69,9%. Chưa có lợi ích so với đối chứng vùng hiện tại. Cập nhật chưa tăng độ phủ trung bình trong phép đo này.

## Demo, khoảng 2 phút
Mở DEMO_QUAN_SAT.html. Giữ seed 101. Phát một ca thành công và một ca thất bại; dừng tại mốc 50% để chỉ ra quyết định đã có trước khi xem phần sau. Chuyển giữa mô hình cố định/cập nhật và đối chứng vùng hiện tại. Đọc bảng toàn bộ 172 clip, không lấy clip minh họa thay benchmark.

## Cô hỏi: Phần nào là đóng góp của em?
Tái lập dữ liệu/biểu diễn, thay và đánh giá bộ phân nhóm trong cùng điều kiện, bổ sung giao thức theo thời gian và chính sách quan sát có đo lường, cùng bộ bằng chứng có thể chạy lại. Các thành phần thuật toán đều được ghi nguồn.

## Cô hỏi: Có mới hơn Duckworth không?
Em chưa chứng minh tính mới toàn cầu. Duckworth đã có cập nhật trực tuyến; Sridhar 2010 đã có quan hệ định tính cộng spectral clustering. Em không dùng những điểm đó làm tuyên bố khoảng trống chưa ai giải quyết.

## Cô hỏi: V7-2017 có tốt hơn V7 cũ không?
Đây là biến thể khác để tuân thủ mốc xuất bản. V7 cũ có 0,69794 V; biến thể mới có 0,68146 trung bình. Em giữ riêng cả hai, không đổi tên rồi dùng lại điểm.

## Cô hỏi: Có thực sự tự học không?
Có học mô hình từ dữ liệu không nhãn và tự học lại sau mỗi lô hoàn thành. Em đã kiểm tra fit/predict/update khi chặn đọc nhãn. Đây chưa phải tối ưu tăng dần từng frame, và mô hình thay đổi không đảm bảo điểm sẽ tăng.

## Cô hỏi: Robot dùng kết quả ở đâu?
Mẫu hành vi phần đầu quyết định vùng ưu tiên quan sát ở phần sau. Đầu ra là mã vùng và phân bố dự báo; chưa điều khiển robot vật lý. Chưa có lợi ích so với đối chứng vùng hiện tại.

## Cô hỏi: Vì sao biết điểm giữa clip?
Dữ liệu gốc đã phân đoạn thủ công; đây là giả định của thí nghiệm. Hệ thống chưa tự phân đoạn video liên tục. Kết luận chỉ áp dụng khi có các đoạn quan sát tương ứng.

## Chốt
Đề nghị chốt phạm vi hệ thống và kết quả thực nghiệm; giới hạn tuyên bố cải tiến theo từng phép đo. Nếu cô yêu cầu hiệu quả robot vượt đối chứng hiện tại hoặc tổng quát sang người/môi trường mới, phần đó cần bằng chứng bổ sung; không coi kết quả mô phỏng này là đã đáp ứng thay thế.
