# Chương 4 Thực nghiệm và đánh giá

Chương này kiểm tra TriG-LDA trên dữ liệu Leeds bằng phân cụm toàn tập và gán nhóm cho ngày chưa tham gia huấn luyện. Kết quả lấy từ lượt học mới ngày 25/10/2026, gồm 1.730 lần fit với năm seed 501–505. Các phương pháp dùng cùng dữ liệu, phép chia và quy tắc chấm; phân tích thành phần, hội tụ và tái lập giúp xác định giới hạn kết luận.

## 4.1 Nền tảng môi trường thực nghiệm

### 4.1.1 Môi trường thực thi và phạm vi đo thời gian

Các mô hình chạy trên CPU trong môi trường Python độc lập. Manifest ghi nhận phần mềm ở Bảng 4.1; Numba tăng tốc vòng lặp số học. Môi trường vẽ hình và dàn trang được tách khỏi môi trường huấn luyện.

Bảng 4.1 Môi trường phần mềm của lượt huấn luyện mới

| Thành phần | Phiên bản | Vai trò |
|---|---|---|
| Hệ điều hành | Windows 11 build 26300 | Thực thi trên máy hiện tại |
| Python | 3.12.10 64 bit | Ngôn ngữ và môi trường chạy |
| NumPy và SciPy | 2.3.5 và 1.18.1 | Ma trận và tính toán khoa học |
| scikit-learn | 1.9.1 | Phân cụm và chỉ số đánh giá |
| Numba | 0.68.0 | Tăng tốc vòng lặp CPU |
| lda | 3.0.2 | Lấy mẫu Gibbs LDA |
| joblib | 1.6.0 | Lưu và nạp trạng thái mô hình |

Tổng thời gian là 15.025,85 giây, khoảng 4 giờ 10 phút 26 giây, cho toàn bộ các nhóm thực nghiệm. Đầu vào là ma trận graphlet đã chuẩn bị và kiểm tra hash; lượt chạy không trích lại QSR hay tư thế từ raw. Manifest chưa ghi đầy đủ CPU, RAM, tải nền và số luồng, nên thời gian này không được dùng để xếp hạng tốc độ thuật toán hoặc khẳng định thời gian thực.

### 4.1.2 Cấu hình mô hình và điều kiện dừng

TriG-LDA ghép counts với hard3, giữ từ xuất hiện trong ít nhất sáu clip train. Khởi tạo Θ dành khối lượng 0,9 cho chủ đề Spectral và 0,1 phân bố đều. Phương pháp chính dùng ρ = 1; λ tỷ lệ với khối lượng token trung bình train.

Bảng 4.2 Các tham số học và suy luận chính

| Thành phần | Thiết lập |
|---|---|
| Số chủ đề và số đoạn | K = 11; m = 3 |
| Ngưỡng từ vựng chủ đề | Document frequency trên train ≥ 6 |
| Prior MAP | α = 1,5; β = 1 + 0,03/4 cho biểu diễn ghép |
| Ngân sách MAP | Tối đa 600 vòng; tối thiểu 40 vòng |
| Điều kiện dừng MAP | Thay đổi tương đối J < 10⁻⁷ và max biến thiên Θ < 10⁻⁴ trong ba vòng liên tiếp |
| Cập nhật Θ | Ba lượt quét hàng trong mỗi bước M |
| Suy luận MAP | Tối đa 500 vòng; biến thiên Θ < 10⁻⁸ trong ba vòng liên tiếp |
| Prior Gibbs | α = 0,5; η = 0,03/số kênh |
| Ngân sách Gibbs | 1.000 sweep; fold-in tối đa 500 vòng ở các biến thể mới |
| Seed | 501, 502, 503, 504, 505 |

Hai bộ suy luận khác prior; 600 vòng MAP không tương đương 1.000 sweep Gibbs về chi phí hoặc chất lượng tối ưu. Gibbs nguồn dùng bộ gán 5 láng giềng của giao thức tái lập cho ngày giữ lại; Gibbs hard3 và joint mới dùng fold-in. Vì vậy, đối sánh nguồn đánh giá cả hệ thống, còn đóng góp khởi tạo hoặc đồ thị cần các cặp cùng họ.

### 4.1.3 Các nhóm thực nghiệm

Hai mươi cấu hình gồm 16 MAP và bốn Gibbs mới. Các MAP còn được học trong vòng lựa chọn cấu hình. Giữ riêng ngày ngoài và ngày validation tạo mười tập train ba ngày khác nhau; mỗi mô hình có thể cung cấp dự đoán cho hai ngày bị loại ở các vai trò tương ứng, không học bằng ngày ngoài.

Bảng 4.3 Số lần fit mới theo nhóm thực nghiệm

| Nhóm | Số lần fit |
|---|---:|
| 20 cấu hình chủ đề × 6 tập toàn tập/ngoài × 5 seed | 600 |
| 16 cấu hình MAP × 10 tập train vòng trong × 5 seed | 800 |
| Gibbs nguồn, Spectral và PAM × 6 tập × 5 seed | 90 |
| Spectral với m = 1 đến 8 × 6 tập × 5 seed | 240 |
| Tổng | 1.730 |

Mỗi tổ hợp được fit mới, không tối ưu tiếp checkpoint cũ. MAP có thể trùng nghiệm nhưng vẫn chạy riêng. Số fit không phải cỡ mẫu thống kê: tất cả sử dụng các tổ hợp của cùng năm ngày.

## 4.2 Bộ dữ liệu và tiền xử lý cụ thể

### 4.2.1 Nguồn dữ liệu và tập đánh giá thống nhất

Dữ liệu Mobile robot observing kitchen activities của University of Leeds, DOI 10.5518/86, cung cấp tư thế người ước lượng, vị trí robot, ranh giới hoạt động và tài nguyên vật thể trong khu bếp chung [@leeds2016]. Khóa luận tiếp nhận bản phân đoạn công khai, không tự thu dữ liệu bằng robot.

Luận án cơ sở báo thiết lập 487 clip; một lượt tái lập gần nguồn chấp nhận 486 clip [@duckworth2017]. Benchmark hiện tại gồm 493 clip, 210 recording và 11 nhãn. Các số lượng khác nhau phản ánh tập mẫu và xử lý khác nhau. Bảng chính chỉ so phương pháp trên cùng 493 clip, không nhập điểm tác giả hay điểm của lượt 486 clip như cùng điều kiện.

### 4.2.2 Phân bố theo ngày và hành vi

Bảng 4.4 cho biết số clip và từ vựng train của từng phép chia. Ngày 06 có 175 clip, còn ngày 08 chỉ có 31. Ngày giữ lại bị loại khỏi fit mô hình và encoder. Toàn tập được chấm trên dữ liệu đã học, không phải test độc lập.

Bảng 4.4 Số clip và kích thước từ vựng của từng phép chia

| Tập giữ lại | Clip train | Clip đánh giá | Từ giữ lại | Chiều joint |
|---|---:|---:|---:|---:|
| Toàn tập | 493 | 493 | 2.875 | 11.500 |
| 05/04 | 347 | 146 | 2.122 | 8.488 |
| 06/04 | 318 | 175 | 1.953 | 7.812 |
| 07/04 | 457 | 36 | 2.750 | 11.000 |
| 08/04 | 462 | 31 | 2.555 | 10.220 |
| 11/04 | 388 | 105 | 2.369 | 9.476 |

Hình 4.1 thể hiện sự chênh lệch số clip giữa năm ngày. Phân bố lớp cũng không cân bằng: washing_up có 82 clip, take_from_fridge có 81, còn openning_double_doors có 11. Ngày 08 chỉ có ba nhãn, với 25/31 clip thuộc hai hoạt động in. Điểm trung bình vì vậy cần được xem cùng từng ngày. Bảng A.1 ở phụ lục cung cấp phân bố nhãn theo ngày; mã nhãn nguồn được giữ nguyên để truy vết.

[FIG:dataset]

Hình 4.1 Phân bố clip theo năm ngày ghi hình

Giữ ngày không đồng nghĩa giữ người hay căn bếp mới. Danh tính người giữa ngày chưa được dùng để xác lập giao thức độc lập theo người; kết quả chỉ mô tả chuyển ngày trong cùng nguồn dữ liệu.

### 4.2.3 Áp dụng biểu diễn và kiểm soát rò rỉ

Nhánh kế thừa chuyển tọa độ và vật thể thành quan hệ định tính rồi graphlet. Bank gốc có 20.647 từ; lọc toàn tập giữ 2.875 từ, tương ứng 11.500 cột joint. Mặt nạ được học riêng từng fold; không dùng mặt nạ toàn tập cho mọi phép chia.

Nhánh đồ thị dùng hard3 và TF-IDF riêng, chỉ học từ train và không thay số đếm trong likelihood. Bản đồ vật thể nguồn là điều kiện chung, không được học riêng từng fold. Occurrence lưu đầu mút theo bước quan sát; báo cáo không quy các bước thành giây hay coi khoảng bao là thời lượng hành vi đo được.

Các phép chia ngoài/trong không giao clip hoặc recording giữa train và test. Nhãn chỉ dùng để chấm và chọn validation. Không loại clip khó khỏi đánh giá. Overlap và duration chuẩn hóa sau mask train, giữ khối lượng joint bằng hai lần counts. Các kiểm tra này hạn chế rò rỉ trực tiếp, nhưng không xóa thiên lệch do nghiên cứu nhiều lần trên cùng dữ liệu.

## 4.3 Các khía cạnh và tiêu chí đánh giá

### 4.3.1 Chất lượng phân cụm toàn tập

Gọi Y là nhãn tham chiếu, Z là mã cụm và H là entropy. Tính đồng nhất h đo mức mỗi cụm chỉ chứa một lớp; tính đầy đủ c đo mức mỗi lớp nằm trong một cụm. V-measure kết hợp hai đại lượng [@vmeasure2007]:

$$h=1-\frac{H(Y\mid Z)}{H(Y)},\qquad c=1-\frac{H(Z\mid Y)}{H(Z)}.$$

$$V=\frac{2hc}{h+c}.$$

Khi entropy mẫu số bằng không, thành phần tương ứng được quy ước bằng một; khi h + c = 0 thì V = 0. V bất biến theo hoán vị cụm và không phải accuracy. Chấm toàn tập dùng argmax Θ_train cuối, không dùng nhãn khởi tạo hoặc fold-in lại train.

ARI bổ sung góc nhìn theo cặp phần tử và điều chỉnh mức phù hợp kỳ vọng ngẫu nhiên [@ari1985]. Đặt n_ij là bảng giao giữa lớp i và cụm j, a_i và b_j là tổng hàng và cột, n là tổng số phần tử. Gọi P = Σ_ij binom(n_ij,2), A = Σ_i binom(a_i,2), B = Σ_j binom(b_j,2), M = binom(n,2). Khi mẫu số khác không:

$$\mathrm{ARI}=\frac{P-AB/M}{(A+B)/2-AB/M}.$$

AMI điều chỉnh mutual information theo giá trị kỳ vọng dưới mô hình phân hoạch ngẫu nhiên với biên cố định [@ami2010]. Cách chuẩn hóa sử dụng trung bình số học entropy, phù hợp thiết lập thư viện trong thực nghiệm:

$$\mathrm{AMI}=\frac{I(Y;Z)-\mathbb{E}[I(Y;Z)]}{[H(Y)+H(Z)]/2-\mathbb{E}[I(Y;Z)]}.$$

V là chỉ số chính cố định. ARI và AMI kiểm tra độ nhất quán của kết luận, không được dùng để đổi tiêu chí sau khi xem kết quả.

### 4.3.2 Chuyển ngày và độ nhạy theo seed

Mỗi fold học trên bốn ngày và suy luận ngày còn lại. Với MAP, Φ và Θ_train giữ cố định; bộ mã hóa không được fit lại bằng test và không có cạnh query–query. Điểm được tính riêng trong mỗi ngày rồi lấy trung bình đều. Với S = 5 seed và tập ngày D có năm phần tử:

$$\overline{V}_{\mathrm{ngay}}=\frac{1}{|D|}\sum_{d\in D}\left(\frac{1}{S}\sum_{s=1}^{S}V_{d,s}\right).$$

Cách tính cho mỗi ngày trọng số bằng nhau. Không nối mã topic giữa fold để chấm một V chung vì các mô hình có định danh chủ đề khác nhau. Train có thể chứa ngày muộn hơn test, nên đây là leave-one-day-out hồi cứu, không phải xử lý luồng nhân quả.

Độ lệch chuẩn được tính trên năm điểm toàn tập hoặc năm trung bình ngày theo seed. Seed đo nhạy khởi tạo trên cùng dữ liệu; SD bằng không không bảo đảm tổng quát hóa. Chương này không nhập bootstrap hay 10 seed cũ vào lượt mới. Chênh lệch điểm được coi là quan sát, chưa là kết luận ý nghĩa thống kê trên ngày mới.

### 4.3.3 Lựa chọn cấu hình bằng vòng trong

Với mỗi ngày ngoài, bốn ngày còn lại luân phiên làm validation: học ba ngày, chấm ngày thứ tư. Chọn trong 16 MAP bằng V validation rồi chấm ngày ngoài sau khi học bốn ngày train. Nhãn validation được dùng để chọn cấu hình, nên toàn bộ quy trình lựa chọn có sử dụng nhãn dù fit không dùng nhãn. Điểm nested đánh giá quy trình này, khác điểm của một cấu hình cố định.

### 4.3.4 Tính hợp lệ và hội tụ của mô hình

Thực nghiệm kiểm tra Θ, Φ dương và chuẩn hóa, nhãn cuối khớp argmax, trace không giảm quá dung sai, cùng trạng thái từ vựng và chia tập. Những kiểm tra này xác nhận tính hợp lệ của hiện thực, không chứng minh tối ưu toàn cục hay xác suất tên hành vi đã hiệu chuẩn.

## 4.4 Kịch bản thực nghiệm và phân tích kết quả

### 4.4.1 Kiểm tra mô hình chủ đề được học

TriG-LDA toàn tập ở seed 501 lưu Θ kích thước 493 × 11 và Φ kích thước 11 × 11.500. Cả 11 chủ đề đều xuất hiện như nhãn trội của ít nhất một clip. ARI giữa phân hoạch cuối và phân hoạch Spectral khởi tạo bằng 0,52276, cho thấy quá trình tối ưu đã thay đổi phân hoạch, thay vì trả lại nguyên nhãn khởi tạo. Việc dùng đủ 11 topic không có nghĩa mỗi topic tương ứng đúng một hành vi; ý nghĩa này phải được kiểm tra bằng nhãn hoặc giải mã graphword.

Hình 4.2 minh họa mục tiêu theo vòng lặp của mô hình đó. J tăng từ khoảng −2.328.508,37 lên −2.225.412,39 và mô hình đạt điều kiện dừng ở vòng 580. Biến thiên Θ cuối khoảng 9,55 × 10⁻⁵ và thay đổi tương đối J khoảng 2,09 × 10⁻⁸. Giá trị tuyệt đối của J phụ thuộc số đếm và prior; không dùng nó như điểm so sánh giữa những biểu diễn có kích thước hoặc khối lượng khác nhau.

[FIG:convergence]

Hình 4.2 Diễn biến mục tiêu MAP của TriG-LDA toàn tập tại seed 501

Kết quả trả lời phần cấu trúc của RQ1: Θ, Φ hợp lệ và phân hoạch đã thay đổi. Lợi ích về phân cụm hoặc chuyển ngày cần các đối chứng dưới đây.

### 4.4.2 Đối sánh chính với Gibbs nguồn

Bảng 4.5 trình bày V của năm seed. Gibbs nguồn là đối chứng tái lập; Spectral và PAM là phân cụm khác họ. MAP bỏ đồ thị giữ joint và khởi tạo Spectral, chỉ bỏ phạt Laplacian. Overlap và duration kiểm tra hai cách dùng khoảng thay cho hard3.

Bảng 4.5 Kết quả V trên cùng năm seed của lượt huấn luyện mới

| Phương pháp | V toàn tập | SD toàn tập | V trung bình ngày | SD theo seed ngày |
|---|---:|---:|---:|---:|
| Gibbs nguồn | 0,61491 | 0,00570 | 0,56575 | 0,00947 |
| TriG-LDA | 0,70806 | 0,00000 | 0,61467 | 0,00213 |
| MAP bỏ đồ thị | 0,65920 | 0,00000 | 0,62425 | 0,00299 |
| MAP overlap có đồ thị | 0,69856 | 0,00000 | 0,58727 | 0,00641 |
| MAP duration có đồ thị | 0,69802 | 0,00000 | 0,60023 | 0,00109 |
| Spectral ba đoạn | 0,71271 | 0,00000 | 0,59030 | 0,00145 |
| PAM Hellinger và tâm L2 | 0,66903 | 0,00000 | 0,68942 | 0,00000 |

TriG-LDA tăng V toàn tập 0,09315 và V ngày 0,04893 so với Gibbs nguồn. Đây là hiệu ứng của tổ hợp biểu diễn, khởi tạo, prior, tối ưu và gán ngày mới, chưa thể quy riêng cho ba đoạn. Điều kiện chung là dữ liệu, phép chia, K, seed và metric; hàm mục tiêu và ngân sách vẫn khác.

[FIG:results]

Hình 4.3 Đối sánh V toàn tập và V trung bình ngày trên năm seed

Spectral có V toàn tập cao hơn TriG-LDA khoảng 0,00465. Ngược lại, TriG-LDA cao hơn Spectral 0,02437 ở trung bình ngày. PAM đạt điểm ngày cao nhất trong nhóm chính, vượt TriG-LDA khoảng 0,07475 dù có điểm toàn tập thấp hơn. Thứ hạng khác nhau giữa hai điều kiện chứng tỏ chất lượng fit trên chính dữ liệu học không đủ đại diện cho khả năng gán ngày khác. Không ghép điểm toàn tập của TriG-LDA với điểm ngày của PAM hoặc MAP bỏ đồ thị để tạo một kết quả cho phương pháp duy nhất.

Bảng 4.6 Các chỉ số ARI và AMI bổ sung

| Phương pháp | ARI toàn tập | ARI ngày | AMI toàn tập | AMI ngày |
|---|---:|---:|---:|---:|
| Gibbs nguồn | 0,41829 | 0,37534 | 0,59463 | 0,50514 |
| TriG-LDA | 0,47228 | 0,40696 | 0,69255 | 0,56757 |
| MAP bỏ đồ thị | 0,46464 | 0,41344 | 0,64149 | 0,57473 |
| MAP overlap có đồ thị | 0,46997 | 0,35827 | 0,68269 | 0,54156 |
| MAP duration có đồ thị | 0,46292 | 0,38891 | 0,68183 | 0,56033 |
| Spectral ba đoạn | 0,51038 | 0,40039 | 0,69795 | 0,53204 |
| PAM Hellinger và tâm L2 | 0,47314 | 0,51864 | 0,65174 | 0,64797 |

ARI và AMI cùng tăng so với Gibbs nguồn, cho thấy nhận xét không chỉ phụ thuộc V. Spectral vẫn cao hơn ở toàn tập, PAM cao hơn ở ngày giữ lại. Đầu ra phân phối topic của TriG-LDA không tự tạo ưu thế về điểm trước mọi bộ phân cụm.

### 4.4.3 Phân tích loại bỏ thành phần

Bảng 4.7 giữ toàn bộ 16 MAP để tránh chỉ chọn các hàng thuận lợi. Cột ρ bằng không nghĩa là bỏ phạt đồ thị, nhưng khởi tạo vẫn có thể là Spectral. “Ghép” chỉ counts nối với ba kênh thời gian; “cứng” chỉ hard3 không nối counts. Hai dòng shuffle chỉ thay thông tin khoảng của likelihood, còn nhánh đồ thị và khởi tạo vẫn sử dụng hard3 thật.

Bảng 4.7 Kết quả của 16 cấu hình MAP trên năm seed

| Biểu diễn | Khởi tạo | ρ | V toàn tập | V ngày |
|---|---|---:|---:|---:|
| Toàn clip | Ngẫu nhiên | 0 | 0,61198 | 0,55561 |
| Ba đoạn cứng | Ngẫu nhiên | 0 | 0,62899 | 0,56242 |
| Ba đoạn cứng | Spectral | 0 | 0,65425 | 0,60194 |
| Ghép cứng | Ngẫu nhiên | 0 | 0,62180 | 0,54278 |
| Ghép cứng | Ngẫu nhiên | 1 | 0,70282 | 0,59077 |
| Ghép cứng | Spectral | 0 | 0,65920 | 0,62425 |
| Ghép cứng | Spectral | 0,1 | 0,66940 | 0,56896 |
| Ghép cứng | Spectral | 1 | 0,70806 | 0,61467 |
| Ghép cứng | Spectral | 10 | 0,62504 | 0,51086 |
| Ghép overlap | Spectral | 0 | 0,65422 | 0,60123 |
| Ghép overlap | Spectral | 1 | 0,69856 | 0,58727 |
| Ghép duration | Spectral | 0 | 0,63128 | 0,62414 |
| Ghép duration | Spectral | 1 | 0,69802 | 0,60023 |
| Ghép căn duration | Spectral | 1 | 0,69551 | 0,60779 |
| Overlap shuffle | Spectral | 1 | 0,70204 | 0,57994 |
| Duration shuffle | Spectral | 1 | 0,69739 | 0,59270 |

Với cùng joint và ρ = 0, đổi ngẫu nhiên sang Spectral tăng V toàn tập từ 0,62180 lên 0,65920 và V ngày từ 0,54278 lên 0,62425. Với ρ = 1, khởi tạo Spectral cũng có điểm cao hơn ngẫu nhiên trong bảng này. Kết quả phù hợp giả thuyết khởi tạo có vai trò, nhưng chỉ áp dụng cho các MAP đã thử. Trong Gibbs joint, khởi tạo Spectral đạt V toàn tập 0,64649 so với 0,63843 của ngẫu nhiên, trong khi V ngày giảm từ 0,59778 xuống 0,55465. Vì thế, khởi tạo có điểm phân cụm ban đầu thuận lợi không bảo đảm cải thiện mọi bộ suy luận hoặc mọi điều kiện đánh giá.

Khi giữ joint và khởi tạo Spectral, thêm đồ thị với ρ = 1 tăng V toàn tập 0,04886, nhưng giảm V ngày 0,00957 so với bỏ đồ thị. Tăng ρ đến 10 làm cả hai điểm giảm. Một cách giải thích phù hợp thiết kế là phạt mạnh ưu tiên sự gần nhau theo đồ thị ngay cả khi lân cận chứa các hoạt động khác nhau. Tuy nhiên, bảng điểm không tự chứng minh quan hệ nhân quả này. Kết luận trực tiếp là lợi ích của đồ thị phụ thuộc tiêu chí và cường độ, chưa hỗ trợ nhận định thêm điều chuẩn luôn giúp chuyển ngày.

Thay hard3 bằng overlap ở MAP có đồ thị làm V ngày giảm 0,02741. Duration tăng 0,01297 so với overlap nhưng vẫn thấp hơn hard3. Biến thể căn độ dài đạt 0,60779, cũng chưa vượt 0,61467 của TriG-LDA. Phân bổ liên tục qua ranh giới có thể giảm một dạng nhạy ranh giới, nhưng đồng thời làm thay đổi độ tập trung và tỷ trọng của graphword. Các số liệu không xác nhận rằng thông tin khoảng chi tiết hơn luôn hữu ích; duration chưa được chọn làm thành phần mặc định.

Hai đối chứng shuffle cho V ngày thấp hơn phiên bản giữ khoảng thật tương ứng, lần lượt khoảng 0,00732 và 0,00753. Đây là dấu hiệu liên hệ từ–khoảng có thể hữu ích trong likelihood, nhưng mức chênh nhỏ không được gọi là có ý nghĩa thống kê khi chưa tính bất định cho lượt mới. Hơn nữa, graph và khởi tạo vẫn giữ thời gian thật. Phép thử không đủ để kết luận toàn bộ lợi ích của hệ thống đến từ vị trí thời gian hoặc chứng minh mô hình mất hết thông tin thời gian sau shuffle.

### 4.4.4 Chuyển ngày và lựa chọn cấu hình lồng

Bảng 4.8 cho thấy TriG-LDA tốt hơn Gibbs nguồn ở bốn ngày, còn ngày 08 có cùng V thấp 0,26001. PAM không đứng đầu ở mọi ngày, nhưng khác biệt lớn của nó ở ngày 08 làm tăng trung bình đều ngày. Bản bỏ đồ thị cải thiện ngày 08 so với TriG-LDA, đồng thời giảm điểm ở một số ngày còn lại. Vì vậy, tác động của thành phần không đồng nhất trên toàn bộ điều kiện quan sát.

Bảng 4.8 V trung bình năm seed theo ngày giữ lại

| Ngày | Gibbs nguồn | TriG-LDA | MAP bỏ đồ thị | Spectral | PAM |
|---|---:|---:|---:|---:|---:|
| 05/04 | 0,66540 | 0,72570 | 0,67489 | 0,68208 | 0,72245 |
| 06/04 | 0,64824 | 0,68423 | 0,63351 | 0,67646 | 0,66876 |
| 07/04 | 0,65176 | 0,72650 | 0,70591 | 0,73144 | 0,72650 |
| 08/04 | 0,26001 | 0,26001 | 0,53008 | 0,26001 | 0,69899 |
| 11/04 | 0,60332 | 0,67692 | 0,57685 | 0,60151 | 0,63041 |

[FIG:days]

Hình 4.4 Sự thay đổi V giữa các ngày giữ lại

Trong 16 MAP, bản joint Spectral không phạt đồ thị có V ngày cao nhất quan sát được là 0,62425. Việc chọn hàng tốt nhất sau khi xem toàn bộ điểm outer không đại diện cho một quy trình triển khai chưa biết nhãn ngày mới. Bảng 4.9 trình bày kết quả của lựa chọn bằng vòng trong. Các tên cấu hình được viết theo thành phần để thấy quy trình có thể chọn những biểu diễn khác nhau ở mỗi fold.

Bảng 4.9 Lựa chọn MAP bằng validation vòng trong

| Ngày ngoài | Cấu hình được chọn | V validation | V ngày ngoài |
|---|---|---:|---:|
| 05/04 | Joint Spectral, ρ = 0,1 | 0,62585 | 0,63831 |
| 06/04 | Overlap Spectral, ρ = 1 | 0,53364 | 0,62997 |
| 07/04 | Duration Spectral, ρ = 0 | 0,59560 | 0,72650 |
| 08/04 | Joint ngẫu nhiên, ρ = 1 | 0,68893 | 0,19779 |
| 11/04 | Duration Spectral, ρ = 0 | 0,61154 | 0,60434 |
| Trung bình ngày ngoài | | | 0,55938 |

Điểm nested 0,55938 thấp hơn các điểm của cấu hình cố định nổi bật và thấp hơn Gibbs nguồn trong bảng chính. Ngày 08 có điểm validation cao nhưng điểm ngoài thấp, minh họa việc kết quả trên các ngày còn lại không đủ dự báo độ khó của ngày mới. Kết quả này không có nghĩa fit đã dùng nhãn outer; nó phản ánh giới hạn lựa chọn cấu hình từ một số ít ngày và những khác biệt phân bố giữa chúng. Công bố cả điểm cố định lẫn nested giúp giữ rõ câu hỏi mà từng phép đánh giá trả lời.

### 4.4.5 Trường hợp thất bại ngày 08 tháng 04

Ngày 08 gồm 15 clip printing_interface, 10 clip printing_take_printout và sáu clip openning_double_doors. Ở TriG-LDA seed 501, cả 25 clip in được gán vào topic 0; ba trong sáu clip mở cửa cũng nằm trong topic đó. V toàn ngày là 0,26001. Khi chỉ xét hai lớp in, V bằng không vì mô hình không tách chúng thành các nhóm khác nhau. Mã topic trong phân tích này chỉ có ý nghĩa đối với mô hình của fold đang xét.

[FIG:failure]

Hình 4.5 Phân bố nhãn tham chiếu theo cụm của ngày 08 tháng 04 tại seed 501

Bỏ đồ thị nâng V cả ngày lên 0,53008, nhưng V riêng hai lớp in chỉ bằng 0,04991. Phần tăng đáng kể đến từ việc nhóm clip mở cửa được phân biệt tốt hơn; nó không có nghĩa hai hành vi in đã được giải quyết. PAM cho V cả ngày 0,69899 và V riêng hai lớp in khoảng 0,79322 ở seed minh họa, nhờ phân tách phần lớn thao tác giao diện khỏi lấy bản in. So sánh ở cấp lớp giúp tránh diễn giải quá mức một điểm tổng hợp.

Sự nhập nhằng phù hợp với khả năng hai hoạt động chia sẻ ngữ cảnh vật thể và nhiều cấu trúc quan hệ. Đồ thị có thể nối chúng gần nhau và điều chuẩn duy trì tính tương tự đó. Tuy nhiên, đây là chẩn đoán sau thực nghiệm, chưa là chứng minh nguyên nhân duy nhất. Muốn xác định nguyên nhân cần phân tích occurrence và quan hệ cụ thể hoặc một tập kiểm tra mới; không dùng ngay nhãn của ngày khó để điều chỉnh rồi tiếp tục gọi đó là test độc lập.

### 4.4.6 Căn cứ lựa chọn ba đoạn

Phép quét m = 1 đến 8 sử dụng cùng pipeline Spectral, mỗi m được fit lại trên toàn tập và năm phép giữ ngày với cùng năm seed. Bảng 4.10 cho thấy m = 3 đạt điểm toàn tập cao nhất trong dải này. Phương án năm đoạn đứng thứ hai về toàn tập, còn tăng số đoạn tiếp tục không đem lại xu hướng tăng điểm. Kết quả phù hợp với sự đánh đổi giữa giữ vị trí và làm thưa số đếm.

Bảng 4.10 Kết quả quét số đoạn với Spectral

| Số đoạn m | V toàn tập | V trung bình ngày |
|---|---:|---:|
| 1 | 0,68112 | 0,58671 |
| 2 | 0,68024 | 0,58271 |
| 3 | 0,71271 | 0,59030 |
| 4 | 0,68239 | 0,57644 |
| 5 | 0,69706 | 0,58531 |
| 6 | 0,67924 | 0,57811 |
| 7 | 0,66669 | 0,58059 |
| 8 | 0,65847 | 0,57621 |

[FIG:segments]

Hình 4.6 Ảnh hưởng số đoạn trong pipeline Spectral

So ba đoạn với một đoạn, V toàn tập tăng 0,03159 nhưng V ngày chỉ tăng 0,00360. Mức tăng nhỏ ở chuyển ngày cho thấy lựa chọn thuận lợi khi phân cụm toàn tập chưa chắc tạo cải thiện tương ứng ngoài mẫu. Ba đoạn cũng giữ một vùng giữa riêng, khác đường cắt ở giữa của số đoạn chẵn; đây là một cơ chế có thể xem xét khi phân tích các khoảng bao, không phải bằng chứng ba đoạn tương ứng ba pha hành vi có tên.

Phép quét này không thay m trong toàn bộ các MAP TriG-LDA. Vì vậy, nó cung cấp căn cứ thực nghiệm cho một lựa chọn biểu diễn kế thừa, chưa xác lập ba là tối ưu trong họ MAP, trong mọi căn bếp hoặc đối với mục tiêu chuyển ngày. Kết quả chính vẫn phải gọi đúng là TriG-LDA ba đoạn trong cấu hình đã kiểm tra; không mở rộng thành một định luật về số đoạn.

### 4.4.7 Hội tụ và khả năng tái lập

Trong 1.280 fit MAP, có 922 fit chưa đạt điều kiện dừng trước ngân sách 600 vòng. Toàn bộ năm TriG-LDA toàn tập hội tụ ở vòng 580, nhưng 21/25 fit giữ ngày của chính phương pháp này chạm ngân sách. Bảng 4.11 cho thấy không thể suy từ trace toàn tập đẹp sang kết luận mọi fold đã hội tụ. Hết ngân sách vẫn tạo ra một kết quả hợp lệ theo protocol đã công bố, song kết quả đó phải được hiểu là nghiệm trong ngân sách thay vì nghiệm hội tụ hoàn toàn.

Bảng 4.11 Trạng thái dừng của TriG-LDA theo tập chia

| Tập chia | Fit chưa hội tụ | Số vòng quan sát được |
|---|---:|---|
| Toàn tập | 0/5 | 580 |
| Giữ 05/04 | 5/5 | 600 |
| Giữ 06/04 | 2/5 | 436, 442, 446, 600 |
| Giữ 07/04 | 5/5 | 600 |
| Giữ 08/04 | 5/5 | 600 |
| Giữ 11/04 | 4/5 | 392, 600 |

Kiểm tra sau chạy đã nạp đủ 1.730 mô hình và 1.730 bộ dự đoán, tính lại V, ARI, AMI và kiểm tra các chỉ số chia tập. Điểm tính lại khớp CSV; công thức entropy độc lập khớp V trong dung sai 10⁻¹². Kiểm tra xác suất của 1.430 mô hình chủ đề và Gibbs nguồn cho sai số tổng hàng lớn nhất khoảng 5,85 × 10⁻¹³. Các trace MAP thỏa dung sai không giảm, còn tính lại mục tiêu cuối cho TriG-LDA seed 501 trên toàn tập và năm fold khớp trong khoảng 4,61 × 10⁻⁸.

Các dự đoán mới khớp từng nhãn với hồ sơ lịch sử tương ứng; Θ train/query của 1.400 mô hình chủ đề cũng khớp. Điều này xác nhận khả năng tái lập với cùng dữ liệu, seed và cấu hình, đồng thời giải thích vì sao số liệu mới giống báo cáo trước. Nó không phải bằng chứng thu được kết quả trên dữ liệu độc lập mới. Lượt kiểm tra sau chạy không huấn luyện lại và không gọi suy luận lại toàn bộ test bằng từng mô hình; nó kiểm tra artifact, phân phối, chỉ số và các bất biến đã nêu.

Hồ sơ 240 fit Spectral số đoạn có mô hình và dự đoán nhưng chưa có fit.json riêng. Vì vậy, 2.980 hash của 1.490 fit còn lại được đối chiếu với bản ghi lúc huấn luyện; 480 hash của nhóm số đoạn được chụp lần đầu khi audit. Giới hạn này ảnh hưởng mức truy vết tại thời điểm fit, không làm các mô hình số đoạn biến thành dữ liệu thiếu. Báo cáo không bổ sung ngược hồ sơ thời gian giả. Seed bổ sung, bootstrap 5.000 lần, kéo dài hội tụ và trích lại raw không nằm trong lượt 1.730 fit đang được trình bày.

## 4.5 Thảo luận và giới hạn hiệu lực

### 4.5.1 Trả lời các câu hỏi nghiên cứu

RQ1 được trả lời bằng đặc tả Chương 3 và kiểm tra Θ, Φ, trace cùng thay đổi phân hoạch ở mục 4.4.1: có thể kết hợp vị trí ba đoạn với một mô hình chủ đề được tối ưu thực. RQ2 cho kết quả có điều kiện: khởi tạo Spectral hỗ trợ các MAP được xét, đồ thị tăng điểm toàn tập nhưng chưa tăng điểm ngày so với bỏ phạt, còn overlap và duration chưa vượt hard3. Hiệu ứng không đồng nhất giữa MAP và Gibbs, nên không có cơ sở gọi một thành phần là cải tiến phổ quát.

RQ3 cho thấy mức cải thiện quan sát so với Gibbs nguồn ở trung bình ngày, nhưng TriG-LDA chưa vượt PAM và gặp thất bại rõ ở ngày 08. Quy trình lựa chọn lồng đạt 0,55938, hạn chế mức kỳ vọng khi chọn cấu hình từ những ngày có sẵn. RQ4 được trả lời trong phạm vi Spectral m = 1 đến 8: ba đoạn là lựa chọn thuận lợi trong dải thử, đặc biệt ở toàn tập, nhưng chưa được chứng minh tối ưu cho MAP. RQ5 có bằng chứng tái lập từ học mới và kiểm tra artifact, đồng thời chịu giới hạn số ngày, hội tụ và phạm vi đặc trưng đầu vào.

### 4.5.2 Những yếu tố ảnh hưởng kết luận

Giới hạn dữ liệu quan trọng nhất là chỉ có một không gian và năm ngày. Thành phần lớp không đều và các clip trong cùng recording có liên quan, nên số clip không đại diện cho 493 tình huống độc lập hoàn toàn. Phép giữ ngày giảm rò rỉ trực tiếp giữa train và test, nhưng chưa đánh giá người mới hay môi trường mới. Bản đồ vật thể, ranh giới clip và K biết trước cũng làm nhiệm vụ hẹp hơn một hệ khám phá hành vi hoàn toàn tự động.

Giới hạn phương pháp gồm thay đổi đồng thời prior, biểu diễn và bộ suy luận khi so với Gibbs nguồn, sự phụ thuộc khởi tạo, cùng tỷ lệ MAP chưa hội tụ cao. Các phép ablation giảm một phần nhập nhằng bằng cách giữ những yếu tố còn lại, nhưng global so với joint vẫn thay cả số chiều và khối lượng token. Không thể từ một chênh lệch hệ thống suy ra mức đóng góp thuần của thời gian. Tăng vòng lặp có thể tăng J, song không có bảo đảm tăng V vì hai mục tiêu khác nhau.

Giới hạn quy trình nghiên cứu là những ngày này đã được dùng trong nhiều thử nghiệm trước đó. Chạy mới cùng seed giúp xác nhận tái lập, không xóa tác động của quá trình chọn hướng sau quan sát dữ liệu. Các bài gần đây ở Chương 2 chưa được tái lập trong một benchmark Leeds tương đương, nên chương này không đưa ra bảng xếp hạng với chúng. Hướng tiếp tục phù hợp là khóa giao thức trên dữ liệu mới, thay vì tìm thêm cấu hình trên cùng năm ngày rồi coi mức tăng là bằng chứng tổng quát hóa độc lập.

### 4.5.3 Mức đáp ứng kịch bản sử dụng

Trong kịch bản phân tích nhật ký ở Chương 1, hệ thống hiện nhận đặc trưng clip đã hoàn tất, suy ra phân phối chủ đề, gán nhóm và lưu trạng thái để kiểm tra lại. Kết quả có thể hỗ trợ xem nhóm quan sát và nhận diện nơi phân hoạch chưa phù hợp, như tình huống máy in. Những chức năng này phù hợp với một công cụ nghiên cứu phân nhóm dữ liệu đã có. Chúng chưa tạo thành hệ thu nhận trực tuyến, tự đặt tên hành vi hay điều khiển robot; các chức năng đó cần dữ liệu và đánh giá riêng trước khi đưa vào phạm vi kết quả.

## 4.6 Tổng kết chương

Lượt học mới xác nhận TriG-LDA đạt V toàn tập 0,70806 và V trung bình ngày 0,61467, cao hơn Gibbs nguồn trong giao thức năm seed. Đồng thời, Spectral còn có điểm toàn tập cao hơn và PAM có điểm chuyển ngày cao hơn. Các phép phân tích cho thấy tác động của đồ thị, khởi tạo và mã hóa khoảng phụ thuộc điều kiện; lựa chọn ba đoạn có căn cứ trong Spectral nhưng chưa là kết luận tối ưu tổng quát. Hồ sơ tái lập hỗ trợ kiểm tra các con số, còn tỷ lệ chưa hội tụ và trường hợp ngày 08 xác định rõ giới hạn cần giữ trong kết luận khóa luận.
