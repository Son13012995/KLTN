# Chương 2 Các nghiên cứu liên quan

Chương này khảo sát cách sử dụng thông tin thời gian và cấu trúc dữ liệu trong phân tích hành vi, sau đó thu hẹp vào QSR, graphlet và LDA phù hợp với dữ liệu đã có. Sáu công trình giai đoạn 2021–2025 cung cấp bối cảnh nghiên cứu gần đây; Duckworth 2017 là nghiên cứu cơ sở được kế thừa và đối sánh. Việc khảo sát phân biệt rõ phân đoạn khung hình, học biểu diễn tư thế và phân cụm clip vì các hướng này không giải quyết cùng một bài toán.

## 2.1 Tổng quan phân tích hành vi trong nhà

### 2.1.1 Các bài toán và mức đầu ra

Đối với một tập quan sát trong nhà, câu hỏi “con người đang làm gì” cần được cụ thể hóa trước khi lựa chọn mô hình. Khi ranh giới một lần thực hiện hành vi đã biết, nhận dạng clip tìm tên lớp cho toàn bộ đoạn. Khi ranh giới chưa biết, phân đoạn cần xác định cả vị trí chuyển tiếp và nhãn hoặc mã nhóm ở từng bước. Phân cụm clip lại tìm các nhóm quan sát có cấu trúc tương đồng, trong đó số hiệu nhóm không tự mang ý nghĩa như “đun nước” hay “in tài liệu”. Những khác biệt này quyết định dữ liệu đầu vào, cách sử dụng nhãn và tiêu chí đánh giá.

Khóa luận làm việc với clip đã được phân đoạn trong bộ dữ liệu nguồn. Bộ học nhận biểu diễn của từng clip, suy ra phân phối chủ đề và lấy chủ đề trội làm mã cụm. Nhãn hành vi được dùng sau quá trình học để đánh giá mức tương ứng giữa phân hoạch và lớp tham chiếu. Như vậy, việc không dùng nhãn trong hàm mục tiêu học vẫn đi cùng một bước đánh giá bằng nhãn. Nếu sử dụng nhãn validation để chọn cấu hình, bước lựa chọn đó phải được công bố riêng.

Bảng 2.1 Phân biệt các bài toán trong phân tích hành vi

| Bài toán | Đơn vị và đầu ra | Vai trò của nhãn | Chỉ số phù hợp |
|---|---|---|---|
| Nhận dạng clip | Clip đã cắt → tên lớp | Thường dùng khi học bộ phân loại | Accuracy, macro F1 |
| Phân cụm clip | Clip đã cắt → mã nhóm | Không dùng khi fit; dùng để đánh giá ngoài | V-measure, ARI, AMI |
| Phân đoạn hành vi | Chuỗi dài → ranh giới và nhóm theo thời gian | Phụ thuộc chế độ học | MoF, F1 theo đoạn, IoU |
| Dự báo | Lịch sử quan sát → trạng thái tiếp theo | Phụ thuộc bài toán và tín hiệu học | Log loss, Brier, sai số dự báo |
| Phát hiện bất thường | Quan sát → mức lệch khỏi quy luật | Có thể dùng dữ liệu bình thường hoặc nhãn sự kiện | Precision, recall và độ trễ |

Bảng 2.1 xác định giới hạn đối sánh: MoF của phân đoạn không thể so trực tiếp với V-measure của phân cụm clip. Chương này đối chiếu các nghiên cứu về thiết kế; bảng điểm ở Chương 4 chỉ dùng những mô hình chạy trên giao thức chung, với cùng đơn vị chấm và tập mẫu.

### 2.1.2 Các nhóm dữ liệu và biểu diễn

Ảnh RGB giữ hình dáng, màu sắc và bối cảnh, trong khi thông tin độ sâu bổ sung quan hệ hình học. Tuy nhiên, để dùng dữ liệu ảnh cho phân nhóm hành vi, cần xác định đặc trưng phù hợp và xem xét ảnh hưởng của góc nhìn, che khuất cùng nền cảnh. Chuỗi skeleton biểu diễn cơ thể bằng các khớp, giúp mô tả chuyển động trực tiếp hơn ở cấp hình học, nhưng bản thân tư thế chưa nhất thiết phân biệt được hai thao tác tương tự thực hiện với hai đồ vật khác nhau. Điều này gợi ý xem ngữ cảnh tương tác là một phần của đầu vào thay vì chỉ nhìn chuyển động độc lập.

Cảm biến môi trường ghi nhận sự kiện thay đổi trạng thái tại vị trí lắp đặt; cảm biến đeo ghi tín hiệu gắn với người mang thiết bị. Chuyển một thuật toán giữa những đầu vào này đòi hỏi xây dựng lại biểu diễn. Tên gọi chung “hành vi trong nhà” chưa đủ để xem các bộ dữ liệu là tương đương.

Trong phạm vi khóa luận, bộ dữ liệu đã cung cấp tọa độ tư thế, vị trí robot và thông tin vật thể. QSR được dùng để chuyển các đại lượng hình học thành quan hệ định tính; graphlet tổng hợp những quan hệ này thành từ vựng mô tả hoạt động. Lựa chọn ấy giữ được mối liên hệ với đối tượng tương tác và cho phép truy ngược một số từ đặc trưng về cấu trúc quan sát. Đổi lại, lượng tử hóa có thể gộp các khác biệt hình học nhỏ, còn từ vựng graphlet có thể trở nên thưa. Đây là sự đánh đổi cần kiểm tra, không phải bằng chứng rằng biểu diễn định tính luôn tốt hơn đặc trưng học sâu.

### 2.1.3 Tiêu chí lựa chọn nghiên cứu để khảo sát

Phần khảo sát gần đây tập trung vào ba vấn đề trực tiếp liên quan đến thiết kế: đưa cấu trúc thời gian vào phân cụm, học biểu diễn từ quan sát người và xử lý hành vi biến đổi. TW-FINCH, phương pháp của Kumar và cộng sự, ASOT cùng CLOT đại diện cho các cơ chế thời gian ở mức khung hình. ActCLR bổ sung góc nhìn về học biểu diễn skeleton. Công trình của Chua và cộng sự giúp phân biệt tổng quát hóa sang dữ liệu mới với học tăng dần.

Cả sáu công trình đều chưa được chạy lại trên Leeds. Chúng giúp định vị các lựa chọn kỹ thuật và làm rõ giả định; chưa có căn cứ khẳng định việc tái lập toàn bộ đều phù hợp ngân sách hiện tại. Tài liệu cũ về QSR, LDA, điều chuẩn mạng và histogram thời gian thuộc nhóm nền tảng riêng.

## 2.2 Học cấu trúc và thông tin thời gian

### 2.2.1 Phân cụm có cấu trúc thời gian

TW-FINCH của Sarfraz và cộng sự xây dựng đồ thị láng giềng gần nhất giữa các khung hình, sử dụng đồng thời khoảng cách đặc trưng và chênh lệch vị trí thời gian đã chuẩn hóa theo chiều dài video. Các thành phần liên thông tạo phân hoạch, sau đó được xử lý theo phân cấp. Cơ chế này không cần một giai đoạn huấn luyện bộ phân đoạn trên video đích, nhưng vẫn nhận đặc trưng khung hình làm đầu vào. Bài báo đánh giá phân đoạn hành vi; số cụm và cách ghép cụm với lớp thuộc giao thức đánh giá của bài [@twfinch2021].

Điểm liên quan là vai trò của thời gian trong quan hệ tương đồng. Tuy nhiên, khoảng cách giữa khung hình trong cùng video khác với vị trí graphlet trong hai clip. TriG-LDA cần các phần đầu, giữa và cuối tương ứng giữa clip dài ngắn khác nhau; không chuyển nguyên thuật toán TW-FINCH thành bộ học chủ đề.

### 2.2.2 Học biểu diễn và phân đoạn không giám sát

Kumar và cộng sự kết hợp học biểu diễn với phân cụm trong cùng vòng tối ưu. Đặc trưng khung hình và các prototype tạo dự đoán; một bài toán temporal optimal transport tạo nhãn giả để học lại biểu diễn. Cơ chế vận chuyển có thành phần bảo toàn thứ tự thời gian. “Online clustering” ở đây chỉ việc xử lý từng mini-batch thay vì phải lưu đặc trưng toàn tập trước khi phân cụm. Vì thế, thuật ngữ này không đồng nghĩa hệ thống nhận biết hành vi nhân quả từ một dòng video chưa kết thúc [@kumar2022].

ASOT của Xu và Gould sử dụng vận chuyển tối ưu Gromov–Wasserstein không cân bằng để tạo phân đoạn nhất quán theo thời gian từ ma trận chi phí khung hình–lớp. Phương pháp không cần biết trước thứ tự hành vi của một video để đạt tính nhất quán đó. Đầu ra vận chuyển còn được dùng làm nhãn giả trong tự huấn luyện. Tính không cân bằng cho phép xử lý phân bố hành vi không đều; nó không có nghĩa loại bỏ mọi giả định cấu trúc khỏi quá trình học [@asot2024].

CLOT của Bueno-Benito và Dimiccoli mở rộng hướng này bằng tương tác giữa biểu diễn khung hình và biểu diễn đoạn. Kiến trúc giải các bài toán vận chuyển ở nhiều mức, sau đó dùng cross-attention giữa frame và segment để tinh chỉnh biểu diễn cùng nhãn giả. Mục tiêu là tận dụng phản hồi từ cấu trúc đoạn thay vì chỉ dựa vào phép gán từng khung hình. Bài báo được công bố tại ICCV 2025 và vẫn thuộc bài toán phân đoạn không giám sát, không phải mô hình chủ đề graphlet của clip [@clot2025].

Khóa luận chọn một vị trí can thiệp hẹp hơn các cơ chế trên: bổ sung vị trí tương đối vào từ vựng trước khi học chủ đề. Cách này giữ nguyên graphlet nguồn để đối chứng, nhưng ba phần thời gian không khôi phục toàn bộ thứ tự chi tiết và đầu ra theo clip không thay thế phân đoạn từng khung hình.

### 2.2.3 Tự giám sát trên skeleton

ActCLR của Lin, Zhang và Liu học biểu diễn skeleton bằng học tương phản. Phương pháp xác định actionlet, tức vùng cơ thể có thông tin chuyển động phân biệt, rồi áp dụng biến đổi dữ liệu và tổng hợp đặc trưng có xét sự khác nhau giữa vùng chuyển động và vùng còn lại. Trong đánh giá tuyến tính, bộ mã hóa đã học được giữ cố định, còn một bộ phân loại tuyến tính dùng để dự đoán lớp hành vi. Do đó, cần tách giai đoạn tiền huấn luyện không nhãn với giai đoạn đánh giá có nhãn [@actclr2023].

Đối sánh trực tiếp với ActCLR cần cùng tập clip, chia train/test, giới hạn sử dụng nhãn và đầu ra phân cụm tương ứng. Dự án chưa thực hiện các điều kiện đó. Các thử nghiệm tương phản trên histogram ở nhánh nội bộ là nghiên cứu riêng, không phải tái lập ActCLR hoặc bằng chứng phủ định học tương phản.

### 2.2.4 Môi trường động và học tăng dần

Chua và cộng sự nghiên cứu học tăng dần trong nhà thông minh bằng prediction by partial matching. Các chuỗi được mã hóa theo thời gian, vị trí và hoạt động; mô hình sử dụng ngữ cảnh để dự đoán và xem xét mẫu mới. Thực nghiệm dùng Aruba, MIT PlaceLab và van Kasteren, với các tập train, validation và test. Vì biểu diễn và thiết lập có thông tin hoạt động, không nên mô tả toàn bộ quy trình như phân cụm không nhãn từ dữ liệu cảm biến thô [@chua2022].

Khóa luận sử dụng một nghĩa hẹp hơn của khả năng xử lý dữ liệu mới: sau khi học trên các ngày train, mô hình giữ cố định từ vựng và tham số chủ đề để suy luận clip thuộc ngày giữ lại. Việc này đo khả năng chuyển ngày; nó không tạo thêm chủ đề, không phát hiện trôi dạt và không cập nhật kiến thức liên tục. Phân biệt này giúp đặt đúng kỳ vọng ứng dụng và xác định một hướng phát triển có thể kiểm chứng về sau.

Bảng 2.2 Tổng hợp các nghiên cứu gần đây và quan hệ với khóa luận

| Công trình | Đầu vào và mức xử lý | Cơ chế đáng chú ý | Khác với TriG-LDA | Chạy lại trên Leeds |
|---|---|---|---|---|
| TW-FINCH 2021 | Đặc trưng khung hình | Láng giềng có trọng số thời gian | Phân đoạn trong video | Chưa |
| Kumar và cộng sự 2022 | Đặc trưng khung hình | Nhãn giả và temporal optimal transport | Học biểu diễn cùng phân đoạn | Chưa |
| Chua và cộng sự 2022 | Chuỗi trong nhà thông minh | Ngữ cảnh và học tăng dần | Có cơ chế cập nhật kiến thức | Chưa |
| ActCLR 2023 | Chuỗi skeleton | Học tương phản theo actionlet | Đánh giá biểu diễn, có linear probe | Chưa |
| ASOT 2024 | Đặc trưng khung hình | Vận chuyển có nhất quán thời gian | Gán ở mức khung hình | Chưa |
| CLOT 2025 | Đặc trưng frame và segment | Tinh chỉnh qua nhiều mức vận chuyển | Học cấu trúc đoạn | Chưa |

Bảng 2.2 không xếp hạng hiệu quả. Nền tảng thực nghiệm của khóa luận cần cho phép giữ quan sát và giao thức đánh giá ổn định khi thay biểu diễn hoặc bộ học.

## 2.3 Nền tảng QSR graphlet và mô hình chủ đề

### 2.3.1 Quan hệ không gian định tính và graphlet

Trong quy trình kế thừa từ Duckworth, dữ liệu hình học được chuyển thành các quan hệ định tính giữa cơ thể, chuyển động và đồ vật. QDC mô tả khoảng cách định tính; QTC mô tả quan hệ chuyển động tương đối; TPCC sử dụng cấu hình các điểm để mô tả quan hệ định tính của tư thế. Chẳng hạn, thay vì lưu mọi giá trị khoảng cách bàn tay–vật thể trong biểu diễn cuối, một chuỗi có thể được chuyển thành các trạng thái định tính tương ứng. Đây là bước trừu tượng hóa quan sát, không phải gán nhãn hành vi [@duckworth2017].

Các quan hệ liên tiếp không đổi được tổ chức thành episode. Quan hệ thời gian giữa episode tạo một đồ thị khoảng, từ đó trích các cấu trúc cục bộ gọi là graphlet. Mỗi kiểu graphlet tương ứng một từ trong từ vựng. Histogram của clip đếm số lần xuất hiện các kiểu này. Một graphlet có thể chứa thông tin về thứ tự hoặc chồng lấn cục bộ; vì vậy, không thể nói biểu diễn nguồn hoàn toàn bỏ qua thời gian. Thông tin bị giảm ở bước histogram là vị trí và cách bố trí của các occurrence trong phạm vi toàn clip.

Thêm chỉ số phần thời gian có thể phân biệt các clip giống histogram nhưng khác bố trí occurrence. Ngược lại, ranh giới clip lệch hoặc tốc độ thực hiện thay đổi có thể khiến các quan sát tương tự rơi vào những phần khác nhau. Lợi ích của cách mã hóa mới vì thế phải được kiểm chứng.

### 2.3.2 LDA và vai trò của chủ đề ẩn

LDA biểu diễn một tài liệu như hỗn hợp các chủ đề, mỗi chủ đề là một phân phối trên từ vựng; các phân phối có prior Dirichlet [@blei2003]. Trong bài toán hiện tại, “tài liệu” là clip, “từ” là graphlet hoặc graphlet gắn phần thời gian. Ma trận Θ biểu diễn phân phối chủ đề của clip, còn Φ biểu diễn phân phối từ của chủ đề. Một clip có thể có khối lượng ở nhiều chủ đề, phù hợp với ý tưởng quan sát chứa nhiều thành phần tương tác. Tuy nhiên, chủ đề ẩn không tự đồng nhất với lớp hành vi do con người đặt tên.

Đầu ra xác suất cho phép kiểm tra tính hợp lệ, truy vết từ đặc trưng và biểu diễn clip mới trong cùng không gian chủ đề. Tuy nhiên, xác suất chủ đề chưa phải độ tin cậy đã hiệu chuẩn cho tên hành vi; likelihood cao hơn cũng không bảo đảm V-measure cao hơn.

Gibbs, suy luận biến phân và MAP là những cách tiếp cận suy luận khác nhau. Baseline trong dự án dùng nhánh Gibbs kế thừa, còn TriG-LDA tối ưu MAP bằng generalized EM. Khi thay bộ suy luận cùng với prior và biểu diễn, một phép so sánh giữa hai hệ thống chỉ cho biết hiệu quả tổng hợp. Muốn giải thích riêng tác dụng của thời gian, đồ thị hoặc khởi tạo, cần các cấu hình loại bỏ thành phần tương ứng ở Chương 4.

### 2.3.3 Điều chuẩn đồ thị và khởi tạo phổ

LapPLSI của Cai và cộng sự nghiên cứu mô hình chủ đề có xét cấu trúc manifold của tập tài liệu. Mei và cộng sự cũng đề xuất kết hợp mô hình chủ đề với điều chuẩn dựa trên mạng [@cai2008] [@mei2008]. Các công trình này là tiền lệ cho giả thuyết: hai đối tượng có liên kết mạnh nên có biểu diễn chủ đề gần nhau. Chúng không đồng nhất với LDA có prior Dirichlet và bộ giải MAP của khóa luận.

Đồ thị tương đồng giữa clip điều chỉnh Θ thông qua Laplacian. Nếu đồ thị nối mạnh hai nhóm hành vi khó phân biệt, điều chuẩn có thể củng cố sự gộp sai. Vì vậy, hệ số phạt bằng không là một đối chứng cần thiết; đồ thị không được coi là thành phần luôn có lợi.

Spectral Clustering còn được dùng để tạo trạng thái khởi đầu cho mô hình. Vai trò này khác với điều chuẩn: khởi tạo quyết định điểm xuất phát, trong khi điều chuẩn tiếp tục tác động trong các vòng tối ưu. Sau khởi tạo, Θ và Φ vẫn được cập nhật, nên cần kiểm tra nhãn cuối cùng thay vì lấy nhãn Spectral làm kết quả LDA. Khởi tạo phổ ở đây cũng không phải phương pháp spectral moments có bảo đảm ước lượng tham số LDA.

## 2.4 Nghiên cứu cơ sở và khoảng trống kỹ thuật

### 2.4.1 Căn cứ lựa chọn Duckworth làm nghiên cứu cơ sở

Duckworth được chọn dựa trên sự phù hợp đồng thời của biểu diễn, đầu ra, điều kiện thực nghiệm và khả năng kiểm chứng. Trước hết, quy trình mô tả quan hệ giữa người với vật thể từ quan sát robot phù hợp trực tiếp với dữ liệu Leeds đã có. Khóa luận có thể nghiên cứu bộ học trên những quan sát này mà không phải xây dựng thêm một bài toán chuyển đổi GPS thành hoạt động trong bếp hay giả lập một mạng cảm biến mới. Đây là lợi thế về mức độ kiểm soát thí nghiệm, không phải thứ hạng chất lượng giữa các miền dữ liệu.

Thứ hai, phân phối clip–chủ đề và chủ đề–từ phù hợp với mục tiêu kiểm tra prior, suy luận clip mới và điều chuẩn. Bộ phân cụm chỉ trả về mã nhóm vẫn hữu ích làm đối chứng nhưng không có cùng cấu trúc tham số. Việc chọn LDA không dựa trên khẳng định nó đạt điểm cao nhất trong luận án nguồn; LSA là một nhánh riêng.

Thứ ba, dữ liệu và mã tác giả cho phép truy vết cấu hình và tái lập gần đúng nhánh Gibbs. Hồ sơ vẫn giữ các sai khác về môi trường cũ, từ vựng và số clip được chấp nhận. Mốc nguồn kiểm tra được giúp phân biệt tác dụng của đề xuất với sai khác do nhập dữ liệu hoặc chuyển môi trường.

Về chi phí, hiện thực trên số đếm thưa cho phép tái sử dụng biểu diễn và thực hiện các bộ học bằng CPU. Cấu hình mới có thể giữ quan sát và graphlet, chỉ thay cách mã hóa vị trí hoặc cách tối ưu. Điều này phù hợp với mục tiêu tiến hành nhiều đối chứng trên máy hiện có. Tuy nhiên, trích QSR, tăng kích thước từ vựng, tính khoảng cách và tối ưu mô hình đều có chi phí riêng. Chưa có phép đo thống nhất với các mô hình sâu nên không kết luận Duckworth hoặc TriG-LDA tiết kiệm tổng thời gian và bộ nhớ hơn mọi hướng hiện đại.

Về tiềm năng cải tiến, occurrence còn đầu mút thời gian nhưng histogram chưa tận dụng vị trí tương đối. Mô hình chủ đề cũng cho phép thay khởi tạo và thêm ràng buộc tương đồng mà không phải thay hệ cảm nhận. Những khả năng này tạo giả thuyết nghiên cứu; mức tăng thực tế cần được xác nhận bằng đối chứng.

Bảng 2.3 So sánh phạm vi của ba tài liệu cơ sở được khảo sát

| Tài liệu | Đối tượng quan sát | Cơ chế và đầu ra chính | Quan hệ với nghiên cứu hiện tại |
|---|---|---|---|
| Duckworth 2017 | Tư thế, quỹ đạo, vật thể từ robot | QSR, graphlet và học cấu trúc hoạt động | Có dữ liệu gốc và nhánh Gibbs được tái lập gần đúng |
| Ye và cộng sự 2009 | Lịch sử vị trí GPS | Khai phá mẫu sống và chú giải thời gian | Khác đơn vị quan sát; cohort và giao thức nguồn chưa khớp hoàn toàn |
| Rashidi 2007 | Chuỗi sự kiện cảm biến trong nhà | Khai phá mẫu, mô hình thời gian và thích nghi | Có phân tích nguồn; chưa hiện thực và xác minh toàn bộ hệ trên dữ liệu gốc |

LP-Mine tập trung vào mẫu lặp trong lịch sử vị trí, với xử lý điểm dừng, chuỗi địa điểm và thông tin thời gian [@ye2009]. Rashidi nghiên cứu khai phá mẫu hành vi, mô hình phân cấp cùng cơ chế thích nghi từ phản hồi trong nhà thông minh [@rashidi2007]. Hai hướng này có ý nghĩa riêng, nhưng không cung cấp một phép đối sánh trực tiếp tương đương cho đầu vào graphlet của khóa luận. Việc chọn Duckworth là quyết định về bài toán và bằng chứng hiện có; dự án chưa thực hiện một cuộc thi ba phương pháp đầy đủ để kết luận phương pháp nào nhanh nhất hoặc chính xác nhất.

### 2.4.2 Quy trình cơ sở được tái lập

Quy trình cơ sở nhận dữ liệu tọa độ và thông tin vật thể đã được thu nhận, thực hiện các bước chuyển hệ tọa độ và xử lý quan sát theo nguồn, rồi trích QSR. Từ các episode và quan hệ khoảng, hệ thống tạo graphlet và histogram cho mỗi clip. Sau lọc từ vựng, Gibbs LDA học các chủ đề; phân phối chủ đề của từng clip được chuyển thành phân hoạch để đánh giá. Nhánh này kế thừa một phần cụ thể trong luận án Duckworth, không đại diện cho toàn bộ các hệ thống và thí nghiệm của luận án [@duckworth2017].

Thuật toán 2.1 Quy trình cơ sở ở mức khái niệm

1. Nhận các clip đã có ranh giới, quan sát tư thế và thông tin vật thể.
2. Áp dụng quy tắc tiền xử lý và chuyển hệ tọa độ của nguồn.
3. Tính chuỗi quan hệ định tính và các episode tương ứng.
4. Dựng đồ thị khoảng, trích graphlet và đếm theo từng clip.
5. Xây từ vựng từ tập train, áp dụng ngưỡng lọc đã định.
6. Học Gibbs LDA với số chủ đề và tham số được công bố.
7. Lấy chủ đề trội để tạo mã cụm; chỉ dùng nhãn tham chiếu ở bước đánh giá.

Với thí nghiệm chuyển ngày, cần bổ sung cách áp dụng một mô hình học từ ngày train sang clip giữ lại. Baseline `source_gibbs` trong giao thức đối sánh hiện tại dùng bộ chuyển nhãn 5 láng giềng gần nhất của dự án. Nó không phải phép suy luận posterior fold-in của LDA. Các biến thể Gibbs mới có phép fold-in riêng và được ghi bằng tên cấu hình khác. Phân biệt này cần thiết vì cùng từ “Gibbs” chưa bảo đảm hai mô hình dùng cùng cơ chế dự đoán.

Giao thức nguồn có từ chối clip dưới ngưỡng posterior khác giao thức chấm mọi clip. Các mốc 487, 486 và 493 mẫu được giải thích cùng cohort ở Chương 4; chênh lệch giữa điểm của các tập đó không được dùng làm mức cải tiến.

### 2.4.3 Những hạn chế cần kiểm chứng

Hạn chế thứ nhất là mất vị trí tương đối ở bước tổng hợp. Xét hai clip cùng chứa hai kiểu graphlet a và b. Nếu a tập trung ở đầu clip thứ nhất nhưng ở cuối clip thứ hai, histogram chỉ đếm số lần a và b có thể không phân biệt được hai cách bố trí. Mã hóa theo phần thời gian giải quyết một phần sự nhập nhằng này. Tuy nhiên, thứ tự giữa các occurrence trong cùng một phần vẫn bị nén, nên phương pháp mới cũng chỉ giữ một mức thông tin thời gian hữu hạn.

Hạn chế thứ hai là độ thưa và độ nhạy biểu diễn. Việc kết hợp quan hệ, vật thể và phần thời gian làm tăng số kiểu từ có thể xuất hiện. Một số từ chỉ xuất hiện trong ít clip; một số từ biến mất khi giữ riêng một ngày. Nếu từ vựng được học từ toàn bộ dữ liệu trước khi chia fold, đánh giá sẽ sử dụng thông tin test ngay ở bước tiền xử lý. Vì vậy, tính hữu ích của biểu diễn phải được xem cùng quy tắc train-only, mức lọc từ và ngân sách tham số.

Hạn chế thứ ba là khoảng cách giữa phân cụm toàn tập và áp dụng sang ngày mới. Khi học trên toàn bộ clip, mỗi quan sát tham gia hình thành cấu trúc chung. Khi giữ riêng một ngày, các clip đó phải được biểu diễn bằng từ vựng, chủ đề và cấu trúc train đã cố định. Điểm cao trong tình huống đầu không bảo đảm tình huống sau. Một thiết kế thuyết phục cần trình bày cả hai, đặc biệt khi số ngày ít và phân bố hành vi giữa ngày không cân bằng.

### 2.4.4 Định vị đề xuất và mức đóng góp

Biểu diễn histogram theo ô thời gian đã có tiền lệ trong nghiên cứu nhận dạng hành động, chẳng hạn công trình của Laptev và cộng sự [@laptev2008]. Điều chuẩn mạng và mô hình chủ đề cũng có nền tảng trước đó. Do đó, đóng góp của khóa luận được xác định ở tổ hợp cụ thể trên biểu diễn graphlet: kết hợp số đếm toàn clip với ba phần tương đối, học mô hình có prior Dirichlet và điều chuẩn đồ thị, rồi suy luận clip mới khi cố định tham số train.

Bảng 2.4 Thành phần kế thừa và phần được thiết kế kiểm chứng

| Thành phần | Vai trò trong khóa luận | Nội dung cần kiểm chứng |
|---|---|---|
| Dữ liệu tọa độ và quy trình QSR | Kế thừa nguồn | Nguồn gốc, cấu hình và tính nhất quán đầu vào |
| Graphlet và histogram | Biểu diễn cơ sở | Phần thông tin được giữ và bị nén |
| LDA và prior Dirichlet | Nền tảng mô hình chủ đề | Θ, Φ hợp lệ và thật sự được học |
| Chia phần thời gian | Thiết kế biểu diễn trên occurrence | Giá trị của vị trí tương đối và lựa chọn số phần |
| Khởi tạo Spectral và Laplacian | Các cơ chế có tiền lệ được kết hợp | Tác dụng riêng của khởi tạo và điều chuẩn |
| Suy luận clip mới | Thiết kế giữ train cố định | Không học từ test, không nối query với query |
| Đối chứng và tái lập | Bằng chứng thực nghiệm của dự án | Cùng cohort, cùng seed, công bố kết quả âm |

Thực nghiệm sẽ kiểm tra ba giả thuyết: giá trị của vị trí tương đối, vai trò của khởi tạo và đồ thị, và hiệu quả khi chuyển ngày. Mỗi giả thuyết có thể bị bác bỏ; sự hợp lý về thiết kế chưa chứng minh ưu thế thực nghiệm.

## 2.5 Tổng kết chương

Nền tảng Duckworth cho phép thay đổi có kiểm soát trên QSR và graphlet. Chương 3 đặc tả cách bổ sung vị trí tương đối và cấu trúc tương đồng vào mô hình chủ đề TriG-LDA; Chương 4 kiểm tra hiệu quả cùng giới hạn của thiết kế.
