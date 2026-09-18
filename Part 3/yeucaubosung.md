# BỘ KHUNG KHÓA LUẬN TỐT NGHIỆP CHUẨN (MASTER OUTLINE)

## PHẦN MỞ ĐẦU (FRONT MATTER)
1. **Trang bìa** (Theo mẫu chuẩn Trường ĐH Công nghệ - ĐHQGHN)
2. **Lời cảm ơn** (Cảm ơn GVHD TS. Vũ Thị Hồng Nhạn, các thầy cô UET, gia đình, bạn bè)
3. **Lời cam đoan** (Cam đoan kết quả tự nghiên cứu, không đạo văn, trích dẫn đầy đủ)
4. **Tóm tắt (Abstract)** 
   - Khoảng 250 - 300 từ (1 trang): Bối cảnh môi trường trong nhà -> Bài toán -> Hạn chế của phương pháp hiện tại -> Đề xuất phương pháp [TÊN PHƯƠNG CỦA BẠN] kết hợp LDA và yếu tố thời gian -> Kết quả đạt được.
   - **Từ khóa (Keywords):** 4 - 5 từ khóa cốt lõi (VD: Môi trường trong nhà, LDA, Yếu tố thời gian, [Tên bài toán], [Tên phương pháp]).
5. **Mục lục**
6. **Danh sách hình vẽ**
7. **Danh sách bảng**
8. **Danh mục chữ cái viết tắt** (Bảng 3 cột: Từ viết tắt | Từ đầy đủ tiếng Anh | Chú thích tiếng Việt - *Giống mẫu của Tân*)

---

## CHƯƠNG 1: GIỚI THIỆU (INTRODUCTION)
*Mục tiêu: Dẫn dắt từ dịch vụ thực tế trong nhà -> Bài toán kỹ thuật -> Hạn chế hiện tại -> Đề xuất của khóa luận.*

### 1.1 Đặt vấn đề
- **Bối cảnh & Miền ứng dụng (Domain):** Sự phát triển của công nghệ hiện nay (IoT, cảm biến, mạng không dây...) hỗ trợ gì cho miền ứng dụng **môi trường trong nhà (Indoor environment)**? Nó đáp ứng nhu cầu thực tiễn nào?
- **Kịch bản ứng dụng thực tế (Scenario):** 
  - Mô tả 1 kịch bản cụ thể (có thể kèm 1 hình vẽ minh họa Scenario): Dịch vụ đang cung cấp là gì? Người dùng/hệ thống hoạt động ra sao trong không gian trong nhà đó?
- **Yêu cầu kỹ thuật & Thách thức:**
  - Để cung cấp được dịch vụ như trong Scenario trên, hệ thống cần giải quyết bài toán kỹ thuật cốt lõi nào?
  - Trước đây bài toán này được triển khai như thế nào? Gặp khó khăn gì khi môi trường trong nhà biến đổi liên tục theo thời gian?
  - **Phân tích Học có giám sát (Supervised) vs. Học không giám sát (Unsupervised):** Chỉ rõ ưu/nhược điểm của từng hướng khi áp dụng vào môi trường động (thay đổi theo thời gian, chi phí gán nhãn lại, sự trôi dạt dữ liệu...).
- **Động cơ nghiên cứu (Motivation) & Hướng tiếp cận:**
  - Nêu các hướng nghiên cứu gần đây và chỉ ra hạn chế kỹ thuật còn tồn đọng.
  - Giới thiệu phương pháp đề xuất của khóa luận: **[TÊN VIẾT TẮT PHƯƠNG PHÁP] (Tên đầy đủ tiếng Anh)** – kết hợp mô hình chủ đề LDA (Latent Dirichlet Allocation) và yếu tố thời gian (Temporal aspect).

### 1.2 Phát biểu bài toán, Giả định và Phạm vi nghiên cứu
- **Phát biểu bài toán:** Nêu rõ Đầu vào (Input), Đầu ra (Output) và Mục tiêu tối ưu của mô hình.
- **Giả định (Assumptions) & Phạm vi (Scope) – *"Lá chắn bảo vệ"*:**
  - Nêu rõ công nghệ/hạ tầng cố định mà khóa luận tập trung (Khẳng định kỹ thuật đề xuất được tối ưu riêng cho công nghệ này, không yêu cầu phần cứng/công nghệ đắt đỏ hơn).
  - Các giới hạn về môi trường và dữ liệu (Những gì nằm ngoài Scope này sẽ không thuộc phạm vi giải quyết của khóa luận).
- **Tóm tắt đóng góp của khóa luận:** Liệt kê 2-3 gạch đầu dòng về đóng góp lý thuyết (cải tiến thuật toán bằng LDA + thời gian) và thực nghiệm.

### 1.3 Cấu trúc khóa luận
- Tóm tắt ngắn gọn nội dung của 5 chương (Theo chuẩn mẫu của Tân và Bách).

---

## CHƯƠNG 2: CÁC NGHIÊN CỨU LIÊN QUAN (LITERATURE REVIEW / SURVEY)
*Mục tiêu: Viết dưới dạng khảo sát học thuật (Academic Survey), tập trung các bài báo trong **5 năm gần đây (2021-2026)**, vừa tầm, phân tích từ rộng đến hẹp.*

### 2.1 Tổng quan các kỹ thuật trong môi trường trong nhà (Indoor Environment)
- Khảo sát các hướng kỹ thuật chính mà các nghiên cứu trước đây thường dùng cho bài toán này trong môi trường Indoor.
- Phân loại và đánh giá ưu/nhược điểm của từng nhóm kỹ thuật.

### 2.2 Các phương pháp tiếp cận học máy trong môi trường động
- Phân tích sâu hơn về mặt học thuật sự đánh đổi giữa các phương pháp **Có giám sát (Supervised)** và **Không giám sát (Unsupervised)** hoặc Bán giám sát khi dữ liệu thay đổi theo thời gian.
- Khảo sát các công trình trong 5 năm gần đây giải quyết vấn đề biến thiên dữ liệu (Concept drift / Temporal dynamics) trong miền ứng dụng này.

### 2.3 Phân tích nghiên cứu cơ sở (Baseline Method) và Hạn chế
- **Giới thiệu nghiên cứu sát nhất (Baseline):** Trình bày chi tiết bài báo của tác giả [Tên tác giả] (Năm [202x]) – công trình giải quyết bài toán gần nhất với khóa luận.
- **Mô tả kỹ thuật của Baseline:** Trình bày ý tưởng, công thức hoặc *Mã giả (Algorithm)* của bài báo đó (giống cách Tân trình bày GNG/LLCS ở Chương 2).
- **Chỉ rõ hạn chế (Limitations):** Phân tích tại sao phương pháp của họ vẫn chưa tối ưu (ví dụ: bỏ qua tính liên tục của thời gian, hoặc cách biểu diễn đặc trưng chưa nắm bắt được cấu trúc ẩn...).
- **Đặt nền móng cho Chương 3:** Từ hạn chế trên, khẳng định lý do khóa luận cải tiến bằng cách đưa **LDA** và **Yếu tố thời gian** vào mô hình.

---

## CHƯƠNG 3: PHƯƠNG PHÁP ĐỀ XUẤT [TÊN PHƯƠNG PHÁP] (SYSTEM DESIGN & PROPOSED METHOD)
*Mục tiêu: Bản thiết kế tổng quát hóa (General Design). Trình bày bằng sơ đồ, công thức toán học và mã giả (Algorithm) sao cho người đọc có thể hiểu và lập trình lại được (Reproducible). Tuyệt đối không trộn lẫn chi tiết bộ dataset cụ thể của Chương 4 vào đây.*

### 3.1 Thiết kế tổng quan và Ý tưởng kỹ thuật cốt lõi
- **Sơ đồ kiến trúc tổng thể (General Architecture):** Vẽ sơ đồ luồng đi từ Dữ liệu thô -> Tiền xử lý -> Mô hình [Tên phương pháp] -> Đầu ra (Giống Hình 3.1 của Tân hoặc Hình 3.2 của Bách).
- **Cơ sở khoa học và Ý tưởng cốt lõi (Core Ideas):**
  - Giải trình cơ sở lý thuyết của phương pháp (dựa trên nền tảng nào, tại sao việc sửa đổi lại hợp lý?).
  - **Vai trò của LDA:** Giải thích rõ trong mô hình này, LDA được dùng để làm gì? (Ánh xạ dữ liệu sang không gian chủ đề ẩn như thế nào?).
  - **Vai trò của Yếu tố thời gian (Temporal Integration):** Bổ sung tham số/cơ chế thời gian vào khâu nào nhằm mục đích gì? Giải quyết triệt để điểm yếu nào của Baseline ở Chương 2?
- **Các giả định và Ký hiệu toán học (Notations & Assumptions):** Định nghĩa bảng ký hiệu các biến số, ma trận và các điều kiện biên của thuật toán (Giống mục 3.6.1 của Bách).

### 3.2 Quy trình thu thập và Tiền xử lý dữ liệu tổng quát (Data Collection & Preprocessing Design)
- **Cấu trúc dữ liệu đầu vào:** Định nghĩa dạng dữ liệu thô thu thập từ môi trường trong nhà.
- **Thiết kế bước Tiền xử lý:** Trình bày phương pháp làm sạch, chia khung (windowing), chuẩn hóa và mã hóa dữ liệu thành đầu vào chuẩn (ma trận/vector) cho mô hình (Giống mục 3.2 của Tân).

### 3.3 Thiết kế mô hình huấn luyện [Tên phương pháp] (Model Training)
- **3.3.1 Biểu diễn đặc trưng với LDA:** Công thức toán học và quy trình trích xuất/cập nhật phân phối thông qua LDA.
- **3.3.2 Tích hợp yếu tố thời gian:** Công thức toán học kết hợp trọng số/lỗi/trạng thái theo thời gian.
- **3.3.3 Thuật toán huấn luyện tổng quát:** Trình bày từng bước và viết **Mã giả (Algorithm)** chi tiết cho quá trình huấn luyện.

### 3.4 Quy trình Kiểm thử / Dự đoán (Testing / Inference Phase)
- Trình bày cách mô hình xử lý và đưa ra quyết định/dự đoán khi có một luồng dữ liệu mới đi vào trong thực tế (Kèm mã giả hoặc lưu đồ).
- *(Tùy chọn như mẫu của Bách)*: Có thể thêm 1 ví dụ minh họa nhỏ chạy từng bước (Step-by-step) hoặc phân tích độ phức tạp/tối ưu thời gian của mô hình (như mục 3.6 của Tân).

---

## CHƯƠNG 4: THỰC NGHIỆM VÀ ĐÁNH GIÁ (EXPERIMENTS & EVALUATION)
*Mục tiêu: Hiện thực hóa bản thiết kế ở Chương 3 trên bộ dữ liệu cụ thể, đánh giá đa khía cạnh và đối sánh công bằng với Baseline.*

### 4.1 Nền tảng môi trường thực nghiệm
- Phần cứng (CPU, RAM, OS...).
- Ngôn ngữ lập trình, phiên bản và các thư viện sử dụng (Python, scikit-learn, numpy, pandas...).

### 4.2 Mô tả và Xử lý bộ dữ liệu thực nghiệm (Experimental Dataset)
- **Nguồn dữ liệu:** Nêu rõ tên bộ dữ liệu, nguồn thu thập và **đính kèm Link truy cập trực tiếp** (URL/DOI).
- **Đặc điểm chính của bộ dữ liệu:** Số lượng mẫu, thời gian thu thập, kịch bản thu thập trong nhà, số chiều, phân bố các lớp/trạng thái (Trình bày bằng Bảng thống kê giống Bảng 4.1 của Tân).
- **Xử lý dữ liệu thực nghiệm:** Mô tả cách áp dụng quy trình tiền xử lý ở Mục 3.2 vào bộ dữ liệu cụ thể này (kích thước cửa sổ cắt bao nhiêu, các siêu tham số khởi tạo cụ thể là gì).

### 4.3 Các phương pháp và Tiêu chí đánh giá (Evaluation Aspects & Metrics)
*(Chia rõ từng khía cạnh đánh giá theo đúng yêu cầu của cô và giống mục 4.1 của Tân)*
- **4.3.1 Đánh giá theo khía cạnh [Khía cạnh 1 - VD: Độ chính xác / Chất lượng mô hình]:** Nêu rõ dùng thông số (metric) nào, viết công thức toán học và giải thích ý nghĩa trong bài toán này.
- **4.3.2 Đánh giá theo khía cạnh [Khía cạnh 2 - VD: Khả năng thích nghi theo thời gian / Độ phức tạp / Thời gian thực thi]:** Nêu rõ thông số đo lường và ý nghĩa.

### 4.4 Kịch bản thực nghiệm và Phân tích kết quả
- **4.4.1 Thực nghiệm đánh giá hoạt động của [Tên phương pháp]:**
  - Trình bày bảng bộ tham số thực nghiệm (Giống Bảng 4.2 của Tân).
  - Đánh giá sự thay đổi của mô hình qua các kịch bản môi trường/thời gian khác nhau (Đánh giá vai trò của LDA và yếu tố thời gian).
- **4.4.2 Đối sánh hiệu quả với các nghiên cứu liên quan (Comparison with Baselines):**
  - **Thiết lập điều kiện tương đương:** Khẳng định chạy mô hình đề xuất và mô hình Baseline (bài báo gần nhất ở Chương 2) trên **cùng bộ dữ liệu, cùng điều kiện môi trường**.
  - **Bảng và Biểu đồ đối sánh:** Trình bày Bảng tổng hợp kết quả (Giống Bảng 4.4 của Tân) và các biểu đồ đường/cột so sánh trực tiếp theo từng tiêu chí ở Mục 4.3.
  - **Bình luận & Lý giải (Discussion):** Giải thích rõ tại sao phương pháp của mình lại vượt trội hơn Baseline ở các chỉ số đó (Liên hệ trực tiếp về cơ chế LDA + Thời gian đã thiết kế ở Chương 3).

---

## CHƯƠNG 5: KẾT LUẬN (CONCLUSION)

### 5.1 Tổng kết
- Tóm tắt lại bài toán thực tiễn (Scenario trong nhà) và ý nghĩa khoa học của phương pháp **[Tên phương pháp]** đã đề xuất.
- Khẳng định lại các kết quả thực nghiệm nổi bật đã đạt được khi đối sánh với nghiên cứu gần nhất.
- Nêu thẳng thắn một số hạn chế còn tồn tại trong phạm vi khóa luận (VD: sự nhạy cảm của tham số, hoặc các giả định môi trường).

### 5.2 Định hướng phát triển
- Đề xuất 3 - 4 hướng mở rộng trong tương lai (VD: tự động tối ưu siêu tham số, mở rộng sang kịch bản đa người dùng/không gian phức tạp hơn, tích hợp thêm cảm biến...).

---

## PHẦN CUỐI (BACK MATTER)
1. **Tài liệu tham khảo** (Trình bày theo chuẩn IEEE `[1], [2]...` như 2 khóa luận mẫu, đảm bảo các bài khảo sát chính nằm trong giai đoạn 2021 - 2026).
2. **Phụ lục (Nếu có)** (Chi tiết bảng dữ liệu mở rộng, cấu hình tham số phụ...).