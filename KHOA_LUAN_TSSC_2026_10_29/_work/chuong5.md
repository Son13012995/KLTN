# Chương 5 Kết luận

## 5.1 Tổng kết

Khóa luận nghiên cứu phân nhóm hành vi trong nhà từ quan sát người–vật thể, với bước học không sử dụng nhãn hành vi. Đóng góp chính là phương pháp phân cụm phổ ba phân đoạn thời gian TSSC: gán vị trí tương đối cho mỗi lần xuất hiện graphlet, biến đổi số đếm theo đoạn bằng TF-IDF và tìm phân hoạch trên đồ thị lân cận thích nghi cục bộ. Nhánh bổ sung TriG-LDA ghép số đếm toàn clip với ba đoạn và ước lượng phân phối chủ đề có điều chuẩn đồ thị. Hai đầu ra hỗ trợ tổ chức các đoạn quan sát thành nhóm và xem xét những mẫu quan hệ đặc trưng của từng nhóm.

Trên 493 clip thuộc 11 lớp hành vi của bộ dữ liệu khu bếp Leeds, TSSC đạt V-measure 0,71271, ARI 0,51038 và AMI 0,69795. So với Gibbs LDA cơ sở tái lập trên cùng tập clip, V-measure tăng 0,09780 điểm. Ba đoạn đạt V cao nhất trong dải số đoạn từ 1 đến 8 đã khảo sát. TriG-LDA đạt V-measure 0,70806 và tính đầy đủ 0,75567, đồng thời cung cấp các phân phối $\Theta,\Phi$ cho phân tích chủ đề. Ngữ cảnh vật thể trong thực nghiệm kế thừa các tâm cụm học tự động của dữ liệu nguồn, không dùng bộ vị trí SOMa chú giải thủ công. Mốc LDA 0,63 của nhánh vật thể tự động trong nghiên cứu Duckworth là tham chiếu tài liệu; so sánh trong cùng điều kiện được thực hiện với Gibbs LDA tái lập vì tập clip được chấm và quy tắc chấp nhận của tài liệu gốc khác thiết lập hiện tại.

Các kết quả hỗ trợ việc bổ sung vị trí thời gian vào biểu diễn graphlet trong phạm vi tập quan sát đã xét. Phân cụm không cần nhãn hành vi trong bước học, nhưng ranh giới clip, số cụm $K$ và thông tin vật thể vẫn là những điều kiện đầu vào. Dữ liệu hiện thuộc một không gian; các thao tác dùng chung vật thể có thể tạo biểu diễn gần nhau. Do đó, khả năng áp dụng sang những không gian và thói quen khác cần được kiểm chứng thêm, đồng thời ý nghĩa của cụm cần được đối chiếu với các quan sát đại diện.

## 5.2 Định hướng phát triển

Từ các kết quả đạt được, khóa luận xác định các hướng nghiên cứu mở rộng tiếp theo:

- **Kiểm chứng trên nhiều không gian và người sử dụng**: Bổ sung các tập quan sát khác về bố trí phòng, thiết bị và cách thực hiện hành vi. Giữ riêng các môi trường dùng để chọn cấu hình và các môi trường đánh giá để xác định mức phụ thuộc của biểu diễn vào bối cảnh vật thể.
- **Điều chỉnh phân đoạn theo cấu trúc hoạt động**: Đối chiếu ba đoạn cố định với cách chia theo điểm chuyển tiếp của quan hệ. Phép thử này giúp xác định khi nào vị trí tương đối đủ phân biệt và khi nào cần giữ chi tiết thứ tự trong từng clip.
- **Giảm phụ thuộc vào số cụm cho trước**: Khảo sát các tiêu chí cấu trúc đồ thị và độ ổn định của phân hoạch để lựa chọn $K$ mà không dựa vào số lớp tham chiếu. Kết quả cần được đánh giá đồng thời theo chất lượng phân cụm và khả năng giữ các nhóm hoạt động ít gặp.
- **Liên hệ chủ đề với quan sát để hỗ trợ diễn giải**: Truy ngược các graphword có xác suất cao trong $\Phi$ về quan hệ người–vật thể và các clip đại diện. Bản mô tả nhóm cần được kiểm tra bằng quan sát thực tế trước khi sử dụng trong dịch vụ tổng hợp hoạt động.
