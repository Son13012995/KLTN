# Chương 5 Kết luận

## 5.1 Tổng kết

### 5.1.1 Bài toán và giải pháp đã thực hiện

Khóa luận nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người trên tập quan sát đã được ghi nhận. Bài toán cụ thể là phân nhóm các clip có ranh giới dựa trên biểu diễn quan hệ người–vật thể, đồng thời suy luận phân phối chủ đề cho clip thuộc ngày giữ lại. Phạm vi này đặt trọng tâm vào biểu diễn và thuật toán học; không bao gồm việc xây dựng bộ phát hiện người từ video hoặc triển khai một hệ thống robot thực địa.

Từ nền tảng QSR, graphlet và mô hình chủ đề, khóa luận đặc tả TriG-LDA với bốn kênh số đếm: một kênh toàn clip và ba kênh vị trí thời gian tương đối. Nhánh TF-IDF độc lập cung cấp đồ thị tương đồng và khởi tạo Spectral. Các phân phối Θ và Φ tiếp tục được học bằng MAP với generalized EM và prior Dirichlet; phạt Laplacian khuyến khích sự nhất quán giữa những clip có quan hệ tương đồng. Khi xử lý clip mới, từ vựng, IDF, Φ và Θ của tập train được giữ cố định, chỉ suy ra phân phối của query bằng liên kết tới train.

Thiết kế tạo ra một cách kết hợp có thể kiểm tra từng thành phần. Vai trò của thời gian được giới hạn ở vị trí tương đối trong clip, vì graphlet nguồn đã chứa quan hệ thời gian cục bộ. Vai trò của đồ thị là một giả thiết độ trơn, không phải bảo đảm chất lượng phân cụm. Vai trò của LDA thể hiện ở các phân phối chủ đề thực và khả năng fold-in, thay vì việc chỉ đổi tên đầu ra của một thuật toán phân cụm khác. Những phân biệt này giúp xác định đúng phần kế thừa, phần phát triển và mức đóng góp của nghiên cứu.

### 5.1.2 Kết quả và mức đóng góp

Thực nghiệm được chạy mới từ đặc trưng đã chuẩn bị trên 493 clip của 210 recording, thuộc năm ngày và 11 nhãn tham chiếu. Lượt chạy phục vụ báo cáo gồm 1.730 lần fit với năm seed 501–505. Trong đó, 1.400 lần thuộc các mô hình chủ đề ở tập toàn bộ, các tập ngoài và tập trong; 90 lần thuộc ba đối chứng; 240 lần kiểm tra số đoạn bằng Spectral. Các dự đoán và mô hình được lưu, tính lại chỉ số và kiểm tra sự nhất quán của xác suất, chia tập và trace mục tiêu.

Với cùng năm seed và giao thức đánh giá, TriG-LDA đạt V toàn tập 0,70806 và V trung bình đều các ngày 0,61467. Đối chứng Gibbs nguồn đạt lần lượt 0,61491 và 0,56575. Chênh lệch quan sát được là +0,09315 và +0,04893. Kết quả cho thấy tổ hợp đã triển khai có thể cải thiện mức phù hợp giữa phân hoạch và nhãn tham chiếu so với nhánh nguồn trong thiết lập này. Vì hai hệ thống còn khác nhau về bộ suy luận, prior và biểu diễn, mức tăng không được quy hoàn toàn cho riêng ba đoạn thời gian.

Các đối chứng đồng thời xác định giới hạn của kết luận tích cực đó. Spectral ba đoạn có V toàn tập 0,71271, cao hơn TriG-LDA. PAM Hellinger với tâm L2 có V tách ngày 0,68942, cao hơn các MAP chính trong bảng đối sánh. Bỏ phạt đồ thị làm V toàn tập của MAP giảm xuống 0,65920 nhưng V tách ngày tăng lên 0,62425. Vì vậy, lợi ích của đồ thị phụ thuộc điều kiện đánh giá; kết quả chưa ủng hộ phát biểu rằng điều chuẩn luôn cải thiện khả năng chuyển ngày.

Quy trình lựa chọn cấu hình MAP bằng vòng trong đạt V ngoài trung bình 0,55938. Con số này thấp hơn điểm của một số cấu hình cố định và phải được báo như kết quả của chính quy trình lựa chọn. Nó cho thấy việc chọn cấu hình theo ngày validation có thể không chuyển ổn định tới ngày ngoài, nhất là khi chỉ có ít ngày với thành phần hành vi khác nhau. Các cấu hình tốt trên bảng hồi cứu chưa tạo thành bảo đảm cho một quy trình chọn mô hình trong môi trường mới.

Quét số đoạn trong pipeline Spectral cung cấp căn cứ thực nghiệm cho việc giữ ba đoạn như một lựa chọn thiết kế. Tuy nhiên, đó chưa phải phép quét tương ứng trong toàn bộ họ MAP. Các phép thay overlap, duration và khởi tạo cũng không tạo một hướng cải thiện đồng nhất. Đóng góp thực nghiệm của khóa luận vì thế nằm ở cả kết quả thuận lợi lẫn việc chỉ ra những điều kiện mà trực giác ban đầu chưa được xác nhận.

### 5.1.3 Những hạn chế còn lại

Hạn chế về dữ liệu là phạm vi một không gian, năm ngày và các clip đã phân đoạn. K được cho trước, bản đồ vật thể nguồn được dùng chung và dữ liệu đã được thăm dò qua nhiều hướng nghiên cứu. Nhãn không đi vào bước fit, nhưng được dùng khi đánh giá và ở bước chọn cấu hình vòng trong. Những điều kiện này cần được giữ khi diễn giải thuật ngữ không giám sát và mức tổng quát hóa của kết quả. Chạy lại với cùng seed và tái tạo đúng dự đoán xác nhận khả năng tái lập, không bổ sung một tập kiểm tra độc lập mới.

Hạn chế về tối ưu thể hiện qua 922 trong 1.280 lần fit MAP chưa đạt tiêu chí dừng trước ngân sách 600 vòng. Riêng TriG-LDA toàn tập đạt ngưỡng dừng ở vòng 580, nhưng nhiều fit giữ ngày còn chạm giới hạn. Do đó, kết quả được hiểu là hiệu quả dưới ngân sách đã công bố; không phải toàn bộ nghiệm hội tụ hoàn toàn hoặc tối ưu toàn cục. Việc tăng số vòng cũng cần được đánh giá riêng vì mục tiêu MAP và V-measure phản ánh hai yêu cầu khác nhau.

Hạn chế về biểu diễn được thể hiện rõ ở ngày 08/04. TriG-LDA gộp 25 clip của hai hành vi liên quan tới máy in vào cùng một topic và đạt V cả ngày 0,26001. Trường hợp này cho thấy một cấu trúc lân cận có thể giữ lại sự nhập nhằng thay vì khắc phục nó. Chẩn đoán theo nhóm hành vi giúp giải thích điểm trung bình, nhưng không được dùng để chỉnh tiếp cấu hình trên cùng ngày rồi xem đó là kiểm tra độc lập.

Cuối cùng, bản thực nghiệm xử lý clip đã hoàn tất từ đặc trưng được chuẩn bị trước. Hệ thống chưa tự phân đoạn luồng, đặt tên chủ đề, tiếp nhận phản hồi người dùng hay đo chi phí cảm nhận đầu cuối. Việc lưu và nạp mô hình, suy luận query và kiểm tra hash là điều kiện hỗ trợ triển khai, nhưng chưa đủ để khẳng định khả năng hoạt động thời gian thực hoặc học liên tục trên robot.

## 5.2 Định hướng phát triển

### 5.2.1 Kiểm tra trên dữ liệu độc lập

Ưu tiên tiếp theo là khóa giao thức trước khi đánh giá những ngày mới, người mới hoặc môi trường khác. Tập dữ liệu bổ sung cần giữ định danh recording và người tham gia nếu có, để tách rõ chuyển ngày với chuyển người. Một tập validation riêng có thể hỗ trợ lựa chọn cấu hình mà không tiếp tục sử dụng chính các ngày đã phân tích nhiều lần. Khi có thêm môi trường, cần kiểm tra cả sự thay đổi từ vựng, bản đồ vật thể và tỷ lệ occurrence không còn được biểu diễn sau lọc.

### 5.2.2 Kiểm tra thời gian trong cùng họ mô hình

Số đoạn, ranh giới và quy tắc phân bổ nên được kiểm tra trong chính bộ học MAP với ngân sách và prior được kiểm soát. Đối sánh cần tách ảnh hưởng của vị trí khỏi việc tăng số chiều hoặc tăng khối lượng token do ghép kênh. Có thể đặt các cấu hình trong một quy trình lựa chọn đã định trước, đánh giá đồng thời chất lượng toàn tập, chuyển ngày và độ thưa. Một thiết kế chia đoạn thích nghi chỉ nên được coi là cải tiến sau khi vượt đối chứng trên dữ liệu không dùng để chọn nó.

### 5.2.3 Hoàn thiện tối ưu và suy luận trên luồng

Về tối ưu, cần khảo sát tiêu chí dừng và ngân sách ở một tập đại diện đã chọn trước, báo cả đường mục tiêu lẫn chất lượng phân hoạch. Về hệ thống, muốn xử lý luồng chưa biết điểm kết thúc phải thay cơ chế ba đoạn tương đối hoặc bổ sung một bước phân đoạn. Mọi thay đổi như vậy tạo một bài toán mới, cần đánh giá tính nhân quả và độ trễ, thay vì dùng lại nguyên kết luận từ clip đã hoàn tất. Cơ chế cập nhật Φ khi xuất hiện dữ liệu mới cũng cần đo khả năng giữ kiến thức cũ và thích nghi, không chỉ thời gian cập nhật.

### 5.2.4 Giải thích chủ đề và đánh giá ứng dụng

Một hướng phát triển gần với kịch bản sử dụng là giải mã các graphword có trọng số lớn thành cấu trúc quan hệ dễ đọc, kết hợp xem lại những clip đại diện của mỗi topic. Phản hồi của người sử dụng có thể giúp phát hiện nhóm đang gộp nhiều hoạt động hoặc nhóm bị phân mảnh. Nếu sử dụng phản hồi để cập nhật mô hình, chế độ học cần được mô tả lại cho phù hợp, vì khi đó hệ thống không còn chỉ học từ dữ liệu không nhãn. Cuối cùng, một đánh giá ứng dụng cần đo thời gian và sai số của toàn luồng cảm nhận, mã hóa, suy luận và diễn giải, cùng lợi ích thực tế đối với người đọc nhật ký quan sát.
