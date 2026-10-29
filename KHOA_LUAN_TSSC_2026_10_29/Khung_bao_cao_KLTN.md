# Khung báo cáo khóa luận · 46 slide

**Đề tài:** Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người  
**Người nghe:** Giảng viên hướng dẫn trong buổi báo cáo chi tiết.  
**Thời lượng đề xuất:** 49:05 trình bày, cộng 10–15 phút trao đổi. Thời gian từng slide là mốc tập nói.  
**Nguồn chính:** `Pre_final.docx` trong cùng thư mục. Ký hiệu § dưới đây chỉ mục trong bản này. Các tệp mã chỉ dùng để minh họa cách hiện thực phương pháp.

## Phân bổ nội dung

| Phần | Slide | Thời lượng | Câu hỏi người nghe cần trả lời được |
|---|---|---:|---|
| Mở đầu | 1–2 | 1:00 | Khóa luận nghiên cứu điều gì? |
| Chương 1 · Bài toán | 3–7 | 5:00 | Vì sao cần gom nhóm các clip hành vi? |
| Chương 2 · Cơ sở nghiên cứu | 8–14 | 7:10 | Phương pháp cơ sở giữ và bỏ qua thông tin nào? |
| Chương 3 · Phương pháp | 15–30 | 18:25 | Làm thế nào một clip trở thành một nhãn cụm hoặc một phân phối chủ đề? |
| Chương 4 · Thực nghiệm | 31–43 | 15:00 | Thiết kế được kiểm chứng bằng phép so nào và có giới hạn gì? |
| Chương 5 · Kết luận | 44–46 | 2:30 | Có thể kết luận gì và nên kiểm chứng tiếp điều gì? |

## Cách dùng khung khi triển khai

Mỗi slide có một việc cần giải thích, một gợi ý hình thức trình bày và một vị trí để tra cứu. Thay chỉ dẫn bằng nội dung đã đối chiếu. Dành lời giải thích dài cho ghi chú người nói. Nếu dựng lại hình, giữ trục, đơn vị, công thức và phạm vi của hình nguồn. Dẫn số tài liệu tham khảo theo bản cuối tại slide dùng nghiên cứu đó.

Dùng mẫu **Operating Review** với nền sáng, chữ xanh đậm, chỉ nhấn màu nhẹ tại vị trí cần đọc. Ưu tiên văn bản, bảng, trục thời gian và sơ đồ sửa được. Dành nhiều diện tích nhất cho hình khi trình bày thuật toán hoặc kết quả.

- **Ranh giới diễn giải.** TSSC ba phân đoạn là phương pháp chính. TriG-LDA là mở rộng chủ đề. Ranh giới clip và K đã biết. Bước học không dùng nhãn hành vi; nhãn được dùng để chấm. Giới hạn kết luận ở phép đánh giá toàn tập.
- **Hai phép so.** Ở slide 37, đối chiếu Bảng 4.6 trên cùng 493 clip. Ở slide 40, trình bày riêng mốc tài liệu Duckworth 0,63 trên 487 clip qua ngưỡng. Gắn 14 tâm vật thể học tự động với dữ liệu của khóa luận. Chỉ nhắc 12 vật thể SOMa khi giải thích điều kiện khác của tài liệu gốc.
- **Mã nguồn.** Các đường dẫn dưới đây tính từ `C:/KLTN/KLTN/`. Khi minh họa, chọn một đoạn ngắn và chỉ đầu vào, đầu ra của hàm. Các bảng, hình và kết quả lấy từ tài liệu cuối.

| Slide | Tệp tra cứu | Điểm cần chỉ trên mã |
|---|---|---|
| 22 | `final_temporal_study/core.py` | `memberships`, `phase_row`, `Encoder.fit`, `Encoder.transform` |
| 23 | `final_temporal_study/core.py`, `v7_pre2018_validation/pipeline.py` | `spectral_geometry`, `graph`, `cluster` |
| 29 | `graph_topic_duration_study/gt_core.py` | `fit_map`, `expectations`, `graph_theta`, `quadratic_row`, `objective` |
| 41 | `CHAY_THUC_NGHIEM.py`, `thesis_protocol/runner.py` | Phân biệt chế độ đọc kết quả đã lưu và chạy mới; chỉ theo nhánh đánh giá toàn tập. |
| 41 | `thesis_protocol/results/replay_20261025_051654_409615/segments_1_to_8.csv` | Đối chiếu hai cột `m`, `full_v` với Bảng 4.4. |

## Mở đầu

### 01. Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người · 0:20

- **Triển khai.** Đặt tên đề tài đúng theo bìa khóa luận. Chừa trống thông tin cá nhân.
- **Trình bày.** Dùng bố cục bìa Operating Review, làm nhạt nền.
- **Tra cứu.** Bìa.

### 02. Lộ trình báo cáo · 0:40

- **Triển khai.** Giới thiệu câu hỏi của từng chương. Dành nhiều thời gian nhất cho cách xây dựng TSSC và cách đọc kết quả toàn tập.
- **Trình bày.** Sơ đồ năm chương, ghi dải slide 3–7, 8–14, 15–30, 31–43 và 44–46.
- **Tra cứu.** Mục lục, §1.3.

## Chương 1 · Bài toán

### 03. Hành vi trong không gian sinh hoạt chung · 1:00

- **Triển khai.** Chọn một tình huống trong bếp theo khóa luận. Chỉ ra quan sát nào về người và vật thể giúp diễn tả hành vi.
- **Trình bày.** Dùng Hình 1.1, ghi rõ đây là kịch bản ứng dụng định hướng.
- **Tra cứu.** §1.1.1–1.1.2, Hình 1.1.

### 04. Vì sao động tác riêng lẻ chưa đủ? · 0:55

- **Triển khai.** Chọn hai khó khăn trong quan sát. Nối từng khó khăn với nhu cầu xét ngữ cảnh vật thể hoặc trình tự thời gian.
- **Trình bày.** Lập hai cặp “quan sát → điểm còn mơ hồ”, lấy ví dụ từ chương 1.
- **Tra cứu.** §1.1.3–1.1.5, Bảng 1.1.

### 05. Bài toán phân cụm ở cấp clip · 1:05

- **Triển khai.** Nêu đơn vị đầu vào, mục tiêu gom clip và đầu ra là mã cụm. Giải thích vì sao mã cụm cần được đối chiếu với nhãn tham chiếu sau khi học.
- **Trình bày.** Vẽ đầu vào → bước học → đầu ra. Đặt nhãn đánh giá trên một nhánh riêng.
- **Tra cứu.** §1.2.1.

### 06. Điều kiện đầu vào và phạm vi học không giám sát · 1:05

- **Triển khai.** Đánh dấu ranh giới clip và số cụm K đã cho. Chỉ rõ bước nào học không dùng nhãn hành vi và bước nào cần nhãn để đánh giá.
- **Trình bày.** Chia bảng thành ba cột “biết trước”, “học từ dữ liệu”, “dùng khi chấm”.
- **Tra cứu.** §1.2.2–1.2.3.

### 07. Các đóng góp cần kiểm chứng · 0:55

- **Triển khai.** Giới thiệu TSSC là phương pháp chính và TriG-LDA là mở rộng. Với mỗi nhánh, đặt một câu hỏi sẽ được trả lời ở Chương 4.
- **Trình bày.** Ghép từng đóng góp với phép kiểm tra tương ứng, chưa điền kết quả.
- **Tra cứu.** §1.2.4, §2.4.3.

## Chương 2 · Cơ sở nghiên cứu

### 08. Nhận dạng, phân đoạn và phân cụm · 0:55

- **Triển khai.** Phân biệt ba nhiệm vụ theo đầu vào, đơn vị dự đoán và đầu ra. Khoanh dòng phân cụm clip để định vị nhiệm vụ của khóa luận.
- **Trình bày.** Rút Bảng 2.1 về ba dòng, giữ điểm khác nhau giữa tìm ranh giới và nhóm các clip đã cắt.
- **Tra cứu.** §2.1, Bảng 2.1.

### 09. Các cách khai thác thứ tự thời gian · 1:10

- **Triển khai.** Đặt TW-FINCH, phương pháp của Kumar, ASOT và CLOT theo cơ chế dùng thời gian. Chọn một khác biệt về đơn vị xử lý so với TSSC.
- **Trình bày.** Dùng bảng “phương pháp / cơ chế / liên hệ với đề tài”, giữ dẫn nguồn của khóa luận.
- **Tra cứu.** §2.2.1–2.2.4, Bảng 2.2.

### 10. Biểu diễn vận động và học trong nhà thông minh · 0:55

- **Triển khai.** Đối chiếu ActCLR với hướng học tăng dần của Chua. Nêu thông tin mà mỗi hướng khai thác và lý do chỉ dùng làm bối cảnh nghiên cứu.
- **Trình bày.** Hai cột, mỗi cột có dữ liệu quan sát, cơ chế học và một liên hệ với bài toán.
- **Tra cứu.** §2.2.5–2.2.7, Bảng 2.2.

### 11. Từ quan hệ định tính đến graphword · 1:05

- **Triển khai.** Theo một quan sát hình học qua quan hệ định tính, graphlet và mục từ trong từ vựng. Giới thiệu cách đếm từ theo clip.
- **Trình bày.** Sơ đồ bốn bước với cùng một ví dụ xuyên suốt. Chú thích cả “graphlet” và “graphword”.
- **Tra cứu.** §2.3.1, Thuật toán 2.1.

### 12. Mô hình chủ đề cơ sở và suy luận Gibbs · 1:15

- **Triển khai.** Giải thích phép tương ứng clip–tài liệu và graphword–từ. Chỉ ra đầu ra nào được dùng để gán clip vào nhóm.
- **Trình bày.** Rút Thuật toán 2.1 thành luồng đếm từ → lấy mẫu Gibbs → phân phối chủ đề của clip.
- **Tra cứu.** §2.3.2–2.3.3, Thuật toán 2.1.

### 13. Thông tin bị mất khi gộp số đếm toàn clip · 0:55

- **Triển khai.** Đặt hai chuỗi có cùng số lần xuất hiện nhưng khác vị trí tương đối cạnh nhau. Giải thích vì sao histogram toàn clip có thể giống nhau.
- **Trình bày.** Dùng ví dụ minh họa có ghi rõ tính giả định; vẽ trục thời gian và histogram tương ứng.
- **Tra cứu.** §2.3.4, §2.4.1.

### 14. Hai câu hỏi dẫn đến thiết kế phương pháp · 0:55

- **Triển khai.** Từ giới hạn của histogram, đặt câu hỏi về vị trí trong clip và độ giống giữa các clip. Nối mỗi câu hỏi với một thành phần của thiết kế.
- **Trình bày.** Dùng hai hàng “thông tin cần giữ / cách biểu diễn”, làm cầu nối sang Hình 3.1.
- **Tra cứu.** §2.4.1–2.5.

## Chương 3 · Phương pháp

### 15. Luồng xử lý của TSSC và TriG-LDA · 1:15

- **Triển khai.** Lần theo phần xử lý chung, điểm tách nhánh và đầu ra. Ghi rõ nhánh TSSC sinh nhãn cụm, TriG-LDA bổ sung các phân phối chủ đề.
- **Trình bày.** Bám Hình 3.1, giữ hướng mũi tên và ghi tên dữ liệu tại điểm tách nhánh.
- **Tra cứu.** §3.1, Hình 3.1, Bảng 3.1.

### 16. Dữ liệu của một lần xuất hiện graphword · 1:00

- **Triển khai.** Chọn một lần xuất hiện làm ví dụ. Đánh dấu mã từ, khoảng thời gian và clip chứa nó; nối các trường này với quan hệ định tính đã mã hóa.
- **Trình bày.** Dùng một dòng bản ghi có chú thích, lấy ký hiệu từ Bảng 3.1.
- **Tra cứu.** §3.2.1–3.2.2, Bảng 3.1.

### 17. Lọc từ vựng theo số clip chứa từ · 0:55

- **Triển khai.** Phân biệt tần suất trong clip với số clip có chứa từ. Minh họa quyết định giữ hoặc bỏ một từ theo ngưỡng của cấu hình được trình bày.
- **Trình bày.** Vẽ ma trận clip–từ nhỏ; đếm theo cột rồi đánh dấu từ được giữ.
- **Tra cứu.** §3.2.3, §4.2.2.

### 18. Chia clip thành ba đoạn theo trung điểm · 1:15

- **Triển khai.** Đi theo ví dụ clip dài 12 bước. Đánh dấu trung điểm từng lần xuất hiện và gán vào đoạn đầu, giữa hoặc cuối theo quy tắc của khóa luận.
- **Trình bày.** Dùng Bảng 3.2 trên trục thời gian có hai ranh giới. Giữ đúng các vị trí của ví dụ gốc.
- **Tra cứu.** §3.3.1, Bảng 3.2, Hình 3.2.

### 19. Biểu diễn TF-IDF theo đoạn · 1:15

- **Triển khai.** Chỉ cách một cặp từ–đoạn thành một chiều đặc trưng. Theo một hàng qua biến đổi tần suất, trọng số IDF và chuẩn hóa L2.
- **Trình bày.** Minh họa một hàng trước và sau biến đổi. Phân biệt với số đếm nguyên của nhánh chủ đề.
- **Tra cứu.** §3.3.2.

### 20. Đồ thị tương đồng giữa các clip · 1:15

- **Triển khai.** Bắt đầu từ các hàng TF-IDF. Chỉ cách chọn láng giềng, đặt thang đo cục bộ và tạo trọng số cạnh giữa hai clip.
- **Trình bày.** Dùng một đồ thị nhỏ có hai vùng mật độ khác nhau, ghi chú các cạnh được giữ.
- **Tra cứu.** §3.3.2, Thuật toán 3.1.

### 21. Phân cụm phổ TSSC · 1:20

- **Triển khai.** Từ ma trận kề, chỉ cách chuẩn hóa theo bậc, tạo tọa độ phổ và phân cụm bằng K-means. Chỉ ra vai trò của K đã cho.
- **Trình bày.** Rút Thuật toán 3.1 thành sơ đồ; dùng đúng tọa độ ở biểu thức 3.8–3.9.
- **Tra cứu.** §3.3.3, Thuật toán 3.1.

### 22. Mã nguồn tạo đặc trưng cho một clip · 1:10

- **Triển khai.** Theo một clip qua memberships, phase_row và Encoder. Chỉ ra nơi gán đoạn, nơi học từ vựng và nơi tạo hàng đặc trưng.
- **Trình bày.** Trích các dòng tạo một hàng; đặt tên hàm, đầu vào và đầu ra cạnh ví dụ của slide 18.
- **Tra cứu.** §3.3.1–3.3.2 · final_temporal_study/core.py.

### 23. Mã nguồn dựng đồ thị và sinh nhãn cụm · 1:10

- **Triển khai.** Theo lời gọi từ spectral_geometry đến graph, rồi đến cluster. Chỉ ra chỗ truyền ma trận tương đồng và số cụm đã biết.
- **Trình bày.** Vẽ chuỗi lời gọi; đánh dấu một đầu ra ở mỗi bước thay vì chụp cả tệp.
- **Tra cứu.** Thuật toán 3.1 · final_temporal_study/core.py · v7_pre2018_validation/pipeline.py.

### 24. Đầu vào và đầu ra của TriG-LDA · 1:10

- **Triển khai.** Chỉ cách ghép số đếm toàn clip với số đếm ba đoạn. Giải thích hai phân phối Θ và Φ trả lời hai câu hỏi khác nhau.
- **Trình bày.** Dùng Hình 3.2 và hai ô đầu ra “clip–chủ đề”, “chủ đề–từ”.
- **Tra cứu.** §3.4.1, Hình 3.2.

### 25. Vai trò của đồ thị trong mục tiêu MAP · 1:15

- **Triển khai.** Tách phần khớp số đếm, tiên nghiệm và điều chuẩn đồ thị. Giải thích ρ điều khiển mức ảnh hưởng của các clip lân cận.
- **Trình bày.** Đặt công thức cạnh một cặp đỉnh. Phân biệt Laplacian của MAP với Laplacian chuẩn hóa của TSSC.
- **Tra cứu.** §3.4.1.

### 26. Ước lượng tham số bằng generalized EM · 1:15

- **Triển khai.** Mô tả một vòng lặp qua bước kỳ vọng và bước cập nhật tham số. Gắn từng bước với đại lượng đầu vào và đầu ra.
- **Trình bày.** Vẽ vòng lặp theo Thuật toán 3.3, đánh dấu nơi kiểm tra mục tiêu và điều kiện dừng.
- **Tra cứu.** §3.4.2, Thuật toán 3.3.

### 27. Cập nhật một hàng Θ bằng chia đôi · 1:05

- **Triển khai.** Nêu ràng buộc của hàng xác suất. Theo một vòng chia đôi để thấy đại lượng nào thay đổi và điều kiện nào được kiểm tra.
- **Trình bày.** Dùng Thuật toán 3.2, tô một hàng của Θ và một khoảng tìm nghiệm.
- **Tra cứu.** §3.4.3, Thuật toán 3.2.

### 28. Chi phí tính toán và điều kiện hội tụ · 1:05

- **Triển khai.** Phân biệt chi phí dựng đồ thị, phân rã phổ và lặp MAP. Tách tính chất của hàm mục tiêu khỏi bằng chứng dừng quan sát được.
- **Trình bày.** Lập bảng “bước / yếu tố chi phối / điều kiện”, giữ ký hiệu và giả định của mục 3.5.
- **Tra cứu.** §3.5.1–3.5.2.

### 29. Mã nguồn ước lượng mô hình chủ đề · 1:10

- **Triển khai.** Theo luồng fit_map, expectations, graph_theta và quadratic_row. Xác định nơi tính objective và nơi ghi thông tin dừng.
- **Trình bày.** Đặt tên hàm tương ứng cạnh các bước của Thuật toán 3.2–3.3.
- **Tra cứu.** §3.4–3.5 · graph_topic_duration_study/gt_core.py.

### 30. Hai cách đọc kết quả từ cùng một clip · 0:50

- **Triển khai.** Theo lại clip ví dụ đến một mã cụm TSSC và một hàng phân phối chủ đề TriG-LDA. Nêu phép đánh giá nào cần để so hai đầu ra.
- **Trình bày.** Hai cột đầu ra; nếu thiếu bản ghi thật, dùng ký hiệu minh họa, không tự gán kết quả.
- **Tra cứu.** §3.6, §4.3.

## Chương 4 · Thực nghiệm

### 31. Thiết lập thực nghiệm và tham số · 1:05

- **Triển khai.** Chọn các thông số ảnh hưởng đến khả năng tái lập. Phân biệt số lần khởi tạo bên trong thuật toán với các seed dùng cho phép đo ổn định.
- **Trình bày.** Rút Bảng 4.1–4.2 thành hai khối “môi trường” và “tham số học”.
- **Tra cứu.** §4.1, Bảng 4.1–4.2.

### 32. Tập dữ liệu Leeds và đơn vị đánh giá · 1:10

- **Triển khai.** Phân biệt bản ghi, clip và lớp hành vi tham chiếu. Đọc phân bố 493 clip thuộc 11 lớp, xác định lớp ít và nhiều clip từ hình gốc.
- **Trình bày.** Dùng Hình 4.1 và Phụ lục A; ghi số clip trên trục, làm rõ vai trò của nhãn lớp.
- **Tra cứu.** §4.2.1, Hình 4.1, Phụ lục A.

### 33. Từ dữ liệu quan sát đến ma trận thực nghiệm · 1:05

- **Triển khai.** Đặt 14 tâm vật thể học tự động đúng vị trí trong luồng xử lý. Tách số từ giữ lại và số chiều biểu diễn theo từng nhánh.
- **Trình bày.** Rút Bảng 4.3 thành sơ đồ kích thước; gắn 11.500 chiều với biểu diễn đếm của TriG-LDA.
- **Tra cứu.** §4.2, Bảng 4.3.

### 34. Giao thức đánh giá trên toàn tập · 1:10

- **Triển khai.** Theo một lượt chạy qua tạo đặc trưng, học trên toàn tập và chấm với nhãn. Giải thích từng phương pháp dùng cùng 493 clip khi đối sánh nội bộ.
- **Trình bày.** Vẽ ranh giới giữa học và chấm, ghi K = 11 và ranh giới clip được cung cấp.
- **Tra cứu.** §4.1.2, §4.3–4.4.

### 35. Các thước đo chất lượng phân cụm · 1:15

- **Triển khai.** Dùng hai ví dụ một cụm trộn nhiều lớp và một lớp tách nhiều cụm để giải thích homogeneity, completeness và V-measure. Bổ sung vai trò ARI, AMI.
- **Trình bày.** Hai bảng lớp–cụm nhỏ; giữ cùng ký hiệu và tên thước đo như Bảng 4.6.
- **Tra cứu.** §4.3.1, Bảng 4.6.

### 36. Tác động của số phân đoạn thời gian · 1:15

- **Triển khai.** So cấu hình từ một đến tám đoạn trên đường V-measure toàn tập. Chỉ ra vị trí ba đoạn và phạm vi của kết luận.
- **Trình bày.** Dùng Hình 4.2 và Bảng 4.4. Đánh dấu S = 3, không diễn giải là lựa chọn tối ưu phổ quát.
- **Tra cứu.** §4.4.1, Bảng 4.4, Hình 4.2.

### 37. Đối chứng Gibbs trên cùng 493 clip · 1:20

- **Triển khai.** Đặt Gibbs tái lập, TSSC và TriG-LDA trong cùng bảng. Lấy V-measure làm điểm so đầu tiên rồi dùng completeness để giải thích khác biệt giữa hai nhánh.
- **Trình bày.** Dùng Bảng 4.6 và Hình 4.4; giữ thống nhất số chữ số khi trình bày chênh lệch.
- **Tra cứu.** §4.4.2, Bảng 4.6, Hình 4.4.

### 38. Bóc tách các thành phần của mô hình MAP · 1:10

- **Triển khai.** Chọn các cặp cấu hình trong Bảng 4.5 có thể so sánh. Nêu điều được giữ cố định và thay đổi trước khi diễn giải kết quả.
- **Trình bày.** Rút Bảng 4.5 thành các cặp đối chiếu; dẫn Phụ lục B cho cấu hình hoặc chỉ số bổ sung.
- **Tra cứu.** §4.4.1, Bảng 4.5, Phụ lục B.

### 39. Độ ổn định của quá trình tối ưu · 1:05

- **Triển khai.** Đọc quỹ đạo mục tiêu MAP và tình trạng dừng qua năm seed. Tách đạt ngưỡng dừng khỏi kết luận về nghiệm tối ưu toàn cục.
- **Trình bày.** Dùng Hình 4.3 và Bảng B.2, gắn chú thích tại vòng đạt ngưỡng.
- **Tra cứu.** §4.3.2, §4.4.1, Hình 4.3, Bảng B.2.

### 40. Mốc Duckworth và điều kiện chọn clip · 1:10

- **Triển khai.** Giải thích V = 0,63 trên 487 clip qua ngưỡng chấp nhận. Phân biệt nguồn thông tin vật thể và nhắc lại lý do chọn Gibbs tái lập cho đối chứng nội bộ.
- **Trình bày.** Dùng Bảng 4.7. Ghi rõ nguồn tài liệu, ngưỡng 0,3 và số clip cạnh mỗi mốc được trích.
- **Tra cứu.** §4.4.2, Bảng 4.7.

### 41. Đối chiếu bảng kết quả với mã thực nghiệm · 1:10

- **Triển khai.** Theo mục chạy lại hoặc đọc kết quả đã lưu đến tệp kết quả. Chỉ đúng cột toàn tập để kiểm tra một điểm số ở Hình 4.2.
- **Trình bày.** Minh họa luồng CHAY_THUC_NGHIEM.py → runner.py → segments_1_to_8.csv; khoanh m và full_v.
- **Tra cứu.** §4.4.1 · thesis_protocol/runner.py · segments_1_to_8.csv.

### 42. Kết quả trả lời được câu hỏi nào? · 1:00

- **Triển khai.** Quay lại hai câu hỏi ở slide 7. Liên hệ chất lượng phân cụm với TSSC, khả năng mô tả chủ đề với TriG-LDA và nêu giới hạn của cách đọc đó.
- **Trình bày.** Hai hàng “câu hỏi / bằng chứng / kết luận trong phạm vi toàn tập”.
- **Tra cứu.** §4.5–4.6, Bảng 4.4–4.6.

### 43. Giới hạn và ý nghĩa ứng dụng · 1:05

- **Triển khai.** Nối từng giới hạn với một kết luận bị giới hạn bởi nó. Tách phân tích hậu nghiệm trên clip có sẵn khỏi kịch bản dịch vụ trực tuyến.
- **Trình bày.** Dùng bảng “điều kiện hiện tại / câu hỏi còn mở” cho môi trường, ranh giới clip và K.
- **Tra cứu.** §1.2.3, §4.5.

## Chương 5 · Kết luận

### 44. Tổng kết đóng góp của khóa luận · 1:00

- **Triển khai.** Trở lại bài toán gom clip không dùng nhãn khi học. Nối một đóng góp về TSSC và một đóng góp về TriG-LDA với bằng chứng đã trình bày.
- **Trình bày.** Dùng hai dòng kết luận; dẫn ngược đến slide kết quả thay vì lặp các bảng số.
- **Tra cứu.** §5.1.

### 45. Bốn hướng nghiên cứu tiếp theo · 1:10

- **Triển khai.** Ghép từng hướng với một giới hạn: thêm không gian và người, tìm chuyển tiếp, chọn K, truy ngược graphword nổi bật về clip để kiểm chứng ý nghĩa chủ đề.
- **Trình bày.** Bốn hàng “giới hạn / hướng kiểm chứng”. Phân biệt công việc tương lai với kết quả hiện có.
- **Tra cứu.** §5.2.

### 46. Trao đổi với giảng viên · 0:20

- **Triển khai.** Đề xuất hai câu hỏi thảo luận: vì sao ba đoạn phù hợp trên tập này, và cần quan sát gì để kiểm chứng ý nghĩa một chủ đề? Gắn số slide để mở lại khi cần.
- **Trình bày.** Bố cục kết thúc của mẫu; dẫn slide 18, 36 và 45, cùng Phụ lục B cho câu hỏi kỹ thuật.
- **Tra cứu.** §3.3, §4.4, §5.2, Phụ lục B.
