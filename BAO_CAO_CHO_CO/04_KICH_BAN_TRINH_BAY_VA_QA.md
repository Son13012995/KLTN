# Kịch bản trình bày với cô

Lời trình bày được sinh từ cùng nội dung với PowerPoint. Đọc hiểu chi tiết nằm ở hai tài liệu 01 và 02; kết quả thực nghiệm gắn với các file nguồn ở cuối từng mục.

## Slide 1: Học không giám sát để phân tích hành vi con người

Em trình bày ba phần: cách từng tài liệu biểu diễn hành vi, căn cứ lựa chọn Duckworth, và bằng chứng tái lập cùng cải tiến. Hồ sơ phân biệt kết quả tác giả công bố với kết quả em chạy. Phần Rashidi hiện dừng ở đọc hiểu và ví dụ khái niệm, chưa có thực nghiệm FPAM/HAM/AAM đầy đủ.

Căn cứ: Ba PDF cô gửi; duckworth_reproduction/TOM_TAT_CHO_CO.md

## Slide 2: Ba tài liệu trong phạm vi nghiên cứu

Ba tài liệu có chung mục tiêu tìm cấu trúc hành vi nhưng khác mức quan sát. Duckworth học nhóm tương tác nhìn thấy từ robot; Rashidi tìm và thích nghi chuỗi tương tác thiết bị; LP-Mine tìm quy luật ghé địa điểm. Các thư viện thuật toán hoặc mã nguồn tác giả chỉ là tài nguyên triển khai. Không có tài liệu nghiên cứu thứ tư được chọn làm baseline.

Căn cứ: Duckworth PDF 1, 25–30; Rashidi PDF 1, 4; LP-Mine PDF 1–4

## Slide 3: Đơn vị hành vi và cách đánh giá

Cần định nghĩa một mẫu hành vi trước khi chọn thuật toán. Một nghìn điểm GPS có thể chỉ là một lần ghé; nhiều khung hình tay gần vật thể có thể chỉ thuộc một quan hệ kéo dài; các xung cảm biến liên tiếp có thể đến từ một thao tác. Vì vậy cách giảm dữ liệu, đếm support và chấm kết quả phải gắn với từng nguồn. Em so sánh khả năng kiểm chứng và nâng cấp, không so trực tiếp V-measure với predictability.

Căn cứ: Duckworth PDF 149–155; Rashidi PDF 125–139; LP-Mine PDF 8–9

## Slide 4: Duckworth: quan sát người từ robot

Luận án nghiên cứu quan sát thụ động từ robot di động. Với Leeds, robot đứng yên trong lúc ghi tư thế để giảm sai số định vị. Pipeline có các bộ tri giác đã được xây dựng trước; tính không giám sát ở đây thuộc bước học cấu trúc hoạt động. Dự án hiện dùng dữ liệu tư thế và robot được tác giả công bố, không huấn luyện lại bộ ước lượng tư thế từ ảnh.

Căn cứ: Duckworth PDF 62–74, 143; ảnh Hình 3.1, PDF 62

## Slide 5: Ba loại quan hệ định tính

QDC biến khoảng cách thành các mức định tính. QTC mô tả thay đổi tương đối giữa hai thời điểm, nên số mẫu có thể khác chuỗi khoảng cách một phần tử. Dấu không đổi khoảng cách không đồng nghĩa người hoàn toàn đứng yên. TPCC dùng ba điểm để mô tả cấu hình tương đối. Quan hệ tay-vật thể nằm trong hệ bản đồ, còn cấu hình cơ thể được xem trong hệ tham chiếu phù hợp của nguồn. Những quan hệ này chưa phải tên hoạt động.

Căn cứ: Duckworth PDF 82–89; Hình 4.1, 4.2, 4.3

## Slide 6: Khoảng thời gian, graphlet và từ vựng

Hai người thực hiện cùng thao tác với tốc độ khác nhau có thể tạo các khoảng dài khác nhau nhưng cùng quan hệ trước-sau hay chồng lấn. Biểu diễn này giảm phụ thuộc vào thời lượng chính xác. Mỗi graphlet vẫn giữ thứ tự cục bộ. Khi đếm toàn bộ graphlet thành histogram, thứ tự toàn cục giữa các phần xa nhau không còn được giữ đầy đủ. Từ mã là cấu trúc quan hệ, không phải tên nhãn hoạt động.

Căn cứ: Duckworth PDF 91–105; ảnh Hình 4.9, PDF 96

## Slide 7: Các lựa chọn học trong Duckworth

Ba thuật toán là các lựa chọn đối chiếu trên biểu diễn, không phải ba bước chạy nối tiếp. LDA trong bài là Latent Dirichlet Allocation. Topic cần được diễn giải sau học. Bản in và mã công khai có một số khác biệt về weighting và cấu hình, nên tái lập phải khóa rõ điều kiện đang theo. Em chọn nhánh LDA làm baseline cho nghiên cứu vì khả năng biểu diễn hỗn hợp và kiểm tra đồng thuận, không suy ra LDA có điểm cao hơn LSA.

Căn cứ: Duckworth PDF 105–125, 155; METHOD_SELECTION_UPDATE.md

## Slide 8: Phạm vi thực nghiệm của toàn luận án

Luận án không chỉ có B1. Nhánh quỹ đạo dùng G4S, nhánh tư thế có CAD120 và Leeds. C1 so topic khi ghép các clip, C2 đưa cả quan sát N/A vào, D1 học tăng dần. Cosine topic 0,90 trong C1 không phải accuracy 90%. Dự án chỉ nhận đã tái lập gần đúng điều kiện B1 Leeds với vị trí vật thể tự động. Các nhánh còn lại là phần đọc hiểu để xác định giả định và hướng phát triển.

Căn cứ: Duckworth PDF 128–175; 01_DOC_HIEU_DUCKWORTH.md

## Slide 9: LP-Mine: từ GPS thành chuỗi địa điểm

LP-Mine tránh đếm trực tiếp hàng nghìn điểm GPS của cùng một lần ghé. Các lần dừng được gom thành nơi có thể lặp lại. Ngày hoặc tuần là đơn vị tính support. Một khoảng mất GPS dài không tự chứng minh người ở nguyên tại chỗ, vì thế thời lượng suy ra cần kiểm tra chất lượng dữ liệu. Ngưỡng trong bài được thiết kế cho GPS; muốn chuyển vào nhà phải đặc tả lại đơn vị quan sát và ngưỡng.

Căn cứ: LP-Mine PDF 5–6, 8

## Slide 10: Support và mẫu đóng trong LP-Mine

Một ngày chỉ đóng góp một lần vào support dù mẫu xuất hiện nhiều lần. Chuỗi con giữ thứ tự nhưng có thể có sự kiện chen giữa. Closed pattern không có superpattern cùng support trong toàn tập mẫu cần xét. Vì vậy giới hạn độ dài bốn rồi kiểm tra closed chỉ đúng tương đối với tập đã bị cắt. Nguồn dùng CLOSET+ cho tập mục và CloSpan cho chuỗi. Mã dự án kiểm tra phần chuỗi singleton bằng bộ liệt kê độc lập.

Căn cứ: LP-Mine PDF 4, 6; lp_mine_reproduction/src/lpmine/mining.py

## Slide 11: Chú thích thời gian và cách chấm LP-Mine

Mỗi embedding tạo một vector thời gian nhưng support vẫn phải đếm theo ngày. Nguồn mô tả xấp xỉ coreset, trong khi dự án có bộ giải rectangle tham chiếu và kiểm tra độ nhạy. Hai cách không tự động tương đương về khả năng khớp dữ liệu sau. Đoạn thảo luận của nguồn về khoảng giờ khó diễn giải không cho phép bỏ arrival/duration khỏi thực nghiệm khách quan. Predictability không phải tỷ lệ nhận dạng đúng hoạt động.

Căn cứ: LP-Mine PDF 6–10; lp_mine_reproduction/REPRODUCTION_AUDIT.md

## Slide 12: Rashidi: cách FPAM phát hiện mẫu

Tần suất cao và có chu kỳ là hai tính chất khác nhau. Một mẫu hằng tuần ít xuất hiện nhưng vẫn có thể đều đặn. Khoảng lặp của toàn mẫu khác khoảng giữa hai sự kiện bên trong mẫu. Việc lưu vị trí giúp mở rộng ứng viên mà không quét lại toàn log theo cách đơn giản. Tuy nhiên bản in có chỗ không thống nhất giữa lời văn, công thức và mã giả; khi cài đầy đủ phải công khai cách giải quyết. Ví dụ chu kỳ hiện tại chưa thực hiện những bước này.

Căn cứ: Rashidi PDF 27–42; 02_DOC_HIEU_LP_MINE_VA_RASHIDI.md

## Slide 13: HAM, AAM và phản hồi người dùng

HAM kết hợp tổ chức phân cấp với mô hình trạng thái, chuyển tiếp và thời gian. AAM tìm lại một thói quen được theo dõi để phát hiện đổi giờ, thời lượng, trigger hoặc cấu trúc. CASA-U cho người dùng sửa và đánh giá hệ thống. Vì các thành phần này đã có trong luận văn, thêm drift detection hoặc Gaussian đơn giản chưa đủ để khẳng định một đóng góp mới. Cần xác định khâu mới và đối chứng với đúng thành phần nguồn.

Căn cứ: Rashidi PDF 45–96, 97–117

## Slide 14: Bằng chứng thực nghiệm trong Rashidi

Thử FPAM thực dùng kịch bản bật/tắt đèn lặp trong khoảng một giờ. AAM có thử đổi thời lượng hai phút thành một phút. Đây là bằng chứng hữu ích cho cơ chế, nhưng chưa phải benchmark sinh hoạt tự nhiên dài hạn. Dự án chưa có đúng realization SAG và log WSU. Dùng CASAS hiện đại hoặc tự sinh log theo mô tả có thể tạo pilot mới, nhưng chưa đáp ứng điều kiện cùng dữ liệu nguồn.

Căn cứ: Rashidi PDF 125–151

## Slide 15: Mức thử nghiệm thực sự đã thực hiện

Em đã khảo sát cả ba nguồn nhưng chưa tái lập cả ba thuật toán trước khi chọn. LP-Mine từng là ứng viên tạm thời; kiểm tra sâu bộc lộ thiếu dữ liệu gốc và chi tiết thời gian. Rashidi hiện chưa có baseline đầy đủ. Duckworth có dữ liệu robot và mã tham chiếu để kiểm chứng. Bảng này trình bày đúng bằng chứng tích lũy, không tạo lại một lịch sử lựa chọn mà các thử nghiệm chưa chứng minh.

Căn cứ: METHOD_COMPARISON.md; lp_mine_reproduction/RESULTS.md; demonstrations/README.md

## Slide 16: Kết quả pilot LP-Mine ảnh hưởng lựa chọn

Pipeline đã chạy trên 41 người, trong đó 39 người tạo pattern tại ngưỡng này. Điểm ký hiệu gần nguồn nhưng khi khớp thời gian, kết quả thay đổi rõ. Không thể từ đây kết luận paper sai vì dữ liệu và thuật toán rectangle chưa tương đương. Thử lọc bằng CV cũng không vượt lựa chọn top-support cùng số pattern và còn giảm độ phủ. Những kiểm tra này khiến việc dùng LP-Mine làm baseline gốc gặp rủi ro thực nghiệm cụ thể.

Căn cứ: lp_mine_reproduction/outputs_temporal_legacy_cohort/summary.csv; outputs_selection_audit

## Slide 17: Căn cứ chọn Duckworth

Lựa chọn dựa vào khả năng hoàn thành quy trình nghiên cứu: tái lập đúng điều kiện rồi đo hiệu quả thay đổi. Duckworth không phải hướng dễ triển khai nhất vì còn Python 2, ROS và QSRLib cũ, nhưng các sai khác có thể đối chiếu được. Với Rashidi, thiếu log và cài đặt đầy đủ; với LP-Mine, thiếu nhận diện cohort và các tham số nguồn. Không có phép đo ba hướng trên cùng nhiệm vụ để khẳng định Duckworth chính xác nhất hoặc nhanh nhất.

Căn cứ: duckworth_reproduction/METHOD_COMPARISON.md

## Slide 18: Benchmark Leeds Kitchen gốc

Đã đối chiếu clip ID, ngày và số lượng từng lớp với nguồn. Dữ liệu có file quan sát tư thế, robot và nhãn. 77 quan sát N/A không nằm trong 493 clip được chấm của nhánh này. Không thay dữ liệu bằng GPS hay log cảm biến nhà thông minh. Bộ tri giác, phân đoạn clip và biết K là những giả định cần giữ rõ khi nói không giám sát. Hình minh họa là hình trong luận án, không phải một robot mới đã triển khai trong dự án.

Căn cứ: Duckworth PDF 144–155; DOI 10.5518/86; leeds_cohort_verification.json; ảnh Hình 6.8

## Slide 19: Tái lập nhánh QSR graphlets + LDA

Kết quả đạt dung sai số đã khai báo cho điều kiện mã công khai. Đây là tái lập gần đúng: từ vựng còn lệch mười từ thô và một từ sau lọc, và chưa chạy nguyên môi trường Python 2/ROS. Nhánh LSA ban đầu cho điểm trên tập được nhận khá cao nhưng thiếu nhiều clip, nên chưa qua tiêu chí tái lập. Không thay tên kết quả LSA thành LDA; hai nhánh được lưu riêng.

Căn cứ: outputs/lda_control/reproduction_review.json; RESULTS.md

## Slide 20: Những cải tiến đã thử và chưa được xác nhận

Việc giữ các kết quả thất bại giúp giải thích vì sao chọn hướng cuối và tránh chỉ báo lần chạy tốt. V1 đến V5 không có lợi ích được xác nhận. V6 cũng không đạt giả thuyết kết hợp hai đồ thị, nhưng đối chứng chỉ dùng graphlet có tín hiệu tốt. V7 công khai lựa chọn phát triển từ tín hiệu đó, khóa tham số trước các seed xác nhận mới. Seed mới vẫn dùng cùng dữ liệu, không phải tập kiểm thử độc lập.

Căn cứ: EXTENSION.md; BACKGROUND_EXTENSION.md; TEMPORAL_EXTENSION.md; MANIFOLD_EXTENSION.md

## Slide 21: Cải tiến bước phân nhóm graphlet

Hai clip có histogram quan hệ tương tự được nối trong đồ thị. Kernel giảm trọng số theo khoảng cách, dùng thang khoảng cách lân cận. Phân cụm phổ tìm cấu trúc nhóm từ đồ thị này. Đây là thay đổi thuật toán phân nhóm có thể cô lập và đo trên cùng đầu vào. Thuật toán phân cụm phổ đã tồn tại; đóng góp hiện tại là một cải tiến quy trình cụ thể đã kiểm chứng trên biểu diễn của nguồn, chưa có tuyên bố phát minh lý thuyết mới.

Căn cứ: manifold/model.py; configs/manifold_confirmation_v7.json; MANIFOLD_EXTENSION.md

## Slide 22: Kết quả trên cùng toàn bộ 493 clip

So sánh cải tiến dùng toàn bộ 493 clip cho mọi phương pháp. LDA đơn lẻ là trung bình 40 fit mới; LDA đồng thuận là trung bình bốn nhóm mười seed. V7 đạt 0,69794, cao hơn đồng thuận 0,62514 với chênh lệch 0,07280. Đây là protocol khác bảng tái lập có ngưỡng posterior, vì vậy không lấy hai số ở hai cohort để tính một mức tăng. V-measure không phải phần trăm nhận dạng đúng.

Căn cứ: outputs/graphlet_manifold_confirmation_v7/results.json và independent_audit.json

## Slide 23: Kiểm chứng bằng bốn nhóm seed mới

Mỗi nhóm có mười lần fit LDA mới, các nhóm dùng seed rời nhau từ 120 đến 159. Cả bốn đối chứng đồng thuận đều thấp hơn phân hoạch chính. Phân hoạch graphlet chính gần như cố định trên dữ liệu này; các nhóm không phải bốn tập dữ liệu độc lập. Khoảng tin cậy thể hiện biến thiên đối chứng theo seed có điều kiện trên bộ dữ liệu đang xét. Audit độc lập tái dựng phân phối, đồ thị, cách chấm và bootstrap.

Căn cứ: outputs/graphlet_manifold_confirmation_v7/results.json; scripts/audit_manifold_confirmation.py

## Slide 24: Đối chứng và giới hạn của kết luận

Kết quả ablation toàn cục cao hơn cấu hình chính được giữ công khai. Em không thay phương pháp chính bằng kết quả tốt nhất sau khi xem điểm. V7 được phát triển sau khi đã thấy kết quả trên cùng corpus, nên seed mới không loại bỏ được rủi ro chọn mô hình theo dữ liệu. Các khoảng bất định không đại diện cho mọi môi trường. Kết luận hiện tại chỉ là cải thiện phân cụm trên benchmark gốc với các giả định nguồn.

Căn cứ: MANIFOLD_EXTENSION.md; COMPLETION_AUDIT.md

## Slide 25: Code và bằng chứng có thể mở khi báo cáo

Tài liệu trình bày cần nối được sang mã và kết quả. File cấu hình mô tả giả định, plan lưu tham số và hash, kết quả lưu phân hoạch cùng metric, audit độc lập kiểm tra lại chúng. Demo giảng giải được đặt riêng trong demonstrations. Những file JSON lịch sử có trường goal_complete=false phản ánh trạng thái tại lúc chạy; quyết định tổng hợp có kiểm chứng nằm ở goal_completion_review.json. Không sửa dữ liệu lịch sử để làm tất cả cờ thành true.

Căn cứ: 03_HUONG_DAN_CODE_VA_BANG_CHUNG.md; outputs/goal_completion_review.json

## Slide 26: Trình diễn ngắn trong buổi gặp cô

Lượt verify-only kiểm tra những artifact đã có, không phải huấn luyện mới. Nếu cần trình diễn huấn luyện mới, dùng script replay_baseline_and_improvement.py: nó fit lại seed 1 và đồ thị trên feature cache, viết vào thư mục riêng, không ghi đè bằng chứng đóng băng. Việc phát lại vẫn dùng cùng dữ liệu. Dự án đã kiểm tra chạy độc lập trong thư mục di chuyển; log kiểm tra được giữ dù bản sao tạm được dọn.

Căn cứ: 03_HUONG_DAN_CODE_VA_BANG_CHUNG.md; tools/replay_baseline_and_improvement.py

## Slide 27: Phần cần làm tiếp để mở rộng kết luận

Goal ban đầu về chọn một nguồn, tái lập gần đúng và cải thiện trên dữ liệu gốc đã có bằng chứng trong phạm vi Duckworth B1. Để nói đã chạy cả ba đầy đủ hoặc có phương pháp tốt hơn trong môi trường mới thì cần các bước bổ sung trên. Chỉ một điểm số cao chưa đủ để nói hệ hiểu toàn bộ hành vi con người. Phần thiếu được nêu cụ thể để cô có thể chốt bước nghiên cứu tiếp theo.

Căn cứ: TOM_TAT_CHO_CO.md; COMPLETION_AUDIT.md; lp_mine_reproduction/SOURCE_REQUEST.md

## Các câu hỏi cần tự trả lời

1. Không giám sát ở khâu nào? Bước học hoạt động không dùng nhãn; K, clip và bộ tri giác vẫn có giả định.
2. Vì sao không chọn LP-Mine? Pipeline chạy được nhưng chưa xác nhận cohort/protocol gốc và lợi ích lọc CV.
3. Đã chạy Rashidi chưa? Mới có ví dụ khái niệm, chưa FPAM/HAM/AAM đầy đủ.
4. V-measure 0,69794 nghĩa là gì? Mức phù hợp phân hoạch với nhãn tham chiếu, không phải accuracy 69,794%.
5. Cải tiến mới ở đâu? Thay bước phân nhóm graphlet và kiểm chứng lợi ích trên nguồn; phân cụm phổ là thuật toán đã có.
6. Tại sao không xóa V1–V6? Chúng là kết quả âm có giá trị giải thích quá trình chọn V7.
7. Seed mới có phải dữ liệu mới? Không. Cùng corpus đã được xem trong phát triển, nên chưa có kết luận tổng quát.
8. Bandwidth cục bộ có cần thiết không? Chưa chứng minh, vì đối chứng toàn cục còn cao hơn.
9. Vì sao số clip ở hai bảng khác nhau? Bảng tái lập theo posterior của nguồn; bảng cải tiến chấm toàn bộ 493 clip.
10. File nào là bằng chứng cuối? Xem danh mục 03, kết quả model, audit độc lập và goal_completion_review.json.
