# TÀI LIỆU HƯỚNG DẪN & YÊU CẦU KHÓA LUẬN TỐT NGHIỆP

Tài liệu này tổng hợp các yêu cầu cốt lõi, cấu trúc nội dung và chiến lược bảo vệ khóa luận dựa trên định hướng của giảng viên hướng dẫn.

---

## I. TƯ DUY CỐT LÕI & CHIẾN LƯỢC BẢO VỆ (MINDSET & DEFENSE STRATEGY)

1. **Tính thực tiễn và Ý nghĩa khoa học:**
   - **Ý nghĩa thực tiễn:** Bài toán phải là bài toán thật, gắn liền với một ứng dụng/dịch vụ thực tế.
   - **Ý nghĩa khoa học:** Kỹ thuật đề xuất phải có cơ sở lý thuyết vững chắc (không tự bịa ra). Việc sửa đổi/cải tiến từ mô hình gốc phải hợp lý và chứng minh được kết quả tốt hơn qua thực nghiệm.

2. **Động cơ nghiên cứu (Motivation):**
   - Nhấn mạnh rằng bài toán này đã có nhiều bài báo nghiên cứu, nhưng các tiếp cận hiện tại vẫn còn những **hạn chế nhất định về mặt kỹ thuật** (đặc biệt khi áp dụng vào bối cảnh cụ thể của mình), từ đó dẫn dắt vào đề xuất của khóa luận.

3. **Giả định (Assumptions) & Phạm vi (Scope) – "Lá chắn" khi bảo vệ:**
   - **Bắt buộc phải định nghĩa rõ ràng:** Giả định của bài toán là gì? Phạm vi nghiên cứu (Scope) giới hạn ở đâu?
   - **Chiến lược trả lời hội đồng:** 
     - Nếu phản biện hỏi các vấn đề vượt ngoài bài toán -> Dùng *Scope* và *Assumption* để từ chối khéo léo (nằm ngoài phạm vi nghiên cứu hiện tại).
     - Nếu phản biện hỏi *"Tại sao không dùng công nghệ/kỹ thuật hiện đại hơn?"* -> Giải thích rõ kỹ thuật của mình được thiết kế tối ưu cho công nghệ/bối cảnh cụ thể này, không nhất thiết phải dùng công nghệ đắt đỏ/hiện đại hơn mà vẫn giải quyết tốt bài toán trong phạm vi đã định.

---

## II. CẤU TRÚC CHI TIẾT CÁC CHƯƠNG (THESIS STRUCTURE)

### CHƯƠNG 1: GIỚI THIỆU (INTRODUCTION)
*Mục tiêu: Đi từ bức tranh tổng quan đến bài toán cụ thể và hướng giải quyết của khóa luận.*

1. **Miền ứng dụng (Application Domain) & Kịch bản (Scenario):**
   - Xác định rõ mình đang tập trung (focus) vào cái gì? Miền ứng dụng là gì? (Ví dụ: Môi trường trong nhà - Indoor environment).
   - **Bổ sung 1 Scenario (Kịch bản thực tế):** Vẽ ra hình ảnh một dịch vụ cụ thể đang cung cấp cho người dùng để người đọc hình dung rõ bài toán.
   - Sự phát triển của công nghệ hiện nay đang hỗ trợ gì cho miền ứng dụng này? Nó đáp ứng được nhu cầu gì?

2. **Đặt bài toán & Thách thức kỹ thuật:**
   - Để cung cấp được dịch vụ như trong Scenario, cần những yêu cầu kỹ thuật như thế nào? Cần giải quyết bài toán cốt lõi nào?
   - Trước đây người ta đã triển khai dịch vụ/bài toán này như thế nào? Gặp phải khó khăn, thách thức gì về mặt kỹ thuật?
   - **Phân tích Học có giám sát (Supervised) vs. Học không giám sát (Unsupervised):** 
     - Chỉ rõ ưu/nhược điểm của từng loại khi đặt trong **môi trường động** (mọi thứ diễn ra và thay đổi liên tục theo thời gian).

3. **Hướng tiếp cận của khóa luận:**
   - Nêu tổng quan các hướng đã có nhưng vẫn còn hạn chế.
   - Khẳng định hướng đi của mình: Giải quyết hạn chế nào, áp dụng cho công nghệ cụ thể nào.

---

### CHƯƠNG 2: KHẢO SÁT CÁC NGHIÊN CỨU LIÊN QUAN (LITERATURE REVIEW / SURVEY)
*Mục tiêu: Tổng hợp theo phong cách báo cáo học thuật (Academic Paper), viết sâu và chi tiết hơn trong quyển khóa luận.*

1. **Nguyên tắc chọn tài liệu khảo sát:**
   - Tìm kiếm các công trình nghiên cứu trong **5 năm gần đây**.
   - **Lưu ý:** Chọn các bài báo vừa tầm, sát với điều kiện thực tế của mình, *không lấy các công trình quá hoành tráng* (dùng siêu máy tính, phần cứng đắt tiền hoặc dữ liệu khổng lồ không thể đối sánh).

2. **Nội dung khảo sát:**
   - Đối với môi trường trong nhà (Indoor), người ta thường dùng những kỹ thuật nào?
   - Phân tích từ rộng đến hẹp: Bài toán này trước đây được triển khai ra sao -> Thu hẹp dần về các kỹ thuật sát nhất với đề tài của mình.

3. **Xác định "Baseline" (Nghiên cứu sát nhất):**
   - Chỉ ra công trình nghiên cứu gần nhất (của tác giả nào, năm nào) giải quyết bài toán tương tự.
   - Họ đã đề xuất phương pháp gì?
   - **Chỉ ra điểm yếu/hạn chế (Limitation)** của phương pháp đó -> Đây chính là bàn đạp để giới thiệu phương pháp của mình ở Chương 3.

---

### CHƯƠNG 3: THIẾT KẾ HỆ THỐNG & PHƯƠNG PHÁP ĐỀ XUẤT (SYSTEM DESIGN & PROPOSED METHOD)
*Mục tiêu: Trình bày bản thiết kế tổng quát hóa. Phải viết rõ ràng đến mức người khác đọc vào có thể hiểu và lập trình/thực nghiệm lại được (Reproducible).*
*(Lưu ý: Phân biệt rõ **Bản thiết kế** ở Chương 3 và **Bản thực nghiệm** ở Chương 4).*

1. **Đặt tên và Tổng quan phương pháp:**
   - **Đặt tên cho phương pháp của mình** (Một cái tên học thuật, thể hiện được đặc trưng của mô hình).
   - Khẳng định sự khác biệt: Đã gọi là "đề xuất" hay "phát triển" thì phải chỉ rõ nó khác gì so với bài báo gốc ở Chương 2.

2. **Giả định (Assumptions) và Phạm vi (Scope):**
   - Trình bày rõ các điều kiện biên, giả định về môi trường, dữ liệu và thiết bị.

3. **Ý tưởng kỹ thuật cốt lõi (Core Technical Ideas):**
   - Phương pháp dựa trên những ý tưởng (ideas) nền tảng nào? Cơ sở khoa học của việc chỉnh sửa mô hình là gì?
   - **Vai trò của LDA (Latent Dirichlet Allocation):** Giải thích rõ dùng LDA để giải quyết vấn đề gì trong hệ thống?
   - **Yếu tố Thời gian (Temporal aspect):** Việc bổ sung thêm yếu tố thời gian vào mô hình nhằm mục đích gì? Nó giải quyết được hạn chế nào của mô hình tĩnh trước đây?

4. **Quy trình tổng quát hóa (General Pipeline):**
   Trình bày chi tiết luồng đi của hệ thống qua các bước (ở mức độ thiết kế, công thức hóa):
   - **Bước 1: Thu thập dữ liệu (Data Collection):** Định nghĩa cấu trúc dữ liệu đầu vào.
   - **Bước 2: Tiền xử lý dữ liệu (Data Preprocessing):** Các bước làm sạch, chuẩn hóa, trích xuất đặc trưng tổng quát.
   - **Bước 3: Huấn luyện mô hình (Model Training):** Thuật toán, công thức toán học kết hợp LDA và yếu tố thời gian.
   - **Bước 4: Kiểm thử / Dự đoán (Testing / Inference):** Cách mô hình hoạt động khi có dữ liệu mới.

---

### CHƯƠNG 4: THỰC NGHIỆM VÀ ĐÁNH GIÁ (EXPERIMENTS & EVALUATION)
*Mục tiêu: Hiện thực hóa bản thiết kế ở Chương 3 bằng dữ liệu cụ thể và chứng minh tính hiệu quả qua con số.*

1. **Dữ liệu thực nghiệm (Dataset):**
   - Nguồn dữ liệu lấy ở đâu? (Đính kèm link trích dẫn rõ ràng).
   - Mô tả các đặc điểm chính của bộ dữ liệu (số lượng mẫu, thời gian thu thập, số chiều, ngữ cảnh...).
   - Chi tiết hóa quá trình xử lý bộ dữ liệu cụ thể này (áp dụng quy trình ở Chương 3 vào bộ data này như thế nào).

2. **Thiết lập thực nghiệm & Tiêu chí đánh giá (Evaluation Metrics):**
   - Nói rõ sẽ đánh giá mô hình theo từng **khía cạnh (aspects)** nào?
   - Mỗi khía cạnh được đo lường bằng **thông số (metrics)** nào? (Định nghĩa công thức và ý nghĩa của các thông số đó).

3. **Kết quả và Đối sánh (Comparison & Discussion):**
   - **Nguyên tắc đối sánh:** Phải chạy thực nghiệm **trong cùng một điều kiện** (cùng bộ dữ liệu, cùng cấu hình) với nghiên cứu gần nhất (bài báo Baseline đã nêu ở Chương 2).
   - Trình bày bảng biểu, đồ thị so sánh kết quả giữa phương pháp đề xuất và phương pháp cũ.
   - Phân tích kết quả: Tại sao phương pháp của mình lại cho kết quả tốt hơn ở các thông số đó? (Liên hệ ngược lại với việc bổ sung yếu tố thời gian và LDA ở Chương 3).

---

## III. CHECKLIST RÀ SOÁT NHANH TRƯỚC KHI NỘP BÀI

- [ ] Đã có **Scenario** minh họa dịch vụ ở Chương 1 chưa?
- [ ] Đã so sánh **Supervised vs. Unsupervised** trong môi trường biến đổi theo thời gian chưa?
- [ ] Đã nêu rõ **Assumption & Scope** để làm "lá chắn" bảo vệ chưa?
- [ ] Các bài báo ở Chương 2 có nằm trong **5 năm gần đây** và vừa sức không?
- [ ] Đã **đặt tên** cho phương pháp đề xuất chưa?
- [ ] Đã giải thích rõ **tại sao dùng LDA** và **tại sao thêm yếu tố thời gian** chưa?
- [ ] Chương 3 đã được viết theo hướng **tổng quát hóa** (người khác nhìn vào làm lại được) thay vì chỉ kể lể code chưa?
- [ ] Chương 4 đã có **link dataset**, mô tả đặc trưng data và **so sánh trực tiếp** với nghiên cứu gần nhất trong cùng điều kiện chưa?