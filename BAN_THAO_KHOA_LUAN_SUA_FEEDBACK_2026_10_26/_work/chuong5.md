# Chương 5 Kết luận

## 5.1 Tổng kết

Khóa luận nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người trong môi trường trong nhà, hướng đến mục tiêu tự động hóa và hỗ trợ chủ động trong các hệ thống nhà thông minh mà không phụ thuộc vào dữ liệu gán nhãn thủ công. Trên cơ sở kế thừa biểu diễn quan hệ không gian định tính (QSR) và cấu trúc đồ thị con (graphlet), khóa luận đã đề xuất khung phương pháp giải quyết hạn chế mất thông tin trình tự thời gian của cách tiếp cận cộng dồn truyền thống bằng cách chia mỗi đoạn quan sát thành ba phân đoạn thời gian tương đối (đầu, giữa, cuối) theo trung điểm khoảng xuất hiện.

Khung phương pháp đề xuất mang lại hai đóng góp cốt lõi:
1. **Phương pháp phân cụm phổ ba phân đoạn thời gian (TSSC)**: Khai thác trọng số TF-IDF phân đoạn và đồ thị tương đồng thích nghi cục bộ để tối ưu trực tiếp bài toán phân cụm cứng. Trên bộ dữ liệu 493 clip thuộc 11 lớp hành vi trong khu bếp của Đại học Leeds, TSSC đạt V-measure 0,71271 (ARI 0,51038, AMI 0,69795), vượt qua mốc công bố 0,71 trong nghiên cứu gốc của Duckworth và cải thiện vượt bậc so với mô hình Gibbs LDA cơ sở tái lập (0,61491).
2. **Mô hình chủ đề điều chuẩn đồ thị (TriG-LDA)**: Tích hợp cấu trúc đồ thị Laplacian vào hàm mục tiêu xác suất hậu nghiệm cực đại (MAP), tối ưu hóa bằng thuật toán generalized EM. TriG-LDA đạt V-measure 0,70806 (Completeness 0,75567), nâng cao chất lượng của họ mô hình chủ đề thêm 15,15% so với Gibbs LDA truyền thống, đồng thời cung cấp ma trận phân phối chủ đề–từ $\Phi$ để diễn giải chi tiết các vi thao tác đặc trưng cho từng nhóm hành vi.

Phân tích bóc tách thành phần đã kiểm chứng tính tối ưu của việc phân chia ba phân đoạn ($m = 3$) và khẳng định vai trò quyết định của cơ chế khởi tạo phổ đối với sự hội tụ của mô hình xác suất. Kết quả nghiên cứu cung cấp một giải pháp khả thi, có cơ sở toán học chặt chẽ để nhận diện và hiểu hành vi con người từ các cảm biến không gian trong môi trường sinh hoạt động.

## 5.2 Định hướng phát triển

Từ các kết quả đạt được, khóa luận xác định các hướng nghiên cứu mở rộng tiếp theo:

- **Mở rộng đánh giá sang nhiều không gian và đối tượng người dùng**: Thu nhận và kiểm chứng phương pháp trên các tập dữ liệu đa dạng hơn về cấu trúc phòng, cách bố trí thiết bị và thói quen sinh hoạt của nhiều người dùng khác nhau nhằm đánh giá tính bền vững của các biểu diễn không gian định tính.
- **Phát triển cơ chế phân đoạn thời gian thích nghi**: Thay vì chia cố định thành ba phân đoạn đều nhau theo chiều dài clip, nghiên cứu thuật toán tự động nhận biết các điểm chuyển tiếp trạng thái (change-point detection) để xác định ranh giới phân đoạn linh hoạt theo độ phức tạp của từng loại hành vi.
- **Xử lý luồng dữ liệu quan sát trực tuyến liên tục**: Tích hợp module tự động phát hiện ranh giới hành vi (online activity segmentation) trực tiếp từ luồng khung hình cảm biến của robot, cho phép phân nhóm và cập nhật phân phối hành vi theo thời gian thực mà không cần các đoạn video đã cắt sẵn.
- **Diễn giải ngữ nghĩa tự động phục vụ dịch vụ nhà thông minh**: Khai thác ma trận phân phối từ vựng $\Phi$ kết hợp với các mô hình ngôn ngữ lớn để tự động sinh bản mô tả hành vi bằng ngôn ngữ tự nhiên (ví dụ: "người dùng đang chuẩn bị bữa sáng"), làm cầu nối thông tin trực quan cho người sử dụng và hệ thống quản lý tòa nhà thông minh.
