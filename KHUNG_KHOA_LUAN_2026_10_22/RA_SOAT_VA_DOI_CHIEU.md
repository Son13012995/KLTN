# Rà soát dự án và đối chiếu yêu cầu khóa luận

Ngày rà soát: 22/10/2026. Tài liệu đi cùng [đề cương chi tiết](DE_CUONG_CHI_TIET.md). Trạng thái “đã bố trí” dưới đây nghĩa là đã có mục và nội dung cần viết trong đề cương, không có nghĩa toàn văn, hình vẽ hoặc bản nộp đã hoàn thành.

## 1. Đầu vào và phạm vi rà soát

Đã đọc toàn bộ [yeucauchitiet.md](../Part%203/yeucauchitiet.md) và [yeucaubosung.md](../Part%203/yeucaubosung.md). Đã trích văn bản hai PDF mẫu của Nguyễn Đức Tân và Phạm Xuân Bách trong `Part 3`, đọc cấu trúc và kiểm tra trực quan mục lục. Hai mẫu hỗ trợ cách tổ chức năm chương, bảng ký hiệu, thuật toán và thực nghiệm; chúng không thay thế mẫu trình bày hiện hành của khoa. PDF của Tân dùng trang Letter, PDF của Bách dùng A4; không suy ra một chuẩn khổ giấy chung từ hai bản này.

Rà soát dự án gồm tài liệu tổng quan của các nhánh nghiên cứu, báo cáo kết luận, đặc tả và mã của mô hình chính, cấu hình đã khóa, các tệp điểm và hồ sơ kiểm chứng. Trong lần lập đề cương đã đối chiếu 10 hash nguồn/dữ liệu đăng ký, tính lại trung bình V từ bảng lượt chạy của chín phương pháp chọn lọc, kiểm tra số clip/recording và phân bố lớp từ nhãn nguồn. Chi tiết máy đọc được lưu tại [_work/project_review.json](_work/project_review.json).

Không học lại toàn bộ các mô hình, không kiểm toán từng dòng mã của mọi nhánh, không tuyên bố đã tái lập các bài mới chỉ được khảo sát. Những kết quả lịch sử dưới đây được đọc theo hồ sơ của từng nghiên cứu, không tự coi là cùng một benchmark.

## 2. Các quyết định định hình khóa luận

| Vấn đề | Quyết định và lý do | Hệ quả khi viết |
|---|---|---|
| Tên phương pháp | TriG-LDA: Three-Segment Graph-Regularized Latent Dirichlet Allocation; LDA ba đoạn có điều chuẩn đồ thị | Ánh xạ duy nhất phương pháp chính với `map_joint_spectral_r1`; tên là đề xuất, chưa là tuyên bố mới toàn cầu |
| Mô hình xác suất | MAP với prior Dirichlet và generalized EM, có Θ/Φ được cập nhật | Không gọi là Collapsed Gibbs hoặc VB; không dùng nhãn Spectral thay Θ cuối |
| Mục tiêu tách ngày | Báo riêng bản có graph, bỏ graph và đối chứng PAM | Bản bỏ graph tốt hơn về điểm trung bình ngày; tên chứa “Graph” không được che giấu kết quả loại bỏ thành phần |
| Ba đoạn | Lựa chọn thiết kế được kế thừa từ kiểm tra m=1…8 trên Spectral | Chưa có quét tương ứng cho toàn họ MAP; không tuyên bố ba luôn tối ưu hoặc là ba pha ngữ nghĩa |
| Duration/overlap | Giữ trong phần ablation và kết quả âm | Khoảng lưu là khoảng bao graphlet; không bảo đảm thời lượng một trạng thái vật lý liên tục |
| Nghiên cứu cơ sở | Duckworth 2017, đúng nguồn đã triển khai và dữ liệu robot | Khảo sát 2021–2026 là phần bổ sung bắt buộc; không thay năm của baseline bằng `[202x]` |
| Khả năng ứng dụng | Phân cụm và suy luận clip đã hoàn tất, dữ liệu hồi cứu | Kịch bản dịch vụ là động cơ, chưa là robot triển khai thực địa hoặc xử lý luồng nhân quả |
| Phạm vi đóng góp | Thiết kế tổ hợp, hiện thực, suy luận clip mới, đối chứng và kiểm chứng | Không tuyên bố phát minh LDA, temporal bins, Spectral hoặc Laplacian |

Các cụm “giải quyết triệt để”, “vượt trội” và “tối ưu cho công nghệ” trong tài liệu hướng dẫn cần được viết bằng kết quả có điều kiện. Dữ liệu hiện có hỗ trợ cải thiện so với Gibbs nguồn trong giao thức chung, không hỗ trợ dẫn đầu mọi phương pháp. Giả định và phạm vi dùng để xác định hiệu lực của kết luận, không thay cho việc trả lời điểm yếu nằm ngay trong phạm vi đó.

## 3. Ma trận đối chiếu từng yêu cầu

Mã **CT** chỉ file yêu cầu chi tiết; **BS** chỉ file yêu cầu bổ sung. Các số mục là của đề cương. Đề cương được phép mở rộng số mục so với khung mẫu để tách nền tảng, thiết kế và thực nghiệm cho rõ.

| Mã | Yêu cầu | Vị trí và nội dung đã bố trí | Trạng thái/điều kiện còn lại |
|---|---|---|---|
| CT-I.1a | Bài toán thật và giá trị thực tiễn | 1.1.1–1.1.2, 4.5.3: kịch bản robot quan sát bếp, xem nhóm clip | Đã bố trí; phân biệt kỳ vọng với chức năng đã đo |
| CT-I.1b | Cơ sở khoa học và thực nghiệm cho cải tiến | 2.3–2.4, 3.3, 4.4.2–4.4.3 | Đã có công thức và các cặp đối chứng; không quy hết tăng V cho thời gian |
| CT-I.2 | Động cơ từ hạn chế kỹ thuật | 1.1.3–1.1.5, 2.4.3 | Mất vị trí toàn clip, đặc trưng thưa, biến thiên giữa ngày |
| CT-I.3a | Nêu giả định và phạm vi | 1.2.2–1.2.3, 3.1.3, 4.5.2 | Có clip/K/bản đồ biết trước; không tuyên bố người/nhà mới |
| CT-I.3b | Giải thích lựa chọn công nghệ trước hướng hiện đại | 2.1.2–2.2.4, 2.4.1, 4.5.3 | Dựa vào dữ liệu, điều kiện và khả năng tái lập; chưa chứng minh tối ưu chi phí |
| CT-II.1a | Miền ứng dụng, scenario, hỗ trợ công nghệ | 1.1.1–1.1.2; Hình 1.1 | Đã lập nội dung hình, chưa vẽ hình toàn văn |
| CT-II.1b | Yêu cầu kỹ thuật và tiếp cận trước đây | 1.1.3, 2.1, 2.4 | Có đường dẫn từ dịch vụ tới bài toán phân cụm clip |
| CT-II.1c | Có giám sát so với không giám sát trong môi trường động | 1.1.4 và Bảng 1.1; 2.2.4 | Tách biến đổi trong clip, khác ngày và học liên tục |
| CT-II.1d | Hướng tiếp cận và hạn chế được xử lý | 1.1.5, 1.2.4 | Nêu kỹ thuật và mức bằng chứng, không hứa bảo đảm |
| CT-II.2a | Khảo sát gần đây, vừa tầm | 2.1.3, 2.2; danh mục học thuật R01–R07 | Sáu bài chính 2021–2025, một preprint 2026 tùy chọn; cần đọc sâu khi viết |
| CT-II.2b | Khảo sát từ rộng tới hẹp trong nhà | 2.1 → 2.2 → 2.3 → 2.4 | Tách cảm biến, nhiệm vụ, biểu diễn, mô hình chủ đề |
| CT-II.2c | Baseline tác giả/năm/kỹ thuật/hạn chế | 2.4.1–2.4.4 | Duckworth 2017 đúng nền tảng; ngoại lệ với gợi ý 202x được công bố |
| CT-II.3a | Đặt tên, chỉ rõ khác nền tảng | A1, 2.4.4, 3.1.2 | TriG-LDA; bảng kế thừa/bổ sung; không sửa tên lịch sử trong mã |
| CT-II.3b | Giả định dữ liệu/thiết bị/môi trường | 3.1.3, 3.2 | Thiết kế tổng quát, tham số Leeds đặt ở Chương 4 |
| CT-II.3c | Vai trò LDA và thời gian, căn cứ sửa đổi | 2.3.2–2.3.3, 3.3.1–3.3.5 | LDA đầu ra chủ đề; thời gian là vị trí tương đối bổ sung |
| CT-II.3d | Pipeline thu thập, tiền xử lý, train, inference | 3.1.1, 3.2–3.4 | Hai thuật toán dự kiến; tách train/query và nhãn đánh giá |
| CT-II.4a | URL, thống kê, thời gian, số chiều, tiền xử lý dataset | 4.2.1–4.2.4 | URL/DOI, cohort, lớp/ngày và quy tắc train-only |
| CT-II.4b | Khía cạnh đánh giá, công thức và ý nghĩa metric | 4.3.1–4.3.5 | V/ARI/AMI, chuyển ngày, bất định, nested, hội tụ/chi phí |
| CT-II.4c | So trực tiếp cùng điều kiện, bảng/đồ thị/thảo luận | 4.4.2–4.4.7 | Cùng cohort/split/K/seed; công bố khác prior và bộ học |
| BS-F.1 | Bìa UET đúng mẫu | B1 | Cần mẫu chính thức và thông tin sinh viên để dàn bản nộp |
| BS-F.2 | Lời cảm ơn, GVHD TS. Vũ Thị Hồng Nhạn | B1–B2 | Đã chỉ rõ; sinh viên xác nhận những hỗ trợ thực tế |
| BS-F.3 | Lời cam đoan | B3 | Có nội dung cần chuẩn bị, không ký/xác nhận thay sinh viên |
| BS-F.4 | Tóm tắt 250–300 từ, khoảng một trang, 4–5 từ khóa | B4 | Có thứ tự ý và năm từ khóa; chưa viết tóm tắt hoàn chỉnh |
| BS-F.5–7 | Mục lục, danh sách hình, danh sách bảng | B5, D | Lập danh mục dự kiến; bản nộp cần tự động cập nhật |
| BS-F.8 | Viết tắt ba cột Anh/Việt | B6; ký hiệu riêng 3.1.3 | Đã quy định cấu trúc và nhóm từ cần dùng |
| BS-1.1 | Đặt vấn đề, scenario, thách thức, chế độ học, tên Anh | 1.1.1–1.1.5, A1 | Đã bố trí đủ; scenario không phải minh chứng triển khai |
| BS-1.2 | Input/output, mục tiêu, scope và 2–3 đóng góp | 1.2.1–1.2.4, A3 | Ba đóng góp kiểm chứng được, không tự nhận định lý mới |
| BS-1.3 | Tóm tắt cấu trúc năm chương | 1.3 | Năm chương theo mạch bài toán → phương pháp → bằng chứng |
| BS-2.1 | Phân loại kỹ thuật indoor và ưu/nhược | 2.1.1–2.1.3 | So theo nhiệm vụ/dữ liệu, không đặt các metric khác nhau chung hạng |
| BS-2.2 | Học trong môi trường động, concept drift, tài liệu mới | 2.2.1–2.2.4 | Chua 2022 cho học tăng dần; TriG-LDA chưa có cơ chế drift |
| BS-2.3 | Baseline [202x], công thức/mã giả và hạn chế | 2.3–2.4 | Giữ baseline thực tế 2017; nếu bắt buộc baseline thực nghiệm mới thì còn một việc nghiên cứu riêng |
| BS-3.1 | Kiến trúc, cơ sở khoa học, LDA/thời gian, ký hiệu | 3.1; 3.3.1–3.3.5 | Hai nhánh counts/graph; định nghĩa đầy đủ Θ/Φ/W/L |
| BS-3.2 | Raw, làm sạch, windowing, chuẩn hóa, mã hóa | 3.2.1–3.2.4 | Mô tả clip phân đoạn/episode thực có; không tự thêm sliding window |
| BS-3.3.1 | Công thức học LDA | 3.3.4–3.3.5 | Likelihood, prior, trách nhiệm và cập nhật MAP |
| BS-3.3.2 | Công thức tích hợp thời gian | 3.3.1–3.3.3 | hard3/joint, overlap/duration, khởi tạo và graph |
| BS-3.3.3 | Mã giả train tổng quát | 3.3.7, Algorithm 3.1 | Có đủ input/output, thứ tự, bất biến và điều kiện dừng |
| BS-3.4 | Suy luận mới và mã giả/lưu đồ | 3.4.1–3.4.3, Algorithm 3.2 | Φ/Θ train cố định; không cạnh query–query |
| BS-3.opt | Ví dụ tính tay và độ phức tạp tùy chọn | 3.4.4, 3.5.1, Phụ lục B | Đã bố trí; số minh họa sẽ ghi nhãn minh họa |
| BS-4.1 | CPU/RAM/OS/ngôn ngữ/thư viện | 4.1.1–4.1.2 | Đã có phiên bản thư viện; không tự điền phần cứng lịch sử thiếu log |
| BS-4.2 | Dataset, thống kê, tham số tiền xử lý cụ thể | 4.2, 4.1.3 | Tách rõ thiết kế Chương 3 và cấu hình Chương 4 |
| BS-4.3 | Khía cạnh và công thức đánh giá | 4.3.1–4.3.5 | Không gọi V là accuracy; không gọi leave-one-day-out là online |
| BS-4.4.1 | Hoạt động mô hình, cấu hình, môi trường/thời gian | 4.1.3, 4.4.1, 4.4.3–4.4.6 | Có trace, ablation, theo ngày và m=1…8 |
| BS-4.4.2 | Đối sánh công bằng, bảng/đồ thị, giải thích kết quả | 4.4.2–4.4.4, 4.5 | Điểm cùng 5 seed/10 seed được tách riêng; không hứa vượt mọi đối chứng |
| BS-5.1 | Kết quả khoa học/thực tiễn, kết luận, hạn chế | 5.1.1–5.1.3 | Liên hệ scenario và kết quả, bao gồm kết quả âm |
| BS-5.2 | Ba hoặc bốn hướng phát triển | 5.2 | Bốn hướng, mỗi hướng cần điều kiện kiểm chứng |
| BS-END.1 | IEEE, tài liệu khảo sát chính 2021–2026 | C1, TAI_LIEU_KHAO_SAT.md | Khóa R01… để làm việc; số IEEE chốt theo thứ tự dẫn toàn văn |
| BS-END.2 | Phụ lục dữ liệu/cấu hình/kết quả | C2–C6 | Năm nhóm phụ lục, có bằng chứng và giới hạn tái lập |

Tám câu hỏi checklist cuối file CT lần lượt được đáp ứng ở: 1.1.2; 1.1.4; 1.2.2–1.2.3; 2.1.3–2.2 và danh mục nguồn; A1; 3.1.2/3.3; toàn Chương 3; 4.2/4.4.2. Điểm cần trao đổi với cô là **baseline đã tái lập thuộc năm 2017**, không phải thiếu phần khảo sát mới.

## 4. Bản đồ các nhánh dự án và quyết định sử dụng

| Nhánh và nguồn đọc | Nội dung có thể sử dụng | Quyết định cho khóa luận |
|---|---|---|
| [duckworth_reproduction](../duckworth_reproduction/README.md) | Nguồn QSR/graphlet, LDA, benchmark và các phiên bản lịch sử | Cơ sở Chương 2–4. Tái lập gần đúng; tách cohort 486/493, không nhận mọi mục của luận án nguồn đã được tái lập |
| [v7_pre2018_validation](../v7_pre2018_validation/README.md) | Đối chứng manifold/Spectral và kiểm tra tiền lệ | Giải thích nền đồ thị; cấu hình khác V7 cũ phải ghi riêng |
| [classical_sequence_study](../classical_sequence_study/README.md) | DTW, histogram, các bộ gom cụm trên giao thức chung | Bảng đối chứng chọn lọc/phụ lục; DTW không mặc nhiên tốt hơn túi từ |
| [adaptive_graphlet_study](../adaptive_graphlet_study/README.md) | Thử graphlet/DTW thích nghi | Phụ lục hướng không chọn; không trở thành thành phần TriG-LDA |
| [leeds_representation_study](../leeds_representation_study/README.md) | Giảm chiều, contrastive, clustering và linear probe | Dùng để bàn lựa chọn biểu diễn; F1 probe có giám sát không đổi thành V |
| [v8_predictive_structure](../v8_predictive_structure/README.md) | Dự báo cấu trúc và Brier, thử cập nhật | Phụ lục/phạm vi học động; Brier không so hạng với V, chưa xác nhận CAD-120 |
| [history_transition_study](../history_transition_study/README.md) | Thứ tự/lịch sử và decoder tăng dần | Bài học về đối chứng shuffle/bag; giảm CPU bước cập nhật không là tốc độ toàn hệ |
| [cross_day_generalization](../cross_day_generalization/README.md) | Nhiều biểu diễn histogram và đánh giá lựa chọn lồng | Căn cứ thiết kế đánh giá tách ngày; không chọn điểm thăm dò cao nhất làm bảo đảm |
| [final_temporal_study](../final_temporal_study/README.md) | m=1…8, hard/soft/overlap, bootstrap, nested | Nguồn chính cho “vì sao ba đoạn”; các số m thuộc Spectral |
| [hybrid_phase3_study](../hybrid_phase3_study/README.md) | Ghép ba đoạn với cách gán ngày mới, thêm seed | Đối chứng chuyển ngày; ứng viên đồng thuận điểm đầu cao nhưng không bền |
| [soft_gaussian_centroid_study](../soft_gaussian_centroid_study/README.md) | Gaussian, PAM/Hellinger, tâm L2, 30 seed | PAM là đối chứng mạnh; Gaussian chưa chứng minh hơn mềm tuyến tính |
| [spectral_soft_transfer_study](../spectral_soft_transfer_study/README.md) | Gán mềm/tâm L2 từ cụm Spectral, chẩn đoán hành vi in | Bổ trợ phân tích lỗi; không mô tả là topic model |
| [graph_topic_duration_study](../graph_topic_duration_study/README.md) | Gibbs warm, MAP graph, duration/overlap, 5/10 seed, mô hình xuất | Lõi Chương 3–4, nguồn ánh xạ tên TriG-LDA; công bố cả nested và hội tụ |
| [lp_mine_reproduction](../lp_mine_reproduction/README.md) | Khai phá mẫu vị trí trên GeoLife | Giải thích lựa chọn nền tảng/phụ lục; chưa tái lập đúng cohort/protocol paper |
| [part1](../part1/) và [part2](../part2/) | PDF nguồn Duckworth, LP-Mine, Rashidi | Nguồn học thuật; Rashidi chưa có FPAM/HAM/AAM đầy đủ trong dự án |
| [BAO_CAO_CHO_CO](../BAO_CAO_CHO_CO/) | Giải thích và báo cáo 01–17, slide/trang trình bày | Chỉ mục bằng chứng; báo cáo mới không làm các bảng lịch sử thành cùng giao thức |
| [demonstrations](../demonstrations/README.md) | Minh họa pipeline/đầu ra | Dùng minh họa khi ghi đúng nguồn; không là thử nghiệm robot thực địa |
| [tools](../tools/) | Công cụ trình bày/kiểm tra hỗ trợ | Hỗ trợ tái lập và biên tập, không tính là đóng góp học thuật độc lập |
| [Part 3](../Part%203/) | Hai yêu cầu và hai khóa luận mẫu | Chuẩn nội dung lần này; mẫu hình thức cần xác nhận khi dàn bản nộp |

Không đưa thứ tự V1→V8→các study thành cấu trúc chương. Hành trình thử nghiệm được tuyển chọn để trả lời câu hỏi nghiên cứu, thay vì chép toàn bộ nhật ký.

## 5. Mốc số liệu được giữ làm chuẩn

| Phương pháp | Toàn tập, 5 seed | Tách ngày, 5 seed | Toàn tập, 10 seed | Tách ngày, 10 seed |
|---|---:|---:|---:|---:|
| Gibbs nguồn | 0,61491 | 0,56575 | Chưa có | Chưa có |
| TriG-LDA | 0,70806 | 0,61467 | 0,70806 | 0,61503 |
| MAP cùng khởi tạo, bỏ graph | 0,65920 | 0,62425 | 0,65920 | 0,62489 |
| MAP overlap + graph | 0,69856 | 0,58727 | 0,69856 | 0,58784 |
| MAP duration + graph | 0,69802 | 0,60023 | 0,69802 | 0,60005 |
| Spectral ba đoạn | 0,71271 | 0,59030 | 0,71271 | 0,59061 |
| PAM Hellinger + L2 | 0,66903 | 0,68942 | 0,66903 | 0,69029 |

Nguồn: [initial_evaluation.json](../graph_topic_duration_study/outputs/v1/initial_evaluation.json), [confirmation_evaluation.json](../graph_topic_duration_study/outputs/v1/confirmation_evaluation.json). Trung bình đã được đối chiếu với bảng lượt chạy; đây không phải một đợt fit mới. Tách ngày là trung bình đều năm ngày, không phải V trên một phân hoạch gộp các topic ID của năm mô hình.

Kết quả chính hợp lệ: TriG-LDA tăng V so với Gibbs nguồn trên cùng 5 seed. Kết luận không hợp lệ: toàn bộ mức tăng do riêng ba đoạn, vượt tất cả phương pháp, hoặc bảo đảm chuyển sang ngày/nhà/người chưa thấy. Quy trình chọn MAP lồng chỉ đạt V ngày 0,55938; giữ kết quả này cạnh điểm cấu hình cố định để người đọc thấy giới hạn lựa chọn mô hình.

## 6. Chỉ mục bằng chứng để viết và kiểm tra

| Nội dung | Tệp chuẩn |
|---|---|
| Mô hình, công thức, biểu diễn, suy luận | [METHODS.md](../graph_topic_duration_study/METHODS.md), [gt_core.py](../graph_topic_duration_study/gt_core.py) |
| Tham số, danh sách ứng viên, hash đã khóa | [registration.json](../graph_topic_duration_study/outputs/v1/registration.json), [gt_common.py](../graph_topic_duration_study/gt_common.py) |
| Kết quả hiện tại và diễn giải | [Báo cáo 17](../BAO_CAO_CHO_CO/17_TLDA_DO_THI_DURATION_2026_10_21.md) và hai evaluation JSON ở mục 5 |
| Căn cứ ba đoạn | [Báo cáo 13](../BAO_CAO_CHO_CO/13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md) |
| PAM/Gaussian, số liệu 30 seed | [Báo cáo 15](../BAO_CAO_CHO_CO/15_L2_TAM_CUM_GAUSSIAN_2026_10_20.md) |
| Chẩn đoán chuyển ngày của Spectral | [Báo cáo 16](../BAO_CAO_CHO_CO/16_GHEP_SPECTRAL_TAM_MEM_2026_10_20.md) |
| Biểu diễn và thống kê chuẩn bị | [preparation.json](../graph_topic_duration_study/outputs/v1/preparation.json) |
| Kiểm chứng mô hình/API và lần chạy dài | [delivery_verification.json](../graph_topic_duration_study/outputs/delivery_verification.json), [convergence/evaluation.json](../graph_topic_duration_study/outputs/convergence/evaluation.json) |
| Mô hình lưu để sử dụng | [export/manifest.json](../graph_topic_duration_study/outputs/export/manifest.json) |
| Kết quả rà soát đề cương | [_work/project_review.json](_work/project_review.json), [_work/completion_audit.json](_work/completion_audit.json) |

## 7. Việc cần làm khi chuyển từ đề cương sang toàn văn

1. Duyệt tên đề tài đăng ký, tên TriG-LDA và phạm vi clip ngoại tuyến; các quyết định ở mục E của đề cương là đề xuất để xem xét, không phải điều kiện ngăn đọc bản khung.
2. Chốt mẫu bìa/dàn trang UET, họ tên/mã sinh viên và thông tin hành chính. Không suy từ hai bài mẫu.
3. Đọc sâu các nguồn đã chọn, ghi trang/công thức hỗ trợ từng luận điểm, hoàn thiện trích dẫn IEEE. Nếu cô bắt buộc một baseline thực nghiệm năm 202x, chọn và thiết kế lại phép đối sánh tương đương trước khi chạy; hiện chưa có kết quả như vậy.
4. Vẽ hình, viết mã giả và dựng bảng theo danh mục D; lấy số từ tệp chuẩn, không chép lẫn 5/10/30 seed hoặc các cohort lịch sử.
5. Hoàn thiện thông tin phần cứng/phiên bản runtime từ log phù hợp. Nếu cần kết luận tốc độ, phải có phép đo chung riêng; ngân sách vòng lặp và dung lượng file không thay cho benchmark thời gian/RAM.
6. Viết lần lượt Chương 3, 4, 2, 1, 5 rồi tóm tắt. Giữ kết quả âm, hạn chế hội tụ và các điều kiện biết trước trong bản nộp.

Những việc này thuộc giai đoạn viết và dàn trang tiếp theo. Bộ khung hiện tại chủ ý chưa viết thay toàn bộ khóa luận.
