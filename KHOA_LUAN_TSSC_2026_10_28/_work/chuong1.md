# Chương 1 Giới thiệu

## 1.1 Đặt vấn đề

### 1.1.1 Bối cảnh phân tích hành vi trong môi trường trong nhà

Nhà thông minh và robot dịch vụ sử dụng dữ liệu cảm biến để hỗ trợ các hoạt động sinh hoạt. Bên cạnh những kịch bản được thiết lập sẵn, một nhu cầu là tìm những mẫu tương tác lặp lại từ dữ liệu quan sát: hoạt động nào thường xuất hiện, những đoạn quan sát nào thể hiện cùng một kiểu tương tác và các mẫu hoạt động được tổ chức ra sao theo thời gian. Việc tổng hợp những thông tin này giúp người sử dụng xem xét cách không gian và thiết bị được sử dụng mà không phải duyệt toàn bộ bản ghi.

Cảm biến RGB-D cung cấp thông tin màu và độ sâu, hỗ trợ biểu diễn tư thế cơ thể cũng như vị trí tương đối giữa người với môi trường. Khi được kết hợp với robot di động, thông tin quan sát còn có thể gắn với các vị trí và vật thể trong không gian sinh hoạt. Từ đó, phân tích hành vi không chỉ dựa vào chuyển động của cơ thể mà còn xét đến ngữ cảnh tương tác, chẳng hạn người đưa tay về phía một thiết bị hoặc rời khỏi một khu vực sau khi hoàn thành thao tác. Hướng nghiên cứu của Duckworth khai thác chính mối liên hệ giữa quan sát robot, quan hệ định tính và cấu trúc hoạt động của con người [@duckworth2017].

Việc gán nhãn đầy đủ mọi tình huống gặp khó khăn khi cùng một công việc được thực hiện với tốc độ, trình tự và tư thế khác nhau. Nghiên cứu về học hoạt động trong nhà thông minh vì vậy quan tâm đến cách xử lý những mẫu xuất hiện theo thời gian [@chua2022]. Học không giám sát khai thác cấu trúc lặp lại từ các quan sát để hình thành nhóm, giảm yêu cầu chú giải hành vi cho bước học mô hình. Ý nghĩa của các nhóm vẫn cần được xác định từ quan sát đại diện và ngữ cảnh tương tác.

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

Cuối cùng, những thao tác dùng chung thiết bị hoặc cùng một khu vực không gian có thể tạo ra các biểu diễn hình học gần nhau. Cấu trúc lân cận giữa các clip cung cấp thêm thông tin cho phân nhóm, nhưng cũng có thể nối những hoạt động khác nhau khi biểu diễn chưa giữ được khác biệt thao tác. Vì vậy, chất lượng đồ thị tương đồng cần được xem xét cùng cách mã hóa dữ liệu.

### 1.1.4 Học có giám sát và học không giám sát trong môi trường biến đổi

Học có giám sát xây dựng ánh xạ từ quan sát đến những lớp hành vi đã được định nghĩa. Ưu điểm của hướng này là đầu ra gắn trực tiếp với tên hoạt động và có thể được tối ưu theo nhiệm vụ nhận dạng cụ thể. Đổi lại, hệ thống cần dữ liệu gán nhãn đủ đại diện cho người sử dụng, vị trí và điều kiện quan sát. Khi xuất hiện cách thực hiện mới hoặc thay đổi môi trường, việc bổ sung nhãn và cập nhật tập huấn luyện trở thành một phần chi phí vận hành.

Học không giám sát khai thác độ tương đồng và cấu trúc ẩn của dữ liệu để hình thành các nhóm quan sát. Hướng này phù hợp với giai đoạn khám phá mẫu hành vi khi dữ liệu chưa được chú giải đầy đủ. Kết quả học là các cụm hoặc phân phối trên biến ẩn; ý nghĩa của từng nhóm được xác định thông qua quan sát đại diện và đối chiếu ngữ cảnh. Bảng 1.1 tóm tắt sự đánh đổi giữa hai hướng trong môi trường trong nhà.

Bảng 1.1 So sánh học có giám sát và học không giám sát trong môi trường trong nhà

| Khía cạnh | Học có giám sát | Học không giám sát |
|---|---|---|
| Dữ liệu dùng để học | Quan sát kèm nhãn hành vi | Quan sát và cấu trúc tương đồng |
| Đầu ra | Nhãn hoặc xác suất của các lớp đã định nghĩa | Cụm hoặc phân phối chủ đề ẩn |
| Chi phí chuẩn bị | Cần chú giải các lớp và tình huống đại diện | Tập trung vào biểu diễn và tổ chức dữ liệu |
| Khi hành vi thay đổi | Có thể cần bổ sung nhãn và huấn luyện lại | Có thể học lại cấu trúc nhóm mà không gán nhãn hành vi cho bước học |
| Vai trò phù hợp | Nhận dạng các hoạt động đã xác định | Khám phá và tổng hợp các mẫu tương tác |

Bảng 1.1 cho thấy hai hướng sử dụng thông tin khác nhau. Học có giám sát tối ưu trực tiếp theo các lớp đã định nghĩa, trong khi học không giám sát tìm cấu trúc từ biểu diễn và quan hệ tương đồng. Vì mục tiêu học khác nhau, mức phù hợp với các lớp hành vi cần được đo bằng thực nghiệm. Trong môi trường sinh hoạt có biến đổi, học không giám sát giảm yêu cầu bổ sung nhãn cho bước học nhóm, nhưng khả năng tự cập nhật mô hình còn phụ thuộc thiết kế cụ thể.

Khóa luận lựa chọn học không giám sát để ước lượng tham số mà không đưa tên hành vi vào quá trình học. Nhãn tham chiếu chỉ được dùng ở bước đánh giá để đo mức phù hợp giữa các nhóm thu được và hoạt động do con người chú giải.

### 1.1.5 Động cơ nghiên cứu và hướng tiếp cận

Mô hình chủ đề LDA cung cấp một cách mô tả đoạn quan sát như hỗn hợp của những mẫu hoạt động tiềm ẩn. Khi kết hợp với graphlet, các từ trong mô hình mang thông tin về tương tác người–vật thể, còn phân phối chủ đề biểu diễn cấu trúc chung của đoạn. Khóa luận kế thừa nền tảng này và tập trung cải tiến cách tổ chức thông tin thời gian cũng như cách khai thác sự tương đồng giữa các đoạn quan sát.

Trọng tâm của khóa luận là phương pháp phân cụm phổ ba phân đoạn thời gian, gọi tắt là TSSC. Mỗi lần xuất hiện graphlet được gán vào phần đầu, giữa hoặc cuối clip theo trung điểm khoảng xuất hiện. Số đếm theo đoạn được biến đổi bằng TF-IDF và dùng để dựng đồ thị lân cận thích nghi cục bộ; phân cụm phổ trên đồ thị tạo phân hoạch các clip.

Khóa luận đồng thời phát triển mô hình chủ đề điều chuẩn đồ thị TriG-LDA như một nhánh phân tích bổ sung. Nhánh này ghép số đếm toàn clip với ba đoạn, sử dụng phân hoạch phổ để khởi tạo và tối ưu mục tiêu MAP bằng generalized EM. Ma trận $\Theta$ biểu diễn mức tham gia của các clip vào chủ đề; ma trận $\Phi$ cho biết những graphword có xác suất cao trong từng chủ đề. Các phân phối này hỗ trợ xem xét cấu trúc tương tác sau khi học.

Hai nhánh cùng sử dụng thông tin vị trí tương đối của graphlet nhưng cho đầu ra khác nhau: TSSC trả phân hoạch cứng, còn TriG-LDA trả các phân phối chủ đề. Các thành phần cốt lõi được đánh giá bằng khảo sát số đoạn, phân tích loại bỏ thành phần và đối sánh với mô hình Gibbs LDA cơ sở.

## 1.2 Phát biểu bài toán và phạm vi nghiên cứu

### 1.2.1 Đầu vào, đầu ra và mục tiêu

Đầu vào là tập các đoạn quan sát, gọi là clip, có ranh giới và thứ tự thời gian xác định. Mỗi clip chứa thông tin tư thế người, vị trí robot và vật thể để mã hóa thành graphword cùng số lần và vị trí xuất hiện.

Đầu ra chính là nhãn phân cụm $z_d\in\{1,\ldots,K\}$ của mỗi clip $d$, với $K$ là số cụm được thiết lập trước. Nhánh chủ đề bổ sung ma trận $\Theta$ biểu diễn phân phối chủ đề của các clip và ma trận $\Phi$ biểu diễn phân phối từ của từng chủ đề. Mã cụm hoặc chủ đề chưa phải tên hành vi; ý nghĩa được phân tích thông qua các clip và graphword tiêu biểu.

Mục tiêu là cải thiện mức phù hợp giữa cấu trúc nhóm học được và các hoạt động tham chiếu. Hiệu quả được đánh giá bằng V-measure làm thước đo chính, kết hợp tính đồng nhất $h$ (Homogeneity), tính đầy đủ $c$ (Completeness), chỉ số Rand hiệu chỉnh (ARI) và thông tin tương hỗ hiệu chỉnh (AMI).

### 1.2.2 Các giả định

Tính không giám sát được xác định ở bước học nhóm hành vi: việc lập từ vựng, xây dựng đồ thị và ước lượng tham số mô hình không sử dụng nhãn hành vi của từng clip. Nhãn tham chiếu được dùng để đánh giá các cấu hình đã khảo sát. Điều này cho phép phân tích quan sát mà không huấn luyện một bộ phân loại theo tên hành vi, nhưng vẫn cần các điều kiện đầu vào và tham số cấu hình được xác định.

Khóa luận giả định dữ liệu tư thế và thông tin vật thể đã được cung cấp trong cùng hệ quy chiếu phù hợp. Ranh giới và chiều dài clip được biết trước, cho phép xác định ba phần thời gian tương đối. Các quy tắc mã hóa quan hệ và số cụm hoặc chủ đề $K$ được thiết lập trước trong từng cấu hình. Bộ lọc từ vựng theo ngưỡng tần suất tài liệu và trọng số IDF được xác định từ tập clip đưa vào học.

Trong thực nghiệm, ngữ cảnh vật thể được kế thừa từ các tâm cụm học tự động trong dữ liệu nguồn; bộ vị trí vật thể SOMa chú giải thủ công không được sử dụng. Khóa luận nghiên cứu bước học nhóm hành vi trên đầu vào này, không học lại bộ phát hiện vật thể từ ảnh thô. Nguồn và cấu hình vật thể được làm rõ ở Chương 4.

### 1.2.3 Phạm vi nghiên cứu

Phạm vi đánh giá tập trung vào biểu diễn phân đoạn thời gian và đồ thị tương đồng trên các clip đã xác định ranh giới trong cùng một không gian sinh hoạt. Nội dung chính gồm xây dựng biểu diễn thời gian, phân cụm phổ, học mô hình chủ đề trên CPU và phân tích ảnh hưởng của các thành phần. Dữ liệu cùng các thiết lập thực nghiệm cụ thể được trình bày ở Chương 4.

Các bài toán thu nhận ảnh thô từ cảm biến, tự động xác định ranh giới hành vi, tự động ước lượng số lượng cụm $K$ và điều khiển cơ học cho robot nằm ngoài phạm vi thực nghiệm.

### 1.2.4 Mục tiêu và đóng góp của khóa luận

Khóa luận có ba đóng góp chính:

- **Phát triển TSSC**: Kết hợp biểu diễn graphlet ba đoạn, TF-IDF và đồ thị lân cận thích nghi cục bộ để phân nhóm clip.
- **Xây dựng TriG-LDA**: Học các phân phối $\Theta,\Phi$ từ số đếm ghép và điều chuẩn Laplacian bằng generalized EM để phân tích chủ đề.
- **Đánh giá thực nghiệm**: Khảo sát số đoạn, khởi tạo và hệ số điều chuẩn $\rho$; đối sánh với Gibbs LDA trên cùng tập quan sát.

## 1.3 Cấu trúc khóa luận

Khóa luận gồm năm chương. Chương 1 giới thiệu bài toán và phạm vi; Chương 2 khảo sát các nghiên cứu liên quan. Chương 3 trình bày TSSC và phần mở rộng TriG-LDA. Chương 4 mô tả dữ liệu, thiết lập và kết quả thực nghiệm. Chương 5 tổng kết đóng góp và hướng phát triển.
