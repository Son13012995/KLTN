# Thực nghiệm và đánh giá

Chương này đánh giá hiệu năng phân nhóm hành vi con người của phương pháp phân cụm phổ ba phân đoạn thời gian (TSSC) và mô hình chủ đề điều chuẩn đồ thị (TriG-LDA) trên bộ dữ liệu hoạt động trong khu bếp của Đại học Leeds. TSSC là phương pháp phân cụm chính; TriG-LDA được khảo sát như một mở rộng cung cấp phân phối chủ đề. Thực nghiệm xem xét ảnh hưởng của số phân đoạn, đối sánh chất lượng phân nhóm trên cùng tập clip và phân tích sự khác nhau giữa đầu ra phân hoạch với đầu ra xác suất.

## Nền tảng môi trường thực nghiệm

### Phần cứng và phần mềm

Các mô hình được thực thi trên máy tính cá nhân có cấu hình trình bày tại Bảng 4.1. Toàn bộ tính toán được thực hiện trên CPU; thư viện Numba hỗ trợ tăng tốc các vòng lặp cập nhật số học. Bước phân cụm và học chủ đề không sử dụng GPU.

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

### Tham số và giao thức thực nghiệm

Mô hình thiết lập số chủ đề $K = 11$ tương ứng với 11 lớp hành vi tham chiếu và chia mỗi clip thành ba phân đoạn thời gian tương đối ($m = 3$). Từ vựng chủ đề giữ lại những graphword xuất hiện trong ít nhất sáu clip quan sát ($\mathrm{df} \ge 6$). Tham số điều chuẩn đồ thị khảo sát trong tập $\rho \in \{0; 0,1; 1; 10\}$, với $\rho = 1$ là cấu hình mặc định của TriG-LDA.

Bảng 4.2 Tham số học của các mô hình thực nghiệm

| Thành phần | Thiết lập |
|---|---|
| Biểu diễn TSSC | Ba phân đoạn theo trung điểm; TF-IDF và chuẩn hóa L2 |
| Biểu diễn TriG-LDA | Số đếm toàn clip ghép ba phân đoạn ($4V$ chiều) |
| Phân cụm phổ | Laplacian chuẩn hóa, bộ giải ARPACK; K-means với 20 khởi tạo |
| Khởi tạo phân phối chủ đề | 90% khối lượng theo cụm TSSC, 10% phân bố đều |
| Tiên nghiệm MAP (TriG-LDA) | $\alpha = 1,5$; $\beta = 1 + 0,03/4$ đối với biểu diễn ghép |
| Hệ số đồ thị khảo sát | $\rho \in \{0; 0,1; 1; 10\}$ |
| Số vòng lặp MAP | Tối thiểu 40, tối đa 600 vòng |
| Tiêu chí dừng MAP | Biến thiên tương đối $\mathcal{J} < 10^{-7}$ và biến thiên lớn nhất của $\Theta < 10^{-4}$ (3 vòng liên tiếp) |
| Cập nhật $\Theta$ | Ba lượt quét hàng Gauss–Seidel trong mỗi bước M |
| Tiên nghiệm Gibbs LDA | $\alpha = 0,5$; $\eta = 0,03 / \text{số kênh biểu diễn}$ |
| Lấy mẫu Gibbs | 1.000 lượt quét lấy mẫu |

Mỗi cấu hình được chạy với năm hạt giống ngẫu nhiên 501–505 trên cùng 493 clip. Các điểm báo cáo là trung bình trên năm lần chạy; độ lệch chuẩn mô tả biến thiên theo hạt giống. Toàn bộ clip tham gia xây dựng biểu diễn và phân cụm, sau đó được chấm với nhãn tham chiếu. Đây là đánh giá phân cụm trên toàn tập quan sát, không phải độ chính xác của một bộ phân loại được huấn luyện bằng nhãn.

## Bộ dữ liệu và tiền xử lý

### Nguồn dữ liệu và đặc điểm quan sát

Bộ dữ liệu Mobile robot observing kitchen activities của Đại học Leeds [@leeds2016] được thu nhận bởi robot di động tuần tra trong khu bếp và không gian sinh hoạt chung. Dữ liệu cung cấp chuỗi tọa độ khớp xương người ước lượng, vị trí robot, tọa độ vật thể và các đoạn hoạt động đã được gán nhãn tham chiếu. Nguồn truy cập trực tiếp là https://doi.org/10.5518/86. Tập dữ liệu gồm 493 clip thuộc 11 lớp hành vi (rửa đồ, lấy đồ từ tủ lạnh, dùng ấm nước, bỏ rác, lấy khăn giấy, thao tác máy in, lấy bản in, lấy túi trà, dùng máy nước, hâm thức ăn, mở cửa đôi).

Bộ vật thể sử dụng 14 tâm cụm được học tự động từ đám mây điểm và các định danh vật thể được chọn theo mã nguồn của Duckworth. Thực nghiệm không sử dụng bộ 12 vật thể SOMa chú giải thủ công. Nhãn hành vi không đi vào các bước lọc từ, tính TF-IDF, dựng đồ thị hoặc ước lượng phân hoạch. Ranh giới clip và số cụm vẫn được cung cấp trước, nên tính không giám sát được xác định ở bước học nhóm hành vi từ biểu diễn quan hệ đã có.

Bảng 4.3 Quy mô dữ liệu và kích thước biểu diễn trên toàn tập

| Đại lượng | Giá trị |
|---|---|
| Clip; bản ghi nguồn; đợt thu thập | 493; 210; 5 |
| Lớp hành vi tham chiếu; cụm được thiết lập | 11; 11 |
| Vật thể ngữ cảnh | 14 tâm cụm học từ đám mây điểm |
| Từ vựng graphword ban đầu | 20.647 |
| Từ giữ lại ở nhánh chủ đề ($\mathrm{df} \ge 6$) | 2.875 |
| Chiều biểu diễn ghép của TriG-LDA | 11.500 |

![Hình 4.1 Phân bố số lượng clip theo 11 lớp hành vi tham chiếu](figures/dataset.png){#fig:dataset}

Từ 20.647 graphword ban đầu được trích xuất từ chuỗi quan hệ không gian định tính, bộ lọc tần suất tài liệu $\mathrm{df} \ge 6$ giữ lại $V = 2.875$ từ vựng đặc trưng. Khi ghép một kênh toàn cục với ba kênh thời gian tương đối, mỗi đoạn quan sát được biểu diễn bằng một vector $11.500$ chiều.

### Áp dụng quy trình tiền xử lý

Các quan hệ không gian định tính (khoảng cách, hướng di chuyển) giữa các bộ phận cơ thể và vật thể được xác định theo quy trình cơ sở, tạo thành các episode và graphlet. Mỗi lần xuất hiện graphlet mang khoảng thời gian $[s_o, e_o]$. Phương pháp xác định trung điểm tương đối $t_o = (s_o + e_o)/(2T_d)$ để gán vào một trong ba phân đoạn thời gian (đầu, giữa, cuối).

Nhánh phân cụm phổ áp dụng trọng số sublinear TF-IDF riêng trên từng phân đoạn để giảm ảnh hưởng của số đếm lớn và các quan hệ phổ biến. Đồ thị lân cận thích nghi cục bộ được xây dựng với $q = \lceil\sqrt{D}\rceil = 23$ láng giềng gần nhất. TSSC sử dụng Laplacian chuẩn hóa để tìm biểu diễn phổ. TriG-LDA dùng Laplacian chưa chuẩn hóa của cùng đồ thị trong số hạng phạt; hai ma trận có vai trò khác nhau như đã định nghĩa ở Chương 3.

## Các tiêu chí đánh giá

### Chất lượng phân cụm

V-measure ($V$) được chọn làm thước đo chính vì kết hợp hai khía cạnh bổ sung: tính đồng nhất $h$ (Homogeneity) của từng cụm và tính đầy đủ $c$ (Completeness) của từng lớp hành vi tham chiếu [@vmeasure2007]. Gọi $Y$ là tập nhãn tham chiếu, $Z$ là tập mã cụm dự đoán và $H$ là entropy:

$$h=1-\frac{H(Y\mid Z)}{H(Y)},\qquad c=1-\frac{H(Z\mid Y)}{H(Z)}.$$

V-measure là trung bình điều hòa của hai thành phần:

$$V=\frac{2hc}{h+c}.$$

Chỉ số Rand hiệu chỉnh (ARI) đo mức độ phù hợp giữa các cặp clip, có hiệu chỉnh mức phù hợp ngẫu nhiên [@ari1985]. Với bảng giao $n_{ij}$ giữa lớp $i$ và cụm $j$, gọi $a_i,b_j$ là tổng hàng, tổng cột và $n$ là số clip. Đặt:

$$P=\sum_{i,j}\binom{n_{ij}}{2},\quad A=\sum_i\binom{a_i}{2},\quad B=\sum_j\binom{b_j}{2},\quad M=\binom{n}{2}.$$

Khi đó:

$$\mathrm{ARI}=\frac{P-AB/M}{(A+B)/2-AB/M}.$$

Thông tin tương hỗ hiệu chỉnh (AMI) bổ sung góc nhìn dựa trên lượng thông tin chung giữa hai phân hoạch, hiệu chỉnh theo kỳ vọng ngẫu nhiên [@ami2010]:

$$\mathrm{AMI}=\frac{I(Y;Z)-\mathbb{E}[I(Y;Z)]}{[H(Y)+H(Z)]/2-\mathbb{E}[I(Y;Z)]}.$$

V nằm trong khoảng từ 0 đến 1; ARI và AMI có thể âm khi mức phù hợp thấp hơn kỳ vọng ngẫu nhiên. Các chỉ số đều bất biến khi hoán vị tên cụm và có giá trị tối đa là 1. Với entropy ở mẫu số bằng không, thành phần $h$ hoặc $c$ tương ứng được quy ước bằng một; khi $h+c=0$, quy ước $V=0$.

### Độ ổn định của quá trình học

Độ ổn định của mô hình được đánh giá thông qua độ lệch chuẩn (SD) của các chỉ số trên năm hạt giống ngẫu nhiên 501–505. Đối với mục tiêu MAP, quá trình hội tụ được theo dõi qua hàm mục tiêu $\mathcal{J}$ và độ thay đổi lớn nhất của ma trận phân phối chủ đề $\Theta$. Quá trình học kết thúc khi đồng thời đạt hai ngưỡng trong Bảng 4.2 hoặc khi hết số vòng cho phép. Điểm phân cụm được đánh giá bằng nhãn tham chiếu, độc lập với mục tiêu MAP.

## Kịch bản thực nghiệm và kết quả

### Ảnh hưởng của số đoạn và các thành phần mô hình

**Ảnh hưởng của số lượng phân đoạn thời gian.** Bảng 4.4 và Hình 4.2 khảo sát chất lượng phân nhóm khi thay đổi số phân đoạn thời gian $m$ từ 1 đến 8 trong cùng quy trình phân cụm phổ TSSC.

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

![Hình 4.2 Chất lượng phân nhóm khi thay đổi số phân đoạn ở nhánh TSSC](figures/segments.png){#fig:segments}

Trong dải khảo sát, ba phân đoạn đạt V-measure cao nhất, tăng 0,03160 so với một phân đoạn. Điểm số không tăng đều theo số đoạn: từ 0,68239 ở bốn đoạn lên 0,69706 ở năm đoạn, rồi giảm còn 0,65847 ở tám đoạn. Việc thêm phân đoạn làm tăng số cột tiềm năng và chia số lần xuất hiện vào nhiều ô hơn. Kết quả cung cấp căn cứ thực nghiệm để chọn ba đoạn cho tập dữ liệu này; chưa xác lập một số đoạn tối ưu cho mọi tập quan sát.

**Quá trình hội tụ của mục tiêu MAP.** Trên toàn bộ 493 clip, TriG-LDA học ma trận $\Theta$ kích thước $493 \times 11$ và ma trận $\Phi$ kích thước $11 \times 11.500$. Cả 11 chủ đề đều xuất hiện trong kết quả gán chủ đề trội.

![Hình 4.3 Diễn biến mục tiêu MAP của TriG-LDA trên toàn tập dữ liệu](figures/convergence.png){#fig:convergence}

Tại hạt giống 501, hàm mục tiêu $\mathcal{J}$ tăng từ $-2.328.508,37$ lên $-2.225.412,39$. Khoảng 96,09% tổng mức tăng đạt được trong 50 vòng đầu và 98,07% đạt được ở vòng 200. Cả năm lần huấn luyện toàn tập đạt tiêu chí dừng định lượng ở vòng 580, đáp ứng hai ngưỡng đã công bố trong ngân sách 600 vòng. Mốc 150–200 trên đường cong chỉ cho thấy mức thay đổi nhỏ trên thang hiển thị; tiêu chí dừng được thỏa ở vòng 580.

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

Các cấu hình MAP ở Bảng 4.5 được so sánh với cùng ngân sách tối đa 600 vòng; một số cấu hình dừng ở giới hạn này khi chưa đạt tiêu chí hội tụ. Vì vậy, bảng không thể được diễn giải như so sánh giữa toàn bộ các nghiệm đã hội tụ. Giới hạn này cũng áp dụng cho cấu hình $\rho=0$ được báo cáo lại ở Bảng 4.6.

Khi khởi tạo ngẫu nhiên và bỏ phạt đồ thị, chuyển từ toàn clip sang ba đoạn làm V tăng từ 0,61198 lên 0,62899. Với biểu diễn ghép, khởi tạo phổ nâng V từ 0,62180 lên 0,65920. Thêm phạt đồ thị ở $\rho=1$ đưa điểm lên 0,70806; tăng tiếp lên $\rho=10$ làm điểm giảm còn 0,62504. Các cặp đối chiếu cho thấy lợi ích phụ thuộc cách kết hợp biểu diễn, khởi tạo và mức điều chuẩn, thay vì tăng theo từng thành phần một cách độc lập.

### Đối sánh với nghiên cứu cơ sở

Bảng 4.6 trình bày kết quả đối sánh giữa mô hình Gibbs LDA cơ sở tái lập và các phương pháp đề xuất trên toàn bộ 493 clip.

Bảng 4.6 Chất lượng phân nhóm của mô hình cơ sở và các phương pháp đề xuất

| Phương pháp | Homogeneity $h$ | Completeness $c$ | V-measure $V$ | ARI | AMI |
|---|---|---|---|---|---|
| Gibbs LDA cơ sở | 0,60748 | 0,62261 | 0,61491 | 0,41829 | 0,59463 |
| Gibbs ba đoạn, ngẫu nhiên | 0,61156 | 0,63926 | 0,62509 | 0,46551 | 0,60511 |
| Gibbs ba đoạn, khởi tạo phổ | 0,63163 | 0,61955 | 0,62553 | 0,41373 | 0,60608 |
| Gibbs ghép, ngẫu nhiên | 0,62448 | 0,65325 | 0,63843 | 0,48746 | 0,61920 |
| Gibbs ghép, khởi tạo phổ | 0,63614 | 0,65720 | 0,64649 | 0,47471 | 0,62761 |
| TSSC (phân cụm phổ) | 0,72682 | 0,69914 | 0,71271 | 0,51038 | 0,69795 |
| TriG-LDA $(\rho=1)$ | 0,66609 | 0,75567 | 0,70806 | 0,47228 | 0,69255 |
| TriG-LDA $(\rho=0)$ | 0,66253 | 0,65590 | 0,65920 | 0,46464 | 0,64149 |

![Hình 4.4 Đối sánh chất lượng phân nhóm giữa các phương pháp trên toàn tập dữ liệu](figures/results.png){#fig:results}

TSSC đạt V-measure 0,71271, tăng 0,09780 so với Gibbs LDA cơ sở 0,61491, tương đương 15,91% tính theo điểm cơ sở. Trong các phương pháp ở Bảng 4.6, TSSC cũng đạt $h$, ARI và AMI cao nhất. Độ lệch chuẩn V qua năm hạt giống là 0,00000; kiểm tra quan hệ cùng cụm cho thấy phân hoạch không đổi giữa năm lần chạy, dù số hiệu cụm có thể bị hoán vị. Kết quả này mô tả độ ổn định trong năm khởi tạo được khảo sát.

TriG-LDA với $\rho=1$ đạt V 0,70806 và có tính đầy đủ cao nhất trong bảng, $c=0,75567$. So với TSSC, tính đồng nhất giảm từ 0,72682 xuống 0,66609, còn tính đầy đủ tăng từ 0,69914 lên 0,75567. Do đó, TSSC được chọn làm đầu ra phân nhóm chính; TriG-LDA bổ sung phân phối clip–chủ đề $\Theta$ và chủ đề–từ $\Phi$ để xem xét cấu trúc quan hệ của từng chủ đề.

Bảng 4.7 Mốc LDA của Duckworth theo nguồn thông tin vật thể

| Thiết lập tài liệu gốc | Clip được phân loại | V-measure |
|---|---|---|
| 14 vật thể học tự động, Hình 6.13(a) | 487 | 0,63 |
| 12 vật thể SOMa chú giải thủ công, Hình 6.13(b) | 486 | 0,71 |

Mốc 0,63 là tham chiếu chính từ luận án Duckworth vì cùng hướng sử dụng vật thể học tự động [@duckworth2017]. Khóa luận giữ nguồn vật thể này và không bổ sung chú giải SOMa vào bước học. TSSC đạt 0,71271 trên 493 clip, còn nghiên cứu gốc báo cáo 0,63 trên 487 clip được chấp nhận sau ngưỡng xác suất chủ đề 0,3. Sự khác nhau về số clip và quy tắc chấp nhận khiến hai điểm này là đối chiếu tài liệu, không phải mức tăng được đo trong cùng giao thức. Mức cải thiện trực tiếp được tính với Gibbs LDA tái lập trên cùng 493 clip ở Bảng 4.6. Mốc SOMa được ghi để phân biệt thiết lập vật thể, không dùng làm đối chứng chính.

## Thảo luận kết quả và ý nghĩa ứng dụng

Biểu diễn ba đoạn bổ sung vị trí tương đối ở mức toàn clip cho các graphword, trong khi mỗi graphlet đã mang quan hệ thời gian cục bộ. Khảo sát một đến tám đoạn cho thấy cách phân chia đầu, giữa và cuối phù hợp nhất trong phạm vi dữ liệu đã đánh giá. Tuy vậy, các lần xuất hiện trong cùng một đoạn vẫn được cộng gộp, nên biểu diễn chưa giữ đầy đủ thứ tự chi tiết. Tần suất và vị trí quan hệ là cơ sở phân nhóm; tên hành vi được đối chiếu sau khi học.

TSSC và TriG-LDA sử dụng hai mục tiêu khác nhau. TSSC phân nhóm từ không gian phổ của đồ thị TF-IDF, còn TriG-LDA tối ưu mức phù hợp của số đếm với mô hình chủ đề, tiên nghiệm và phạt Laplacian. Sau bước MAP, ARI giữa phân hoạch chủ đề cuối và phân hoạch TSSC ban đầu là 0,52276, cho thấy mô hình xác suất đã thay đổi phép gán nhóm. Sự tăng tính đầy đủ đi cùng giảm tính đồng nhất phù hợp với sự khác nhau này. Các thí nghiệm hiện tại chưa tách riêng ảnh hưởng của tiên nghiệm khỏi thay đổi biểu diễn và mục tiêu, nên không thể quy toàn bộ chênh lệch cho riêng tác động làm trơn Dirichlet.

Trong kịch bản dịch vụ ở Chương 1, TSSC cung cấp các nhóm clip để tổng hợp và xem lại những mẫu tương tác lặp lại; $\Phi$ của TriG-LDA cung cấp các graphword đặc trưng để người phân tích diễn giải chủ đề. Khả năng truy xuất từ vựng chưa đồng nghĩa với một đánh giá định lượng về chất lượng diễn giải ngữ nghĩa. Bước kiểm chứng tiếp theo cần đối chiếu graphword, clip đại diện và nhận xét của người sử dụng.

Phạm vi kết luận là phân cụm không dùng nhãn hành vi trên 493 clip trong cùng một không gian, với số cụm và ranh giới clip có trước. Việc sử dụng vật thể học tự động giúp giữ nhánh đầu vào tương ứng mốc 0,63 của Duckworth; nó không loại bỏ các điều kiện đầu vào này. Số đoạn được chọn từ khảo sát trên cùng tập quan sát. Để đánh giá khả năng áp dụng rộng hơn, cần cố định thiết lập rồi kiểm tra trên dữ liệu thu thập độc lập, có cách bố trí vật thể và phân bố hoạt động khác.

## Tổng kết chương

TSSC đạt V-measure 0,71271 và cải thiện 0,09780 so với Gibbs LDA tái lập trong cùng giao thức. Khảo sát số đoạn hỗ trợ lựa chọn ba phần thời gian cho đầu ra phân cụm chính. TriG-LDA đạt V 0,70806, đồng thời cung cấp các phân phối chủ đề để phân tích từ vựng quan hệ. Đối chiếu với luận án Duckworth được đặt ở mốc vật thể học tự động 0,63, có nêu rõ khác biệt về số clip được chấp nhận.
