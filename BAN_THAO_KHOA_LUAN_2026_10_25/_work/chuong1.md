# Chương 1 Giới thiệu

## 1.1 Đặt vấn đề

### 1.1.1 Bối cảnh phân tích hành vi trong nhà

Một tập quan sát về hoạt động trong nhà thường chứa nhiều lần con người thực hiện những thao tác tương tự: đi đến một vị trí, tương tác với đồ vật rồi rời đi. Khi số lần quan sát tăng, việc xem và gán tên thủ công cho từng đoạn trở nên tốn công. Bài toán đặt ra là khai thác cấu trúc lặp lại trong dữ liệu để tập hợp những đoạn quan sát có đặc điểm gần nhau. Kết quả phân nhóm có thể hỗ trợ người nghiên cứu xem lại dữ liệu, tìm các tình huống thường gặp và xác định những nhóm còn nhập nhằng trước khi xây dựng một ứng dụng nhận dạng cụ thể.

Khóa luận này nghiên cứu bài toán trên dữ liệu hành vi đã được ghi nhận và xử lý cảm nhận từ trước. Dữ liệu Leeds cung cấp các quan sát của robot trong một khu bếp và phòng sinh hoạt chung, bao gồm tư thế người ước lượng từ cảm biến độ sâu, vị trí robot và chú giải hoạt động [@leeds2016]. Khóa luận sử dụng những quan sát có sẵn đó để khảo sát cách biểu diễn và phân cụm clip. Việc thiết kế robot, phát hiện người từ ảnh hay triển khai mạng cảm biến không thuộc phần đóng góp thực hiện trong nghiên cứu này.

Cách tiếp cận không giám sát phù hợp với mục tiêu tìm cấu trúc mà không đưa tên hành vi vào quá trình học tham số. Tuy nhiên, một cụm thu được chỉ là một nhóm tương đồng theo biểu diễn và hàm mục tiêu đã chọn. Nó không tự có tên ngữ nghĩa, cũng không nhất thiết trùng với một lớp do con người chú giải. Do đó, cần phân biệt quá trình học không dùng nhãn với quá trình đánh giá dùng nhãn tham chiếu để đo mức phù hợp của phân hoạch. Trong khóa luận, thuật ngữ “tự học không giám sát” được hiểu theo nghĩa này; nó không hàm ý mô hình đã tự cập nhật liên tục hay tự phát hiện mọi hành vi mới.

### 1.1.2 Kịch bản sử dụng và ranh giới xử lý

Kịch bản hướng tới là một công cụ phân tích nhật ký quan sát trong không gian sinh hoạt chung. Người sử dụng có một tập clip đã hoàn tất, mỗi clip đi kèm chuỗi tọa độ tư thế và thông tin về vật thể. Công cụ chuyển chuỗi quan sát thành đặc trưng quan hệ, ước lượng phân phối chủ đề của clip và xếp clip vào nhóm có chủ đề trội tương ứng. Người sử dụng có thể xem các clip trong cùng nhóm để diễn giải hoạt động hoặc phát hiện trường hợp cần kiểm tra thêm. Việc gắn một tên như “sử dụng máy in” cho nhóm vẫn cần đối chiếu của con người.

Hình 1.1 mô tả luồng sử dụng này. Phần đầu vào cảm nhận được tiếp nhận từ bộ dữ liệu; phần nghiên cứu tập trung vào biểu diễn theo thời gian và học phân phối chủ đề. Một clip thuộc ngày chưa tham gia học được xử lý bằng các tham số đã học, thay vì bổ sung clip đó vào tập huấn luyện rồi phân cụm lại toàn bộ. Yêu cầu này tạo sự khác biệt giữa đánh giá phân cụm trên toàn tập và đánh giá khả năng gán nhóm cho ngày giữ lại.

[FIG:scenario]

Một hệ thống triển khai đầy đủ còn cần xác định điểm bắt đầu và kết thúc hành vi, xử lý mất quan sát, quản lý thay đổi bản đồ vật thể và có cơ chế tương tác với người sử dụng. Bản thực nghiệm hiện tại chưa giải quyết các chức năng đó. Kịch bản được sử dụng để xác định nhu cầu đối với đầu ra phân nhóm, còn bằng chứng của khóa luận đến từ đánh giá ngoại tuyến trên bộ dữ liệu công khai. Phân biệt này giúp kết quả thực nghiệm được hiểu ở đúng cấp độ thay vì đồng nhất một thuật toán phân cụm với một dịch vụ robot đã vận hành.

### 1.1.3 Những thách thức kỹ thuật

Thách thức thứ nhất là biểu diễn ngữ cảnh. Các chuyển động của tay hoặc thân người có thể giống nhau khi tương tác với những vật thể khác nhau. Nếu chỉ so sánh tọa độ chuyển động mà không giữ quan hệ với môi trường, những hoạt động có ý nghĩa khác nhau có thể bị gộp chung. Ngược lại, sử dụng trực tiếp toàn bộ tọa độ làm tăng sự phụ thuộc vào vị trí quan sát và nhiễu cảm nhận. Biểu diễn quan hệ không gian định tính là một cách trừu tượng hóa thông tin này, nhưng mức lượng tử hóa cũng quyết định những khác biệt nào được giữ lại.

Thách thức thứ hai nằm ở thông tin thời gian. Graphlet trong hệ thống nguồn đã mã hóa cấu trúc quan hệ không gian và thời gian cục bộ. Khi toàn bộ graphlet được cộng thành một histogram của clip, vị trí xuất hiện của chúng trong toàn clip không còn được thể hiện tường minh. Hai clip có những graphlet tương tự với số lần xuất hiện giống nhau vẫn có thể khác ở việc graphlet xuất hiện chủ yếu ở đầu hay cuối. Vấn đề cần kiểm tra là liệu bổ sung vị trí tương đối này có giúp phân nhóm mà vẫn duy trì một mô hình chủ đề xác suất hay không.

Thách thức thứ ba là độ thưa. Từ vựng graphlet có nhiều cấu trúc hiếm và số clip không lớn. Chia thêm các kênh thời gian làm tăng số chiều, đồng thời có thể giảm lượng bằng chứng trong từng cột. Một biểu diễn chi tiết hơn vì vậy chưa chắc có ích cho việc học. Cần lọc từ theo dữ liệu huấn luyện, dùng prior phù hợp và đánh giá số đoạn trong một giao thức xác định. Không thể suy từ trực giác “nhiều thông tin hơn” thành kết luận “phân cụm tốt hơn”.

Thách thức thứ tư là biến thiên giữa các ngày. Phân bố hành vi, độ dài clip và thành phần lớp có thể khác nhau. Mô hình có điểm phân cụm cao trên chính tập dùng để học chưa chắc gán tốt cho clip của ngày khác. Ngoài ra, nhiều clip có thể xuất phát từ cùng một recording, khiến chúng không phải các đơn vị độc lập hoàn toàn. Thiết kế đánh giá phải giữ nguyên cấu trúc ngày và recording, tránh đưa những quan sát liên quan chặt chẽ vào hai phía của cùng một phép chia.

Cuối cùng, tiêu chí tối ưu và tiêu chí đánh giá không trùng nhau. Mô hình chủ đề tối ưu độ phù hợp của dữ liệu cùng prior và điều chuẩn, trong khi V-measure so sánh phân hoạch với nhãn hành vi do con người cung cấp. Một bước tối ưu tăng mục tiêu MAP không bắt buộc tăng V-measure. Tương tự, cờ dừng do hết ngân sách không đồng nghĩa đã hội tụ. Hai vấn đề này cần được theo dõi riêng trong hiện thực và báo cáo kết quả.

### 1.1.4 Các chế độ học trong môi trường biến đổi

Học có giám sát sử dụng cặp dữ liệu và nhãn để học ánh xạ tới các lớp đã định nghĩa. Khi có đủ nhãn đại diện cho điều kiện sử dụng, đầu ra của mô hình có thể gắn trực tiếp với tên hành vi. Khó khăn phát sinh khi tập hành vi hoặc điều kiện quan sát thay đổi: dữ liệu mới có thể cần được chú giải và quy trình học phải được đánh giá lại. Học không giám sát giảm nhu cầu nhãn ở bước fit, nhưng chuyển trách nhiệm sang lựa chọn biểu diễn, xác định số nhóm và diễn giải cấu trúc học được.

Tự giám sát là một lựa chọn khác, trong đó tín hiệu huấn luyện được xây dựng từ chính dữ liệu. Chẳng hạn, mô hình có thể học biểu diễn skeleton bằng sự nhất quán giữa các phép biến đổi quan sát. Tuy nhiên, việc đánh giá biểu diễn bằng một bộ phân loại tuyến tính sử dụng nhãn vẫn là đánh giá có giám sát ở giai đoạn đó. Các kết quả như vậy không thể được thay trực tiếp cho điểm phân cụm clip của khóa luận. Bảng 1.1 làm rõ sự khác biệt ở cùng một số khía cạnh.

Bảng 1.1 So sánh các chế độ học đối với dữ liệu hành vi

| Khía cạnh | Có giám sát | Tự giám sát | Không giám sát |
|---|---|---|---|
| Tín hiệu khi học | Nhãn hành vi cung cấp | Nhiệm vụ tạo từ dữ liệu | Cấu trúc hoặc độ phù hợp của dữ liệu |
| Đầu ra trực tiếp | Điểm cho các lớp đã định nghĩa | Biểu diễn học được | Cụm hoặc biến ẩn |
| Diễn giải tên lớp | Gắn với bộ nhãn huấn luyện | Cần một bước đánh giá hay ánh xạ | Cần đối chiếu và diễn giải |
| Khi dữ liệu thay đổi | Có thể cần nhãn và học lại | Cần kiểm tra khả năng chuyển biểu diễn | Cần kiểm tra độ bền của cụm |
| Vai trò trong khóa luận | Nguồn nhãn chỉ dùng để đánh giá hoặc chọn cấu hình | Nhóm hướng tiếp cận khảo sát | Chế độ học của mô hình chính |

Ba cách dùng khái niệm thời gian cũng cần được phân biệt. Thứ nhất là thứ tự bên trong một clip; thứ hai là sự khác biệt giữa các ngày ghi hình; thứ ba là việc cập nhật tri thức khi một luồng mới tiếp tục xuất hiện. Khóa luận bổ sung biểu diễn cho trường hợp thứ nhất và đánh giá trường hợp thứ hai. Mô hình giữ cố định tham số huấn luyện khi suy luận ngày mới, nên chưa thực hiện cơ chế học liên tục của trường hợp thứ ba. Sự phân biệt này được duy trì trong cả tên các giao thức và diễn giải kết quả.

### 1.1.5 Động cơ và hướng tiếp cận

Nghiên cứu của Duckworth xây dựng một nền tảng phù hợp để khảo sát hành vi từ các quan hệ định tính và mô hình chủ đề trên quan sát robot [@duckworth2017]. Khóa luận chọn nhánh histogram graphlet và Gibbs LDA đã được tái lập trong dự án làm đối chứng trực tiếp. Điểm thuận lợi là dữ liệu trung gian, cấu trúc từ vựng và mô hình chủ đề có thể được kiểm tra riêng, cho phép sửa đổi biểu diễn mà không phải xây dựng lại một hệ cảm nhận mới. Lý do chọn nền tảng sẽ được phân tích sâu hơn ở Chương 2.

Phương pháp đề xuất mang tên TriG-LDA, viết đầy đủ là Three-Segment Graph-Regularized Latent Dirichlet Allocation. Mỗi clip được biểu diễn đồng thời bằng số đếm graphlet toàn clip và số đếm theo ba phần thời gian tương đối. Một nhánh TF-IDF tạo cấu trúc tương đồng giữa các clip, dùng cho khởi tạo Spectral và điều chuẩn đồ thị. Mô hình tiếp tục học phân phối clip–chủ đề và chủ đề–từ bằng ước lượng hậu nghiệm cực đại với generalized EM. Vì vậy, đầu ra cuối cùng là phân phối đã được tối ưu, không phải chỉ đổi tên một phân hoạch Spectral thành LDA.

Giả thuyết nghiên cứu là sự kết hợp này có thể tăng mức phù hợp giữa phân hoạch và nhãn hành vi trong một giao thức kiểm tra xác định. Giả thuyết không bao hàm việc đồ thị luôn có lợi, ba đoạn luôn tối ưu hoặc khởi tạo Spectral luôn giúp mọi bộ suy luận. Các thành phần được kiểm tra bằng những đối chứng tương ứng, trong đó có cả cấu hình bỏ đồ thị, khởi tạo ngẫu nhiên và các cách phân bổ occurrence qua ranh giới thời gian. Cách đặt vấn đề này tạo ra những câu hỏi có thể trả lời bằng thực nghiệm, kể cả khi câu trả lời không ủng hộ một phần của thiết kế.

## 1.2 Phát biểu bài toán và phạm vi nghiên cứu

### 1.2.1 Đầu vào và đầu ra

Đầu vào là một tập clip đã có ranh giới. Mỗi clip chứa chuỗi quan sát có thứ tự về tư thế người và các quan hệ cần thiết với robot, vật thể hoặc hệ tọa độ của môi trường. Sau bước mã hóa, clip được biểu diễn bằng các graphword cùng số đếm và khoảng xuất hiện. Metadata về ngày và recording phục vụ chia tập, còn nhãn hành vi tham chiếu được tách khỏi giao diện học mô hình.

Đầu ra huấn luyện gồm ma trận Θ chứa phân phối chủ đề của từng clip và ma trận Φ chứa phân phối từ của từng chủ đề. Mỗi hàng của hai ma trận không âm và có tổng bằng một. Mã cụm của clip được lấy bằng chủ đề có xác suất lớn nhất trong hàng tương ứng của Θ. Với clip mới, mô hình sử dụng từ vựng, bộ mã hóa và Φ đã học để suy ra một hàng Θ mới; các phân phối của tập huấn luyện được giữ cố định.

Mục tiêu tối ưu là hàm MAP kết hợp độ phù hợp số đếm, prior Dirichlet và phạt chênh lệch giữa các phân phối chủ đề trên đồ thị. Mục tiêu đánh giá là chất lượng phân cụm toàn tập và chất lượng gán nhóm khi giữ riêng một ngày. V-measure là chỉ số chính; ARI và AMI bổ sung góc nhìn có hiệu chỉnh theo mức phù hợp ngẫu nhiên. Cụm được học không có thứ tự tên cố định, do đó các chỉ số đánh giá cần bất biến khi hoán vị mã cụm.

### 1.2.2 Các giả định

Giả định đầu tiên là ranh giới clip và chiều dài toàn clip đã biết. Chia clip thành ba phần tương đối cần biết điểm kết thúc; một đoạn đang tiếp tục được ghi nhận chưa thể được xử lý theo đúng biểu diễn này mà không thay đổi quy tắc. Vì thế, đơn vị suy luận hiện tại là clip đã hoàn tất. Khóa luận không xem việc sử dụng ranh giới được chú giải trước là một thành quả tự động phân đoạn của mô hình.

Giả định thứ hai là số chủ đề K được cho trước trong benchmark. Việc dùng K tương ứng số lớp tham chiếu giúp đối sánh các phương pháp trong cùng thiết lập, nhưng không chứng minh mô hình tự tìm được số hành vi trong một căn bếp mới. Tương tự, bản đồ vật thể nguồn và các quy tắc mã hóa quan hệ là điều kiện chung của dữ liệu. Đánh giá train-only áp dụng cho các tham số học như mask từ vựng, IDF và mô hình chủ đề; nó không biến bản đồ môi trường nguồn thành một hệ cảm nhận được học riêng trong từng fold.

Giả định thứ ba liên quan đến đơn vị thống kê. Clip, recording và ngày là ba cấp tổ chức khác nhau. Một recording có thể chứa nhiều clip, còn một ngày có thể chứa nhiều recording và có phân bố hành vi riêng. Phép chia giữ ngày giúp tách recording giữa train và test trong bộ dữ liệu đang xét. Tuy nhiên, năm ngày không mặc nhiên tương ứng năm người độc lập, và khác ngày trong cùng một không gian không đồng nghĩa chuyển sang một môi trường mới.

### 1.2.3 Phạm vi và tiêu chí đánh giá

Phạm vi chính gồm thiết kế biểu diễn theo thời gian, học mô hình chủ đề trên CPU, suy luận clip mới với mô hình cố định, xây dựng đối chứng và kiểm tra khả năng tái lập. Dữ liệu sử dụng là dữ liệu công khai hồi cứu. Lượt huấn luyện phục vụ báo cáo được chạy mới từ các ma trận graphlet đã chuẩn bị và kiểm tra tính toàn vẹn. Nó không thực hiện lại bộ trích tư thế hay toàn bộ quá trình tạo QSR từ dữ liệu cảm nhận thô.

Những chức năng chưa được triển khai gồm phát hiện và theo dõi người từ video mới, cắt luồng hành vi liên tục, học lớp mới, tự đặt tên chủ đề, phát hiện thay đổi phân bố và điều khiển robot thực. Khóa luận cũng chưa đánh giá khả năng chuyển sang căn bếp khác hoặc cung cấp độ trễ đầu cuối từ cảm biến tới quyết định. Các giới hạn này xác định phạm vi kết luận; chúng không làm mất ý nghĩa của việc kiểm tra một thiết kế thuật toán trong điều kiện đầu vào đã nêu.

Năm câu hỏi nghiên cứu định hướng nội dung thực nghiệm được trình bày trong Bảng 1.2. Với các câu hỏi về thành phần, kết quả của cả hệ thống chỉ là điểm bắt đầu; cần đối sánh cặp cấu hình giữ nguyên những yếu tố có thể giữ nguyên. Với câu hỏi về chuyển ngày, điểm trung bình phải được xem cùng điểm từng ngày và quy trình lựa chọn cấu hình, tránh chỉ báo cáo một cấu hình thuận lợi sau khi quan sát tập kiểm tra.

Bảng 1.2 Các câu hỏi nghiên cứu và bằng chứng cần thu thập

| Mã | Câu hỏi nghiên cứu | Bằng chứng chính |
|---|---|---|
| RQ1 | Có thể kết hợp ba đoạn với mô hình chủ đề có Θ và Φ thực như thế nào | Đặc tả MAP và kiểm tra mô hình đã học |
| RQ2 | Khởi tạo, đồ thị và mã hóa khoảng đóng góp ra sao | Các cặp đối chứng và loại bỏ thành phần |
| RQ3 | Hiệu quả còn lại khi giữ riêng một ngày là bao nhiêu | Điểm từng ngày và lựa chọn cấu hình lồng |
| RQ4 | Căn cứ và giới hạn của lựa chọn ba đoạn là gì | Quét số đoạn trong pipeline Spectral |
| RQ5 | Kết quả có tái lập được và chịu giới hạn nào | Hồ sơ chạy mới, hội tụ và kiểm tra artifact |

### 1.2.4 Đóng góp của khóa luận

Đóng góp thứ nhất là một đặc tả và hiện thực mô hình chủ đề ghép thông tin toàn clip với ba đoạn thời gian, khởi tạo bằng Spectral và điều chuẩn phân phối chủ đề trên đồ thị. Các thành phần LDA, chia ô thời gian và Laplacian có nền tảng nghiên cứu trước; phần công việc của khóa luận là lựa chọn, kết hợp và kiểm tra chúng trong thiết lập graphlet cụ thể. Tên TriG-LDA được dùng để chỉ tổ hợp đó, không phải tuyên bố về tính mới toàn cầu của từng thành phần.

Đóng góp thứ hai là quy trình suy luận clip mới giữ nguyên tham số đã học, với từ vựng và IDF chỉ ước lượng từ train. Đồ thị suy luận chỉ nối clip mới tới các clip train; các clip test không truyền thông tin cho nhau qua cạnh query–query. Cùng với phân biệt nhãn train và nhãn fold-in, thiết kế này giúp kết quả toàn tập và chuyển ngày có ý nghĩa rõ ràng, có thể kiểm tra bằng artifact đã lưu.

Đóng góp thứ ba là thực nghiệm có đối chứng và khả năng truy vết. Lượt chạy mới gồm 1.730 lần fit trên cùng dữ liệu, cấu hình và tập seed đã xác định; các mô hình, dự đoán và số liệu được lưu để đối chiếu. Báo cáo công bố cả trường hợp TriG-LDA tăng điểm so với Gibbs nguồn, trường hợp chưa vượt đối chứng khác và các fit chưa đạt ngưỡng hội tụ. Đây là đóng góp về thiết kế và đánh giá thực nghiệm, không phải một định lý tối ưu toàn cục hoặc một hệ thống đã được triển khai thực địa.

## 1.3 Cấu trúc khóa luận

Chương 1 xác định nhu cầu phân nhóm dữ liệu hành vi đã có, kịch bản sử dụng, các giả định và câu hỏi nghiên cứu. Chương 2 khảo sát những hướng liên quan về cấu trúc thời gian, học biểu diễn và môi trường biến đổi, sau đó phân tích nền tảng QSR, graphlet và LDA để giải thích lựa chọn Duckworth làm nghiên cứu cơ sở.

Chương 3 đặc tả TriG-LDA ở mức tổng quát, bao gồm hai nhánh biểu diễn, hàm mục tiêu, thuật toán tối ưu và suy luận clip mới. Chương 4 áp dụng thiết kế vào dữ liệu Leeds, trình bày giao thức, kết quả của lượt huấn luyện mới và những giới hạn ảnh hưởng tới kết luận. Chương 5 tổng hợp mức đóng góp, các vấn đề chưa giải quyết và những hướng phát triển có thể kiểm chứng. Phần phụ lục cung cấp bảng kết quả mở rộng và hướng dẫn truy vết để hỗ trợ đọc, kiểm tra và tái lập nội dung kỹ thuật.
