# Chương 4 Thực nghiệm và đánh giá

Chương này đánh giá hiệu năng phân nhóm hành vi con người của phương pháp phân cụm phổ ba phân đoạn thời gian (TSSC) và mô hình chủ đề điều chuẩn đồ thị (TriG-LDA) trên bộ dữ liệu hoạt động trong khu bếp của Đại học Leeds. Thực nghiệm tập trung vào ba nội dung chính: (1) Phân tích bóc tách ảnh hưởng của các thành phần kỹ thuật (số phân đoạn thời gian, khởi tạo phổ và hệ số điều chuẩn đồ thị); (2) Đối sánh hiệu năng phân nhóm với mô hình Gibbs LDA cơ sở và các mốc công bố của Duckworth; (3) Thảo luận cơ chế đánh đổi giữa mô hình phân cụm phân biệt và mô hình sinh xác suất.

## 4.1 Nền tảng môi trường thực nghiệm

### 4.1.1 Phần cứng và phần mềm

Các mô hình được thực thi trên máy tính cá nhân có cấu hình trình bày tại Bảng 4.1. Toàn bộ tính toán được thực hiện trên CPU; thư viện Numba hỗ trợ tăng tốc các vòng lặp cập nhật số học. Thiết lập này bảo đảm tính khả thi của phương pháp trên phần cứng thông dụng mà không đòi hỏi GPU chuyên dụng.

Bảng 4.1 Cấu hình máy tính và môi trường thực nghiệm

| Thành phần | Cấu hình hoặc phiên bản |
|---|---|
| Bộ xử lý | AMD Ryzen 5 6600H with Radeon Graphics; 6 nhân, 12 luồng logic |
| Bộ nhớ | 16 GB RAM lắp đặt |
| Hệ điều hành | Windows 11 Home 64 bit, build 26300 |
| Python | 3.12.10, 64 bit |
| NumPy; SciPy | 2.3.5; 1.18.1 |
| scikit-learn | 1.9.1 |
| Numba | 0.68.0 |
| Thư viện Gibbs LDA | lda 3.0.2 |

Đầu vào thực nghiệm là các cấu trúc graphlet và khoảng xuất hiện đã được trích từ dữ liệu quan sát. Toàn bộ quá trình đánh giá, đối chứng và khảo sát tham số được thực hiện trong khoảng 4 giờ 10 phút trên cấu hình này.

### 4.1.2 Tham số và giao thức thực nghiệm

Mô hình thiết lập số chủ đề $K = 11$ tương ứng với 11 lớp hành vi tham chiếu và chia mỗi clip thành ba phân đoạn thời gian tương đối ($m = 3$). Từ vựng chủ đề giữ lại những graphword xuất hiện trong ít nhất sáu clip quan sát ($\mathrm{df} \ge 6$). Tham số điều chuẩn đồ thị khảo sát trong tập $\rho \in \{0; 0,1; 1; 10\}$, với $\rho = 1$ là cấu hình mặc định của TriG-LDA.

Bảng 4.2 Tham số học của các mô hình thực nghiệm

| Thành phần | Thiết lập |
|---|---|
| Biểu diễn thời gian | Số đếm toàn clip ghép ba phân đoạn theo trung điểm ($4V$ chiều) |
| Khởi tạo phân phối chủ đề | 90% khối lượng theo cụm TSSC, 10% phân bố đều |
| Tiên nghiệm MAP (TriG-LDA) | $\alpha = 1,5$; $\beta = 1 + 0,03/4$ đối với biểu diễn ghép |
| Hệ số đồ thị khảo sát | $\rho \in \{0; 0,1; 1; 10\}$ |
| Số vòng lặp MAP | Tối thiểu 40, tối đa 600 vòng |
| Tiêu chí dừng MAP | Biến thiên tương đối $\mathcal{J} < 10^{-7}$ và biến thiên lớn nhất của $\Theta < 10^{-4}$ (3 vòng liên tiếp) |
| Cập nhật $\Theta$ | Ba lượt quét hàng Gauss–Seidel trong mỗi bước M |
| Tiên nghiệm Gibbs LDA | $\alpha = 0,5$; $\eta = 0,03 / \text{số kênh biểu diễn}$ |
| Lấy mẫu Gibbs | 1.000 lượt quét lấy mẫu |

Mỗi cấu hình thực nghiệm được đánh giá lặp lại trên năm hạt giống ngẫu nhiên (501–505) trên toàn bộ 493 clip của bộ dữ liệu để bảo đảm tính ổn định thống kê.

## 4.2 Bộ dữ liệu và tiền xử lý

### 4.2.1 Nguồn dữ liệu và đặc điểm quan sát

Bộ dữ liệu Mobile robot observing kitchen activities của Đại học Leeds [@leeds2016] được thu nhận bởi robot di động tuần tra trong khu bếp và không gian sinh hoạt chung. Dữ liệu cung cấp chuỗi tọa độ khớp xương người ước lượng, vị trí robot, tọa độ vật thể và các đoạn hoạt động đã được gán nhãn tham chiếu. Nguồn truy cập trực tiếp là https://doi.org/10.5518/86. Tập dữ liệu gồm 493 clip thuộc 11 lớp hành vi (rửa đồ, lấy đồ từ tủ lạnh, dùng ấm nước, bỏ rác, lấy khăn giấy, thao tác máy in, lấy bản in, lấy túi trà, dùng máy nước, hâm thức ăn, mở cửa đôi).

[FIG:dataset]

Hình 4.1 Phân bố số lượng clip theo 11 lớp hành vi tham chiếu

Từ 20.647 graphword ban đầu được trích xuất từ chuỗi quan hệ không gian định tính, bộ lọc tần suất tài liệu $\mathrm{df} \ge 6$ giữ lại $V = 2.875$ từ vựng đặc trưng. Khi ghép một kênh toàn cục với ba kênh thời gian tương đối, mỗi đoạn quan sát được biểu diễn bằng một vector $11.500$ chiều.

### 4.2.2 Áp dụng quy trình tiền xử lý

Các quan hệ không gian định tính (khoảng cách, hướng di chuyển) giữa các bộ phận cơ thể và vật thể được xác định theo quy trình cơ sở, tạo thành các episode và graphlet. Mỗi lần xuất hiện graphlet mang khoảng thời gian $[s_o, e_o]$. Phương pháp xác định trung điểm tương đối $t_o = (s_o + e_o)/(2T_d)$ để gán vào một trong ba phân đoạn thời gian (đầu, giữa, cuối).

Nhánh phân cụm phổ áp dụng trọng số sublinear TF-IDF riêng trên từng phân đoạn nhằm giảm thiểu độ thưa và khử nhiễu từ các quan hệ phổ biến. Đồ thị lân cận thích nghi cục bộ được xây dựng với $q = \lceil\sqrt{D}\rceil = 23$ láng giềng gần nhất. Ma trận Laplacian chuẩn hóa từ đồ thị này đóng vai trò quyết định phân hoạch cụm của TSSC và cung cấp số hạng điều chuẩn đa tạp cho TriG-LDA.

## 4.3 Các tiêu chí đánh giá

### 4.3.1 Chất lượng phân cụm

V-measure ($V$) được chọn làm thước đo chính vì đánh giá đồng thời hai khía cạnh độc lập: tính đồng nhất $h$ (Homogeneity) của từng cụm và tính đầy đủ $c$ (Completeness) của từng lớp hành vi tham chiếu [@vmeasure2007]. Gọi $Y$ là tập nhãn tham chiếu, $Z$ là tập mã cụm dự đoán và $H$ là entropy:

$$h=1-\frac{H(Y\mid Z)}{H(Y)},\qquad c=1-\frac{H(Z\mid Y)}{H(Z)}.$$

V-measure là trung bình điều hòa của hai thành phần:

$$V=\frac{2hc}{h+c}.$$

Chỉ số Rand hiệu chỉnh (ARI) đo mức độ phù hợp giữa các cặp clip, có hiệu chỉnh mức phù hợp ngẫu nhiên [@ari1985]:

$$\mathrm{ARI}=\frac{P-AB/M}{(A+B)/2-AB/M}.$$

Thông tin tương hỗ hiệu chỉnh (AMI) bổ sung góc nhìn dựa trên lượng thông tin chung giữa hai phân hoạch, hiệu chỉnh theo kỳ vọng ngẫu nhiên [@ami2010]:

$$\mathrm{AMI}=\frac{I(Y;Z)-\mathbb{E}[I(Y;Z)]}{[H(Y)+H(Z)]/2-\mathbb{E}[I(Y;Z)]}.$$

Cả ba chỉ số đều đạt giá trị tối đa là 1 và bất biến trước các phép hoán vị nhãn cụm.

### 4.3.2 Độ ổn định của quá trình học

Độ ổn định của mô hình được đánh giá thông qua độ lệch chuẩn (SD) của các chỉ số trên năm hạt giống ngẫu nhiên 501–505. Đối với mục tiêu MAP, quá trình hội tụ được theo dõi qua hàm mục tiêu $\mathcal{J}$ và độ thay đổi lớn nhất của ma trận phân phối chủ đề $\Theta$. Tiêu chí dừng định lượng đảm bảo thuật toán đạt nghiệm ổn định trước khi kết thúc ngân sách lặp.

## 4.4 Kịch bản thực nghiệm và kết quả

### 4.4.1 Đánh giá quá trình huấn luyện và ảnh hưởng của các thành phần

**Quá trình hội tụ của mục tiêu MAP.** Trên toàn bộ 493 clip, TriG-LDA học ma trận $\Theta$ kích thước $493 \times 11$ và ma trận $\Phi$ kích thước $11 \times 11.500$. Cả 11 chủ đề đều xuất hiện trong kết quả gán chủ đề trội. 

[FIG:convergence]

Hình 4.2 Diễn biến mục tiêu MAP của TriG-LDA trên toàn tập dữ liệu

Tại hạt giống 501, hàm mục tiêu $\mathcal{J}$ tăng từ $-2.328.508,37$ lên $-2.225.412,39$. Khoảng 96,09% tổng mức tăng đạt được trong 50 vòng đầu và 98,07% đạt được ở vòng 200. Cả năm lần huấn luyện toàn tập đạt tiêu chí dừng định lượng ở vòng 580, xác nhận tính hội tụ trơn tru của thuật toán generalized EM.

**Ảnh hưởng của số lượng phân đoạn thời gian.** Bảng 4.4 và Hình 4.3 khảo sát chất lượng phân nhóm khi thay đổi số phân đoạn thời gian $m$ từ 1 đến 8 trong cùng quy trình phân cụm phổ TSSC.

Bảng 4.4 Chất lượng phân nhóm khi thay đổi số phân đoạn thời gian ở nhánh TSSC

| Số phân đoạn $m$ | V-measure |
|---|---|
| 1 (Toàn clip) | 0,68112 |
| 2 | 0,68024 |
| 3 (Ba phân đoạn) | 0,71271 |
| 4 | 0,68239 |
| 5 | 0,69706 |
| 6 | 0,67924 |
| 7 | 0,66669 |
| 8 | 0,65847 |

[FIG:segments]

Hình 4.3 Chất lượng phân nhóm khi thay đổi số phân đoạn ở nhánh TSSC

Kết quả chỉ ra rằng cấu hình ba phân đoạn ($m = 3$) đạt điểm V-measure cao nhất ($0,71271$), tăng rõ rệt so với biểu diễn một đoạn ($0,68112$). Khi $m > 3$, không gian biểu diễn bị phân mảnh và thưa hóa nghiêm trọng khiến điểm số suy giảm, chứng minh tính tối ưu của việc chia ba giai đoạn tương đối (đầu, giữa, cuối).

**Vai trò của biểu diễn, khởi tạo và điều chuẩn đồ thị.** Bảng 4.5 bóc tách vai trò của từng thành phần trong mô hình MAP.

Bảng 4.5 Phân tích bóc tách các thành phần kỹ thuật của mô hình MAP

| Biểu diễn | Khởi tạo | $\rho$ | V-measure |
|---|---|---|---|
| Toàn clip | Ngẫu nhiên | 0 | 0,61198 |
| Ba đoạn | Ngẫu nhiên | 0 | 0,62899 |
| Ba đoạn | Phổ | 0 | 0,65425 |
| Ghép | Ngẫu nhiên | 0 | 0,62180 |
| Ghép | Ngẫu nhiên | 1 | 0,70282 |
| Ghép | Phổ | 0 | 0,65920 |
| Ghép | Phổ | 0,1 | 0,66940 |
| Ghép | Phổ | 1 (TriG-LDA) | 0,70806 |
| Ghép | Phổ | 10 | 0,62504 |

Dữ liệu cho thấy:
1. Chuyển từ biểu diễn toàn clip sang ba đoạn giúp V-measure tăng từ $0,61198$ lên $0,62899$.
2. Khởi tạo phổ đóng vai trò quyết định đưa nghiệm ban đầu vào lưu vực tốt, nâng V-measure từ $0,62180$ lên $0,65920$ (khi $\rho = 0$).
3. Bổ sung phạt đồ thị với $\rho = 1$ giúp V-measure tăng thêm $0,04886$, đạt $0,70806$. Khi phạt quá mạnh ($\rho = 10$), ràng buộc lân cận lấn át dữ liệu quan sát khiến điểm số giảm xuống $0,62504$.

### 4.4.2 Đối sánh với nghiên cứu cơ sở

Bảng 4.6 trình bày kết quả đối sánh toàn diện giữa mô hình Gibbs LDA cơ sở tái lập và các phương pháp đề xuất trên toàn bộ 493 clip.

Bảng 4.6 Chất lượng phân nhóm của mô hình cơ sở và các phương pháp đề xuất

| Phương pháp | Homogeneity $h$ | Completeness $c$ | V-measure $V$ | ARI | AMI |
|---|---|---|---|---|---|
| Gibbs LDA cơ sở | 0,60748 | 0,62261 | 0,61491 | 0,41829 | 0,59463 |
| Gibbs ba đoạn, ngẫu nhiên | 0,61156 | 0,63926 | 0,62509 | 0,46551 | 0,60511 |
| Gibbs ba đoạn, khởi tạo phổ | 0,63163 | 0,61955 | 0,62553 | 0,41373 | 0,60608 |
| Gibbs ghép, ngẫu nhiên | 0,62448 | 0,65325 | 0,63843 | 0,48746 | 0,61920 |
| Gibbs ghép, khởi tạo phổ | 0,63614 | 0,65720 | 0,64649 | 0,47471 | 0,62761 |
| Phương pháp phân cụm phổ TSSC | 0,72682 | 0,69914 | 0,71271 | 0,51038 | 0,69795 |
| Mô hình chủ đề TriG-LDA ($\rho = 1$) | 0,66609 | 0,75567 | 0,70806 | 0,47228 | 0,69255 |
| Mô hình chủ đề TriG-LDA ($\rho = 0$) | 0,66253 | 0,65590 | 0,65920 | 0,46464 | 0,64149 |

[FIG:results]

Hình 4.4 Đối sánh chất lượng phân nhóm giữa các phương pháp trên toàn tập dữ liệu

Từ Bảng 4.6 và Hình 4.4, ghi nhận hai kết quả cốt lõi:
1. **Phương pháp phân cụm phổ TSSC** đạt hiệu năng phân nhóm cứng cao nhất trên mọi độ đo: $V = 0,71271$, $h = 0,72682$, $\mathrm{ARI} = 0,51038$ và $\mathrm{AMI} = 0,69795$. Độ lệch chuẩn của TSSC qua năm hạt giống bằng $0$, thể hiện tính ổn định tuyệt đối.
2. **Mô hình chủ đề TriG-LDA ($\rho = 1$)** đạt $V = 0,70806$, cải thiện $+0,09315$ điểm V-measure (tăng $15,15\%$ tương đối) so với Gibbs LDA cơ sở ($0,61491$). Đồng thời, TriG-LDA đạt chỉ số Completeness cao nhất ($c = 0,75567$), chứng minh khả năng gom trọn vẹn các đoạn thuộc cùng một lớp hành vi vào chủ đề tương ứng.

Bảng 4.7 ghi lại các mốc công bố trong luận án gốc của Duckworth [@duckworth2017].

Bảng 4.7 Mốc LDA trong nghiên cứu của Duckworth với thiết lập gốc

| Thiết lập tài liệu gốc | Clip được phân loại | V-measure |
|---|---|---|
| Vật thể được học tự động, Hình 6.13(a) | 487 | 0,63 |
| Vật thể được chú giải SOMa, Hình 6.13(b) | 486 | 0,71 |

So với nghiên cứu của Duckworth:
- Trong điều kiện tự học không giám sát hoàn toàn, TSSC ($V = 0,71271$) vượt qua mốc tự động của Duckworth ($0,63$) tới $0,08271$ điểm, đồng thời vượt qua cả mốc $0,71$ vốn đòi hỏi con người can thiệp chú giải vật thể thủ công (SOMa).
- TriG-LDA ($V = 0,70806$) tiệm cận sát nút mốc $0,71$ trong khi đánh giá đủ 493 clip mà không loại trừ bất kỳ quan sát khó nào như nghiên cứu gốc.

## 4.5 Thảo luận kết quả và ý nghĩa ứng dụng

**Cơ chế cải thiện từ biểu diễn ba phân đoạn thời gian.** Việc phân tách thành ba khoảng thời gian tương đối giải quyết triệt để vấn đề mất thứ tự thời gian của cách tiếp cận Bag-of-Words truyền thống. Các hành vi có cùng tập thao tác nhưng đảo ngược thứ tự xuất hiện (ví dụ: lấy cốc trước khi rót nước so với cất cốc sau khi uống) được biểu diễn bằng các tọa độ phân đoạn khác nhau, giúp đồ thị lân cận phân tách chính xác ranh giới giữa các lớp hành vi.

**Sự đánh đổi giữa mô hình phân biệt (TSSC) và mô hình sinh xác suất (TriG-LDA).** Kết quả thực nghiệm minh chứng rõ nét sự đánh đổi toán học giữa hai lớp phương pháp:
- Nhánh TSSC hoạt động như một bộ phân cụm phân biệt, tối ưu trực tiếp bài toán cắt chuẩn hóa đa tạp trên vector TF-IDF đã được lọc nhiễu. Do đó, TSSC đạt độ sắc nét cụm rất cao ($h = 0,72682$) và chỉ số ARI vượt trội ($0,51038$).
- Nhánh TriG-LDA tối ưu hóa hàm hợp lý đa thức trên số đếm nguyên kết hợp tiên nghiệm làm trơn Dirichlet $\alpha = 1,5$. Tác động làm trơn này kéo các phân phối $\Theta$ về phía phân bố đều, khiến độ sắc nét $h$ giảm xuống $0,66609$, nhưng đổi lại chỉ số Completeness $c$ tăng vọt lên $0,75567$. Quan trọng nhất, TriG-LDA cung cấp ma trận $\Phi$ biểu diễn phân phối từ vựng đặc trưng, đáp ứng yêu cầu giải thích ngữ nghĩa cấu thành từng hành vi mà các phương pháp phân cụm phẳng không thể cung cấp.

**Giới hạn thực nghiệm.** Đánh giá hiện tại được thực hiện trên 493 clip đã được cắt sẵn ranh giới trong cùng một không gian bếp của Đại học Leeds với số cụm $K = 11$ cố định. Khả năng khái quát sang các không gian sinh hoạt mới và bài toán phân đoạn trực tuyến từ luồng video liên tục là các hướng cần tiếp tục kiểm chứng.

## 4.6 Tổng kết chương

Thực nghiệm trên 493 clip của bộ dữ liệu Leeds Kitchen đã chứng minh tính hiệu quả của các phương pháp đề xuất:
- Phương pháp phân cụm phổ TSSC xác lập hiệu năng phân nhóm cao nhất ($V = 0,71271$, $\mathrm{ARI} = 0,51038$), vượt qua mốc LDA công bố của Duckworth ($0,71$).
- Mô hình chủ đề TriG-LDA nâng cao chất lượng phân nhóm của họ mô hình chủ đề từ $0,61491$ lên $0,70806$, đồng thời trích xuất phân phối từ vựng $\Phi$ phục vụ diễn giải ngữ nghĩa.
- Khảo sát bóc tách thành phần làm rõ vai trò quyết định của biểu diễn ba phân đoạn và cơ chế khởi tạo phổ đối với sự hội tụ của mô hình.
