# Khung báo cáo khóa luận · 48 slide

**Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người**

Bản hướng dẫn triển khai dựa trên Pre_final.docx. Thời lượng dự kiến 50 phút 25 giây, chưa kể thảo luận.

| Dải slide | Phần | Thời lượng |
|---|---|---:|
| 1–2 | Mở đầu | 0 phút 55 giây |
| 3–8 | Chương 1 · Bài toán nhà thông minh | 6 phút |
| 9–23 | Chương 2 · Các nghiên cứu liên quan | 15 phút 10 giây |
| 24–35 | Chương 3 · Phương pháp đề xuất | 14 phút 20 giây |
| 36–45 | Chương 4 · Thực nghiệm | 11 phút 30 giây |
| 46–48 | Chương 5 · Kết luận | 2 phút 30 giây |

Tình huống gia đình thay đổi lịch làm việc là ví dụ minh họa cho động cơ ở mục 1.1. Khi triển khai, trở lại tình huống này ở phần thảo luận để phân biệt chất lượng phát hiện nhóm hành vi với lợi ích người dùng mong đợi. Các số mục, bảng, hình và tài liệu tham khảo bên dưới theo bản khóa luận cuối.

## Mở đầu · Slide 1–2

### 01. Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người

- **Nội dung.** Mở bằng lợi ích mà người ở mong đợi: ngôi nhà tự lo những thao tác lặp lại, kể cả khi nếp sống thay đổi.
- **Trình bày.** Dùng tên đề tài chính thức trên bìa. Dẫn vào một thay đổi quen thuộc trong đời sống gia đình.
- **Căn cứ.** Bìa, §1.1.1.
- **Thời lượng.** 20 giây.

### 02. Lộ trình báo cáo

- **Nội dung.** Vì sao phải cài lại thiết bị? Hệ thống có thể học gì từ sinh hoạt hằng ngày? Các nghiên cứu đã trả lời phần nào và khóa luận kiểm chứng phần nào?
- **Trình bày.** Mục lục năm chương. Giới thiệu chương phương pháp bằng câu hỏi nghiên cứu.
- **Căn cứ.** §1.3.
- **Thời lượng.** 35 giây.

## Chương 1 · Bài toán nhà thông minh · Slide 3–8

### 03. Khi sự tiện lợi phụ thuộc vào một lịch cài sẵn

- **Nội dung.** Lấy ví dụ giả định: trước đây cả nhà đi làm buổi sáng. Một lịch tự động tắt đèn và điều hòa sau khi mọi người ra khỏi nhà giúp họ bớt hai thao tác mỗi ngày.
- **Trình bày.** Vẽ một buổi sáng theo hai bước: gia đình rời nhà → thiết bị tự tắt theo lịch đã đặt. Ghi “tình huống minh họa”.
- **Căn cứ.** §1.1.1, §1.1.4 · ví dụ minh họa cho báo cáo.
- **Thời lượng.** 55 giây.

### 04. Lịch làm việc thay đổi, ngôi nhà vẫn chạy theo lịch cũ

- **Nội dung.** Một thành viên chuyển sang làm việc tại nhà vài ngày mỗi tuần. Đến giờ cũ, đèn và điều hòa tắt khi người đó vẫn đang làm việc. Họ phải bật lại thiết bị hoặc sửa lịch cho từng ngày.
- **Trình bày.** Đặt hai ngày cạnh nhau: ngày đến cơ quan và ngày làm tại nhà. Cùng một cấu hình, hai nhu cầu khác nhau.
- **Căn cứ.** §1.1.1, §1.1.4 · tiếp nối ví dụ ở slide 3.
- **Thời lượng.** 60 giây.

### 05. Công sức duy trì các quy tắc rơi vào người dùng

- **Nội dung.** Lần theo các việc phải làm khi lịch tiếp tục thay đổi: phát hiện luật nào gây bất tiện, sửa điều kiện và xử lý ngày ngoại lệ. Điều cần giải quyết là sự phụ thuộc vào người ở để khai báo từng thay đổi.
- **Trình bày.** Minh họa một quy tắc ban đầu và hai lần sửa. Phân biệt công sức cài lần đầu với công sức duy trì về sau.
- **Căn cứ.** §1.1.1, §1.1.4.
- **Thời lượng.** 55 giây.

### 06. Ngôi nhà cần học được gì để bớt phải cài lại?

- **Nội dung.** Từ tình huống trên, đặt yêu cầu cho dịch vụ: nhận ra kiểu sinh hoạt đang lặp lại, nhận biết khi kiểu mới xuất hiện và dùng hiểu biết đó để điều chỉnh cách phục vụ. Đích ứng dụng là tự động thích nghi, giảm dần việc cấu hình thủ công.
- **Trình bày.** Vẽ chuỗi chức năng mong muốn: học thói quen → cập nhật khi hoàn cảnh đổi → điều chỉnh thiết bị. Ghi rõ đây là mục tiêu của dịch vụ.
- **Căn cứ.** §1.1.1–1.1.4 · yêu cầu ứng dụng.
- **Thời lượng.** 60 giây.

### 07. Vì sao chọn hướng tự học không giám sát?

- **Nội dung.** Nếu mỗi nếp sinh hoạt mới đều cần người ở đặt tên và cung cấp ví dụ đã gán nhãn, công việc bảo trì lại quay về phía họ. Học không giám sát cho phép tìm các kiểu hành vi lặp lại từ những quan sát tương đồng.
- **Trình bày.** So sánh hai cách tiếp nhận một thói quen mới: chuẩn bị nhãn để nhận dạng, hoặc khám phá nhóm rồi xem xét ý nghĩa. Dựa vào Bảng 1.1.
- **Căn cứ.** §1.1.4, Bảng 1.1.
- **Thời lượng.** 65 giây.

### 08. Phần nào của bài toán được giải trong khóa luận?

- **Nội dung.** Khoanh bước nền tảng: từ dữ liệu chưa gán nhãn hành vi, có thể tự tìm được các nhóm phản ánh những hoạt động tương đồng đến mức nào? Khả năng tự cập nhật và chọn cấu hình phù hợp là những bước tiếp theo để tiến tới vận hành hoàn toàn tự động.
- **Trình bày.** Dùng lại chuỗi ở slide 6. Tô đậm bước học nhóm mà khóa luận đánh giá; giữ các bước còn lại ở mức mục tiêu ứng dụng.
- **Căn cứ.** §1.1.4, §1.2.1–1.2.4.
- **Thời lượng.** 65 giây.

## Chương 2 · Các nghiên cứu liên quan · Slide 9–23

### 09. Các công trình giải những phần nào của bài toán?

- **Nội dung.** Giới thiệu ba vấn đề để đọc tài liệu: học khi hoạt động mới xuất hiện, tìm đặc trưng có ích từ dữ liệu chưa gán nhãn, và phát hiện cấu trúc trong một hoạt động. Phân biệt đầu ra nhận dạng, phân đoạn và phân nhóm.
- **Trình bày.** Bản đồ sáu công trình theo câu hỏi chúng trả lời. Dùng cùng ba điểm để so sánh từng bài: cơ chế, lợi ích và giới hạn.
- **Căn cứ.** §2.1–2.2, Bảng 2.1–2.2.
- **Thời lượng.** 55 giây.

### 10. Chua và cộng sự: học dần khi sinh hoạt thay đổi

- **Nội dung.** Mô hình khớp từng phần kết hợp ngữ cảnh thời gian, địa điểm và hoạt động. Việc cập nhật khi có quan sát mới trực tiếp đáp ứng nhu cầu thích nghi. Cách làm phụ thuộc loại cảm biến và thông tin hoạt động có trong thiết lập nghiên cứu.
- **Trình bày.** Dùng ví dụ một thói quen mới xuất hiện để giải thích “học tăng dần”. Làm rõ cơ chế cập nhật và thông tin phương pháp cần.
- **Căn cứ.** §2.2.6, Chua và cộng sự [2].
- **Thời lượng.** 60 giây.

### 11. ActCLR: học từ phần chuyển động giàu thông tin

- **Nội dung.** ActCLR tập trung vào những khớp và thời điểm thể hiện động tác rõ nhất để học biểu diễn tương phản. Ưu điểm là khai thác chuỗi tư thế chưa gán nhãn. Hai động tác tay giống nhau nhưng hướng đến hai đồ vật khác nhau vẫn có thể khó phân biệt.
- **Trình bày.** Minh họa hai lần đưa tay. Dùng ví dụ để chỉ ra tín hiệu mà tư thế cung cấp và vai trò của ngữ cảnh vật thể.
- **Căn cứ.** §2.2.5, Lin và cộng sự [7].
- **Thời lượng.** 55 giây.

### 12. TW-FINCH: nhóm các khung hình lân cận

- **Nội dung.** Phương pháp nối các khung hình gần nhau cả về đặc trưng lẫn vị trí trong chuỗi rồi gom nhóm theo phân cấp. Có thể khai thác cấu trúc thời gian trực tiếp; ở ranh giới thao tác, hai khung hình sát nhau vẫn có thể thuộc hai hoạt động khác nhau.
- **Trình bày.** Sơ đồ một chuỗi ngắn với một ranh giới. Đánh dấu một cạnh hữu ích và một cạnh có nguy cơ nối nhầm.
- **Căn cứ.** §2.2.1, Sarfraz và cộng sự [3].
- **Thời lượng.** 60 giây.

### 13. Kumar và cộng sự: học biểu diễn cùng với phân cụm

- **Nội dung.** Đặc trưng hiện tại sinh nhãn giả có ràng buộc thời gian; nhãn giả hướng dẫn cập nhật đặc trưng. Vòng lặp giúp biểu diễn thích ứng với nhiệm vụ phân nhóm, đồng thời có thể củng cố một phép gán sai ban đầu.
- **Trình bày.** Vẽ một vòng cập nhật. Phân biệt cập nhật theo lô nhỏ khi huấn luyện với việc duy trì dịch vụ khi nếp sống đổi.
- **Căn cứ.** §2.2.2, Kumar và cộng sự [4].
- **Thời lượng.** 60 giây.

### 14. ASOT: cho phép các thao tác có thời lượng khác nhau

- **Nội dung.** ASOT dùng vận tải tối ưu không cân bằng để gán khung hình cho hành động. Cách gán linh hoạt khi các hành động có tỷ trọng khác nhau. Kết quả vẫn phụ thuộc đặc trưng đầu vào và giả định nhất quán theo thời gian.
- **Trình bày.** So sánh một thao tác diễn ra ngắn với một thao tác kéo dài. Chỉ ra vì sao ép hai thao tác có tỷ trọng bằng nhau sẽ bất lợi.
- **Căn cứ.** §2.2.3, Xu và Gould [5].
- **Thời lượng.** 55 giây.

### 15. CLOT: kết hợp bằng chứng ở mức khung hình và mức đoạn

- **Nội dung.** CLOT dùng vận tải tối ưu và một vòng học liên kết biểu diễn khung hình với đoạn. Ngữ cảnh rộng hơn có thể giúp tinh chỉnh phép gán cục bộ; sai lệch của đoạn ước lượng cũng có thể lan qua các vòng học.
- **Trình bày.** Vẽ hai mức quan sát và một lượt phản hồi. Nêu rõ đầu ra được nghiên cứu là phân đoạn hành vi.
- **Căn cứ.** §2.2.4, Bueno-Benito và Dimiccoli [6].
- **Thời lượng.** 55 giây.

### 16. Tiêu chí lựa chọn cho bài toán của khóa luận

- **Nội dung.** Đặt sáu công trình cạnh nhau. Học tăng dần giải quyết việc cập nhật; học biểu diễn và phân đoạn giúp phát hiện cấu trúc. Với mục tiêu khám phá hành vi, khóa luận còn cần cách mô tả tương tác đủ cụ thể để người xem hiểu vì sao các quan sát được gom lại.
- **Trình bày.** Bảng sáu hàng với cơ chế, ưu điểm và giới hạn. Kết bằng tiêu chí ghép chuyển động với vật thể và khả năng truy về ví dụ đại diện.
- **Căn cứ.** §2.2.7, Bảng 2.2, §1.2.1.
- **Thời lượng.** 70 giây.

### 17. Duckworth: một hướng học hoạt động qua tương tác

- **Nội dung.** Giới thiệu câu hỏi của Duckworth: có thể tìm các kiểu hoạt động bằng cách học những mẫu quan hệ thường xuất hiện cùng nhau hay không? Đây là phương án đáng khảo sát vì nó nối việc gom hoạt động với việc giải thích nhóm bằng các tương tác cụ thể.
- **Trình bày.** Đặt tiêu chí ở slide 16 cạnh ý tưởng của công trình: mô tả quan hệ, học mẫu chung, truy lại các tương tác tiêu biểu.
- **Căn cứ.** §1.1.5, §2.3, Duckworth [1].
- **Thời lượng.** 65 giây.

### 18. Biểu diễn một tương tác bằng quan hệ định tính

- **Nội dung.** Theo ví dụ bàn tay tiến gần rồi rời một đồ vật. Giải nghĩa quan hệ không gian định tính (QSR), cách nhóm các quan hệ ổn định và cách mô tả quan hệ giữa chúng bằng một đồ thị con, gọi là graphlet.
- **Trình bày.** Dùng một hình minh họa xuyên suốt: động tác → quan hệ → graphlet. Giới thiệu thuật ngữ tại nơi người nghe cần dùng.
- **Căn cứ.** §2.3.1, Thuật toán 2.1.
- **Thời lượng.** 65 giây.

### 19. Từ các mẫu quan hệ đến bảng đếm

- **Nội dung.** Giải thích graphword là định danh của một mẫu graphlet. Khi cùng một mẫu xuất hiện nhiều lần trong một hoạt động, cộng các lần đó vào cùng một cột. Bảng đếm cho biết mẫu nào thường gặp.
- **Trình bày.** Một ví dụ có ba mẫu A, B, C và một hàng số đếm. Liên hệ hoạt động với tài liệu, mẫu quan hệ với từ.
- **Căn cứ.** §2.3.1–2.3.2, (2.1).
- **Thời lượng.** 55 giây.

### 20. Mô hình chủ đề học được gì từ các số đếm?

- **Nội dung.** Trình bày LDA qua hai câu hỏi: mỗi đoạn hoạt động chứa các chủ đề với tỷ lệ nào, và mỗi chủ đề gắn với những mẫu quan hệ nào? Giải thích trực giác một lượt lấy mẫu Gibbs theo số đếm hiện có.
- **Trình bày.** Hai bảng minh họa đoạn–chủ đề và chủ đề–từ. Dùng một hàng của mỗi bảng để chỉ cách diễn giải kết quả.
- **Căn cứ.** §2.3.2–2.3.3, Thuật toán 2.1.
- **Thời lượng.** 70 giây.

### 21. Điều gì khiến phương án của Duckworth hứa hẹn?

- **Nội dung.** Trở lại tiêu chí lựa chọn. Từ một nhóm, người xem có thể tra mẫu quan hệ nổi bật và xem hoạt động đại diện. Đây là lý do kế thừa biểu diễn tương tác. Ý nghĩa của chủ đề vẫn cần được kiểm tra từ các ví dụ.
- **Trình bày.** Minh họa đường truy từ chủ đề → mẫu quan hệ → hoạt động tiêu biểu. Nêu rõ đâu là thông tin do mô hình học được.
- **Căn cứ.** §2.3.4, §2.4.
- **Thời lượng.** 55 giây.

### 22. Hai clip có cùng số đếm nhưng khác diễn biến

- **Nội dung.** Đặt A–A–B–B và B–B–A–A trên hai trục thời gian. Đếm cả clip để thấy hai histogram giống nhau. Phân biệt thứ tự cục bộ bên trong graphlet với vị trí của graphlet trong toàn bộ hoạt động.
- **Trình bày.** Dùng ví dụ giả định có chú thích, giữ nguyên số lần xuất hiện của A và B; chỉ hoán đổi vị trí.
- **Căn cứ.** §2.3.4, §2.4.1.
- **Thời lượng.** 65 giây.

### 23. Hai câu hỏi kỹ thuật còn mở

- **Nội dung.** Nếu giữ vị trí tương đối của mỗi lần xuất hiện, các clip có phân nhóm tốt hơn không? Khi hai clip có mẫu tương tác gần nhau, quan hệ láng giềng giúp học nhóm đến mức nào? Nêu cả rủi ro đặc trưng thưa và liên kết nhầm.
- **Trình bày.** Ghép từng câu hỏi với bằng chứng cần có: khảo sát số đoạn và khảo sát tác động của đồ thị. Đây là điểm chuyển sang chương 3.
- **Căn cứ.** §2.4.1–2.5.
- **Thời lượng.** 65 giây.

## Chương 3 · Phương pháp đề xuất · Slide 24–35

### 24. Hai cải tiến của khóa luận trên biểu diễn của Duckworth

- **Nội dung.** Giới thiệu TSSC là phương pháp chính, giữ vị trí tương đối của graphword và phân cụm trên đồ thị tương đồng. TriG-LDA là mở rộng chủ đề, kết hợp số đếm ghép với điều chuẩn đồ thị. Nối mỗi lựa chọn với câu hỏi vừa đặt ra ở slide 23.
- **Trình bày.** Dùng Hình 3.1 để tách phần kế thừa, phần cải tiến và đầu ra của từng nhánh. Từ đây mới chuyển sang dữ liệu hiện thực hóa phương pháp.
- **Căn cứ.** §1.2.4, §2.4.3, §3.1, Hình 3.1.
- **Thời lượng.** 80 giây.

### 25. Đầu vào thực tế của hai nhánh phương pháp

- **Nội dung.** Lúc này mới giới thiệu bộ dữ liệu Leeds, robot mang cảm biến RGB-D và thông tin tư thế, vật thể trong clip đã có ranh giới. Theo một lần xuất hiện graphword gồm mã từ, thời điểm đầu và cuối. Phân biệt bộ lọc theo từ và bộ lọc theo cặp từ–đoạn.
- **Trình bày.** Sơ đồ nguồn dữ liệu → một clip → một lần xuất hiện. Ghi rõ số nhóm được cung cấp trước; dành thống kê toàn bộ dữ liệu cho chương 4.
- **Căn cứ.** §1.2.1–1.2.3, §3.2, §4.2.
- **Thời lượng.** 75 giây.

### 26. Ví dụ TSSC gán ba lần xuất hiện vào ba đoạn

- **Nội dung.** Theo từng dòng Bảng 3.2 của clip dài 12 bước. Tính trung điểm tương đối, xác định đoạn của A, B, C rồi đọc hàng số đếm thu được.
- **Trình bày.** Trục thời gian đầu–giữa–cuối có đủ khoảng xuất hiện, đặc biệt là A kéo dài qua ranh giới nhưng được gán theo trung điểm.
- **Căn cứ.** §3.3.1, Bảng 3.2, Hình 3.2.
- **Thời lượng.** 75 giây.

### 27. Tạo đặc trưng TF-IDF theo đoạn trong mã nguồn

- **Nội dung.** Lần theo memberships, phase_row và Encoder. Chỉ ra nơi tạo cột từ–đoạn, tính IDF và chuẩn hóa L2; giải thích vì sao một từ phổ biến ở nhiều clip có trọng số nhỏ.
- **Trình bày.** Một hàng đặc trưng đặt cạnh đoạn mã ngắn trong final_temporal_study/core.py. Dùng lại ví dụ ở slide 26.
- **Căn cứ.** §3.3.1–3.3.2, (3.5), final_temporal_study/core.py.
- **Thời lượng.** 75 giây.

### 28. TSSC xác định láng giềng của một clip

- **Nội dung.** Từ hàng đặc trưng, chuyển sang khoảng cách giữa các clip. Giải thích bán kính cục bộ, cách lập cạnh đối xứng và trọng số cạnh ở những vùng có mật độ khác nhau.
- **Trình bày.** Một đồ thị nhỏ với hai vùng mật độ; ghi rõ đỉnh là clip và độ đậm của cạnh biểu thị mức tương đồng.
- **Căn cứ.** §3.3.2, (3.6)–(3.8).
- **Thời lượng.** 70 giây.

### 29. Từ đồ thị đến mã cụm và lời gọi trong chương trình

- **Nội dung.** Đi từ ma trận kề đến Laplacian chuẩn hóa, tọa độ phổ và K-means. Đối chiếu ba bước với spectral_geometry, graph và cluster để thấy nơi truyền ma trận tương đồng và K.
- **Trình bày.** Sơ đồ kèm trích mã. Chú thích tọa độ Y theo bậc đỉnh ở (3.9) và tách số khởi tạo K-means khỏi số lần chạy đánh giá.
- **Căn cứ.** §3.3.3, Thuật toán 3.1, final_temporal_study/core.py, v7_pre2018_validation/pipeline.py.
- **Thời lượng.** 85 giây.

### 30. Vì sao bổ sung nhánh chủ đề TriG-LDA?

- **Nội dung.** Quay lại nhu cầu xem mẫu đại diện. Mã cụm của TSSC cho biết clip thuộc nhóm nào; hai phân phối của nhánh chủ đề còn cho biết một clip pha trộn những chủ đề nào và từ nào nổi bật trong mỗi chủ đề.
- **Trình bày.** Hai đầu ra dùng chung một clip minh họa. Chỉ cách người xem có thể đối chiếu graphword với đoạn quan sát để diễn giải.
- **Căn cứ.** §3.4.1, §3.6.
- **Thời lượng.** 65 giây.

### 31. Số đếm ghép và điều chuẩn đồ thị

- **Nội dung.** Theo một graphword vào khối đếm toàn clip và đúng một trong ba khối thời gian. Trong mục tiêu MAP, giải thích vì sao hai clip nối mạnh chịu phạt khi có phân phối chủ đề khác nhau.
- **Trình bày.** Đặt sơ đồ bốn khối đếm cạnh một cặp đỉnh. Tách bằng chú thích số đếm nguyên ở đây với TF-IDF của TSSC.
- **Căn cứ.** §3.4.1, (3.10)–(3.13), Hình 3.2.
- **Thời lượng.** 75 giây.

### 32. Một vòng ước lượng và cập nhật hàng theo chia đôi

- **Nội dung.** Theo bước kỳ vọng phân bổ số đếm, cập nhật phân phối chủ đề–từ rồi cập nhật từng hàng clip–chủ đề. Giải thích lý do phải giữ tổng xác suất của hàng bằng một.
- **Trình bày.** Rút Thuật toán 3.2–3.3 thành vòng lặp; đánh dấu nơi chia đôi và nơi kiểm tra điều kiện dừng.
- **Căn cứ.** §3.4.2–3.4.3, Thuật toán 3.2–3.3.
- **Thời lượng.** 85 giây.

### 33. Mã nguồn nối các bước tối ưu như thế nào?

- **Nội dung.** Theo fit_map đến expectations, graph_theta, quadratic_row và objective. Tại mỗi bước, chỉ rõ đại lượng đầu vào, ma trận được cập nhật và thông tin được lưu để theo dõi quá trình học.
- **Trình bày.** Trích lời gọi hàm trong graph_topic_duration_study/gt_core.py và đặt cạnh vòng lặp của slide 32.
- **Căn cứ.** §3.4–3.5, graph_topic_duration_study/gt_core.py.
- **Thời lượng.** 65 giây.

### 34. Chi phí và điều kiện hội tụ

- **Nội dung.** Phân biệt chi phí tạo khoảng cách theo cặp, phân rã phổ và cập nhật MAP. Nêu điều kiện để mục tiêu không giảm và ý nghĩa của việc một lượt chạy đạt ngưỡng dừng.
- **Trình bày.** Bảng “bước tính / yếu tố chi phối / dấu hiệu cần theo dõi”, dẫn lại ký hiệu ở Bảng 3.1.
- **Căn cứ.** §3.5, (3.18).
- **Thời lượng.** 60 giây.

### 35. Từ lựa chọn thiết kế đến phép kiểm chứng

- **Nội dung.** Ghép ba lựa chọn với ba phép thử: vị trí thời gian với số phân đoạn, phương pháp chính với đối chứng cùng giao thức, điều chuẩn chủ đề với bóc tách thành phần. Mỗi hàng chỉ cần một câu hỏi định lượng.
- **Trình bày.** Bảng ba hàng nối chương phương pháp và chương thực nghiệm. Để phần số liệu cho các slide sau.
- **Căn cứ.** §3.6, §4.4.
- **Thời lượng.** 50 giây.

## Chương 4 · Thực nghiệm · Slide 36–45

### 36. Thiết lập tái lập thí nghiệm

- **Nội dung.** Giới thiệu cấu hình máy, môi trường phần mềm và các tham số cần để tái lập. Phân biệt 20 khởi tạo nội bộ của K-means với năm seed dùng để đánh giá ổn định.
- **Trình bày.** Rút Bảng 4.1–4.2 theo ba nhóm “máy chạy / phân cụm / mô hình chủ đề”.
- **Căn cứ.** §4.1, Bảng 4.1–4.2.
- **Thời lượng.** 55 giây.

### 37. Bộ dữ liệu Leeds và đơn vị đánh giá

- **Nội dung.** Theo luồng từ 210 bản ghi qua năm đợt đến 493 clip. Dùng phân bố 11 lớp để thấy mức độ chênh lệch số mẫu, rồi giải thích thời điểm nhãn lớp được dùng để chấm.
- **Trình bày.** Hình 4.1 hoặc biểu đồ từ Phụ lục A. Giữ đơn vị số clip và dùng tên lớp trong bản cuối.
- **Căn cứ.** §4.2.1, Hình 4.1, Phụ lục A.
- **Thời lượng.** 65 giây.

### 38. Từ quan sát thực đến ma trận đầu vào

- **Nội dung.** Đặt 14 tâm vật thể học tự động vào bước tạo ngữ cảnh. Đối chiếu các kích thước thật, đặc biệt từ vựng giữ lại và 11.500 chiều đếm ghép của nhánh chủ đề.
- **Trình bày.** Chuyển Bảng 4.3 thành sơ đồ kích thước theo nhánh, giải nghĩa từng con số một lần.
- **Căn cứ.** §4.2.2, Bảng 4.3.
- **Thời lượng.** 60 giây.

### 39. Đánh giá toàn tập và ý nghĩa của các chỉ số

- **Nội dung.** Trình bày K = 11, ranh giới clip được cung cấp và việc học nhóm trên toàn tập. Dùng ví dụ cụm trộn lớp và lớp chia nhiều cụm để giải thích homogeneity, completeness và V; bổ sung vai trò của ARI, AMI.
- **Trình bày.** Hai bảng lớp–cụm nhỏ và ranh giới giữa bước học với bước đánh giá. Ghi rõ cấu hình được đối chiếu trên cùng tập quan sát.
- **Căn cứ.** §4.1.2, §4.3.1.
- **Thời lượng.** 75 giây.

### 40. Số đoạn nào giữ được thông tin hữu ích?

- **Nội dung.** Trả lời câu hỏi ở slide 22 bằng khảo sát từ một đến tám đoạn trong cùng nhánh phổ. So một đoạn với ba đoạn, rồi đọc các cấu hình chia nhỏ hơn để thảo luận sự đánh đổi với độ thưa.
- **Trình bày.** Dùng Hình 4.2 và Bảng 4.4. Đánh dấu V = 0,68112 ở một đoạn và 0,71271 ở ba đoạn.
- **Căn cứ.** §4.4.1, Bảng 4.4, Hình 4.2.
- **Thời lượng.** 75 giây.

### 41. Đối chứng trên cùng 493 clip

- **Nội dung.** So TSSC, TriG-LDA và Gibbs LDA tái lập bằng Bảng 4.6. Đọc chênh lệch V giữa TSSC và Gibbs, rồi đối chiếu completeness để giải thích đầu ra của nhánh chủ đề.
- **Trình bày.** Bảng đối chứng cùng giao thức là hình chính. Nếu cần nhắc mốc tài liệu 0,63, chỉ ghi trong ghi chú: 487 clip qua ngưỡng chấp nhận; dẫn Bảng 4.7.
- **Căn cứ.** §4.4.2, Bảng 4.6–4.7, Hình 4.4.
- **Thời lượng.** 85 giây.

### 42. Thành phần nào làm thay đổi kết quả của TriG-LDA?

- **Nội dung.** Chọn các cặp cấu hình trong Bảng 4.5 sao cho chỉ thay một yếu tố: biểu diễn, khởi tạo hoặc mức điều chuẩn. Đọc trường hợp điều chuẩn quá mạnh cùng với tác dụng ở giá trị vừa phải.
- **Trình bày.** Ba cặp so sánh có ghi phần giữ cố định. Dẫn Phụ lục B để người nghe tra các cấu hình còn lại.
- **Căn cứ.** §4.4.1, Bảng 4.5, Bảng B.1.
- **Thời lượng.** 75 giây.

### 43. Độ ổn định và kiểm tra lại kết quả trong mã

- **Nội dung.** Đọc quỹ đạo MAP qua Hình 4.3 và tình trạng dừng qua năm seed. Minh họa riêng cách kiểm tra một điểm trên đường số đoạn bằng m và full_v trong tệp kết quả.
- **Trình bày.** Hai phần nhỏ: dấu dừng trên đường MAP và một dòng CSV của khảo sát số đoạn. Nêu chế độ đọc kết quả đã lưu của CHAY_THUC_NGHIEM.py.
- **Căn cứ.** §4.3.2, §4.4.1, Hình 4.3, Bảng B.2, thesis_protocol/runner.py.
- **Thời lượng.** 75 giây.

### 44. Kết quả giúp gì cho mục tiêu giảm cấu hình thủ công?

- **Nội dung.** Quay lại gia đình ở slide 4. Kết quả toàn tập cho thấy bước học có thể tổ chức quan sát thành nhóm mà không cần nhãn hành vi của từng mẫu. Để ngôi nhà tự sửa lịch thiết bị còn cần phát hiện thay đổi và suy ra cách phục vụ phù hợp.
- **Trình bày.** Dùng lại chuỗi ở slide 6. Gắn kết quả thực nghiệm vào bước học nhóm, đặt hai chức năng còn lại vào phần cần kiểm chứng. Không suy ra số lần cài lại đã giảm từ V-measure.
- **Căn cứ.** §1.1.4, §1.2.3, §4.5–4.6.
- **Thời lượng.** 65 giây.

### 45. Những thay đổi môi trường nào còn cần kiểm chứng?

- **Nội dung.** Phân tích hệ quả của ba điều kiện: dữ liệu trong cùng một không gian, clip đã cắt, K có trước. Nêu phép thử còn thiếu để biết hệ thống có duy trì chất lượng khi đổi người, cách bố trí hoặc thói quen hay không.
- **Trình bày.** Bảng “điều kiện hiện tại / kết luận có thể rút ra / câu hỏi khi môi trường thay đổi”.
- **Căn cứ.** §1.2.3, §4.5–4.6.
- **Thời lượng.** 60 giây.

## Chương 5 · Kết luận · Slide 46–48

### 46. Đóng góp đối với bài toán tự học hành vi

- **Nội dung.** Khép lại câu hỏi mở đầu: để nhà tự thích nghi, trước hết phải học được những kiểu hành vi lặp lại. Tóm tắt cách khóa luận giữ ngữ cảnh tương tác, bổ sung thông tin cho phân nhóm và kiểm tra trên dữ liệu quan sát.
- **Trình bày.** Nối nhu cầu của người ở với hai đóng góp và bằng chứng ở chương 4. Giữ kết luận trong phạm vi học nhóm ngoại tuyến.
- **Căn cứ.** §5.1, §4.5.
- **Thời lượng.** 60 giây.

### 47. Bốn hướng phát triển xuất phát từ giới hạn hiện tại

- **Nội dung.** Gắn mỗi hướng ở chương 5 với một câu hỏi còn mở: đổi không gian/người, xác định ranh giới theo chuyển tiếp, chọn K, kiểm chứng graphword nổi bật bằng clip đại diện.
- **Trình bày.** Bốn hàng “giới hạn / nghiên cứu tiếp theo”. Làm rõ hướng nào giúp kiểm tra khả năng thích nghi khi dữ liệu thay đổi.
- **Căn cứ.** §5.2.
- **Thời lượng.** 65 giây.

### 48. Trao đổi về bước tiếp theo hướng tới nhà tự thích nghi

- **Nội dung.** Nếu một gia đình đổi lịch sinh hoạt, làm sao kiểm tra hệ thống đã nhận ra thói quen mới? Ngoài chất lượng phân nhóm, cần quan sát gì để biết người dùng thực sự phải cài lại thiết bị ít hơn?
- **Trình bày.** Hai câu hỏi thảo luận cho phần phát triển ứng dụng. Dẫn lại tình huống ban đầu và giới hạn kiểm chứng ở slide 45.
- **Căn cứ.** §1.1.4, §4.5, §5.2 · câu hỏi thảo luận.
- **Thời lượng.** 25 giây.
