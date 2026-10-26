# Chương 1 Giới thiệu

## 1.1 Đặt vấn đề

### 1.1.1 Bối cảnh phân tích hành vi trong môi trường trong nhà

Trong sự phát triển của công nghệ hỗ trợ cuộc sống thường ngày, các hệ thống nhà thông minh và robot dịch vụ đóng vai trò tự động hóa không gian sinh hoạt nhằm nâng cao chất lượng sống của con người. Để hỗ trợ người dùng một cách chủ động mà không đòi hỏi người dùng phải tự thiết lập kịch bản hay cấu hình thủ công phức tạp, hệ thống cần có khả năng tự động phát hiện, phân tích và hiểu được các hành vi sinh hoạt thường ngày từ dữ liệu quan sát. Một yêu cầu nền tảng của các ứng dụng này là chuyển dữ liệu quan sát thành thông tin có ý nghĩa: hoạt động nào thường xuất hiện, những đoạn quan sát nào thể hiện cùng một kiểu tương tác và cấu trúc các mẫu hoạt động diễn ra ra sao theo thời gian.

Cảm biến RGB-D cung cấp thông tin màu và độ sâu, hỗ trợ biểu diễn tư thế cơ thể cũng như vị trí tương đối giữa người với môi trường. Khi được kết hợp với robot di động, thông tin quan sát còn có thể gắn với các vị trí và vật thể trong không gian sinh hoạt. Từ đó, phân tích hành vi không chỉ dựa vào chuyển động của cơ thể mà còn xét đến ngữ cảnh tương tác, chẳng hạn người đưa tay về phía một thiết bị hoặc rời khỏi một khu vực sau khi hoàn thành thao tác. Hướng nghiên cứu của Duckworth khai thác chính mối liên hệ giữa quan sát robot, quan hệ định tính và cấu trúc hoạt động của con người [@duckworth2017].

Việc gán nhãn đầy đủ mọi tình huống gặp khó khăn khi cùng một công việc được thực hiện với tốc độ, trình tự và tư thế khác nhau. Nghiên cứu về học hoạt động trong nhà thông minh vì vậy quan tâm đến cách xử lý những mẫu xuất hiện theo thời gian [@chua2022]. Học không giám sát là một hướng tiếp cận phù hợp để khai thác cấu trúc lặp lại từ các quan sát chưa có nhãn, tạo nền tảng cho việc tự động tổ chức và diễn giải hành vi mà không phụ thuộc vào dữ liệu chú giải thủ công.

### 1.1.2 Kịch bản dịch vụ trong không gian sinh hoạt chung

Xét một khu bếp kết hợp không gian sinh hoạt chung trong tòa nhà. Người sử dụng thường xuyên thực hiện những hoạt động như lấy đồ trong tủ lạnh, rửa dụng cụ, sử dụng thiết bị và di chuyển qua các cửa. Một robot trợ lý được trang bị cảm biến chiều sâu quan sát tư thế người cùng vị trí các vật thể. Dịch vụ mong muốn là tổng hợp những mẫu tương tác thường gặp, giúp người quản lý hoặc người sử dụng hiểu cách các khu vực và thiết bị được sử dụng trong sinh hoạt hằng ngày.

Trong kịch bản này, dữ liệu cảm nhận được chuyển thành các quan hệ giữa người và vật thể theo thời gian. Hệ thống phân tích gom những đoạn tương tác có cấu trúc gần nhau, đồng thời cung cấp thông tin về các mẫu thao tác đặc trưng của từng nhóm. Các nhóm thu được có thể được trình bày bằng những quan sát đại diện và thống kê tần suất. Người sử dụng xem các mẫu tiêu biểu để diễn giải ý nghĩa của nhóm, qua đó giảm khối lượng dữ liệu cần xem xét thủ công khi xây dựng hồ sơ hoạt động cho không gian chung.

[FIG:scenario]

Hình 1.1 Kịch bản dịch vụ phân tích hành vi trong không gian bếp và sinh hoạt chung

Hình 1.1 thể hiện luồng xử lý từ quan sát người–vật thể đến mã hóa quan hệ, học các nhóm hành vi và cung cấp thông tin tổng hợp. Khóa luận tập trung vào thành phần phân tích nằm giữa cảm nhận và ứng dụng, với đầu vào là các đoạn quan sát đã có ranh giới, thông tin tư thế và vật thể.

### 1.1.3 Các thách thức kỹ thuật

Thách thức đầu tiên là kết hợp chuyển động với ngữ cảnh tương tác. Hai thao tác đưa tay có thể gần nhau về tư thế nhưng hướng đến những vật thể khác nhau. Ngược lại, cùng một hoạt động có thể tạo ra các tọa độ khác nhau do vị trí đứng hoặc góc quan sát. Biểu diễn quan hệ không gian định tính giúp chuyển thông tin hình học thành các mẫu tương tác có mức khái quát phù hợp.

Thách thức tiếp theo liên quan đến tổ chức thời gian. Graphlet đã chứa quan hệ thời gian cục bộ giữa các thành phần. Tuy nhiên, khi các graphlet được cộng vào một biểu đồ tần suất chung, vị trí xuất hiện tương đối của chúng bị lược bỏ. Hai đoạn có cùng số lần xuất hiện của các mẫu quan hệ có thể vẫn khác nhau ở việc một mẫu tập trung ở phần đầu hay phần cuối. Bổ sung vị trí tương đối là hướng cải tiến trực tiếp đối với cách tổng hợp này.

Biểu diễn thời gian đồng thời đặt ra vấn đề về độ thưa. Chia đoạn thành nhiều phần làm tăng số chiều trong khi mỗi phần chứa ít quan sát hơn. Sự khác biệt về tốc độ thực hiện cũng có thể làm cùng một thao tác rơi vào các phần khác nhau. Thiết kế cần cân bằng khả năng giữ cấu trúc thời gian với độ ổn định của thống kê dùng để phân nhóm hành vi.

Cuối cùng, những thao tác dùng chung thiết bị hoặc cùng một khu vực không gian có thể tạo ra các biểu diễn hình học rất gần nhau. Mô hình cần khai thác cấu trúc tương đồng thích nghi cục bộ để phân biệt rõ rệt các nhóm thao tác khác nhau từ không gian đặc trưng thưa.

### 1.1.4 Học có giám sát và học không giám sát trong môi trường biến đổi

Học có giám sát xây dựng ánh xạ từ quan sát đến những lớp hành vi đã được định nghĩa. Ưu điểm của hướng này là đầu ra gắn trực tiếp với tên hoạt động và có thể được tối ưu theo nhiệm vụ nhận dạng cụ thể. Đổi lại, hệ thống cần dữ liệu gán nhãn đủ đại diện cho người sử dụng, vị trí và điều kiện quan sát. Khi xuất hiện cách thực hiện mới hoặc thay đổi môi trường, việc bổ sung nhãn và cập nhật tập huấn luyện trở thành một phần chi phí vận hành.

Học không giám sát khai thác độ tương đồng và cấu trúc ẩn của dữ liệu để hình thành các nhóm quan sát. Hướng này phù hợp với giai đoạn khám phá mẫu hành vi khi dữ liệu chưa được chú giải đầy đủ. Kết quả học là các cụm hoặc phân phối trên biến ẩn; ý nghĩa của từng nhóm được xác định thông qua quan sát đại diện và đối chiếu ngữ cảnh. Bảng 1.1 tóm tắt sự đánh đổi giữa hai hướng trong môi trường trong nhà.

Bảng 1.1 So sánh học có giám sát và học không giám sát trong môi trường trong nhà

| Khía cạnh | Học có giám sát | Học không giám sát |
|---|---|---|
| Dữ liệu dùng để học | Quan sát kèm nhãn hành vi | Quan sát và cấu trúc tương đồng |
| Đầu ra | Nhãn hoặc xác suất của các lớp đã định nghĩa | Cụm hoặc phân phối chủ đề ẩn |
| Chi phí chuẩn bị | Cần chú giải các lớp và tình huống đại diện | Tập trung vào biểu diễn và tổ chức dữ liệu |
| Khi hành vi thay đổi | Có thể cần bổ sung nhãn và huấn luyện lại | Tự động thích nghi từ quan sát mới |
| Vai trò phù hợp | Nhận dạng các hoạt động đã xác định | Khám phá và tổng hợp các mẫu tương tác |

Bảng 1.1 cho thấy sự đánh đổi trực tiếp giữa hai hướng tiếp cận. Do không sử dụng nhãn hành vi trong quá trình tối ưu hóa, các phương pháp tự học không giám sát thường đạt độ chính xác phân nhóm thấp hơn so với các mô hình học có giám sát được huấn luyện trên nhãn chuẩn. Đổi lại, học không giám sát phù hợp với môi trường sinh hoạt động (dynamic environments), nơi tốc độ thực hiện thao tác, trình tự thói quen hoặc cách bố trí vật thể thay đổi theo thời gian. Thay vì yêu cầu người dùng cấu hình lại hệ thống hoặc thu thập và gán nhãn lại tập huấn luyện, mô hình không giám sát tự động gom nhóm các mẫu tương tác từ dữ liệu quan sát mới.

Khóa luận lựa chọn học không giám sát để ước lượng tham số mà không đưa tên hành vi vào quá trình học. Nhãn tham chiếu chỉ được dùng ở bước đánh giá để đo mức phù hợp giữa các nhóm thu được và hoạt động do con người chú giải.

### 1.1.5 Động cơ nghiên cứu và hướng tiếp cận

Mô hình chủ đề LDA cung cấp một cách mô tả đoạn quan sát như hỗn hợp của những mẫu hoạt động tiềm ẩn. Khi kết hợp với graphlet, các từ trong mô hình mang thông tin về tương tác người–vật thể, còn phân phối chủ đề biểu diễn cấu trúc chung của đoạn. Khóa luận kế thừa nền tảng này và tập trung cải tiến cách tổ chức thông tin thời gian cũng như cách khai thác sự tương đồng giữa các đoạn quan sát.

Khóa luận đề xuất khung phương pháp kết hợp hai cơ chế đầu ra bổ trợ cho nhau:
- **Phương pháp phân cụm phổ ba phân đoạn thời gian (TSSC)**: Mỗi đoạn quan sát được chia thành ba phân đoạn tương đối (đầu, giữa, cuối) theo trung điểm khoảng thời gian xuất hiện của graphlet. Nhánh này sử dụng trọng số TF-IDF phân đoạn và đồ thị lân cận thích nghi cục bộ nhằm tối ưu trực tiếp bài toán phân cụm cứng, đạt hiệu năng phân nhóm cao nhất.
- **Mô hình chủ đề điều chuẩn đồ thị (TriG-LDA)**: Tích hợp cấu trúc đồ thị từ biểu diễn ba phân đoạn vào hàm mục tiêu xác suất có ràng buộc Laplacian. Mô hình được tối ưu bằng thuật toán generalized EM nhằm thu được ma trận phân phối chủ đề $\\Theta$ và ma trận phân phối từ vựng $\\Phi$, cung cấp khả năng diễn giải ngữ nghĩa chi tiết cho từng cụm hành vi.

Thiết kế kết hợp giữ ngữ cảnh toàn đoạn, bổ sung vị trí tương đối và duy trì khả năng giải thích cấu trúc hành vi. Các thành phần cốt lõi được đánh giá bằng phân tích loại bỏ thành phần và đối sánh với mô hình Gibbs LDA cơ sở.

## 1.2 Phát biểu bài toán và phạm vi nghiên cứu

### 1.2.1 Đầu vào, đầu ra và mục tiêu

Đầu vào là tập các đoạn quan sát, gọi là clip, có ranh giới và thứ tự thời gian xác định. Mỗi clip chứa thông tin tư thế người, vị trí robot và vật thể để mã hóa thành graphword cùng số lần và vị trí xuất hiện.

Đầu ra của hệ thống gồm hai cấp độ:
1. Nhãn phân cụm cứng  \\in \\{1, \\dots, K\\}$ cho mỗi clip, xác định nhóm hành vi tương ứng.
2. Ma trận $\\Theta$ biểu diễn phân phối chủ đề của các clip và ma trận $\\Phi$ biểu diễn phân phối từ của từng chủ đề. Phân phối $\\Phi$ chỉ ra các graphword đặc trưng cấu thành từng chủ đề hành vi.

Mục tiêu là tối ưu hóa độ chính xác phân nhóm hành vi trên tập dữ liệu quan sát. Hiệu quả được đánh giá bằng chỉ số V-measure làm thước đo chính, kết hợp với tính đồng nhất $ (Homogeneity), tính đầy đủ $ (Completeness), cùng các chỉ số Rand hiệu chỉnh (ARI) và thông tin tương hỗ hiệu chỉnh (AMI).

### 1.2.2 Các giả định

Nghiên cứu được xây dựng trên giả định hệ thống vận hành theo cơ chế tự học không giám sát hoàn toàn trong môi trường trong nhà có tính động. Toàn bộ quá trình trích chọn từ vựng, xây dựng đồ thị tương đồng và ước lượng tham số mô hình chỉ sử dụng chuỗi quan sát người và vật thể, không sử dụng nhãn hành vi. Vì không có tín hiệu giám sát định hướng ranh giới phân lớp, chất lượng phân cụm kỳ vọng được đặt dưới ngưỡng chặn trên của học có giám sát, ưu tiên khả năng tự khám phá cấu trúc hành vi mà không cần can thiệp cấu hình từ người sử dụng.

Khóa luận giả định dữ liệu tư thế và thông tin vật thể đã được cung cấp trong cùng hệ quy chiếu phù hợp. Ranh giới và chiều dài clip được biết trước, cho phép xác định ba phần thời gian tương đối. Các quy tắc mã hóa quan hệ và số chủ đề $ được thiết lập trước trong từng cấu hình. Bộ lọc từ vựng theo ngưỡng tần suất tài liệu và trọng số IDF được học thống nhất từ dữ liệu thực nghiệm.

### 1.2.3 Phạm vi nghiên cứu

Phạm vi đánh giá của khóa luận tập trung vào việc kiểm chứng hiệu quả của biểu diễn phân đoạn thời gian và cấu trúc đồ thị tương đồng trên tập dữ liệu các đoạn quan sát đã xác định ranh giới trong cùng một không gian sinh hoạt. Nội dung chính gồm xây dựng biểu diễn thời gian, học mô hình phân cụm phổ và mô hình chủ đề trên CPU, phân tích bóc tách các thành phần kỹ thuật. Thực nghiệm được thực hiện trên 493 clip thuộc bộ dữ liệu khu bếp của Đại học Leeds.

Các bài toán thu nhận ảnh thô từ cảm biến, tự động cắt ranh giới trực tuyến trên luồng video liên tục, tự động ước lượng số lượng cụm $ và điều khiển cơ học cho robot nằm ngoài phạm vi thực nghiệm của khóa luận.

### 1.2.4 Mục tiêu và đóng góp của khóa luận

Mục tiêu của khóa luận là phát triển phương pháp phân tích hành vi không giám sát có khả năng kết hợp vị trí thời gian và cấu trúc tương đồng của các đoạn tương tác người–vật thể. Các đóng góp chính gồm:

- **Đề xuất biểu diễn ba phân đoạn thời gian và phương pháp phân cụm phổ TSSC**: Mã hóa mỗi clip thành ba phân đoạn thời gian tương đối theo trung điểm xuất hiện của graphlet kết hợp trọng số TF-IDF phân đoạn và đồ thị lân cận thích nghi cục bộ. Phương pháp đạt V-measure 0,71271 (ARI 0,51038), vượt qua mốc LDA công bố của Duckworth (0,71) trên cùng bộ dữ liệu.
- **Xây dựng mô hình chủ đề điều chuẩn đồ thị TriG-LDA**: Tích hợp cấu trúc đồ thị từ biểu diễn ba phân đoạn vào hàm mục tiêu MAP với phạt Laplacian, tối ưu hóa bằng generalized EM. Mô hình đạt V-measure 0,70806, nâng cao chất lượng mô hình chủ đề thêm 15,15% so với Gibbs LDA cơ sở (0,61491), đồng thời cung cấp ma trận phân phối $\\Phi$ để diễn giải ngữ nghĩa các thao tác đặc trưng của từng cụm hành vi.
- **Thực hiện phân tích bóc tách thành phần toàn diện**: Đánh giá chi tiết vai trò độc lập của từng kỹ thuật (số lượng phân đoạn thời gian, vai trò khởi tạo phổ, hệ số điều chuẩn đồ thị $\\rho$), làm rõ nguyên nhân cải thiện hiệu năng và sự đánh đổi giữa mô hình phân biệt và mô hình sinh xác suất.

## 1.3 Cấu trúc khóa luận

Khóa luận gồm năm chương. Chương 1 trình bày bối cảnh ứng dụng, bài toán và phạm vi nghiên cứu. Chương 2 khảo sát các hướng phân tích hành vi liên quan, phân tích nền tảng QSR, graphlet và mô hình chủ đề để xác định hướng cải tiến. Chương 3 trình bày thiết kế chi tiết của phương pháp phân cụm phổ ba phân đoạn TSSC và mô hình chủ đề TriG-LDA. Chương 4 mô tả dữ liệu, môi trường và giao thức thực nghiệm, sau đó phân tích kết quả của các phương pháp đề xuất cùng các đối chứng. Chương 5 tổng kết đóng góp và nêu những hướng phát triển tiếp theo.
