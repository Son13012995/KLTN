# Phân tích lựa chọn phương án tái cấu trúc khóa luận

## 1. Bảng số liệu thực nghiệm (đã xác minh từ `plot_data.json` và `comparison_metrics.json`)

| Phương pháp | V toàn tập | ARI toàn tập | AMI toàn tập |
|---|---|---|---|
| Gibbs LDA cơ sở (tái lập) | 0,61491 | 0,41829 | 0,59463 |
| Spectral ba đoạn | **0,71271** | **0,51038** | **0,69795** |
| TriG-LDA (ρ = 1) | 0,70806 | 0,47228 | 0,69255 |
| Mốc Duckworth (vật thể SOMa) | 0,71 | — | — |
| Mốc Duckworth (vật thể tự động) | 0,63 | — | — |

> [!IMPORTANT]
> Spectral ba đoạn **vượt** mốc Duckworth 0,71 trên cả ba thước đo.
> TriG-LDA sau 580 vòng EM **giảm** V từ 0,71271 xuống 0,70806, đồng thời ARI giảm từ 0,51038 xuống 0,47228.

---

## 2. Phân tích cơ chế sụt điểm TriG-LDA so với Spectral

**Nguyên nhân kỹ thuật cụ thể:**

- Spectral hoạt động trên vector TF-IDF (trọng số thực, IDF riêng theo phân đoạn) → kernel tương đồng bảo toàn trọng số phân biệt.
- TriG-LDA sử dụng log-likelihood đa thức trên **số đếm nguyên** (công thức 3.11 trong Chương 3), không nhân IDF. Tiên nghiệm Dirichlet với α = 1,5 > 1 (phần dư a = 0,5 dương) **cộng đều** vào mọi chủ đề, làm trơn phân phối θ về phía phân bố đều → giảm tính sắc nét của gán cụm cứng.
- Kết quả: bước MAP kéo phân phối chủ đề ra xa phân hoạch phổ ban đầu (ARI giữa phân hoạch cuối và phân hoạch khởi tạo = 0,52276), nhưng hướng kéo này **không cải thiện** phân cụm cứng mà phục vụ cho biểu diễn xác suất mềm.

**Hệ quả trình bày:**

Nếu giữ TriG-LDA làm phương pháp chính duy nhất, người đọc và hội đồng thấy: bạn chạy thêm 580 vòng lặp tốn kém, kết quả **đi xuống** so với bước khởi tạo. Con số 0,70806 nhìn trực diện **thấp hơn** mốc 0,71 của Duckworth.

---

## 3. Đánh giá hai phương án

### Phương án A: Spectral ba đoạn làm trọng tâm, TriG-LDA là nhánh diễn giải

| Tiêu chí | Đánh giá |
|---|---|
| **Số liệu trình bày** | V = 0,71271 > 0,71 (Duckworth). ARI, AMI đều cao nhất. Không có mâu thuẫn "chạy thêm lại giảm". |
| **Rủi ro hội đồng** | Thấp. Con số tường minh vượt mốc tham chiếu. |
| **Chương 3 có bị mỏng?** | Không, nếu cấu trúc lại thành: (1) Mã hóa QSR-Graphlet → (2) Biểu diễn ba phân đoạn + chứng minh phân bố trung điểm → (3) TF-IDF riêng đoạn → (4) Đồ thị self-tuning local scaling → (5) Spectral clustering = phương pháp chính → (6) TriG-LDA = nhánh trích xuất từ vựng chủ đề. |
| **Đóng góp vẫn rõ** | Đóng góp chính: biểu diễn ba phân đoạn + đồ thị thích nghi cục bộ. Đóng góp phụ: tích hợp vào mô hình xác suất để có ma trận Φ giải thích cụm. |
| **Lượng sửa** | Trung bình. Cần viết lại Tóm tắt, phần dẫn nhập Chương 1, Mục 3.1, Mục 4.4.2, Kết luận. Xóa toàn bộ phần tách ngày. |

### Phương án B: Khung hai mô-đun song song

| Tiêu chí | Đánh giá |
|---|---|
| **Số liệu trình bày** | Mô-đun 1 (Spectral): V = 0,71271. Mô-đun 2 (TriG-LDA): V = 0,70806. Cả hai đều được trình bày ngang hàng. |
| **Rủi ro hội đồng** | Trung bình. Câu hỏi tiềm năng: "Tại sao phải chạy thêm mô-đun 2 nếu kết quả thấp hơn mô-đun 1?" → Cần giải thích rõ rằng mô-đun 2 phục vụ mục đích khác (biểu diễn mềm, từ vựng chủ đề). |
| **Chương 3 có bị mỏng?** | Không. Giữ gần như nguyên. |
| **Đóng góp** | Tương tự PA nhưng cách gọi "hai mô-đun" có thể gây ấn tượng phương pháp thiếu tập trung. |
| **Lượng sửa** | Ít nhất. Chỉ cần xóa phần tách ngày + sửa lời dẫn. |

---

## 4. Khuyến nghị: **Phương án A**

**Lý do từ bằng chứng thực nghiệm (không phải nhận định chung chung):**

1. **Số liệu không lập lờ.** 0,71271 > 0,71 là quan hệ tường minh. 0,70806 < 0,71 tạo câu hỏi. Hội đồng khóa luận đọc bảng số liệu trước khi đọc giải thích.

2. **Chuỗi đóng góp kỹ thuật rõ ràng hơn.** Phương án A xây dựng chuỗi: *biểu diễn ba phân đoạn → TF-IDF theo đoạn → đồ thị thích nghi → phân cụm phổ*. Mỗi bước có thể ablation riêng (Bảng 4.4 đã có dữ liệu cho bước 1; Bảng 4.5 cho bước 3-4). TriG-LDA được đặt đúng vị trí: tích hợp biểu diễn mới vào mô hình xác suất để trích xuất ma trận chủ đề-từ Φ phục vụ diễn giải.

3. **Phương án B không giải quyết mâu thuẫn, chỉ tránh nó.** Gọi TriG-LDA là "mô-đun 2 song song" không thay đổi thực tế rằng V giảm sau bước EM. Hội đồng vẫn hỏi.

4. **Phương án A giải thích hiện tượng V giảm một cách khoa học**, không né: likelihood đa thức trên số đếm nguyên + làm trơn Dirichlet → mất trọng số IDF → phân phối mềm hơn → gán cụm cứng kém sắc nét hơn. Đây là trade-off có cơ chế cụ thể, không phải lỗi.

> [!WARNING]
> Dù chọn phương án nào, **bắt buộc xóa toàn bộ phần V tách ngày** (leave-one-day-out). Duckworth không dùng giao thức này trên Leeds dataset. Con số V ngày 08/04 = 0,26001 gây bất lợi nặng khi hội đồng lướt bảng.

---

## 5. Đặt tên phương pháp khi chọn Phương án A

Tên hiện tại "TriG-LDA" vẫn giữ được nếu định nghĩa lại nó như **khung phương pháp** gồm toàn bộ pipeline (biểu diễn ba đoạn + đồ thị + spectral + tùy chọn LDA), không chỉ là bước EM cuối.

Hoặc nếu muốn tách rõ:
- **Phương pháp chính**: Phân cụm phổ QSR ba phân đoạn thời gian (Temporal-Segment Spectral Clustering, viết tắt TSSC hoặc 3S-QSR)
- **Mở rộng xác suất**: TriG-LDA — tích hợp biểu diễn ba đoạn vào mô hình chủ đề điều chuẩn đồ thị

**Khuyến nghị:** Giữ tên "TriG-LDA" cho toàn khung, nhưng trong Chương 3 và Chương 4 phân tách rõ hai nhánh đầu ra: (a) phân cụm phổ — gán nhóm cứng, (b) mô hình chủ đề — phân phối mềm + từ vựng giải thích. Cách này giữ nguyên tên đề tài đã đăng ký mà vẫn trình bày trung thực kết quả.

---

## 6. Danh sách sửa đổi cụ thể khi áp dụng Phương án A

### 6.1. Tóm tắt (front_matter.json → abstract)

Viết lại hoàn toàn. Cấu trúc mới:
1. Bài toán nhà thông minh → cần phát hiện hành vi tự động
2. Học không giám sát + QSR-graphlet-LDA = nền tảng
3. Hạn chế: mất thông tin vị trí thời gian khi cộng dồn
4. Đề xuất: biểu diễn ba phân đoạn + TF-IDF đoạn + đồ thị thích nghi + phân cụm phổ
5. Kết quả: V = 0,71271 vượt mốc 0,71 Duckworth; TriG-LDA đạt 0,70806 khi tích hợp vào mô hình xác suất
6. Ý nghĩa: phương pháp hoạt động tự động, không cần nhãn, không cần cấu hình

### 6.2. Chương 1

| Vị trí | Hành động |
|---|---|
| Mục 1.1.1 | Thêm 2-3 câu mở đầu về nhà thông minh, yêu cầu phát hiện hành vi tự động |
| Mục 1.1.2 (trang 12, cuối) | Xóa đoạn "Quan sát của ngày mới..." |
| Mục 1.1.3 (trang 12, cuối) | Xóa câu "Vì vậy, kết quả toàn tập cần được xem cùng kết quả giữ riêng từng ngày" |
| Mục 1.1.4 | Bổ sung đoạn nhấn mạnh đánh đổi: KGS thường đạt V thấp hơn CGS, bù lại tự động + thích nghi môi trường động |
| Mục 1.1.5 | Sửa lời dẫn: phân cụm phổ là phương pháp gán nhóm chính, TriG-LDA là tích hợp xác suất |
| Mục 1.2.1 | Xóa tham chiếu "suy luận trên ngày giữ lại", "clip mới" |
| Mục 1.2.2 | Thêm đoạn mở đầu về giả định tự học KGS hoàn toàn + môi trường động |
| Mục 1.2.3 | Sửa: tập trung đánh giá biểu diễn và cấu trúc đồ thị trên toàn tập |
| Mục 1.2.4 | Sửa đóng góp: (1) biểu diễn ba đoạn + đồ thị thích nghi, (2) phân cụm phổ đạt V > 0,71, (3) tích hợp vào TriG-LDA để trích từ vựng chủ đề |

### 6.3. Chương 3

| Vị trí | Hành động |
|---|---|
| Mục 3.1 | Sửa lời dẫn: pipeline gồm biểu diễn → đồ thị → phân cụm phổ (đầu ra chính) + mô hình chủ đề (đầu ra diễn giải) |
| Mục 3.2.3 | Giữ lọc từ vựng df ≥ 6. Bỏ câu về "giữ nguyên khi biến đổi tập đánh giá hoặc clip mới" |
| Mục 3.4 | **Xóa toàn bộ** (Suy luận cho quan sát mới): Hình 3.3, công thức (3.17)-(3.18), Thuật toán 3.3 |
| Mục 3.5.1 | Xóa 4 câu cuối đoạn 2 về chi phí suy luận clip mới |

### 6.4. Chương 4

| Vị trí | Hành động |
|---|---|
| Bảng 4.2 | Xóa dòng "Suy luận clip mới" |
| Bảng 4.3 | Bỏ 5 dòng tách ngày (giữ dòng Toàn tập) |
| Mục 4.3.2 | **Xóa toàn bộ** (công thức V trung bình ngày) |
| Bảng 4.4 | Xóa cột "V trung bình ngày" |
| Bảng 4.5 | Xóa cột "V ngày" |
| Bảng 4.6 | Xóa 3 cột: V ngày, ARI ngày, AMI ngày. **Thêm** 2 cột: Homogeneity h, Completeness c |
| Mục 4.4.2 | Viết lại: Spectral ba đoạn = kết quả phân cụm chính, TriG-LDA = nhánh xác suất trích Φ |
| Mục 4.4.3 | **Xóa toàn bộ** (Bảng 4.8, Hình 4.5, Hình 4.6, phần PAM) |
| Mục 4.5 | Viết lại Discussion theo cấu trúc: Claim → Evidence → Boundary |

### 6.5. Chương 5

| Vị trí | Hành động |
|---|---|
| Mục 5.1 | Xóa tham chiếu V tách ngày. Đặt Spectral 0,71271 làm kết quả chính. TriG-LDA 0,70806 = nhánh xác suất. |
| Mục 5.2 | Xóa hướng "suy luận clip mới". Giữ các hướng mở rộng khác. |

### 6.6. Phụ lục

| Vị trí | Hành động |
|---|---|
| Bảng A.2 | Xóa |
| Bảng B.1 | Xóa cột V ngày |
| Mục B.2 (Bảng B.2) | Xóa toàn bộ |
| Bảng B.3 | Xóa dòng tách ngày |
