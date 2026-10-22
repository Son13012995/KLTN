# Danh mục nguồn và kế hoạch khảo sát học thuật

Chốt danh mục làm việc: 22/10/2026. Dùng cùng [đề cương](DE_CUONG_CHI_TIET.md), nhất là Chương 2. Các khóa R01–R16 phục vụ quản lý; khi viết toàn văn đổi thành số IEEE theo thứ tự trích dẫn. Đây là danh mục có chú giải để duyệt hướng khảo sát, chưa phải một chương tổng quan hoàn chỉnh.

## 1. Cách chọn và sử dụng

Sáu nguồn R01–R06 tạo phần khảo sát chính 2021–2025; R07 cập nhật năm 2026 nhưng là preprint. Tiêu chí chọn: liên quan tới thời gian, cấu trúc, dữ liệu người hoặc môi trường trong nhà; đủ cụ thể để phân tích đầu vào, đầu ra và giả định. “Vừa tầm” ở đây là khả năng đọc hiểu và đối chiếu kỹ thuật; chưa có phép đo để khẳng định tái lập mọi bài đều vừa ngân sách máy hiện tại.

Nghiên cứu mới dùng để định vị bài toán. Baseline đã triển khai và chấm trực tiếp trên Leeds vẫn là nhánh Gibbs nguồn từ Duckworth 2017. Không đưa điểm của các bài phân đoạn frame, phân loại có nhãn hoặc dự báo vào cùng bảng V phân cụm clip.

| Nhóm | Khóa tài liệu | Đặt ở mục | Vai trò |
|---|---|---|---|
| Phân cụm có thời gian | R01 | 2.2.1 | Quan hệ lân cận và vị trí thời gian |
| Học biểu diễn/phân đoạn | R02, R05, R06; R07 tùy chọn | 2.2.2 | Pseudo-label, ràng buộc thời gian, frame/segment |
| Môi trường động | R03 | 1.1.4, 2.2.4 | Học tăng dần khác với đánh giá giữ ngày |
| Skeleton tự giám sát | R04 | 2.2.3 | Tiếp cận hiện đại, phân biệt pretrain và linear evaluation |
| Nền tảng và dữ liệu | R08–R13 | 2.3–2.4, 3, 4.2 | LDA, QSR, đồ thị, temporal bins, Leeds |
| Metric | R14 | 4.3.1 | Định nghĩa V-measure |
| Các tài liệu ban đầu khác | R15–R16 | 2.4.1 và Phụ lục E | Lý do chọn nền tảng và khác biệt bài toán |

## 2. Sáu công trình gần đây nên khảo sát chính

### R01 — TW-FINCH, CVPR 2021

M. S. Sarfraz, N. Murray, V. Sharma, A. Diba, L. Van Gool và R. Stiefelhagen, “Temporally-Weighted Hierarchical Clustering for Unsupervised Action Segmentation,” CVPR, 2021. [Bản tác giả và thông tin công bố](https://arxiv.org/abs/2103.11264).

**Ý chính cần khai thác:** phân nhóm frame bằng cấu trúc lân cận có xét thời gian, trên đặc trưng video. Đây là một tiền lệ gần về việc đưa thời gian vào phân cụm. **Khác đề tài:** đầu ra phân đoạn frame, không phải topic của clip. Không coi chi phí phân cụm là chi phí cả bộ trích đặc trưng. **Trạng thái:** chưa chạy lại trên Leeds; nên đọc phần xây khoảng cách và protocol trước khi viết sâu. [Mã tác giả](https://github.com/ssarfraz/FINCH-Clustering/tree/master/TW-FINCH).

### R02 — Học biểu diễn và online clustering, CVPR 2022

S. Kumar, S. Haresh, A. Ahmed, A. Konin, M. Z. Zia và Q.-H. Tran, “Unsupervised Action Segmentation by Joint Representation Learning and Online Clustering,” CVPR, 2022. [Bản tác giả](https://arxiv.org/abs/2105.13353), [bài hội nghị](https://openaccess.thecvf.com/content/CVPR2022/papers/Kumar_Unsupervised_Action_Segmentation_by_Joint_Representation_Learning_and_Online_Clustering_CVPR_2022_paper.pdf).

**Ý chính cần khai thác:** học biểu diễn cùng pseudo-label phân cụm, có thành phần temporal optimal transport và giải mã chuỗi. **Khác đề tài:** “online” trong tối ưu mini-batch không đồng nghĩa xử lý robot nhân quả; bài đánh giá phân đoạn trên benchmark video. **Trạng thái:** khảo sát, chưa tái lập. Preprint có từ 2021 nhưng năm hội nghị là 2022. Khi viết cần phân tích giả định về trình tự và đặc trưng tiền trích, không so MoF/F1 với V của khóa luận.

### R03 — Học tăng dần trong nhà thông minh, Sensors 2022

S.-L. Chua, L. K. Foo, H. W. Guesgen và S. Marsland, “Incremental Learning of Human Activities in Smart Homes,” *Sensors*, vol. 22, no. 21, art. 8458, 2022, doi: 10.3390/s22218458. [Toàn văn tác giả trên PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9656698/).

**Ý chính cần khai thác:** dùng prediction by partial matching để học thêm hành vi và giữ kiến thức trước, thử trên Aruba, MIT PlaceLab và van Kasteren. **Khác đề tài:** chuỗi cảm biến nhà thông minh và cơ chế cập nhật; TriG-LDA hiện giữ Φ cố định khi suy luận. **Trạng thái:** chưa tái lập; cần phân tích riêng dữ liệu khởi tạo, validation và việc học thêm mẫu mới trước khi gọi toàn hệ không giám sát. Dùng cho yêu cầu môi trường động, không lấy accuracy của bài làm đối chứng V.

### R04 — ActCLR, CVPR 2023

L. Lin, J. Zhang và J. Liu, “Actionlet-Dependent Contrastive Learning for Unsupervised Skeleton-Based Action Recognition,” CVPR, 2023. [Bản tác giả](https://arxiv.org/abs/2303.10904), [bài hội nghị](https://openaccess.thecvf.com/content/CVPR2023/papers/Lin_Actionlet-Dependent_Contrastive_Learning_for_Unsupervised_Skeleton-Based_Action_Recognition_CVPR_2023_paper.pdf).

**Ý chính cần khai thác:** học tương phản trên skeleton, tận dụng vùng chuyển động liên quan hành động. **Khác đề tài:** học biểu diễn sâu; pretraining không nhãn và linear evaluation có nhãn là hai giai đoạn khác nhau. **Trạng thái:** chưa tái lập. Nhánh contrastive histogram của dự án không được gọi là ActCLR. Khi viết, đối chiếu cấu trúc đầu vào và cách đánh giá, không suy ra ưu thế hoặc thất bại của bài từ thí nghiệm nội bộ khác biểu diễn.

### R05 — ASOT, CVPR 2024

M. Xu và S. Gould, “Temporally Consistent Unbalanced Optimal Transport for Unsupervised Action Segmentation,” CVPR, pp. 14618–14627, 2024. [Trang hội nghị](https://openaccess.thecvf.com/content/CVPR2024/html/Xu_Temporally_Consistent_Unbalanced_Optimal_Transport_for_Unsupervised_Action_Segmentation_CVPR_2024_paper.html), [mã tác giả](https://github.com/mingu6/action_seg_ot).

**Ý chính cần khai thác:** vận chuyển tối ưu không cân bằng kết hợp tính nhất quán thời gian để phân đoạn không giám sát. **Khác đề tài:** học trên đặc trưng frame; cách ghép nhãn để chấm ảnh hưởng ý nghĩa điểm. Không cần một decoder áp trình tự cố định không có nghĩa mọi prior thời gian trong huấn luyện đều biến mất. **Trạng thái:** chưa chạy lại trên Leeds; là nguồn để phân tích các lựa chọn thời gian hiện đại, không là kết quả đối sánh đã hoàn thành.

### R06 — CLOT, ICCV 2025

E. Bueno-Benito và M. Dimiccoli, “CLOT: Closed Loop Optimal Transport for Unsupervised Action Segmentation,” ICCV, pp. 10719–10729, 2025. [Bài hội nghị](https://openaccess.thecvf.com/content/ICCV2025/papers/Bueno-Benito_CLOT_Closed_Loop_Optimal_Transport_for_Unsupervised_Action_Segmentation_ICCV_2025_paper.pdf), [bản tác giả](https://arxiv.org/abs/2507.03539).

**Ý chính cần khai thác:** dùng quan hệ giữa biểu diễn frame và segment để tinh chỉnh phân đoạn qua optimal transport. **Khác đề tài:** cấp độ đầu ra và thuật toán khác mô hình chủ đề graphlet. **Trạng thái:** nguồn khảo sát mới, chưa tái lập. Dùng để cho thấy việc kết hợp cấu trúc thời gian với biểu diễn vẫn được nghiên cứu; không dùng làm bằng chứng rằng TriG-LDA có tính mới hay đạt kết quả tương đương bài này.

## 3. Cập nhật tùy chọn năm 2026

### R07 — D-CLOT, preprint tháng 8/2026

E. Bueno-Benito và M. Dimiccoli, “D-CLOT: Double Closed Loop Optimal Transport for Unsupervised Action Segmentation,” arXiv:2608.05877v1, 2026. [Hồ sơ tác giả](https://arxiv.org/abs/2608.05877v1).

Hồ sơ ghi nộp ngày 06/08/2026; ở lần rà soát này chưa có căn cứ ghi tên hội nghị/tạp chí. Bài mở rộng cơ chế tinh chỉnh bằng ràng buộc đồ thị và cập nhật prototype. Đặt như cập nhật cuối mục khảo sát, không dùng thay nguồn nền tảng hoặc baseline đã tái lập. Nếu đưa vào bản nộp sau này, kiểm tra lại tình trạng xuất bản. Không suy diễn rằng mọi dạng đồ thị + thời gian đều là đóng góp mới của khóa luận.

## 4. Nguồn nền tảng cần giữ dù ngoài giai đoạn khảo sát mới

### R08 — Duckworth 2017, nền tảng trực tiếp

P. Duckworth, *Unsupervised Human Activity Analysis for Intelligent Mobile Robots*, Ph.D. dissertation, University of Leeds, 2017. [Kho luận án chính thức](https://etheses.whiterose.ac.uk/id/eprint/18850/).

Dùng cho biểu diễn quan hệ, graphlet và mô hình chủ đề trên quan sát robot. Phải chỉ rõ nhánh nào đã tái lập trong dự án; luận án còn các nội dung khác không tự trở thành chức năng của TriG-LDA. Hạn chế “mất vị trí toàn clip” nói về histogram được chọn, không phủ nhận mọi quan hệ thời gian trong graphlet. Mã nguồn tác giả được truy vết từ [thesis_repo](https://github.com/PDuckworth/thesis_repo) và manifest nội bộ.

### R09 — LDA 2003

D. M. Blei, A. Y. Ng và M. I. Jordan, “Latent Dirichlet Allocation,” *Journal of Machine Learning Research*, vol. 3, pp. 993–1022, 2003. [Bài gốc JMLR](https://jmlr.org/papers/volume3/blei03a/blei03a.pdf).

Dùng cho mô hình chủ đề và prior Dirichlet. Không gán bộ giải MAP có graph của dự án cho bài gốc; nêu riêng lựa chọn suy luận ở Chương 3.

### R10 — LapPLSI 2008

D. Cai, Q. Mei, J. Han và C. Zhai, “Modeling Hidden Topics on Document Manifold,” CIKM, 2008. [Bản tác giả](https://public.websites.umich.edu/~qmei/pub/cikm2008-cai.pdf).

Tiền lệ kết hợp học chủ đề với cấu trúc manifold/Laplacian. Tên thuật toán của bài là LapPLSI; không đổi thành LapLDA. Phần prior Dirichlet và bộ giải của TriG-LDA phải được đặc tả riêng.

### R11 — Điều chuẩn mạng cho mô hình chủ đề, 2008

Q. Mei, D. Cai, D. Zhang và C. Zhai, “Topic Modeling with Network Regularization,” WWW, 2008. [Bản tác giả](https://www-personal.umich.edu/~qmei/pub/www08-netplsa.pdf).

Dùng cho giả thuyết các đỉnh liên kết có phân phối chủ đề gần nhau. Đây là cơ sở lựa chọn hàm phạt, không là bảo đảm V của mọi dữ liệu tăng khi thêm graph.

### R12 — Biểu diễn thời gian theo ô, 2008

I. Laptev, M. Marszałek, C. Schmid và B. Rozenfeld, “Learning Realistic Human Actions from Movies,” CVPR, 2008. [Trang tác giả](https://www.di.ens.fr/~laptev/actions/), [bản bài báo](https://www.cs.ucf.edu/courses/cap6412/fall2008/papers/LaptevMarszalekSchmidRozenfeld-CVPR08-HumanActions.pdf).

Dùng để ghi nhận tiền lệ chia ô không gian–thời gian. Không dùng bài này làm định lý rằng ba đoạn là tối ưu cho Leeds. Câu trả lời thực nghiệm “vì sao ba” của dự án nằm ở báo cáo 13, và bị giới hạn bởi pipeline đã thử.

### R13 — Nguồn dữ liệu Leeds

P. Duckworth, M. Alomari và A. G. Cohn, *Mobile robot observing kitchen activities – University of Leeds*, dataset, University of Leeds, 2016, doi: 10.5518/86. [Hồ sơ dữ liệu chính thức](https://archive.researchdata.leeds.ac.uk/235/).

Hồ sơ ghi thời gian thu thập 05–11/04/2016, cập nhật dữ liệu segmented và vị trí vật thể trong năm 2017. Ghi phiên bản sử dụng trong Chương 4; số clip giữ lại của benchmark phải lấy từ dữ liệu dự án, không suy trực tiếp từ năm phát hành. Trích nguồn dữ liệu tách với nguồn thuật toán.

### R14 — V-measure

A. Rosenberg và J. Hirschberg, “V-Measure: A Conditional Entropy-Based External Cluster Evaluation Measure,” EMNLP-CoNLL, pp. 410–420, 2007. [ACL Anthology](https://aclanthology.org/D07-1043/).

Dùng cho tính đồng nhất, tính đầy đủ và trung bình điều hòa của chúng. V là đánh giá phân cụm với nhãn tham chiếu, không phải accuracy. Bổ sung nguồn gốc ARI/AMI khi hoàn thiện công thức các metric phụ ở bản toàn văn.

## 5. Hai nguồn được giao ban đầu nhưng không chọn làm lõi

### R15 — LP-Mine

Y. Ye, Y. Zheng, Y. Chen, J. Feng và X. Xie, “Mining Individual Life Pattern Based on Location History,” MDM, 2009. [Hồ sơ Microsoft Research](https://www.microsoft.com/en-us/research/publication/mining-individual-life-pattern-based-on-location-history/), [PDF trong dự án](../part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf).

Đặt vào bảng lựa chọn nền tảng: khai phá quy luật ghé địa điểm từ GPS khác phân cụm clip QSR trong bếp. Nhánh nội bộ chưa tái lập đúng cohort/protocol bài gốc. Danh sách năm tác giả lấy từ PDF; trang Microsoft chỉ hiển thị hai tác giả thuộc tổ chức nhưng xác nhận MDM 2009. Không tự điền số trang hội nghị từ số trang của PDF rời.

### R16 — Rashidi 2007

P. Rashidi, *Smart Home Adaptation Based on Explicit and Implicit User Feedback*, M.S. thesis, Washington State University, December 2007. [PDF nguồn trong dự án](../part2/p_rashidi_120707.pdf).

Nguồn cho chuỗi sự kiện, mẫu hành vi và thích nghi bằng phản hồi trong nhà thông minh. Đặt ở mục chọn nền tảng và giới hạn học không giám sát. Dự án có phân tích nguồn, chưa có hiện thực đầy đủ FPAM/HAM/AAM; không viết đây là baseline đã chạy trên Leeds.

## 6. Khuôn đọc và viết khảo sát

Với mỗi công trình, khi viết toàn văn cần lập phiếu đọc gồm: bài toán; đầu vào/đầu ra; nhãn dùng ở từng giai đoạn; giả định thời gian; thuật toán; giao thức/dữ liệu/metric; điều kiện tính toán; đóng góp; giới hạn có nguồn; điểm liên quan và khác với TriG-LDA. Ghi trang hoặc mục hỗ trợ nhận định quan trọng. Hạn chế do người viết suy luận phải được ghi rõ là phân tích, không gán thành lời kết luận của tác giả.

Cuối mục 2.2 cần một bảng so sánh, sau đó tổng hợp theo vấn đề thay vì viết sáu bản tóm tắt rời rạc. Không yêu cầu mọi tài liệu gần đây đều phải kém TriG-LDA: mục đích là định vị bài toán, giải thích lựa chọn và xác định những gì chưa được kiểm tra.

Các nguồn trên đã được đối chiếu về danh tính, năm và ý tưởng sử dụng qua nguồn chính thức/bản tác giả hoặc PDF được cung cấp. Mức này đủ chọn khung khảo sát; chưa thay thế việc đọc và dẫn chiếu toàn văn chi tiết khi viết khóa luận. R07 phải giữ nhãn preprint. Nếu quyết định tái lập một bài gần đây, cần lập giao thức riêng trước khi viết bất kỳ kết quả so sánh nào.
