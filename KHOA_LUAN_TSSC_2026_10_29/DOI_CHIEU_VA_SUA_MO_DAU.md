# Đối chiếu và chỉnh sửa phần mở đầu

Ngày chỉnh sửa: 29/10/2026.

Đã đọc trực tiếp hai bản Word người dùng chỉ định và hai tài liệu yêu cầu được dẫn ở cuối báo cáo. File mang tên TriG-LDA đã chứa những chỉnh sửa theo hướng TSSC của người dùng; việc đối chiếu dưới đây là giữa hai phiên bản văn bản thực tế.

## Kết quả đối chiếu

Lần chuyển trọng tâm trước đã làm rõ vai trò TSSC, sửa các giới hạn của kết luận và giữ điều kiện đầu vào. Tuy nhiên, phần tóm tắt và mở đầu bị nghiêng về mô tả kỹ thuật. Động cơ xây dựng dịch vụ ít phụ thuộc vào kịch bản thủ công và lý do chọn học không giám sát trong môi trường biến đổi vì thế kém nổi bật. Mục tiêu học, mục tiêu đánh giá và vị trí của bộ học trong toàn hệ thống cũng chưa được tách rõ.

| Nội dung trong hai file yêu cầu | Bản mang tên TriG-LDA | Bản TSSC ngày 28/10 | Cách xử lý ở bản mới |
|---|---|---|---|
| Đi từ dịch vụ thực tế đến bài toán | Nêu trực tiếp nhu cầu hỗ trợ người dùng mà không phải định nghĩa mọi kịch bản | Rút thành nhu cầu tổng hợp cách sử dụng không gian và thiết bị | Khôi phục động cơ dịch vụ ở tóm tắt và 1.1.1; giải thích vì sao dữ liệu cảm biến cần được tổ chức thành các mẫu tương tác |
| Có kịch bản cụ thể | Có dịch vụ tổng hợp hoạt động trong khu bếp | Kịch bản và Hình 1.1 vẫn được giữ | Viết rõ người dùng cần xem gì, thành phần phân tích cung cấp gì và phần nào mới là kịch bản ứng dụng |
| Có giám sát và không giám sát trong môi trường động | Nhấn mạnh biến thiên thói quen và chi phí nhãn, nhưng có câu suy rộng về tự thích nghi | Giữ so sánh hai hướng nhưng làm yếu động cơ lựa chọn | Nối biến thiên người dùng, cách thao tác và bố trí với công sức chú giải; chỉ rõ lợi ích và chi phí của đầu ra chưa có tên hành vi |
| Động cơ kỹ thuật dẫn đến phương pháp | Có thời gian, đồ thị và LDA, nhưng nhiều chi tiết và kết quả chen vào giới thiệu | TSSC được đặt đúng vị trí chính | Đặt câu hỏi về vị trí xuất hiện graphlet trước khi giới thiệu TSSC; phân biệt khảo sát số đoạn với đối sánh toàn phương pháp |
| Đầu vào, đầu ra, mục tiêu | Có các thành phần nhưng lỗi ký hiệu và dùng “độ chính xác” chung | Ký hiệu đúng; mục tiêu chủ yếu là mức phù hợp nhãn | Tách đầu vào, đầu ra, mục tiêu học và mục tiêu đánh giá ở 1.2.1; V-measure không phải hàm mất mát cập nhật tham số |
| Hạ tầng, giả định, phạm vi | Có RGB-D, CPU, clip và K, nhưng lẫn tuyên bố tự học hoàn toàn | Giới hạn đầu vào được nêu chính xác hơn | Gom thành phạm vi của bộ học trên dữ liệu đã xử lý; nêu rõ clip và K có trước, ngữ cảnh vật thể học tự động, đánh giá ngoại tuyến trong một không gian |
| Độ dài tóm tắt và từ khóa | 414 từ, 6 từ khóa | 284 từ, 6 từ khóa | Tóm tắt mới 286 từ, 5 từ khóa; thay nội dung để phục hồi động cơ, không nối dài phần cũ |

## Mạch lập luận của bản đã sửa

1. Nhà thông minh cần học các mẫu sử dụng không gian và thiết bị để giảm phụ thuộc vào việc mô tả thủ công từng kịch bản.
2. Khi thói quen và cách thực hiện thay đổi, việc chuẩn bị nhãn và duy trì luật trở thành một khó khăn của dịch vụ.
3. Khóa luận thu hẹp nhu cầu đó thành bài toán học nhóm clip tương tác người–vật thể, trên hạ tầng dữ liệu RGB-D và vị trí robot đã có.
4. Biểu đồ graphlet toàn clip lược bỏ vị trí xuất hiện tương đối, dù vẫn giữ thông tin thời gian cục bộ bên trong graphlet. Đây là điểm kỹ thuật cần khảo sát.
5. TSSC là phương pháp chính để học phân hoạch từ biểu diễn thời gian; TriG-LDA cung cấp nhánh chủ đề bổ sung trên cùng tập clip.
6. Phát biểu bài toán chỉ rõ đầu vào, đầu ra, mục tiêu học và cách đánh giá; giả định và phạm vi xác định ranh giới của kết luận.

## Những phát biểu được giới hạn lại

Động cơ giảm cấu hình kịch bản không được chuyển thành khẳng định hệ thống đã tự động toàn bộ. Thực nghiệm không học lại bộ cảm nhận từ ảnh thô; ranh giới clip, số cụm và các quy tắc mã hóa vẫn là điều kiện đầu vào. Việc học không dùng nhãn hành vi được phân biệt với sử dụng nhãn để đánh giá và đối chiếu cấu hình trên cùng tập quan sát.

Học không giám sát giảm yêu cầu nhãn trong bước học, nhưng không tự bảo đảm thích nghi trực tuyến hay khớp các lớp hành vi đã đặt tên. Bản sửa không phục hồi các câu “loại bỏ hoàn toàn chi phí gán nhãn”, “tự động thích nghi từ quan sát mới” hoặc xem học có giám sát là một chặn trên đã được đo.

Phạm vi hiện hành chỉ trình bày đánh giá toàn tập. Việc chuyển môi trường, tự phân đoạn luồng liên tục, tự chọn số cụm, gán tên hành vi và điều khiển thiết bị chưa được kiểm chứng. Các điều kiện này được đặt cạnh phát biểu bài toán, để người đọc hiểu bộ học giải quyết phần nào của dịch vụ.

Mốc Duckworth 0,63 tiếp tục là tham chiếu cho nhánh vật thể tự động trên 487 clip có ngưỡng chấp nhận. Đối chứng trực tiếp vẫn là Gibbs LDA tái lập trên 493 clip. Các số liệu và cách đối sánh của Chương 4 được giữ nguyên.

## Thống nhất thuật ngữ

| Thuật ngữ | Cách dùng trong phần sửa |
|---|---|
| TSSC | Temporal-Segment Spectral Clustering; phương pháp phân cụm phổ ba phân đoạn thời gian, đầu ra chính |
| TriG-LDA | Nhánh mô hình chủ đề bổ sung trên cùng tập clip; không mặc định diễn giải đúng các cụm cuối của TSSC |
| Tự học không giám sát | Không dùng nhãn hành vi trong bước học biểu diễn và nhóm; vẫn có điều kiện đầu vào và cấu hình |
| Môi trường biến đổi | Động cơ ứng dụng; chưa phải kết quả kiểm chứng khả năng thích nghi trực tuyến |
| V-measure | Thước đo mức phù hợp với lớp tham chiếu, không phải accuracy hay hàm mất mát có giám sát |

## Phạm vi chỉnh sửa và cách áp dụng nature-polishing

Đã thay phần tóm tắt, từ khóa và các mục 1.1.1, 1.1.2, 1.1.4, 1.1.5, 1.2.1–1.2.4. Mục 1.1.3, 1.3 và nội dung Chương 2–5 được giữ nguyên. Chương 1 tăng từ 2.592 lên 3.136 đơn vị tách bằng khoảng trắng để trình bày đủ động cơ, phát biểu bài toán và phạm vi. Đây là lượt sửa cấu trúc lập luận có chủ đích, không chỉ thay từ.

Áp dụng nature-polishing bằng cách đưa nhu cầu ứng dụng lên trước chi tiết thuật toán, tách mỗi đoạn theo một chức năng và đặt giới hạn gần khẳng định tương ứng. Những đoạn cũ trùng chức năng được thay thế. Số liệu chính được giữ trong tóm tắt và Chương 4; phần đóng góp ở Chương 1 mô tả công việc, không lặp bảng kết quả. Định dạng của trường và yêu cầu tóm tắt 250–300 từ là chuẩn trình bày.

Bản Word được lưu thành phiên bản mới ngày 29/10. Hai file người dùng cung cấp được giữ nguyên. Lượt này không chạy lại thực nghiệm và không chỉnh hồ sơ dự đoán đã lưu.

## Kiểm tra bản xuất

Bản Word cuối có 57 trang. Tóm tắt nằm gọn trên một trang; Chương 1 nằm ở các trang in 10–16. Đã mở và kiểm tra trực quan toàn bộ 57 trang sau khi xuất. Không phát hiện lỗi tràn lề, mất ký hiệu hoặc bảng bị cắt. Toàn bộ 102 đích trong mục lục và danh sách hình, bảng khớp số trang thực tế. Các công thức tiếp tục là đối tượng toán học Word có thể chỉnh sửa.

Đã rà soát độc lập mạch lập luận theo hai file yêu cầu. Ba điểm phát hiện thêm đã được sửa: nêu rõ nguồn dữ liệu Leeds trong tóm tắt; phân biệt tác dụng của khảo sát số đoạn với đối sánh Gibbs; tránh mô tả TriG-LDA như phép diễn giải trực tiếp các cụm TSSC khi hai nhánh có thể cho phân hoạch khác nhau.

## Tài liệu đối chiếu

- [Yêu cầu chi tiết](<C:/KLTN/KLTN/Part 3/yeucauchitiet.md>).
- [Yêu cầu bổ sung](<C:/KLTN/KLTN/Part 3/yeucaubosung.md>).
- [Bản mang tên TriG-LDA](C:/KLTN/KLTN/BAN_THAO_KHOA_LUAN_SUA_FEEDBACK_2026_10_26/KHOA_LUAN_TRIG_LDA_SUA_FEEDBACK.docx).
- [Bản TSSC ngày 28/10](C:/KLTN/KLTN/KHOA_LUAN_TSSC_2026_10_28/KHOA_LUAN_TSSC_BAN_SUA.docx).
