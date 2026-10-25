# V7-2017: bằng chứng để chốt phạm vi khóa luận

Báo cáo bổ sung ngày 11/10/2026 | Dữ liệu Leeds Kitchen | Kiểm chứng hồi cứu trên quan sát robot thật

Tên đề tài: “Nghiên cứu tự học không giám sát hành vi con người phục vụ cho môi trường robot thông minh.”

Đã có chuỗi học không nhãn, học lại theo lô và quyết định quan sát có thể chạy lại. Đề nghị chốt phạm vi hệ thống và kết quả thực nghiệm; giới hạn tuyên bố cải tiến theo từng phép đo.

| Kết quả chính | Số đo thực tế |
| --- | --- |
| Phân cụm V7-2017, cùng 493 clip | 0,68146 ± 0,00000 V-measure |
| Chênh so với LDA cùng 5 seed | +0,06224 V-measure |
| Robot cập nhật: đúng vùng / phủ frame | 55,2% / 54,4% |
| Đối chứng vùng hiện tại: đúng / phủ | 75,6% / 69,9% |

| Tiêu chí | Bằng chứng đạt được | Giới hạn |
| --- | --- | --- |
| Không giám sát | Nhãn hành vi bị chặn khi fit/predict/update | K = 11 đã biết; dữ liệu từng được xem |
| Tự học | Học lại từ 321 lên 357 và 388 clip | Học lại theo lô; không tối ưu online |
| Phục vụ robot | Dự báo vùng từ phần đầu, đo trên 172 clip | Chưa có lợi ích so với đối chứng vùng hiện tại. |
| Đóng góp | So sánh 5 phương pháp × 5 seed | Kế thừa thuật toán; chưa chứng minh tính mới toàn cầu |

V7-2017 là biến thể thay gán cụm QR bằng k-means. Điểm lịch sử 0,69794 của V7 dùng QR không được gán cho biến thể mới. Các con số ± là độ lệch chuẩn mẫu giữa 5 seed, không phải bất định trên người dùng mới.

# Phương pháp và nguồn trước năm 2018

Pose/robot → quan hệ QDC/QTC/TPCC → histogram QSR graphlets → log(1+count) × log(N/df) → chuẩn hóa L2 → đồ thị kNN → phân cụm phổ + k-means. Nhãn hoạt động chỉ vào bước chấm sau khi đã lưu mô hình và dự đoán.

| Thành phần | Thiết lập đã khóa |
| --- | --- |
| Phân cụm | K = 11; df ≥ 6; k = ceil(sqrt(N_train)); 5 seed 101–105 |
| Gán cụm | k-means; n_init = 20; ARPACK; eigen_tol = 0 |
| Đối chứng LDA | 11 topic; 1.000 vòng Gibbs; alpha 0,5; eta 0,03; chấm tất cả clip |
| Suy luận mẫu mới | 5NN trên TF-IDF train, bỏ phiếu mã cụm; cùng adapter cho các phương pháp |
| Cập nhật | Học lại toàn bộ các ngày đã hoàn thành; không đưa ngày test vào trước khi dự đoán |

| Kỹ thuật | Nguồn chính thức | Năm |
| --- | --- | --- |
| QSR graphlets và nền tảng robot | Duckworth, luận án Leeds [S2] | 2017 |
| Phổ + k-means | Ng, Jordan & Weiss, NIPS [S3] | 2001 |
| Bandwidth cục bộ | Zelnik-Manor & Perona, NIPS [S4] | 2004 |
| Đồ thị kNN; Laplacian | von Luxburg, Statistics and Computing [S5] | 2007 |
| LDA / láng giềng | Blei et al. [S6] / Cover & Hart [S7] | 2003 / 1967 |
| PCA ngẫu nhiên / k-means++ | Halko et al. [S8] / Arthur et al. [S10] | 2011 / 2007 |

Tiền lệ gần: Sridhar, Cohn & Hogg 2010 đã kết hợp quan hệ định tính và spectral clustering [S9]. Duckworth 2017 đã có học tăng dần ở chương 7 [S2]. Vì vậy đóng góp là tích hợp, tái lập và kiểm chứng có đối chứng trong phạm vi này; chưa phải thuật toán mới hoặc giải quyết toàn bộ khoảng trống của nguồn.

Phiên bản thư viện hiện tại là công cụ tính toán. Kỹ thuật QR bị loại khỏi ứng viên chính vì bài xuất bản chính thức năm 2018/2019. Biến thể dùng bandwidth toàn cục được giữ làm đối chứng, không đổi thành kết quả chính sau khi xem điểm.

# Kết quả phân cụm trên toàn bộ 493 clip

| Phương pháp | V-measure ± SD | ARI ± SD | Fit (giây) |
| --- | --- | --- | --- |
| V7-2017 | 0,68146 ± 0,00000 | 0,50139 ± 0,00000 | 0,32 |
| Spectral toàn cục | 0,67976 ± 0,00043 | 0,50042 ± 0,00113 | 0,23 |
| LDA (Gibbs) | 0,61921 ± 0,01916 | 0,45326 ± 0,03672 | 36,45 |
| TF-IDF + k-means | 0,68043 ± 0,01060 | 0,47589 ± 0,01781 | 1,59 |
| PCA32 + k-means | 0,68817 ± 0,01364 | 0,49726 ± 0,02616 | 0,29 |

Tất cả hàng dùng cùng 493 clip, 5 seed 101–105; độ phủ phân cụm 100% cho cả 5 phương pháp, không loại mẫu theo độ tự tin. LDA là từng fit Gibbs, không đồng nhất với đối chứng đồng thuận 40 fit trong báo cáo V7 cũ. V-measure và ARI đo chất lượng phân cụm, không phải accuracy nhận dạng.

V7-2017 chênh 0,06224 V so với LDA; chênh -0,00671 so với PCA32 + k-means; chênh 0,00169 so với bandwidth toàn cục. Không chọn seed tốt nhất làm đại diện.

Đây là phân cụm transductive: toàn bộ clip tham gia xây đồ thị. Thử nghiệm không tự chứng minh khả năng nhận dạng người mới, ngày mới hoặc tự xác định số hành vi.

| Dấu vết thực nghiệm | Giá trị |
| --- | --- |
| Dữ liệu nguồn | 493 clip; 67.486 cặp frame pose/robot; 5 ngày |
| Đặc trưng nửa đầu mới | 33,629 frame; 9,940 graphword thô |
| Mô hình lưu trên đĩa | 175 mô hình; gồm full-clip và prefix |
| Trích prefix toàn bộ | 249,14 giây với 4 worker |
| Huấn luyện toàn bộ | 219,13 giây với 4 worker |
| Clip ngắn hơn cửa sổ pose | 19 / 493; giữ zero-padding của bộ lọc nguồn |

Thời gian fit gồm học trọng số và mô hình từ histogram; không gồm thu thập quan sát hoặc trích QSR. Các fit chạy đồng thời nên thời gian từng fit chịu tải máy; không dùng bảng này để khẳng định tốc độ robot thời gian thực. Mọi quan sát benchmark là dữ liệu thật; dữ liệu nhỏ tạo tại chỗ chỉ dùng cho unit test.

# Kiểm chứng cập nhật theo thứ tự ngày

| Ngày test (2016) | Train cố định | Train cập nhật | Test |
| --- | --- | --- | --- |
| 07/04 | 321 | 321 | 36 |
| 08/04 | 321 | 357 | 31 |
| 11/04 | 321 | 388 | 105 |

Train ban đầu: 05–06/04. Mỗi ngày được dự đoán xong mới trở thành dữ liệu cập nhật. Nhãn hành vi không vào việc học; kiểm tra không trùng recording giữa train/test. Có tổng cộng 172 clip test, 91 recording.

| Phương pháp | V cố định | V cập nhật | Chênh |
| --- | --- | --- | --- |
| V7-2017 | 0,59215 | 0,58680 | -0,00534 |
| Spectral toàn cục | 0,59191 | 0,58698 | -0,00493 |
| LDA (Gibbs) | 0,54311 | 0,55611 | 0,01301 |
| TF-IDF + k-means | 0,56490 | 0,60930 | 0,04440 |
| PCA32 + k-means | 0,58549 | 0,59187 | 0,00637 |

| Ngày test | V7 cố định | V7 cập nhật | PCA cập nhật |
| --- | --- | --- | --- |
| 07/04 | 0,75578 | 0,75578 | 0,75578 |
| 08/04 | 0,27186 | 0,26001 | 0,26001 |
| 11/04 | 0,63061 | 0,62535 | 0,63365 |

Các điểm gộp là trung bình V từng ngày có trọng số theo số clip, rồi trung bình seed. Không gộp mã cụm giữa các mô hình khác nhau. 5NN chuyển giao cấu trúc cụm đã học; đây không phải phép suy luận nguyên bản của LDA hoặc mở rộng Nyström của spectral clustering.

Cơ chế cập nhật học lại từ đầu, không phải tối ưu tăng dần. Việc mô hình thay đổi chưa đồng nghĩa điểm tốt hơn. Ba ngày test thuộc cùng môi trường đã được khảo sát; không xem 15 tổ hợp ngày/seed như 15 bộ dữ liệu độc lập.

# Robot sử dụng tri thức: chọn vùng quan sát

Đầu vào là nửa đầu clip. Mỗi cụm prefix học phân bố vùng ở nửa sau của các clip TRAIN, tính từ tọa độ bàn tay và vật thể. Vùng gần nhất trong 0,5 m là một chỉ báo hình học; ngoài phạm vi này là “none”. Không có tên hoạt động do người gán trong quyết định.

| Chính sách | Đúng vùng | Phủ frame | Phủ khi đổi vùng |
| --- | --- | --- | --- |
| V7-2017 cập nhật | 55,2% | 54,4% | 47,0% |
| V7-2017 cố định | 55,2% | 54,4% | 47,0% |
| PCA cập nhật | 55,2% | 54,4% | 47,0% |
| Vùng phổ biến train | 54,1% | 52,2% | 53,3% |
| Vùng hiện tại | 75,6% | 69,9% | 24,4% |

Có 42 / 172 clip đổi vùng so với frame cuối phần đầu; 93 clip có vùng chủ đạo là none. Độ phủ là trung bình tỷ lệ frame đúng vùng trong từng clip; chọn none chỉ được điểm trên frame thực sự none. Không loại mẫu dự phòng.

Ở seed 101, V7 cập nhật chọn none ở 148/172 clip. Có 3/172 clip (1,7%) không có đặc trưng prefix hợp lệ và dùng phân bố vùng chung của train. V7 cố định, V7 cập nhật và PCA cho cùng quyết định vùng trong phép đo này; các mô hình cụm vẫn khác nhau.

Chưa có lợi ích so với đối chứng vùng hiện tại. Cập nhật chưa tăng độ phủ trung bình trong phép đo này.

| Chênh độ phủ của V7 cập nhật | Ước lượng | Khoảng 95% |
| --- | --- | --- |
| So với V7 cố định | 0,0% | [0,0%; 0,0%] |
| So với vùng phổ biến | 2,1% | [-1,7%; 6,5%] |
| So với vùng hiện tại | -15,6% | [-22,7%; -8,9%] |
| So với PCA cập nhật | 0,0% | [0,0%; 0,0%] |

Chênh lệch trong bảng trên tính bằng điểm phần trăm. Khoảng bootstrap 2.000 lần lấy mẫu theo recording, sau khi lấy trung bình seed trên từng clip. Đây là bất định có điều kiện của các mô hình và ngày đang xét; còn phụ thuộc chung người/môi trường và việc lựa chọn nghiên cứu trước đó.

Độ trễ suy luận V7 sau khi có histogram: median 6,28 ms, p95 10,96 ms. Chưa gồm chờ nửa đầu clip và trích QSR; không suy ra FPS camera hoặc điều khiển thực.

# Kiểm chứng, giới hạn và nội dung đề nghị cô chốt

| Kiểm tra | Kết quả |
| --- | --- |
| Đủ và duy nhất dự đoán | 17200 dòng, không thiếu clip/seed/nhánh |
| Nhãn trong học và quyết định | Chặn đọc nhãn; fit/predict/update trên dữ liệu thật vẫn hoạt động |
| Không nhìn trước tương lai | Thay suffix của 3 clip; prefix graphlet giữ nguyên |
| Thời gian và recording | Không dùng ngày tương lai; không trùng recording train/test |
| Ngày test đầu tiên | Nhánh cố định và cập nhật cho cùng dự đoán |
| Chấm độc lập | Tính lại V/ARI, quyết định vùng và độ phủ từ dữ liệu đã lưu |

Giới hạn cần nói trước: clip phân đoạn thủ công và mốc 50% đã biết; K = 11; bản đồ 14 vật thể có sẵn; duy nhất môi trường Leeds; không xác nhận cross-subject. Độ gần tay-vật thể là proxy nhiễu. Robot mô phỏng không có camera/FOV, che khuất, phản hồi người hoặc hành động vật lý. Thêm mô phỏng chưa tự chứng minh lợi ích robot nếu thua đối chứng đơn giản.

Đề nghị chốt phạm vi hệ thống và kết quả thực nghiệm; giới hạn tuyên bố cải tiến theo từng phép đo. Có thể trình bày “đã hoàn thành hệ thống kiểm chứng trong phạm vi dữ liệu và mô phỏng này”; mức cải tiến, khả năng ứng dụng thực và yêu cầu tốt nghiệp phải được kết luận riêng từ bằng chứng và góp ý của cô.

Bộ bàn giao: báo cáo này; 10 slide; DEMO_QUAN_SAT.html chạy ngoại tuyến; bảng CSV; code, cấu hình, model và hash bằng chứng trong v7_pre2018_validation. Cách tái chạy chi tiết ở README của thư mục nghiên cứu. Seed minh họa là 101; demo cung cấp cả ca thành công và thất bại, cùng toàn bộ 172 clip test.

Nguồn tra cứu (chi tiết và đường dẫn bấm được trong bản Markdown):

[S1] Duckworth (2017), Mobile robot observing kitchen activities.

[S2] Duckworth (2017), Unsupervised Human Activity Analysis for Intelligent Mobile Robots, luận án University of Leeds.

[S3] Ng, Jordan & Weiss, On Spectral Clustering: Analysis and an algorithm, NIPS 2001.

[S4] Zelnik-Manor & Perona, Self-Tuning Spectral Clustering, NIPS 2004.

[S5] von Luxburg, A Tutorial on Spectral Clustering, Statistics and Computing 17, 395–416 (2007).

[S6] Blei, Ng & Jordan, Latent Dirichlet Allocation, JMLR 3, 993–1022 (2003).

[S7] Cover & Hart, Nearest Neighbor Pattern Classification, IEEE TIT 13(1), 21–27 (1967).

[S8] Halko, Martinsson & Tropp, Finding Structure with Randomness, SIAM Review 53(2), 217–288 (2011).

[S9] Sridhar, Cohn & Hogg, Unsupervised Learning of Event Classes from Video, AAAI 2010.

[S10] Arthur & Vassilvitskii, k-means++: The Advantages of Careful Seeding, SODA 2007.

## Nguồn và bằng chứng

- [S1: Duckworth (2017), Mobile robot observing kitchen activities](https://archive.researchdata.leeds.ac.uk/235/) — Pose/robot thật, clip phân đoạn, bản đồ và nhãn chỉ để chấm; DOI 10.5518/86
- [S2: Duckworth (2017), Unsupervised Human Activity Analysis for Intelligent Mobile Robots, luận án University of Leeds](https://etheses.whiterose.ac.uk/id/eprint/18850/) — Chương 4–6: biểu diễn và thực nghiệm; chương 7 đã có học tăng dần. Không coi cập nhật là khoảng trống mới.
- [S3: Ng, Jordan & Weiss, On Spectral Clustering: Analysis and an algorithm, NIPS 2001](https://papers.neurips.cc/paper_files/paper/2001/hash/801272ee79cfde7fa5960571fee36b9b-Abstract.html) — Họ phương pháp phổ + k-means; không tuyên bố cài đặt giống từng bước của bài gốc
- [S4: Zelnik-Manor & Perona, Self-Tuning Spectral Clustering, NIPS 2004](https://papers.nips.cc/paper_files/paper/2004/hash/40173ea48d9567f1f393b20c855bb40b-Abstract.html) — Kế thừa exp(-d²/(sigma_i sigma_j)); không triển khai toàn bộ cơ chế tự chọn K của bài
- [S5: von Luxburg, A Tutorial on Spectral Clustering, Statistics and Computing 17, 395–416 (2007)](https://doi.org/10.1007/s11222-007-9033-z) — Đồ thị kNN hợp hai hướng và phân cụm phổ chuẩn hóa
- [S6: Blei, Ng & Jordan, Latent Dirichlet Allocation, JMLR 3, 993–1022 (2003)](https://www.jmlr.org/papers/v3/blei03a.html) — Mô hình LDA; Gibbs và tham số cụ thể kế thừa code Duckworth 2017, không nhận là suy luận nguyên bản của Blei 2003
- [S7: Cover & Hart, Nearest Neighbor Pattern Classification, IEEE TIT 13(1), 21–27 (1967)](https://doi.org/10.1109/TIT.1967.1053964) — Quy tắc láng giềng đã có; ở đây đích bỏ phiếu là mã cụm không nhãn, không phải tên hành vi
- [S8: Halko, Martinsson & Tropp, Finding Structure with Randomness, SIAM Review 53(2), 217–288 (2011)](https://doi.org/10.1137/090771806) — Đối chứng giảm chiều PCA32, không phải đóng góp mới
- [S9: Sridhar, Cohn & Hogg, Unsupervised Learning of Event Classes from Video, AAAI 2010](https://eprints.whiterose.ac.uk/id/eprint/75461/12/hoggdc8.pdf) — Đã có biểu diễn quan hệ định tính và self-tuning spectral clustering; khác BoG kernel, MCMC và dữ liệu
- [S10: Arthur & Vassilvitskii, k-means++: The Advantages of Careful Seeding, SODA 2007](https://theory.stanford.edu/~sergei/papers/kMeansPP-soda.pdf) — Khởi tạo k-means của thư viện; n_init=20 được khóa trước chấm

- [Bảng phân cụm](../../v7_pre2018_validation/outputs/v1/full_cohort_runs.csv)
- [Bảng theo ngày](../../v7_pre2018_validation/outputs/v1/temporal_runs.csv)
- [Quyết định robot](../../v7_pre2018_validation/outputs/v1/robot_predictions.csv)
- [Kiểm chứng](../../v7_pre2018_validation/outputs/v1/verification.json)
- [Code và hướng dẫn tái chạy](../../v7_pre2018_validation/README.md)