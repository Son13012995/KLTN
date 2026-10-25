# Kiểm tra tính mới của V7 và đối chiếu hướng nghiên cứu

Ngày kiểm tra: 11/10/2026. Phạm vi: đọc tài liệu định hướng đã gửi, đối chiếu mã nguồn thực thi V7, kết quả đã lưu và tìm các công trình tiền nhiệm từ nguồn gốc. Đây là rà soát có mục tiêu, không phải tổng quan hệ thống toàn bộ công bố. Lần này không huấn luyện thêm mô hình và không tạo số benchmark mới.

## 1. Kết luận

**V7 cải thiện V-measure so với đối chứng LDA trong thực nghiệm trên cùng 493 clip Leeds Kitchen. Tuy nhiên, chưa có cơ sở gọi V7 là thuật toán mới.** V7 là tên phiên bản nội bộ cho một cấu hình kết hợp biểu diễn graphlet của Duckworth với các kỹ thuật phân cụm phổ đã công bố.

Đã xác nhận sự trùng về thành phần và cả ý tưởng gần ở cấp bài toán. Chưa xác nhận một công trình dùng đúng toàn bộ cấu hình V7 trên đúng 493 clip này; việc chưa tìm thấy không chứng minh tổ hợp đó là mới.

Các hồ sơ trước đã giới hạn tuyên bố về tính mới, nhưng chưa có bảng đối chiếu công trình tiền nhiệm cụ thể. Tài liệu này bổ sung phần còn thiếu. Khi trình bày, nên dùng “phương án thay thế bước phân cụm được kiểm chứng thực nghiệm” thay cho “thuật toán V7 mới”.

## 2. V7 thực sự làm gì?

Pipeline đang chạy:

**Pose/robot → QSR graphlets của nguồn → histogram → log-TF/log-IDF → chuẩn hóa L2 → đồ thị k láng giềng → spectral clustering với cluster_qr.**

Các vị trí có thể kiểm tra:

| Bước | Mã nguồn và thiết lập |
| --- | --- |
| Trọng số graphword | [learning.py](../duckworth_reproduction/src/duckworth/learning.py), `source_tfidf`: log(1 + count) × log(N/df) |
| Chuẩn hóa và đồ thị | [model.py](../duckworth_reproduction/manifold/model.py), `word_graph`, `local_graph`: L2, khoảng cách Euclid, hợp hai hướng kNN, k = ceil(sqrt(493)) = 23 |
| Bandwidth | sigma của mỗi clip bằng khoảng cách tới láng giềng thứ k; trọng số exp(−d²/(sigma_i × sigma_j)) trên cạnh được giữ |
| Phân cụm | Cùng file, `cluster_graph`: `sklearn.cluster.SpectralClustering`, ARPACK, `affinity="precomputed"`, `assign_labels="cluster_qr"`, 11 cụm |
| Chọn cấu hình | [manifold_confirmation_v7.json](../duckworth_reproduction/configs/manifold_confirmation_v7.json): giữ nhánh word-only sau ablation V6; lựa chọn hồi cứu đã công khai |

V7 không sửa hàm mục tiêu LDA. Nhánh ứng viên cuối không cần LDA để tạo phân hoạch; LDA dùng làm đối chứng. V7 cũng không học một encoder chuỗi pose, không tự phát hiện số lớp và chưa có quy tắc suy luận được kiểm chứng cho ngày mới ngoài đồ thị.

## 3. Các thành phần đã có trong nghiên cứu trước

| Thành phần/ý tưởng | Công trình hoặc bằng chứng gốc | Đánh giá đối với V7 |
| --- | --- | --- |
| Quan hệ định tính và biểu diễn hoạt động của robot | Duckworth 2017, luận án được cung cấp; bài mở rộng [Duckworth, Hogg & Cohn 2019](https://doi.org/10.1016/j.artint.2018.12.005) | Kế thừa biểu diễn, không phải đóng góp mới của V7 |
| Công thức TF-IDF cụ thể | [Mã LSA của tác giả, commit đã ghim](https://github.com/PDuckworth/thesis_repo/blob/1269d134fdf398f0755265e06aedf67bbcd9148d/ch6_2/src/ch6_2/LSA.py), dòng 46 và 53 | Công thức log-TF/log-IDF đã có trong code nguồn; không đồng nhất nó với mọi biến thể TF-IDF mô tả trong văn bản luận án |
| Hợp đồ thị kNN hai hướng | [von Luxburg 2007, mục 2.2](https://arxiv.org/pdf/0711.0189), trang PDF 3 | Cấu trúc lân cận tiêu chuẩn |
| Bandwidth cục bộ sigma_i và nhân sigma_i sigma_j | [Zelnik-Manor & Perona, NIPS 2004](https://papers.nips.cc/paper_files/paper/2004/file/40173ea48d9567f1f393b20c855bb40b-Paper.pdf), mục 2, công thức (1)–(2), trang PDF 3 | Công thức cốt lõi trùng trực tiếp; k = 23 và giới hạn cạnh kNN là thiết lập của V7. Không gọi V7 là bản sao toàn bộ thuật toán tự chọn số cụm của bài này |
| Phân cụm từ không gian riêng của đồ thị | [Ng, Jordan & Weiss, NIPS 2001](https://papers.neurips.cc/paper_files/paper/2001/hash/801272ee79cfde7fa5960571fee36b9b-Abstract.html) | Họ thuật toán đã có từ lâu; không nhận cách chia phổ là mới |
| Gán cụm bằng QR | [Damle, Minden & Ying, 2019](https://doi.org/10.1093/imaiai/iay008); [API scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.SpectralClustering.html) dẫn trực tiếp công trình này | V7 gọi lại triển khai thư viện. Bài xuất bản online năm 2018, trong số tạp chí năm 2019; bản tiền công bố có từ 2016 |

Mã còn chia toàn bộ trọng số cạnh cho cùng một hằng số dương. Với Laplacian chuẩn hóa, nếu W' = cW thì D' = cD và D'^(-1/2) W' D'^(-1/2) = D^(-1/2) W D^(-1/2). Vì vậy, trong nhánh chỉ có một đồ thị của V7, phép đổi tổng khối lượng cạnh không tạo cấu trúc phổ mới về mặt toán học. Đây là suy luận từ công thức, không phải một kết quả benchmark bổ sung. Chuẩn hóa riêng hai đồ thị trước khi trộn ở V6 là trường hợp khác.

### Tiền lệ gần về bài toán: Sridhar, Cohn & Hogg 2010

[Unsupervised Learning of Event Classes from Video, AAAI 2010](https://eprints.whiterose.ac.uk/id/eprint/75461/12/hoggdc8.pdf) dùng đồ thị quan hệ định tính, histogram “bag of graphemes”, rồi self-tuning spectral clustering trong tìm kiếm MCMC. Xem mục 3 và 7, trang in 1633 và 1636; trang PDF 4 và 7 của bản lưu có bìa.

Khác V7: bài này dùng BoG kernel và tìm cách phân rã sự kiện từ track; V7 phân cụm các clip Leeds đã phân đoạn bằng TF-IDF, đồ thị kNN và QR. Không phải cùng pipeline, nhưng ý tưởng rộng “quan hệ định tính + phổ để khám phá hoạt động” đã có.

Luận án Duckworth đã bàn về tiền lệ này ở mục 2.4.2, trang in 31; xem [bản trích luận án](../part1/analysis/thesis_extracted.txt), dòng 1657 và danh mục tham khảo dòng 6680. Do đó, không nên trình bày sự kết hợp rộng nói trên như khoảng trống chưa ai nghiên cứu.

## 4. Điểm số tốt hơn nói được điều gì?

Tất cả giá trị dưới đây lấy lại từ file thực nghiệm đã lưu, không phải số của các bài về spectral clustering.

| Phương án | V-measure trên 493 clip | Phạm vi diễn giải |
| --- | ---: | --- |
| LDA đồng thuận | 0,62514 | Trung bình bốn nhóm, mỗi nhóm 10 seed LDA |
| V7 local word graph | 0,69794 | Cùng một phân hoạch qua bốn seed bộ giải; không phải bốn tập dữ liệu |
| Spectral bandwidth toàn cục | 0,70489 | Ablation đã lưu; cao hơn V7 cục bộ |
| TF-IDF + k-means | 0,68043 ± 0,01060 | Trung bình ± độ lệch chuẩn mẫu, 5 seed |
| PCA32 + k-means | 0,68817 ± 0,01364 | Trung bình ± độ lệch chuẩn mẫu, 5 seed |

Nguồn số: [results.json của V7](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/results.json) và [summary.json của benchmark bổ sung](../leeds_representation_study/outputs/benchmark_v1/summary.json).

V7 tăng **0,07280 V-measure** so với LDA đồng thuận, nhưng chỉ cao hơn trung bình PCA32 + k-means **0,00977**. Bandwidth toàn cục còn cao hơn V7 **0,00695**. Kết quả không chứng minh bandwidth cục bộ là nguyên nhân tạo ưu thế, không chứng minh thắng mọi baseline và không xác lập tính mới.

Khoảng bất định theo seed hoặc bootstrap có điều kiện không thay thế bằng chứng trên dữ liệu độc lập. Việc đã dùng nhãn đánh giá các phiên bản để chọn hướng cần được khai báo; giữ nhãn ngoài bước fit không tự loại bỏ ảnh hưởng của việc lựa chọn mô hình qua nhiều lần thử. Lượt đánh giá tách ngày của TF-IDF/PCA/AE/tương phản không phải đánh giá tách ngày của V7.

## 5. Đối chiếu đúng tài liệu định hướng người dùng gửi

Đã đọc lại [tài liệu được lưu trong dự án](../leeds_representation_study/REFERENCE_DIRECTION.txt) và đối chiếu tệp đính kèm gốc. Tài liệu có nhắc spectral clustering trong taxonomy; vì vậy V7 thuộc nhánh phân cụm cổ điển được tài liệu liệt kê.

Tuy nhiên, phần định hướng video/skeleton nhấn mạnh học biểu diễn theo không gian–thời gian, masked/contrastive learning, các view joint/bone/velocity, và kiểm tra tổng quát hóa theo người/ngày/camera. V7 chưa thực hiện nhánh này.

| Hướng trong tài liệu | Công trình đối chiếu | Trạng thái thực tế ở dự án |
| --- | --- | --- |
| Skeleton contrastive nhiều view | [CrosSCLR, Li et al., CVPR 2021](https://openaccess.thecvf.com/content/CVPR2021/html/Li_3D_Human_Action_Representation_Learning_via_Cross-View_Consistency_Pursuit_CVPR_2021_paper.html): joint, motion, bone và trao đổi thông tin giữa view | Chưa tái lập CrosSCLR. Nhánh tương phản bổ sung dùng MLP và mask chiều histogram graphlet; không có cơ chế học chuỗi skeleton hoặc cross-view knowledge mining của bài này |
| Masked video representation | [VideoMAE, Tong et al., NeurIPS 2022](https://papers.nips.cc/paper_files/paper/2022/hash/416f9cb3276121c42eebb86352a4354a-Abstract-Conference.html): tái tạo video qua tube masking | Chưa thực hiện; không lấy điểm số RGB của paper làm benchmark Leeds pose |
| Đối chứng và khả năng chuyển sang dữ liệu mới | Tài liệu yêu cầu AE/contrastive/baseline đơn giản, nhiều seed, linear/kNN probe, chia nhóm dữ liệu | Đã bổ sung một phần trên graphlet: 125 lượt đánh giá, 5 seed, 5 fold theo ngày. Chưa phải cross-subject; V7 chưa có phép thử ngoài đồ thị |

Do đó, câu “đã làm hết hướng robot/pose trong tài liệu” sẽ không đúng. Câu chính xác hơn là: **đã kiểm tra nhánh graphlet + clustering và một số encoder histogram; nhánh học trực tiếp chuỗi pose theo thời gian vẫn chưa được thực hiện.**

## 6. Cách trình bày đóng góp và bước phát triển

Đóng góp hiện có có thể trình bày ở mức tái lập và đánh giá thực nghiệm: xác minh dữ liệu nguồn, khôi phục biểu diễn, so sánh một phương án phân cụm đã biết với LDA, lưu các lần thử thất bại, đưa thêm baseline mạnh và công khai giới hạn. Giá trị của các việc này không phụ thuộc vào việc tự đặt tên thuật toán.

Cách viết đề xuất cho báo cáo:

> Đề tài khảo sát việc thay bộ phân nhóm LDA bằng spectral clustering trên biểu diễn QSR graphlet kế thừa. Trên cùng 493 clip Leeds Kitchen, cấu hình khảo sát đạt V-measure 0,69794, so với trung bình 0,62514 của đối chứng LDA đồng thuận. Phương pháp kết hợp các thành phần đã có trong tài liệu; đóng góp hiện tại là tái lập, kiểm chứng và phân tích thực nghiệm, chưa phải đề xuất thuật toán mới hoặc xác nhận khả năng tổng quát hóa.

Nếu mục tiêu tiếp theo là phát triển phương pháp, nên giữ V7 làm baseline. Một câu hỏi cần kiểm tra là liệu biểu diễn **chuỗi pose và quan hệ với đồ vật**, với phép biến đổi bảo toàn tương tác, có cải thiện khả năng chuyển sang ngày khác hoặc chống nhiễu đo hay không. Đây mới là giả thuyết để phát triển, chưa phải tuyên bố khoảng trống mới. Cần rà soát riêng nghiên cứu human–object interaction, skeleton SSL và robustness trước khi chốt tính mới của thiết kế đó.

Giao thức tiếp theo cần giữ baseline TF-IDF/PCA/V7, chọn cấu hình bằng train/validation tách theo ngày hoặc recording, phân biệt dữ liệu ngoài đồ thị với phân cụm toàn tập, và không nhận một seed cao nhất làm kết quả chính. Do cohort hiện đã được xem nhiều lần, đánh giá trên dữ liệu mới sẽ là bằng chứng mạnh hơn cho khả năng tổng quát hóa.

## 7. Dấu vết kiểm tra và giới hạn tìm kiếm

Đã tìm theo tên dataset, tác giả và tổ hợp thuật ngữ, gồm “Leeds Kitchen spectral”, “Duckworth self-tuning”, “qualitative spatio-temporal spectral clustering”, “graphlets TF-IDF spectral activity”; theo liên kết công bố từ kho dataset và theo trích dẫn trong luận án. Kết quả tìm kiếm không liên quan đã không được dùng làm bằng chứng.

Đã lưu năm PDF nguồn từ NeurIPS, White Rose, trang tác giả Stanford và CVF, cùng văn bản trích xuất và SHA-256 tại [thư mục kiểm tra](../_audit/novelty_v7_20261011/source_manifest.json). [Script tải nguồn](../_audit/novelty_v7_20261011/fetch_sources.py) cho phép kiểm tra lại việc lấy tài liệu. Các mã nguồn và kết quả benchmark lịch sử không bị thay đổi.

Mức chắc chắn: **cao** đối với việc các thành phần V7 đã tồn tại và có tiền lệ gần ở cấp bài toán; **chưa xác lập** đối với việc có hay không một bài trùng đúng toàn bộ tổ hợp, cấu hình và cohort. Không suy ra kết luận “chưa từng có ai làm” từ phạm vi tìm kiếm này.
