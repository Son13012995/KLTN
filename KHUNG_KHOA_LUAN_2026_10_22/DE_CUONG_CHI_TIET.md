# Đề cương chi tiết khóa luận về phân tích hành vi trong nhà bằng TriG-LDA

Ngày lập: 22/10/2026. Trạng thái: đề xuất để sinh viên và giảng viên duyệt cấu trúc, tên phương pháp và phạm vi. Đây là bản thiết kế nội dung; các gạch đầu dòng mô tả những gì cần viết, không phải toàn văn khóa luận.

Đề cương bám hai tài liệu [yêu cầu chi tiết](../Part%203/yeucauchitiet.md) và [yêu cầu bổ sung](../Part%203/yeucaubosung.md), tham khảo cách tổ chức năm chương trong hai khóa luận mẫu của Nguyễn Đức Tân và Phạm Xuân Bách. Kết quả dự án được đối chiếu đến báo cáo 17. Bảng rà soát toàn dự án và ma trận từng yêu cầu nằm trong [bản đối chiếu](RA_SOAT_VA_DOI_CHIEU.md); tài liệu khảo sát có đường dẫn nguồn trong [danh mục học thuật](TAI_LIEU_KHAO_SAT.md).

Bổ sung để duyệt Chương 3: [sơ đồ, mã giả và ví dụ tính tay](SO_DO_VA_MA_GIA.md). Có thể đọc và ghi chú cả bộ trong [bản đọc ngoại tuyến](BAN_DOC_DE_CUONG.html).

## A Định hướng đề xuất để duyệt

### A1 Tên đề tài và tên phương pháp

**Tên đề tài đề xuất:** “Phân tích hành vi con người trong môi trường trong nhà bằng mô hình chủ đề kết hợp biểu diễn ba đoạn thời gian và điều chuẩn đồ thị”.

Tên này phản ánh bài toán và kỹ thuật đã có. Tránh đưa “thời gian thực”, “học liên tục”, “tự động phát hiện mọi hành vi” hoặc “tối ưu” vào tên vì chưa có thực nghiệm tương ứng cho phương pháp chính. Nếu tên đăng ký chính thức đã cố định, giữ tên đăng ký trên bìa; dùng tên phương pháp dưới đây trong nội dung.

**Tên phương pháp đề xuất:** **TriG-LDA**, viết đầy đủ **Three-Segment Graph-Regularized Latent Dirichlet Allocation**; tiếng Việt **LDA ba đoạn có điều chuẩn đồ thị**. “Tri” chỉ ba phần thời gian tương đối; “G” chỉ đồ thị tương đồng giữa clip; “LDA” chỉ mô hình chủ đề với prior Dirichlet. Luôn ghi rõ học bằng **MAP với generalized EM**, không gọi thành Gibbs hay VB. Tên là nhãn trình bày của khóa luận, không phải tuyên bố thuật toán hoàn toàn mới hoặc tên chưa từng được dùng ở mọi nơi.

| Tên dùng trong khóa luận | Cấu hình hiện có | Vai trò |
|---|---|---|
| TriG-LDA | `map_joint_spectral_r1` | Phương pháp chính, counts + hard3, khởi tạo Spectral, điều chuẩn đồ thị |
| TriG-LDA bỏ điều chuẩn đồ thị | `map_joint_spectral` | Đối chứng cùng họ MAP, hệ số phạt bằng 0; điểm tách ngày cao nhất trong nhóm MAP được kiểm tra 10 seed |
| TriG-LDA với overlap | `map_overlap_spectral_r1` | Thử phân bổ theo phần giao khoảng bao |
| TriG-LDA với duration | `map_duration_spectral_r1` | Thử trọng số độ dài khoảng bao; chưa chọn mặc định |
| Gibbs LDA ba đoạn khởi tạo Spectral | `gibbs_joint_spectral` | Một hướng suy luận riêng để kiểm tra warm-start |
| Spectral ba đoạn | `spectral_native` trong báo cáo 17 | Đối chứng phân cụm, không gọi là LDA |
| PAM với Hellinger và tâm L2 | `pam_l2` trong báo cáo 17 | Đối chứng mạnh về chuyển ngày, không gọi là LDA |

Không đổi tên mã nguồn hoặc sửa những thí nghiệm đã khóa chỉ để áp dụng tên mới. Đặt bảng ánh xạ này trong phụ lục tái lập.

### A2 Luận điểm xuyên suốt

Luận điểm cần bảo vệ là: biểu diễn graphlet theo vị trí thời gian tương đối có thể kết hợp với mô hình chủ đề có prior và đồ thị tương đồng; mô hình học được phân phối chủ đề thực, có mức cải thiện quan sát được so với Gibbs LDA nguồn trong giao thức đã kiểm tra. Lợi ích phụ thuộc bộ học và điều kiện đánh giá, chưa tạo ưu thế trước mọi đối chứng hoặc bảo đảm tốt trên ngày mới.

Không xây câu chuyện “LDA gốc không có thời gian”. Graphlet nguồn đã mô tả quan hệ thời gian cục bộ. Phần bổ sung của khóa luận là **vị trí tương đối trong toàn clip**, cùng cách khởi tạo và điều chuẩn phân phối chủ đề. Cũng không coi V thấp là bằng chứng trực tiếp của cực trị likelihood xấu.

### A3 Câu hỏi nghiên cứu và đóng góp dự kiến

| Mã | Câu hỏi nghiên cứu | Nơi giải thích phương pháp | Nơi trả lời bằng thực nghiệm |
|---|---|---|---|
| RQ1 | Có thể kết hợp ba đoạn với một mô hình chủ đề có Θ và Φ thực như thế nào? | 3.1 đến 3.4 | 4.4.1 và 4.4.2 |
| RQ2 | Khởi tạo, đồ thị và cách mã hóa khoảng đóng góp gì khi giữ các yếu tố còn lại tương ứng? | 3.3.2 đến 3.3.6 | 4.4.3 |
| RQ3 | Hiệu quả còn lại bao nhiêu khi giữ riêng một ngày để kiểm tra? | 3.4 | 4.3.2, 4.4.4 và 4.4.5 |
| RQ4 | Vì sao chọn ba đoạn và giới hạn của lựa chọn này là gì? | 3.3.1 | 4.4.6 |
| RQ5 | Kết quả có tái lập được và các giới hạn hội tụ, dữ liệu, tính toán là gì? | 3.3.7 và 3.5 | 4.4.7 và 4.5 |

Ba đóng góp dự kiến: (1) đặc tả và hiện thực một biến thể mô hình chủ đề kết hợp toàn clip, ba đoạn và điều chuẩn đồ thị; (2) thiết kế suy luận clip mới giữ cố định tham số train, cùng các đối chứng tách thành phần; (3) đánh giá có lưu mô hình/dự đoán trên toàn tập và tách ngày, công bố cả kết quả âm và giới hạn. Đây là đóng góp thiết kế và thực nghiệm; chưa có định lý mới hoặc bằng chứng về tính mới toàn cầu.

### A4 Quy mô trình bày

Đề xuất thân bài khoảng 55–65 trang: Chương 1 khoảng 7–8; Chương 2 khoảng 10–12; Chương 3 khoảng 17–20; Chương 4 khoảng 18–21; Chương 5 khoảng 3–4. Đây là phân bổ để viết, không phải quy định số trang của trường. Bìa, tóm tắt, mục lục, tài liệu tham khảo và phụ lục tính riêng; mẫu chính thức của khoa quyết định khổ giấy, font, lề và kiểu đánh số.

## B Phần đầu khóa luận

### B1 Trang bìa

- Dùng mẫu chính thức của Trường Đại học Công nghệ, ĐHQGHN; điền đúng khoa, ngành, họ tên, mã sinh viên, khóa và năm nộp sau khi xác nhận từ hồ sơ.
- Tên giảng viên theo tài liệu cung cấp: TS. Vũ Thị Hồng Nhạn. Không suy ra tên sinh viên hoặc thông tin khóa học từ hai bản mẫu.
- Không sao chép bìa mẫu như một quy định hiện hành: hai PDF dùng kích thước trang khác nhau. Chốt mẫu trình bày khi bắt đầu dàn trang bản nộp.

### B2 Lời cảm ơn

Lập các ý cần cảm ơn: giảng viên hướng dẫn, thầy cô, đơn vị tạo dữ liệu/mã nguồn và người hỗ trợ thực tế. Sinh viên tự xác nhận đóng góp của từng người trước khi viết thành đoạn; không tự đặt ra trải nghiệm hoặc sự hỗ trợ chưa xảy ra.

### B3 Lời cam đoan

Chuẩn bị nội dung về trách nhiệm đối với kết quả, nguồn dữ liệu, mã kế thừa và trích dẫn. Phân biệt rõ dữ liệu công khai của Leeds, thư viện bên ngoài, phần triển khai và đánh giá của dự án. Sinh viên kiểm tra và ký theo mẫu của khoa; đề cương không viết sẵn một lời xác nhận thay người thực hiện.

### B4 Tóm tắt và từ khóa

- Dự kiến 250–300 từ, khoảng một trang theo yêu cầu: bối cảnh robot trong nhà; bài toán phân cụm clip không dùng nhãn hành vi khi fit; hạn chế vị trí thời gian toàn cục; TriG-LDA; giao thức và kết quả chính; một câu về giới hạn chuyển ngày.
- Khi dùng kết quả đối sánh Gibbs nguồn, lấy bảng cùng 5 seed. Khi báo độ bền, dùng bảng 10 seed và nói rõ đây là cùng dữ liệu, thêm khởi tạo.
- Không diễn giải V=0,70806 thành độ chính xác 70,806%; không ghép V toàn tập của bản có đồ thị với V tách ngày của bản bỏ đồ thị.
- Đề xuất 5 từ khóa: phân tích hành vi; mô hình chủ đề; graphlet; biểu diễn thời gian; điều chuẩn đồ thị. Abstract tiếng Anh chỉ thêm nếu mẫu chính thức yêu cầu; nội dung phải tương đương bản Việt.

### B5 Mục lục và danh mục hình bảng

Mục lục tự động tới cấp ba, thống nhất số mục với đề cương. Mỗi hình/bảng có tên, số và được dẫn giải trong thân bài; danh mục không thay cho giải thích. Danh sách hình/bảng dự kiến ở mục D của tài liệu này.

### B6 Danh mục từ viết tắt và ký hiệu

Lập đúng bảng ba cột “Viết tắt | Tên tiếng Anh | Nghĩa tiếng Việt” cho HAR, RGB-D, QSR, LDA, MAP, EM, TF-IDF, PAM, ARI, AMI, L2 và TriG-LDA. Thêm bảng ký hiệu toán học riêng ở 3.1.3; không trộn chỉ số clip, số đoạn m và số chủ đề K vào bảng viết tắt.

## Chương 1 Giới thiệu

**Mục đích:** người đọc hiểu dịch vụ được hướng tới, bài toán cụ thể đang giải quyết, động cơ và phạm vi bằng chứng. Kết thúc chương phải dẫn được sang khoảng trống kỹ thuật của Chương 2.

### 1.1 Đặt vấn đề

#### 1.1.1 Bối cảnh và miền ứng dụng

- Trình bày nhu cầu robot/hệ thống hỗ trợ hiểu những hoạt động lặp lại trong không gian sinh hoạt hoặc khu bếp chung. Đặt việc gom các quan sát tương tự thành nhóm vào vai trò xây dựng biểu diễn hoạt động cho dịch vụ hỗ trợ.
- Giải thích loại quan sát phù hợp: chuỗi tư thế người, vị trí robot và quan hệ với vật thể. Chỉ nhắc IoT, camera RGB-D, bản đồ như bối cảnh cảm nhận; không biến đề tài thành nghiên cứu mọi công nghệ cảm biến.
- Nêu lợi ích kỳ vọng như giảm chi phí gán nhãn và hỗ trợ phân tích nhật ký quan sát. Tách lợi ích kỳ vọng khỏi chức năng đã triển khai và đo được.

#### 1.1.2 Kịch bản ứng dụng minh họa

- Kịch bản đề xuất: robot trong khu bếp chung ghi nhận các lần người tương tác với thiết bị và vật thể. Sau khi một clip quan sát hoàn tất, hệ thống mã hóa quan hệ, suy ra phân phối chủ đề và gom clip vào nhóm tương tự; người vận hành xem các nhóm để hiểu mô thức sử dụng không gian.
- Hình 1.1 gồm người, robot/cảm biến, đồ vật, clip quan sát và màn hình nhóm hoạt động. Tên như “dùng ấm nước” chỉ là chú giải minh họa do người đọc cung cấp; đầu ra tự động hiện tại là mã cụm/phân phối, không tự sinh tên hành vi.
- Từ kịch bản rút ra yêu cầu: đầu vào quan sát có thứ tự, giữ ngữ cảnh vật thể, không cần nhãn khi học cụm, xử lý được clip ngày khác. Tự cắt video liên tục và hành động vật lý của robot nằm ngoài bản triển khai hiện tại.

#### 1.1.3 Các thách thức kỹ thuật

Phân tích từng khó khăn và hệ quả: chuyển động tương tự nhưng đồ vật khác; cùng tập graphlet nhưng vị trí xuất hiện khác; clip dài ngắn khác nhau; số chiều lớn và từ hiếm; nhiễu đầu mút; biến thiên giữa ngày; tiêu chí likelihood không trùng tiêu chí phân cụm theo nhãn. Không mặc định chia nhỏ hơn sẽ tốt hơn hoặc đồ thị luôn khắc phục nhiễu.

#### 1.1.4 Học có giám sát và không giám sát trong môi trường biến đổi

- So sánh ở cùng khía cạnh: nhu cầu nhãn, đầu ra, khả năng diễn giải, chi phí cập nhật, rủi ro khi phân bố thay đổi. Có giám sát cho ánh xạ tên lớp khi có dữ liệu nhãn; không giám sát học cấu trúc nhưng không tự biết tên hay bảo đảm cụm trùng hành vi.
- Giới thiệu tự giám sát như học từ nhiệm vụ tạo nhãn tự động; linear probe vẫn dùng nhãn khi đánh giá có giám sát. Không dùng kết quả probe để thay V của phân cụm.
- Phân biệt “thời gian bên trong clip”, “khác ngày ghi hình” và “học/cập nhật liên tục”. TriG-LDA thực hiện hai nội dung đầu ở mức hồi cứu, chưa có bộ phát hiện concept drift hoặc bộ cập nhật online.
- Đầu ra cần có: bảng 1.1 so sánh ba chế độ học; mỗi nhận định gắn với điều kiện, tránh kết luận không giám sát luôn tốt hơn.

#### 1.1.5 Động cơ và hướng tiếp cận

Đi từ QSR/graphlet và histogram toàn clip đến sự mất vị trí tương đối toàn cục. Giới thiệu ý tưởng nối ba phần thời gian với counts; dùng cấu trúc tương đồng làm khởi tạo và điều chuẩn mô hình chủ đề. Nêu đây là giả thuyết cần đối chứng, không trình bày kết quả tốt như điều chắc chắn do lý thuyết. Kết nối với RQ1–RQ5.

### 1.2 Phát biểu bài toán và phạm vi

#### 1.2.1 Đầu vào đầu ra và mục tiêu học

- Đầu vào thiết kế: tập clip có ranh giới, chuỗi quan sát người/robot/vật thể và thứ tự bước quan sát. Sau mã hóa là số đếm graphlet theo từ và phần thời gian.
- Đầu ra: Θ phân phối chủ đề từng clip, Φ phân phối từ theo chủ đề, cùng mã cụm lấy chủ đề có xác suất lớn nhất. Với clip mới, học Θ mới khi giữ Φ và tham số train cố định.
- Mục tiêu học là tối đa hóa hàm MAP đã đặc tả; mục tiêu đánh giá là chất lượng phân cụm và khả năng chuyển ngày. Nhãn tham chiếu không xuất hiện trong hàm mục tiêu học.

#### 1.2.2 Giả định

Liệt kê và giải thích tác động của từng giả định: clip đã phân đoạn; biết số chủ đề K cho benchmark; quan sát trong một môi trường với hệ tọa độ/bản đồ vật thể nguồn có sẵn; đầu mút occurrence và chiều dài clip biết trước; có đủ quan sát để mã hóa; từ vựng và IDF chỉ học từ train. Không giả định đã kiểm tra người mới, nhà mới hoặc mô hình tự khám phá số lớp.

#### 1.2.3 Phạm vi nghiên cứu

- Giới hạn chính: phân cụm clip và gán clip ngày giữ lại; mô hình chủ đề trên biểu diễn QSR, chạy ngoại tuyến trên CPU; đánh giá dữ liệu công khai hồi cứu.
- Ngoài phạm vi: phân đoạn hành vi liên tục, nhận dạng đa người, cảnh báo y tế/an toàn, điều khiển robot thật, đảm bảo thời gian thực, phát hiện lớp mới, xác suất đã hiệu chuẩn, chuyển miền sang căn bếp khác.
- Mô tả bản đồ vật thể chung giữa các fold như điều kiện benchmark, không tuyên bố toàn bộ hệ cảm nhận được học lại chỉ trên bốn ngày train.

#### 1.2.4 Đóng góp và tiêu chí đánh giá đóng góp

Viết ba đóng góp ở A3 thành các tuyên bố có thể kiểm tra: công thức và mã; suy luận không dùng dữ liệu test để fit; đối chứng và kết quả. Chỉ gọi “cải thiện” kèm tên đối chứng, cùng seed/cohort, metric và khoảng bất định. Kết quả đối sánh hệ thống không đủ quy toàn bộ mức tăng cho riêng ba đoạn vì bộ học, prior và ngân sách token cũng thay đổi.

### 1.3 Cấu trúc khóa luận

Một đoạn ngắn cho mỗi chương: Chương 1 bài toán; Chương 2 khảo sát và nền tảng; Chương 3 thiết kế TriG-LDA; Chương 4 hiện thực, đối chứng và giới hạn; Chương 5 kết luận và phát triển. Không kể tuần tự các phiên bản V1–V8 như cấu trúc chính.

## Chương 2 Các nghiên cứu liên quan

**Mục đích:** tổ chức tài liệu theo vấn đề, từ rộng đến hẹp; kết thúc bằng lý do chọn nền tảng và giới hạn mà đề tài kiểm tra. Phần khảo sát chính dùng công trình 2021–2026 theo file yêu cầu; tài liệu nền tảng cũ được giữ với vai trò riêng.

### 2.1 Tổng quan phân tích hành vi trong nhà

#### 2.1.1 Các bài toán và mức đầu ra

Phân biệt nhận dạng clip, phân cụm clip, phân đoạn theo frame, dự báo bước tiếp theo và phát hiện bất thường. Lập bảng “đơn vị quan sát — đầu ra — nhãn cần dùng — metric”. Chỉ ra khóa luận làm phân cụm/gán clip; không lấy MoF/F1 của phân đoạn hay Brier của dự báo so trực tiếp với V.

#### 2.1.2 Các nhóm dữ liệu và biểu diễn

Khảo sát RGB/RGB-D, skeleton, cảm biến môi trường và cảm biến đeo; so mức giữ ngữ cảnh, nhu cầu thiết bị, gán nhãn và chi phí xử lý. Thu hẹp vào skeleton kết hợp vật thể và quan hệ định tính vì đúng nguồn dữ liệu/triển khai. Không tuyên bố QSR ưu việt hơn mọi biểu diễn sâu khi chưa có đối sánh tương đương.

#### 2.1.3 Tiêu chí lựa chọn nghiên cứu để khảo sát

Dùng ít nhất các công trình cốt lõi đã xác minh trong [danh mục học thuật](TAI_LIEU_KHAO_SAT.md): TW-FINCH 2021; học biểu diễn và online clustering 2022; học tăng dần trong nhà 2022; ActCLR 2023; ASOT 2024; CLOT 2025. D-CLOT 2026 là cập nhật tùy chọn và phải ghi là preprint. Chọn theo liên quan kỹ thuật và khả năng giải thích, không yêu cầu đề tài tái lập tất cả.

### 2.2 Học cấu trúc và thông tin thời gian

#### 2.2.1 Phân cụm có cấu trúc thời gian

- Phân tích TW-FINCH như ví dụ dùng quan hệ lân cận và vị trí thời gian để phân đoạn video. Liên hệ với ý tưởng thêm thông tin thời gian vào một bộ phân cụm nhưng phân biệt rõ nó gom frame, còn đề tài gom clip.
- Nêu đầu vào đặc trưng có sẵn và phần tính toán phân cụm; không gán chi phí thấp cho toàn bộ hệ video nếu chưa tính bộ trích đặc trưng.
- Bảng khảo sát cần có cột “chưa chạy lại trên Leeds” để tách nghiên cứu liên quan khỏi baseline có kết quả nội bộ.

#### 2.2.2 Học biểu diễn và phân đoạn không giám sát

Trình bày hướng joint representation/online clustering 2022, ASOT 2024 và CLOT 2025 ở mức ý tưởng: pseudo-label, ràng buộc thời gian, liên hệ giữa frame và đoạn. Chỉ rõ “online” theo mini-batch không tự đồng nghĩa suy luận nhân quả từ video trực tiếp. Đặt các công trình này vào bối cảnh hiện đại, không so điểm benchmark của họ với V của Leeds.

#### 2.2.3 Tự giám sát trên skeleton

Phân tích ActCLR để thể hiện đã khảo sát hướng hiện đại phù hợp loại quan sát người. Nêu học biểu diễn qua biến đổi dữ liệu và vùng chuyển động, sau đó phân biệt pretraining không nhãn với đánh giá linear classifier có nhãn. Nhánh contrastive trong dự án là thử nghiệm riêng trên histogram, không phải tái lập ActCLR.

#### 2.2.4 Môi trường động và học tăng dần

Khảo sát Chua và cộng sự 2022 về học hành vi mới từ chuỗi cảm biến trong nhà. Đặt câu hỏi cách duy trì kiến thức, điều kiện cập nhật và đầu ra mới; đối chiếu với TriG-LDA hiện giữ cố định K và Φ khi dự đoán ngày mới. Phần lịch sử/V8 trong dự án chỉ cung cấp bài học phạm vi, không chứng minh TriG-LDA có cùng khả năng thích nghi.

### 2.3 Nền tảng QSR graphlet và mô hình chủ đề

#### 2.3.1 Quan hệ không gian định tính và graphlet

Giải thích trực quan QDC/QTC/TPCC trong pipeline nguồn, quá trình tạo episode quan hệ, interval graph và graphlet. Ví dụ nhỏ phải chỉ ra quan hệ được lượng tử hóa thay cho tọa độ liên tục. Nguồn kế thừa là Duckworth và QSRLib; không xem bước trích QSR là phát minh của khóa luận.

#### 2.3.2 LDA và vai trò của chủ đề ẩn

Định nghĩa document là clip, word là graphlet hoặc cặp graphlet–phần thời gian, topic là cấu trúc ẩn. Giới thiệu prior Dirichlet, Θ, Φ, biến gán topic; nhấn mạnh topic không có tên lớp biết sẵn. Nêu Gibbs, VB và MAP là các cách suy luận khác nhau; công thức cập nhật cụ thể của TriG-LDA để ở Chương 3. Nguồn gốc LDA 2003 là nền tảng, không tính vào nhóm công trình mới.

#### 2.3.3 Điều chuẩn đồ thị và khởi tạo phổ

Giải thích Laplacian phạt sự khác nhau của phân phối chủ đề trên các clip tương tự. Dẫn LapPLSI/điều chuẩn mạng như tiền lệ nhưng phân biệt chúng với LDA có prior. Spectral Clustering dùng làm khởi tạo ở đây không phải thuật toán spectral moments có bảo đảm ước lượng LDA. Không đưa một định lý từ bài khác sang quy trình hiện tại.

### 2.4 Nghiên cứu cơ sở và khoảng trống kỹ thuật

#### 2.4.1 Vì sao chọn Duckworth 2017 làm nghiên cứu cơ sở

Đối chiếu ba tài liệu ban đầu: Duckworth phù hợp robot trong nhà, QSR và mô hình chủ đề; LP-Mine nghiên cứu lịch sử vị trí/GPS; Rashidi hướng cảm biến và mẫu hành vi khác thiết lập. Nêu rõ Duckworth không nằm trong khoảng 2021–2026 nhưng là nền tảng thực sự đã tái lập. Mục này không đổi năm xuất bản để khớp mẫu `[202x]`.

#### 2.4.2 Pipeline cơ sở được tái lập

Vẽ pipeline nguồn và viết mã giả ở mức quan sát → quan hệ → graphlet → histogram → Gibbs LDA → phân hoạch. Phân biệt nhánh LSA trong luận án với nhánh Gibbs LDA đã chọn trong dự án. Nêu tái lập gần đúng, không khẳng định đồng nhất hoàn toàn với môi trường/từ vựng tác giả. Số liệu 487/486/493 thuộc các cohort khác nhau, sẽ giải thích bằng bảng riêng ở Chương 4.

#### 2.4.3 Hạn chế có căn cứ

Ba điểm cần lập luận: histogram toàn clip bỏ vị trí tương đối; graphlet/vị trí tạo đặc trưng thưa; chất lượng toàn tập không đảm bảo chuyển ngày. Đưa ví dụ hai clip có cùng tập từ nhưng khác bố trí theo thời gian. Không khẳng định “nén interval xóa toàn bộ start/end”: cache còn đầu mút, song histogram không dùng hết thông tin này.

#### 2.4.4 Định vị đề xuất và mức tính mới

Lập bảng kế thừa/bổ sung/kiểm chứng: QSR và LDA kế thừa; temporal bins, Spectral và Laplacian có tiền lệ; tổ hợp cụ thể, suy luận ngày mới và thực nghiệm đối chứng là phần dự án thực hiện. Khoảng trống ở phạm vi dữ liệu/thiết kế cần kiểm tra, không phải tuyên bố chưa ai từng kết hợp thời gian với LDA. Kết thúc bằng ba giả thuyết: thời gian có thể hữu ích, khởi tạo/đồ thị có thể cải thiện, và mỗi giả thuyết phải qua ablation.

### 2.5 Tổng kết chương

Chốt bảng 2.1 về nghiên cứu mới, bảng 2.2 về phương pháp cơ sở và bảng 2.3 về điểm kế thừa/bổ sung. Dẫn sang Chương 3 bằng câu hỏi thiết kế: giữ đầu ra xác suất của mô hình chủ đề, bổ sung vị trí thời gian và cấu trúc tương đồng như thế nào để có thể tái lập và đánh giá công bằng?

## Chương 3 Phương pháp đề xuất TriG-LDA

**Mục đích:** đặc tả thuật toán để người đọc hiểu và hiện thực lại. Dùng ký hiệu tổng quát, sơ đồ, công thức, mã giả và ví dụ nhỏ; số clip, ngày, phần cứng, ngưỡng và ngân sách chạy cụ thể nằm ở Chương 4. Tên TriG-LDA xuất hiện trong thân bài theo đúng cách viết ở A1.

### 3.1 Thiết kế tổng quan và ý tưởng kỹ thuật

#### 3.1.1 Kiến trúc và ranh giới hệ thống

- Hình 3.1 gồm chuỗi quan sát → xử lý quan hệ → graphlet/occurrence → hai nhánh biểu diễn. Nhánh số đếm đi vào mô hình chủ đề; nhánh TF-IDF ba đoạn dựng đồ thị và khởi tạo Spectral. Hai nhánh gặp nhau khi học Θ và Φ.
- Tách sơ đồ train và suy luận: train tạo từ vựng, IDF, đồ thị, Θ train, Φ; clip mới chỉ biến đổi bằng tham số train và suy ra Θ mới. Nhãn hành vi đi vào ô đánh giá, không nối tới ô fit.
- Phân biệt khối tiếp nhận dữ liệu cảm nhận từ nguồn với chức năng đã tự triển khai. Không vẽ một camera chạy trực tiếp rồi mặc nhiên nhận toàn bộ pipeline perception là đóng góp mới.

#### 3.1.2 Vai trò của từng thành phần

Giải thích nối counts giữ thông tin tổng thể; hard3 bổ sung vị trí tương đối; Spectral cung cấp điểm khởi tạo; LDA cung cấp phân phối chủ đề theo clip và từ theo chủ đề; đồ thị khuyến khích clip tương tự có Θ gần nhau. Mỗi vai trò đi kèm phép loại bỏ tương ứng ở Chương 4. Đồ thị là giả định về độ trơn, có thể giữ lại sự nhập nhằng thay vì luôn giúp phân tách.

#### 3.1.3 Ký hiệu và điều kiện đầu vào

| Ký hiệu | Ý nghĩa | Điều kiện cần nêu |
|---|---|---|
| D, d | Số clip train và chỉ số clip | Phân biệt clip với recording |
| T_d | Chiều dài clip theo bước quan sát | Không mặc định là giây |
| v, V | Graphword và số graphword giữ lại | Chọn bằng train |
| m | Số phần thời gian | Phương pháp chính dùng m=3 |
| K, k | Số chủ đề và chỉ số chủ đề | Không đồng nhất m với K |
| s, e | Đầu mút inclusive của occurrence | 0 ≤ s ≤ e < T_d |
| C, H, X | Counts toàn clip, counts theo đoạn, ma trận ghép | Không âm, giữ đúng quy tắc khối lượng |
| Θ, Φ | Phân phối clip–topic và topic–word | Dương, tổng mỗi hàng bằng 1 |
| W, L | Ma trận cạnh và Laplacian | W đối xứng, đường chéo 0; L=diag(W1)−W |
| a, b | Phần dư prior Dirichlet | α=1+a và β=1+b trong MAP |
| ρ, λ | Hệ số tương đối và hệ số phạt thực tế | λ=ρ nhân khối lượng token trung bình train |

Nêu một điều kiện triển khai không nên che giấu: từ điển graphword gốc có thể là bank chung để định danh cột, nhưng mask giữ từ và IDF của mỗi fit chỉ lấy từ train. Không học lại tham số bằng toàn bộ ngày test.

### 3.2 Thiết kế dữ liệu đầu vào và tiền xử lý

#### 3.2.1 Tiếp nhận chuỗi quan sát

Mô tả record quan sát gồm chỉ số thời gian, tư thế/khớp cần thiết, vị trí robot và hệ tọa độ liên quan vật thể. Giữ định danh clip, recording và ngày ở metadata phục vụ chia tập. Mô tả giao diện nhận dữ liệu thay cho khẳng định đã tự thu thập bằng robot thật. Các đơn vị, tần số lấy mẫu và cách xử lý thiếu phải theo mã nguồn/nguồn dữ liệu đã kiểm tra, không tự đặt quy tắc mới.

#### 3.2.2 Mã hóa quan hệ và trích graphlet

Trình bày các bước kế thừa: chuyển hệ tọa độ, quan hệ định tính, gộp episode theo quan hệ, tạo cấu trúc khoảng và sinh graphlet. Giải thích graphword là định danh cấu trúc và occurrence lưu vị trí xuất hiện. Phần này dẫn nguồn QSRLib/Duckworth, còn bảng tham số dùng cho Leeds ở 4.2.3. Không mô tả một cơ chế windowing mới nếu phương pháp chính không dùng nó.

#### 3.2.3 Đầu mút khoảng và ý nghĩa duration

Định nghĩa khoảng bao của occurrence là từ đầu mút nhỏ nhất đến lớn nhất của các episode được chọn. Các quan hệ có thể xảy ra theo thứ tự; cả graphlet không nhất thiết hiện diện liên tục trong toàn khoảng. Vì vậy duration ở đây là độ dài **khoảng bao**, chưa phải thời lượng vật lý của một trạng thái duy nhất. Nêu chuyển đổi inclusive sang nửa mở [s,e+1) khi tính phần giao; trường hợp s=e vẫn có khối lượng một bước quan sát.

#### 3.2.4 Từ vựng và hai bộ mã hóa

Mô hình chủ đề lọc graphword bằng document frequency toàn clip của train, rồi dùng cùng mask cho các kênh. Đồ thị dùng bộ mã hóa hard3 TF-IDF theo cấu hình Spectral được kế thừa; mask/IDF của đồ thị cũng chỉ học từ train nhưng không nhất thiết bằng mask chủ đề. Clip mới có từ ngoài từ vựng thì bỏ các cột đó; mô tả hành vi khi vector không còn khối lượng theo đúng hàm suy luận, không tự loại clip khó khỏi phép chấm.

### 3.3 Thiết kế biểu diễn và huấn luyện

#### 3.3.1 Biểu diễn toàn clip và ba đoạn cứng

Nội dung cần viết: counts toàn clip C; ba histogram H^(0), H^(1), H^(2); một occurrence đóng góp +1 vào đoạn chứa trung điểm chuẩn hóa. Công thức của bản hard3 đang dùng là t=(s+e)/(2T_d), chỉ số đoạn min(m−1, floor(mt)). Giữ đúng công thức lịch sử; không âm thầm cộng thêm nửa bước rồi gọi là cùng đối chứng.

Ma trận đầu vào chính là X=[C,H^(0),H^(1),H^(2)], kích thước D × 4V sau mask chung. Khối lượng tổng mỗi clip là 2N_d. Đây là hai cách mã hóa của cùng occurrence, không phải tăng gấp đôi số quan sát độc lập. Bản chỉ hard3 có 3V cột, khác bản ghép chính 4V. Ví dụ A→B→C và C→B→A dùng để giải thích tại sao histogram tổng giống nhau nhưng ba đoạn có thể khác; ví dụ không được dùng như số liệu benchmark.

Căn cứ chọn m=3 trình bày như siêu tham số thực nghiệm, dẫn kết quả ở 4.4.6; không gọi ba đoạn là ba pha hành vi đã có nhãn ngữ nghĩa.

#### 3.3.2 Biểu diễn overlap và trọng số độ dài

Đưa công thức phần giao với đoạn b:

\[
\ell_{db}=\max\{0,\min(e+1,(b+1)T_d/m)-\max(s,bT_d/m)\},\quad
u_{db}=\ell_{db}/(e-s+1).
\]

Với overlap đơn vị, tổng trọng số trên các đoạn bằng 1 cho mỗi occurrence. Duration dùng u nhân (e−s+1); biến thể căn bậc hai dùng u nhân căn độ dài. Sau khi lọc từ vựng train, chuẩn hóa khối thời gian theo hàng về N_d trước khi nối counts để giữ tổng 2N_d. Nêu rõ weighted/power likelihood cho số thực; Gibbs chỉ nhận số đếm nguyên. Mục này đặc tả các biến thể kiểm tra, không tuyên bố duration là thành phần tốt hơn đã được chọn.

Hình 3.2 minh họa một khoảng cắt qua hai đoạn và một khoảng phủ cả clip; đưa một bảng tính tay cho midpoint/overlap/duration. Mô tả phép shuffle đổi cặp đầu mút giữa các occurrence trong cùng clip, trong khi khởi tạo/đồ thị vẫn từ hard3 thật; nó không xóa mọi thông tin thời gian của toàn mô hình.

#### 3.3.3 Đồ thị tương đồng và khởi tạo Spectral

- Đặc tả log-TF, IDF học từ train, chuẩn hóa L2 và khoảng cách Euclid trên biểu diễn đồ thị. Dùng q=min(ceil(sqrt(D)),D−1) láng giềng; σ_d là khoảng cách tới láng giềng thứ q. Cạnh tồn tại nếu một trong hai clip chọn clip kia; trọng số ban đầu exp(−dist(d,j)²/(σ_dσ_j)), đường chéo bằng 0. Chia toàn bộ trọng số cho tổng trọng số/D để bậc có trọng số trung bình bằng 1. Nếu σ gần 0, dùng trung vị các σ dương hoặc 1 khi không có giá trị dương; nêu đây là quy tắc số học của hiện thực, không phải tham số học bằng nhãn.
- Giải thích Spectral Clustering tạo phân hoạch khởi tạo z; đánh số lại cụm theo thứ tự xuất hiện để loại khác biệt chỉ do hoán vị tên.
- Khởi tạo Θ_d=(1−ε)one_hot(z_d)+ε/K và Φ theo số đếm mềm cộng prior rồi chuẩn hóa. Không đưa eigenvector có số âm thẳng thành xác suất hoặc bảng đếm.
- Lưu nhãn khởi tạo để đối chiếu với nhãn cuối. Khởi tạo tốt theo V không có bảo đảm thuật toán tiếp theo tăng V hoặc tránh mọi cực trị cục bộ.

#### 3.3.4 Mô hình chủ đề và hàm mục tiêu MAP

Phát biểu prior có điều kiện trên đồ thị train cố định, likelihood và ràng buộc simplex; nhấn mạnh đồ thị suy từ dữ liệu, không phải một mô hình sinh độc lập cho đồ thị. Công thức trung tâm cần có:

\[
J(\Theta,\Phi)=\sum_{d,w}X_{dw}\log\!\left(\sum_k\theta_{dk}\phi_{kw}\right)
+a\sum_{d,k}\log\theta_{dk}+b\sum_{k,w}\log\phi_{kw}
-\lambda\operatorname{tr}(\Theta^T L\Theta).
\]

Giải thích lần lượt độ phù hợp dữ liệu, prior tài liệu, prior từ và độ trơn trên đồ thị. Prior MAP có α>1 và β>1; chúng khác prior Gibbs nguồn. Giữ tổng phần dư β−1 theo số kênh không có nghĩa giữ nguyên tổng nồng độ β. Mọi phép so khởi tạo/đồ thị phải dùng cặp đối chứng phù hợp; không suy ra toàn bộ mức tăng Gibbs→MAP do riêng thời gian.

#### 3.3.5 Cập nhật generalized EM

- E-step: trách nhiệm r_dwk tỷ lệ với θ_dkφ_kw; cộng số đếm kỳ vọng theo clip–topic và topic–word.
- Cập nhật Φ: chuẩn hóa số đếm topic–word cộng b. Cập nhật Θ không có graph: chuẩn hóa số đếm clip–topic cộng a.
- Khi có graph, với các hàng khác cố định, mỗi hàng giải bài toán cực đại lõm trên simplex. Nêu phương trình tọa độ: 2λD_d θ²+(ν_d−2λS_dk)θ−A_dk=0; chọn nghiệm dương và tìm ν để tổng bằng 1. Giải thích Gauss–Seidel cập nhật các hàng.
- Phân biệt tăng mục tiêu từng bước với tối ưu toàn cục; hàm mục tiêu toàn mô hình không trở thành lồi. Dừng bằng thay đổi J/Θ và giới hạn vòng lặp, không bằng V hay nhãn test. Báo cờ hội tụ thay vì mặc nhiên coi hết ngân sách là đã hội tụ.

#### 3.3.6 Đối chứng Gibbs và phép loại bỏ thành phần

Mô tả Gibbs random và Gibbs warm trên cùng số đếm nguyên; warm gán một tỷ lệ token theo cụm rồi dựng lại các bảng C_DT và C_WT từ token thực. Nêu kiểm tra tổng biên trước lấy mẫu. Nguồn thư viện khởi tạo tuần hoàn, nên đối chứng random mới không được gọi là tái lập từng số của nguồn. Thiết lập prior/ngân sách riêng của hai bộ học nằm ở 4.1.3.

Đặt bảng ablation thiết kế: random/warm; graph/bỏ graph; hard/overlap/duration; thật/shuffle; global/hard/joint. Với phép global→joint phải nêu thay cả khối lượng và số chiều nên chưa cô lập thuần hiệu ứng vị trí. Kết quả của mỗi cặp chuyển sang 4.4.3.

#### 3.3.7 Mã giả huấn luyện và các bất biến

Algorithm 3.1 cần thể hiện đầy đủ đầu vào, đầu ra và thứ tự:

1. Nhận chỉ số clip train và cấu hình; học mask chủ đề cùng mask/IDF đồ thị chỉ từ train.
2. Tạo X và biểu diễn đồ thị; kiểm tra khối lượng, tính không âm và kích thước.
3. Dựng W và L; chạy Spectral; khởi tạo Θ, Φ hợp lệ.
4. Lặp E-step, cập nhật Φ, cập nhật Θ; tính J và kiểm tra mục tiêu/độ thay đổi.
5. Dừng theo tiêu chí đã định hoặc ngân sách; lưu trạng thái hội tụ, encoder, graph, Θ, Φ và trace.
6. Trả nhãn train bằng argmax Θ cuối; không trả lại nhãn khởi tạo.

Các bất biến cần giải thích: tổng hàng xác suất bằng 1; số đếm không âm; train-only; không nhận nhãn hành vi; tổng biên Gibbs đúng; mục tiêu MAP không giảm ngoài sai số số học cho phép. Nếu tái dùng MAP vì khởi tạo và dữ liệu giống nhau, phải ghi số lần tối ưu thực, không tính các bản sao là các thí nghiệm dữ liệu độc lập.

### 3.4 Suy luận cho clip mới

#### 3.4.1 Biến đổi bằng tham số đã học

Algorithm 3.2 bắt đầu từ một clip đã hoàn tất, tạo counts/ba đoạn, áp dụng đúng mask và IDF train. Độ dài toàn clip là thông tin cần để xác định ba phần; vì vậy phương pháp hiện tại không suy luận nhân quả trên một luồng chưa biết điểm kết thúc. Không fit lại encoder bằng clip test.

#### 3.4.2 Suy ra phân phối chủ đề mới

Giữ Φ và Θ train cố định, khởi tạo Θ query hợp lệ và tối ưu theo likelihood/prior. Với graph, chỉ có cạnh query→train, tổng trọng số cạnh query được chuẩn hóa theo thiết kế; không thêm cạnh giữa các query. Nêu quy tắc láng giềng/kernel và điều kiện dừng của phép fold-in. Đầu ra là vector chủ đề và argmax, không phải xác suất đã hiệu chuẩn cho các tên hành vi.

#### 3.4.3 Phân biệt gán train và gán clip mới

V toàn tập dùng Θ train cuối từ fit. Gọi predict trên chính train là phép fold-in khác và không tự thay vào phép chấm này. Mã topic chỉ có ý nghĩa trong một mô hình; không cộng các nhãn số của nhiều fold thành một bảng dự đoán rồi tính V như một phân hoạch chung.

#### 3.4.4 Ví dụ tính tay

Chọn hai graphword, ba đoạn và hai chủ đề chỉ để minh họa: lập C/H/X; chỉ rõ một giá trị TF-IDF chỉ dùng cho graph; minh họa một bước trách nhiệm topic và chuẩn hóa; so argmax trước/sau khi học. Dùng số nhỏ do người viết tạo, gắn nhãn “ví dụ minh họa”, không mượn tên lớp thật để khởi tạo mô hình. Ví dụ đầy đủ nên nằm ở phụ lục nếu làm gián đoạn mạch chương.

### 3.5 Chi phí tính toán và khả năng tái lập

#### 3.5.1 Chi phí theo kích thước bài toán

Phân tích theo D, K, V, số phần tử khác 0 của X, số cạnh và số vòng lặp. E-step tỷ lệ với nnz(X)K; phần đồ thị phụ thuộc số cạnh và số lần giải hàng. Mã hiện tại còn dựng khoảng cách giữa các clip train và biểu diễn đồ thị dạng đặc, nên không tuyên bố tổng chi phí tuyến tính theo số clip. Phân biệt chi phí trích QSR, dựng graph, fit topic và fold-in; không lấy thời gian cache làm thời gian train mới.

#### 3.5.2 Thành phần lưu và giao diện sử dụng

Nêu những trạng thái cần lưu để tái hiện: cấu hình, mask/IDF, từ điển, Θ/Φ, graph train, seed, trace, chỉ số train/test và hash nguồn. Mô tả fit/transform/predict bằng đầu vào/đầu ra, tránh đưa đường dẫn máy cá nhân vào phần thiết kế. Đường dẫn thật, lệnh chạy và giới hạn phụ thuộc thư mục nằm ở phụ lục.

### 3.6 Tổng kết chương

Chốt điều gì khác nền tảng: thêm vị trí toàn clip, khởi tạo theo cấu trúc phổ và prior ghép đồ thị; đồng thời giữ đầu ra chủ đề xác suất. Nêu rõ những lợi ích chưa được bảo đảm và chuyển sang việc đo bằng đối chứng trong Chương 4.

## Chương 4 Thực nghiệm và đánh giá

**Mục đích:** áp dụng thiết kế vào dữ liệu cụ thể, trả lời RQ1–RQ5 bằng phép so có thể kiểm tra. Thứ tự trình bày theo câu hỏi, không theo trình tự các lần thử nghiệm. Các số dưới đây là mốc để tổ chức bảng, cần giữ liên kết tới tệp kết quả gốc khi viết toàn văn.

### 4.1 Nền tảng môi trường thực nghiệm

#### 4.1.1 Phần cứng và cách đo

Chuẩn bị bảng CPU, RAM, hệ điều hành, số worker và số luồng tính toán thực dùng. Hồ sơ nhánh biểu diễn từng ghi Ryzen 5 6600H và RAM khoảng 16 GB; không tự gán thông số đó cho mọi lượt chạy nếu log tương ứng không ghi nhận. Với những lượt không có ghi nhận phần cứng/tải đồng thời, công bố thiếu thông tin thay vì bổ sung số đo mới rồi gọi là môi trường lịch sử. Không dùng kết quả giảm CPU cập nhật của V7 để báo tốc độ TriG-LDA.

#### 4.1.2 Phần mềm và nguồn triển khai

Bảng 4.1 lấy phiên bản từ registration của nhánh chính: NumPy 2.3.5; SciPy 1.18.1; scikit-learn 1.9.1; Numba 0.68.0; lda 3.0.2; joblib 1.6.0. Python/hệ điều hành lấy từ hồ sơ runtime thích hợp khi hoàn thiện bảng; không suy từ phiên bản thư viện. Chú thích runtime vẽ hình khác runtime huấn luyện, Numba tăng tốc vòng lặp CPU, không phải một mô hình học sâu.

#### 4.1.3 Cấu hình và ngân sách

- TriG-LDA: m=3, K=11, df tối thiểu 6 clip train, biểu diễn joint, khởi tạo khối lượng Spectral 0,9; ρ=1 cho phương pháp chính. MAP α=1,5; β=1+0,03/4 cho joint. λ=ρ nhân token trung bình train.
- MAP tối đa 600 vòng, tối thiểu 40; thay đổi tương đối mục tiêu <10⁻⁷ và thay đổi Θ <10⁻⁴ trong ba lần liên tiếp; ba lượt cập nhật hàng trong M-step. Query tối đa 500 vòng và ngưỡng 10⁻⁸ theo mã hiện tại.
- Gibbs: α=0,5; η=0,03/số kênh; 1.000 sweep; fold-in tối đa 500. Không viết đây là cùng prior với MAP.
- Đợt đầu 20 cấu hình, seed 501–505; sáu cấu hình bổ sung seed 601–605. Ghi riêng số mô hình theo seed và số tối ưu thực vì MAP có thể trùng phân hoạch khởi tạo.

### 4.2 Bộ dữ liệu và tiền xử lý cụ thể

#### 4.2.1 Nguồn và nguồn gốc dữ liệu

Dùng [Mobile robot observing kitchen activities, University of Leeds, DOI 10.5518/86](https://archive.researchdata.leeds.ac.uk/235/). Mô tả phát hành segmented, dữ liệu text skeleton/robot và vật thể được dùng, tách nhãn đánh giá khỏi đầu vào fit. Ghi ngày truy cập và mã nguồn tác giả theo manifest; không viết sinh viên tự thu thập 493 clip.

Phải có bảng phân biệt ba mốc: luận án báo 487 clip cho điều kiện nguồn; tái lập gần nguồn có lượt 486 clip được chấp nhận; benchmark thống nhất hiện tại giữ 493 clip. Chỉ đối sánh trực tiếp các mô hình cùng 493 clip trong bảng chính. Các mốc gần 0,63 của tác giả và 0,62185 của tái lập lịch sử dùng để giải thích nguồn, không trộn với kết quả 0,61491 của đối chứng benchmark hiện tại.

#### 4.2.2 Thống kê dữ liệu

| Ngày giữ lại | Clip train | Clip test |
|---|---:|---:|
| 05/04/2016 | 347 | 146 |
| 06/04/2016 | 318 | 175 |
| 07/04/2016 | 457 | 36 |
| 08/04/2016 | 462 | 31 |
| 11/04/2016 | 388 | 105 |

Toàn tập có 493 clip, 210 recording, 11 nhãn tham chiếu. Bảng lớp cần ghi tên nguồn và số clip: printing_interface 35; use_water_cooler 26; take_paper_towel 45; washing_up 82; throw_trash 65; take_from_fridge 81; use_kettle 70; microwaving_food 19; take_tea_bag 35; printing_take_printout 24; openning_double_doors 11. Giữ nguyên chính tả mã nguồn trong bảng ánh xạ, có thể thêm tên Việt để đọc.

Nêu phân bố mất cân bằng và ngày có thành phần lớp khác nhau; minh họa bằng hình 4.1 và bảng lớp × ngày. Không nói năm ngày là năm người độc lập; danh tính người giữa ngày chưa được xác nhận. “Toàn tập” là fit và chấm trên chính 493 clip, không phải test ngoài mẫu.

#### 4.2.3 Áp dụng tiền xử lý

Đối chiếu các bước ở 3.2 với dữ liệu Leeds: đơn vị bước quan sát, đồng bộ người/robot, QSR nguồn, 14 vị trí vật thể được chọn theo nguồn và bank graphword. Báo số chiều trước/sau lọc theo từng split; không dùng kích thước từ vựng toàn tập làm kích thước của mọi fold. Chỉ dùng thông tin thời gian theo cache đã kiểm tra, không tự quy đổi số bước thành giây khi timestamp nguồn chưa đủ tin cậy.

#### 4.2.4 Kiểm tra dữ liệu và rò rỉ

Liệt kê kiểm tra mã clip/recording không giao giữa train/test, mask và IDF train-only, không loại clip khó, hash raw/cache, tổng khối lượng overlap/duration. Dòng thứ nhất của label.txt là recording; dòng thứ hai mới là tên hành vi. Bản đồ vật thể nguồn dùng chung là một giả định đã công bố, không phải dữ liệu cảm nhận học riêng trong mỗi fold.

### 4.3 Các khía cạnh và tiêu chí đánh giá

#### 4.3.1 Chất lượng phân cụm toàn tập

Định nghĩa tính đồng nhất h=1−H(Y|C)/H(Y), tính đầy đủ c=1−H(C|Y)/H(C), V=2hc/(h+c), với quy ước khi entropy bằng 0. Giải thích các metric không phụ thuộc hoán vị mã cụm. ARI và AMI là chỉ số bổ sung có hiệu chỉnh ngẫu nhiên; nêu công thức hoặc dẫn nguồn chuẩn, không chỉ liệt kê viết tắt. Dùng V làm tiêu chí chính đã có, không đổi metric sau khi thấy kết quả.

#### 4.3.2 Khả năng chuyển ngày

Mỗi lượt học bốn ngày và suy luận ngày còn lại, không fit lại Φ bằng test. Tính V từng ngày rồi trung bình đều năm ngày sau khi lấy trung bình seed. Định nghĩa rõ macro theo ngày; không thay bằng trung bình trọng số clip từ các nghiên cứu cũ. Các fold không phải triển khai chỉ học quá khứ: khi giữ ngày sớm, train có thể chứa ngày muộn; đây là leave-one-day-out, không phải đánh giá online theo thời gian thực.

#### 4.3.3 Độ bền và độ bất định

- Báo trung bình, SD theo seed, điểm từng ngày và chênh lệch ghép cặp. Seed đo độ nhạy khởi tạo; 10 seed không tạo 10 bộ dữ liệu mới.
- Bootstrap 5.000 lần theo recording, phân tầng ngày, giữ mô hình đã học; không lấy các clip cùng recording như các mẫu độc lập hoàn toàn.
- Khoảng 95% có điều kiện trên mô hình/dữ liệu; khoảng 98,33% chỉ tương ứng họ ba giả thuyết định trước ở một tiêu chí/đối chứng, không điều chỉnh toàn bộ quá trình thử nhiều hướng.
- Khoảng chứa 0 không chứng minh hai phương pháp tương đương. Năm ngày đã được nghiên cứu nhiều lần, nên gọi là bằng chứng hồi cứu.

#### 4.3.4 Lựa chọn siêu tham số bằng vòng trong

Với mỗi ngày test ngoài, dùng bốn ngày train cho bốn lần validation; mỗi lần học ba ngày và chấm ngày thứ tư. Chọn trong 16 cấu hình MAP cố định bằng V validation rồi chấm ngày ngoài. Nêu nhãn được dùng ở bước chọn cấu hình dù bộ học không dùng nhãn khi fit. Tách kết quả nested của một quy trình lựa chọn khỏi kết quả cấu hình cố định được chọn sau khi nhìn bảng outer.

#### 4.3.5 Tính hợp lệ của mô hình và chi phí tính toán

Đo hoặc kiểm tra tổng hàng Θ/Φ, tính dương, số topic có nhãn trội, mục tiêu MAP, cờ hội tụ và khác biệt với phân hoạch khởi tạo. Phần thời gian cần chia preprocessing/graph/fit/query; nếu chưa có benchmark công bằng, chỉ báo ngân sách và thời gian log có phạm vi, không xếp hạng hiệu năng. File model không phải RAM, thời gian query không phải độ trễ từ camera đến hành động robot.

### 4.4 Kịch bản thực nghiệm và phân tích kết quả

#### 4.4.1 Kiểm tra mô hình chủ đề thực sự được học

Trình bày hình 4.2 trace mục tiêu và thay đổi Θ cho một cấu hình/seed cố định, kèm bảng trạng thái toàn bộ. Kiểm tra nhãn cuối lấy từ Θ; ARI với Spectral khởi tạo của TriG-LDA toàn tập khoảng 0,52276 cho thấy phân hoạch đã thay đổi. Các ứng viên bổ sung dùng đủ 11 topic làm nhãn trội trên toàn tập; điều này không chứng minh từng topic là một lớp hành vi duy nhất. Minh họa top graphword của một topic nếu đã giải mã được nguồn cấu trúc; không tự đặt tên ngữ nghĩa như một kết quả mô hình.

#### 4.4.2 Đối sánh chính với Gibbs LDA nguồn trong cùng giao thức

Bảng 4.4 dùng **cùng 5 seed 501–505**, 493 clip, K=11 và cùng chia ngày:

| Phương pháp | V toàn tập | V tách ngày |
|---|---:|---:|
| Gibbs LDA nguồn | 0,61491 | 0,56575 |
| TriG-LDA | 0,70806 | 0,61467 |
| TriG-LDA bỏ điều chuẩn đồ thị | 0,65920 | 0,62425 |
| Spectral ba đoạn | 0,71271 | 0,59030 |
| PAM Hellinger và tâm L2 | 0,66903 | 0,68942 |

TriG-LDA trừ Gibbs nguồn: ΔV toàn tập +0,09315, khoảng 95% [+0,06549; +0,11156]; ΔV ngày +0,04893, khoảng 95% [+0,02041; +0,06571]. Nguồn: initial_evaluation.json và initial_comparisons.csv của báo cáo 17. Phải nêu giới hạn bootstrap và việc có nhiều thí nghiệm trước đó.

“Cùng điều kiện” nghĩa là cùng dữ liệu/chia tập/K/seed và quy tắc đánh giá; không có nghĩa MAP và Gibbs có cùng prior, biểu diễn hoặc số vòng tối ưu tương đương. Vì vậy bảng này trả lời hiệu quả của **hệ thống đề xuất**, còn nguyên nhân thành phần cần bảng ablation. Không dùng mức tăng này để tuyên bố chỉ riêng chia ba đoạn tăng V như vậy.

#### 4.4.3 Phân tích loại bỏ thành phần

Bảng 4.5 ghi rõ cặp so, yếu tố giữ cố định, yếu tố thay đổi và kết luận:

- Gibbs warm với Gibbs random trên joint: kiểm tra khởi tạo; trên 10 seed ΔV ngày −0,05561, khoảng 95% [−0,09382; −0,02015]. Bác bỏ kỳ vọng warm-start luôn có lợi.
- MAP graph với MAP bỏ graph, cùng khởi tạo/biểu diễn: ΔV toàn tập +0,04886; ΔV ngày −0,00986, khoảng 95% còn chứa 0. Đồ thị giúp mục tiêu toàn tập trong phép so này nhưng chưa giúp chuyển ngày chắc chắn.
- Overlap với hard3, cùng MAP graph: ΔV ngày −0,02719 trên 10 seed; khoảng 95% âm, nhưng khoảng 98,33% có cận trên dương. Phân biệt mức điều chỉnh, không chỉ chọn khoảng có kết luận mong muốn.
- Duration với overlap, cùng MAP graph: ΔV ngày +0,01222; khoảng 95% [−0,00022; +0,02483] chứa 0. Không đưa duration thành cải tiến mặc định đã xác nhận.
- Random/warm MAP, căn bậc hai duration và shuffle: dùng bảng 5 seed đầy đủ; không trộn số 5 seed vào cột 10 seed. Đối chứng shuffle vẫn giữ hard3 thật ở graph/khởi tạo.

Mỗi đoạn thảo luận theo cấu trúc: thay gì → đo gì → kết quả gì → cơ chế có thể giải thích → điều chưa chứng minh. Không biến giả thuyết giải thích thành kết luận nhân quả.

#### 4.4.4 Kiểm tra thêm khởi tạo và chuyển ngày

Bảng 4.6 dùng đúng tập seed chung 501–505 và 601–605:

| Phương pháp | V toàn tập | V tách ngày |
|---|---:|---:|
| TriG-LDA | 0,70806 | 0,61503 |
| TriG-LDA bỏ điều chuẩn đồ thị | 0,65920 | 0,62489 |
| TriG-LDA với overlap | 0,69856 | 0,58784 |
| TriG-LDA với duration | 0,69802 | 0,60005 |
| Gibbs joint random | 0,63180 | 0,59909 |
| Gibbs joint warm | 0,64433 | 0,54347 |
| Spectral ba đoạn | 0,71271 | 0,59061 |
| PAM Hellinger và tâm L2 | 0,66903 | 0,69029 |

Gibbs nguồn chưa có khối seed bổ sung, nên không đặt 0,56575 vào cột mang nhãn “10 seed”. Báo cáo 15 có PAM 30 seed đạt 0,68687, để ở bảng bổ sung riêng; khác 0,69029 do tập seed khác, không phải số liệu mâu thuẫn.

Đặt hình đường V từng ngày cạnh bảng trung bình. TriG-LDA bỏ graph đạt 0,62489 là điểm tốt nhất trong các MAP đã kiểm tra thêm, nhưng quy trình chọn MAP lồng chỉ đạt 0,55938 trên 5 seed. Công bố cả hai để tránh chọn cấu hình bằng chính ngày kiểm tra rồi diễn giải như bảo đảm tổng quát hóa.

#### 4.4.5 Phân tích trường hợp thất bại ngày 08 tháng 04

Ngày này có 31 clip, 25 thuộc hai hành vi in. Với TriG-LDA, cả hai nhóm in của train và cả 25 clip in của test vẫn chung một topic ở cả 10 seed. V ngày là 0,26001; duration/overlap có graph chỉ 0,18224. Bản bỏ graph đạt 0,53008 nhưng V riêng hai hành vi in chỉ 0,04991. PAM cùng 10 seed đạt V ngày 0,69899.

Đầu ra cần có: bảng nhãn tham chiếu × topic, một hình phân bố Θ hoặc ma trận đếm, và đoạn giải thích rằng cải thiện V cả ngày không đồng nghĩa đã tách tốt hai hành vi in. Đây là chẩn đoán sau thí nghiệm; không dùng nhãn của ngày này để chỉnh thêm cấu hình rồi báo như kiểm tra độc lập.

#### 4.4.6 Căn cứ chọn ba đoạn

Trình bày bảng m=1…8 từ báo cáo 13, giữ cùng pipeline Spectral. V toàn tập tương ứng: 0,68112; 0,68024; 0,71271; 0,68239; 0,69706; 0,67924; 0,66669; 0,65847. Ba đoạn đứng đầu trong dải đã thử, nhưng khoảng chênh ba với năm vẫn chứa 0.

Giải thích cơ chế dựa trên phép đo: trung điểm nhiều graphlet tập trung gần tâm clip; số lẻ nhỏ nhất lớn hơn một giữ vùng giữa riêng và tránh đường cắt tại 0,5 như số chẵn. Kèm phép đo độ nhạy ranh giới và độ thưa ở báo cáo 13. Đây là giải thích phù hợp dữ liệu, chưa chứng minh nhân quả hoặc ba pha ngữ nghĩa.

Giới hạn bắt buộc: phép so m này thuộc **Spectral**, không phải quét m=1…8 của TriG-LDA. Trên chuyển ngày, ba với một chỉ tăng 0,00360, khoảng 95% [−0,01898; +0,02405]. Khóa luận dùng ba như lựa chọn thiết kế được kế thừa, chưa chứng minh ba là tối ưu cho mọi bộ học hay mục tiêu tách ngày.

#### 4.4.7 Hội tụ và tái lập

- Báo đợt đầu 280 nhóm/1.400 mô hình theo seed nhưng 992 lần tối ưu thực; 611/872 lần tối ưu MAP thực chưa đạt tiêu chí dừng trước 600 vòng. Fold-in MAP có 0/1.200 lượt query theo seed chưa đạt ngưỡng ở 500 vòng.
- Kiểm tra 2.000 vòng bổ sung chỉ cho bốn mô hình toàn tập seed501, báo riêng. TriG-LDA đã dừng ở 580 và giữ V=0,70806; bản bỏ graph 600→991 làm V toàn tập 0,65920→0,65222. Mục tiêu tăng không buộc V tăng.
- Tổng hai đợt 316 nhóm, 1.580 mô hình theo seed, 1.064 lần tối ưu thực; 36 mô hình xuất và sáu lượt fit mới qua API đã kiểm tra. Không nhân các seed MAP trùng nghiệm thành bằng chứng dữ liệu độc lập.
- Giới thiệu kiểm tra dựng lại biểu diễn, xác suất, tổng biên Gibbs, mục tiêu MAP độc lập, query đơn/batch và hash; phụ lục ghi vị trí bằng chứng. Không tuyên bố đã học lại toàn bộ 1.580 mô hình trong lúc viết đề cương.

### 4.5 Thảo luận và giới hạn hiệu lực

#### 4.5.1 Trả lời câu hỏi nghiên cứu

Mỗi RQ có một đoạn dẫn đúng bảng/hình: RQ1 có mô hình và đầu ra xác suất; RQ2 hiệu ứng thành phần khác nhau; RQ3 chưa vượt PAM và nested còn thấp; RQ4 căn cứ ba đoạn phụ thuộc pipeline; RQ5 có kiểm chứng tái lập nhưng giới hạn hội tụ/nguồn. Nêu cả kết quả ủng hộ và kết quả phủ định giả thuyết.

#### 4.5.2 Những yếu tố có thể gây thiên lệch

Một căn bếp, năm ngày, recording có nhiều clip, K và ranh giới biết trước, bản đồ chung, nhiều vòng thăm dò cùng dữ liệu, khác prior/bộ suy luận, số chiều và ngân sách token, giới hạn hội tụ. Mỗi yếu tố gắn với kết luận bị ảnh hưởng và biện pháp hiện có; không dùng một đoạn “dữ liệu nhỏ” chung chung để thay cho phân tích.

#### 4.5.3 Mức đáp ứng kịch bản ứng dụng

Đã có: nhận đặc trưng clip đã hoàn tất, suy ra chủ đề, gán nhóm, lưu/nạp mô hình và đánh giá chuyển ngày. Chưa có: tự cắt stream, tự đặt tên cụm, phản hồi người dùng, điều khiển robot hoặc đo độ trễ đầu cuối. Liên hệ lại Hình 1.1 bằng sơ đồ phần đã làm/phần phát triển tiếp; không trình bày demo mô tả như triển khai thực địa.

## Chương 5 Kết luận

### 5.1 Tổng kết

#### 5.1.1 Bài toán và giải pháp đã thực hiện

Tóm lại nhu cầu phân tích hành vi trong nhà, điều kiện clip phân đoạn và giải pháp TriG-LDA. Nhắc đúng vai trò QSR, ba đoạn, mô hình chủ đề và đồ thị; không đưa một kỹ thuật mới chưa xuất hiện ở các chương trước.

#### 5.1.2 Kết quả và mức đóng góp

Chọn bảng 5 seed để kết luận cải thiện so với Gibbs nguồn, bảng 10 seed để kết luận độ nhạy khởi tạo của ứng viên. Nhắc chưa vượt Spectral về V toàn tập hoặc PAM về V tách ngày. Kết luận về tính khả thi của tổ hợp và bài học đối chứng, không khẳng định dẫn đầu mọi phương pháp.

#### 5.1.3 Hạn chế còn lại

Tập trung ba nhóm: hạn chế dữ liệu/tổng quát hóa; hạn chế tối ưu/khởi tạo; hạn chế hệ thống cảm nhận/triển khai. Nêu thất bại warm Gibbs, kết quả duration chưa chắc chắn và tình huống in là các bằng chứng cụ thể. Không thêm lời hứa rằng chỉ tăng số vòng sẽ giải quyết hết.

### 5.2 Định hướng phát triển

Đề xuất bốn hướng có điều kiện kiểm chứng: (1) dữ liệu ngày/người/môi trường mới với giao thức khóa trước; (2) phân đoạn và suy luận nhân quả không cần toàn chiều dài clip; (3) kiểm tra số đoạn, cách chia và độ thưa trong cùng họ MAP bằng lựa chọn validation phù hợp; (4) hoàn thiện giải mã topic, tiếp nhận phản hồi và đo độ trễ toàn hệ thống. Chỉ khi có đánh giá mới mới bổ sung tuyên bố học liên tục hoặc robot thật. Không trình bày các hướng này như thành quả đã có.

## C Tài liệu tham khảo và phụ lục

### C1 Tài liệu tham khảo

Dùng kiểu IEEE đánh số theo thứ tự xuất hiện. Mỗi tài liệu cần đủ tác giả, tên, nơi xuất bản, năm, DOI/URL; phân biệt bài chính thức và preprint. Danh mục đề xuất và lý do sử dụng ở [TAI_LIEU_KHAO_SAT.md](TAI_LIEU_KHAO_SAT.md). Mã [R01]… trong tài liệu làm việc chỉ là khóa quản lý; khi viết toàn văn chuyển thành [1], [2]… theo thứ tự dẫn thật, không tự nhận các số hiện tại là thứ tự cuối.

### C2 Phụ lục A Dữ liệu và chia tập

Bảng clip/recording/ngày; phân bố 11 nhãn; quy tắc xác định cohort; nguồn dữ liệu; bộ lọc từ vựng từng fold; cách xử lý clip/từ hiếm. Liên kết splits.json và metadata, không đưa toàn bộ dữ liệu raw vào thân bài.

### C3 Phụ lục B Đặc tả và ví dụ thuật toán

Bảng ký hiệu đầy đủ, mã giả Gibbs khởi tạo, công thức nghiệm hàng MAP, ví dụ đếm ba đoạn/overlap, và kiểm tra bất biến. Đánh dấu số liệu minh họa; giữ phần chứng minh hoặc diễn giải dài ở đây.

### C4 Phụ lục C Kết quả đầy đủ

Toàn bộ 20 cấu hình, V/ARI/AMI từng ngày và seed, SD, các khoảng bootstrap và cờ hội tụ. Để riêng bảng 5/10/30 seed cùng nguồn; giữ kết quả thất bại. Các nhánh DTW, thích nghi, histogram và chuyển ngày chỉ đưa bảng tuyển chọn có cùng phép đo; V8/Brier không nhập chung bảng V.

### C5 Phụ lục D Tái lập và mô hình đã lưu

Ánh xạ TriG-LDA với tên cấu hình mã; phiên bản môi trường; lệnh kiểm tra; nguồn dữ liệu/cache; nơi lưu encoder/Θ/Φ; ví dụ nạp mô hình và suy luận. Dẫn `graph_topic_duration_study/README.md` và manifest xuất. Nêu phụ thuộc workspace, đầu vào ma trận đã chuẩn bị, dùng labels_ cho train và transform cho query.

### C6 Phụ lục E Các hướng đã khảo sát nhưng không chọn làm lõi

Tóm tắt có chọn lọc LSA, LP-Mine, adaptive DTW, V8 và lịch sử chuyển vùng: câu hỏi đã thử, kết quả và lý do không đưa vào phương pháp chính. Mục đích giải thích quyết định nghiên cứu; không biến phụ lục thành nơi liệt kê mọi file hoặc khoe tổng số lượt chạy không cùng mục tiêu.

## D Danh mục hình bảng và thuật toán dự kiến

| Loại | Số dự kiến | Nội dung và nguồn chuẩn bị |
|---|---|---|
| Hình | 1.1 | Kịch bản robot phân nhóm clip trong bếp; vẽ mới, ghi minh họa |
| Bảng | 1.1 | Có giám sát, tự giám sát, không giám sát theo cùng khía cạnh |
| Bảng | 2.1 | Sáu nghiên cứu chính 2021–2025 và cập nhật 2026 tùy chọn |
| Bảng | 2.2 | Duckworth, LP-Mine, Rashidi và lý do chọn nền tảng |
| Bảng | 2.3 | Thành phần kế thừa, bổ sung, kiểm chứng và giới hạn tính mới |
| Hình | 3.1 | Hai nhánh counts/graph và luồng train/query, vẽ mới theo mã |
| Bảng | 3.1 | Ký hiệu, kích thước, miền giá trị |
| Hình | 3.2 | Midpoint, overlap và độ dài khoảng bao; ví dụ nhỏ |
| Hình | 3.3 | Quan hệ đồ thị và phân phối chủ đề; không đồng nhất graphlet với graph clip |
| Algorithm | 3.1 | Huấn luyện TriG-LDA và điều kiện dừng |
| Algorithm | 3.2 | Suy luận clip mới, không cạnh query–query |
| Bảng | 4.1 | Môi trường và phiên bản có nguồn ghi nhận |
| Bảng | 4.2 | Tham số/ngân sách của từng bộ học |
| Bảng và hình | 4.3 và 4.1 | Phân bố clip/lớp/ngày, cohort và các fold |
| Hình | 4.2 | Trace mục tiêu, cờ hội tụ và đầu ra Θ/Φ |
| Bảng | 4.4 | So cùng 5 seed với Gibbs nguồn, Spectral và PAM |
| Bảng | 4.5 | Ablation ghép cặp, ΔV và khoảng bất định |
| Bảng và hình | 4.6 và 4.3 | Kiểm tra 10 seed và đường V theo ngày; báo cáo 17 |
| Hình | 4.4 | Phân bố hai hành vi in theo topic ngày 08/04 |
| Bảng và hình | 4.7 và 4.5 | m=1…8, độ nhạy ranh giới; ghi rõ là Spectral, báo cáo 13 |
| Bảng | 4.8 | Nested, số tối ưu thực, hội tụ và kiểm chứng |
| Bảng | 5.1 | RQ → kết quả → giới hạn; gọn, không lặp mọi số |

Các số là dự kiến biên tập; khi gộp/tách bảng phải cập nhật danh mục và dẫn chiếu. Chưa cần vẽ đủ các hình của toàn văn để duyệt bộ khung này.

## E Các điểm đề nghị duyệt trước khi viết toàn văn

1. Dùng tên đề tài ở A1 nếu phù hợp tên đăng ký; tên phương pháp TriG-LDA dùng xuyên suốt cho đúng bản MAP có đồ thị.
2. Giữ trọng tâm LDA + thời gian theo yêu cầu; Spectral/PAM là đối chứng mạnh, không đổi nhãn phương pháp để lấy điểm cao nhất.
3. Duy trì Duckworth 2017 làm baseline đã tái lập, đồng thời có khảo sát 2021–2026. Nếu giảng viên yêu cầu bắt buộc một baseline thực nghiệm 202x, cần một đợt tái lập bổ sung; hiện chưa có bằng chứng để viết là đã làm.
4. Chốt phạm vi clip ngoại tuyến và leave-one-day-out; scenario là định hướng dịch vụ, không phải chứng nhận robot đã triển khai.
5. Công bố cả nested, hội tụ và kết quả âm; không loại PAM hoặc ngày 08/04 để làm đẹp câu chuyện.

Sau khi các điểm này được duyệt, thứ tự viết hợp lý là Chương 3 → Chương 4 → Chương 2 → Chương 1 → Chương 5 → tóm tắt. Các mục trên đã xác định nội dung cần viết; chưa có yêu cầu viết toàn bộ chương ngay ở giai đoạn này.
