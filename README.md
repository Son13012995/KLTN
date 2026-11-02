# Nghiên cứu tự học không giám sát hành vi con người

> **Đề tài:** Nghiên cứu kỹ thuật học không giám sát để phân tích hành vi con người trong môi trường robot thông minh.  
> **Bộ dữ liệu chính:** Leeds Kitchen Dataset (493 clip hoạt động nhà bếp, 11 hành vi tham chiếu, 5 ngày ghi hình độc lập).  
> **Phương pháp đề xuất chính:** TriG-LDA (`map_joint_spectral_r1` — Mô hình chủ đề kết hợp phân đoạn 3 mốc thời gian, điều chuẩn đồ thị quan hệ và thời lượng).  
> **Cập nhật mốc giao thức:** Tháng 10–11/2026.

---

## 1. Điểm Vào & Hướng Dẫn Thực Nghiệm Nhanh

1. **Giao thức thực nghiệm duy nhất**:
   - Sử dụng [PROTOCOL_THUC_NGHIEM.md](PROTOCOL_THUC_NGHIEM.md) và điểm chạy [CHAY_THUC_NGHIEM.py](CHAY_THUC_NGHIEM.py).
   - Chạy kiểm tra nhanh (mặc định đối chiếu kết quả đã lưu, không fit lại):
     ```powershell
     python CHAY_THUC_NGHIEM.py
     ```
   - Cài đặt môi trường độc lập `.venv-thesis`:
     ```powershell
     powershell -NoProfile -ExecutionPolicy Bypass -File .\thesis_protocol\setup_windows.ps1
     ```
     Hoặc cài đặt thủ công:
     ```powershell
     py -3.12 -m venv .venv-thesis
     .\.venv-thesis\Scripts\python.exe -m pip install -r .\thesis_protocol\requirements.txt
     .\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --check
     ```
2. **Quản lý danh mục tệp & Bằng chứng**:
   - Xem [QUAN_LY_DU_AN/PHAN_LOAI_TEP.md](QUAN_LY_DU_AN/PHAN_LOAI_TEP.md) để tra cứu vai trò từng tệp mã nguồn, dữ liệu đặc trưng và mô hình.
   - Bảng ánh xạ tệp nghiên cứu: [QUAN_LY_DU_AN/DANH_MUC_TEP_NGHIEN_CUU.csv](QUAN_LY_DU_AN/DANH_MUC_TEP_NGHIEN_CUU.csv).
3. **Cấu trúc luận văn**:
   - Đề cương chi tiết 5 chương: [KHUNG_KHOA_LUAN_2026_10_22/DE_CUONG_CHI_TIET.md](KHUNG_KHOA_LUAN_2026_10_22/DE_CUONG_CHI_TIET.md).
   - Mã giả và sơ đồ giải thuật: [KHUNG_KHOA_LUAN_2026_10_22/SO_DO_VA_MA_GIA.md](KHUNG_KHOA_LUAN_2026_10_22/SO_DO_VA_MA_GIA.md).

---

## 2. Bản Đồ Tài Liệu Báo Cáo & Nghiên Cứu

Tất cả tài liệu giải thích chi tiết, kịch bản thuyết trình và báo cáo tiến độ được lưu trữ tại [BAO_CAO_CHO_CO/](BAO_CAO_CHO_CO/):

### 📌 Dành Cho Giảng Viên Hướng Dẫn & Hội Đồng

| Thứ tự | Mục tiêu | Tài liệu cần đọc | Nội dung chính |
| :---: | :--- | :--- | :--- |
| **1** | **Báo cáo mô hình TriG-LDA** | [17_TLDA_DO_THI_DURATION_2026_10_21.md](BAO_CAO_CHO_CO/17_TLDA_DO_THI_DURATION_2026_10_21.md) | Báo cáo chi tiết phương pháp TriG-LDA: điều chuẩn đồ thị, thời lượng, 10 seed và chẩn đoán phân cụm. |
| **2** | **Căn cứ chọn 3 phân đoạn thời gian** | [13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md](BAO_CAO_CHO_CO/13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md) | Căn cứ thực nghiệm quét phân đoạn $m=1\dots 8$, cơ chế midpoint và tính thưa trên Spectral. |
| **3** | **Báo cáo tổng kết toàn diện** | [11_TONG_KET_XIN_DINH_HUONG_2026_10_15.md](BAO_CAO_CHO_CO/11_TONG_KET_XIN_DINH_HUONG_2026_10_15.md) | Tổng hợp 11 chặng nghiên cứu, bảng đối chứng 10 mô hình, kết quả trung thực và các điểm định hướng. |
| **4** | **Slide trình chiếu báo cáo** | [BAO_CAO_NGHIEN_CUU.pptx](BAO_CAO_CHO_CO/BAO_CAO_NGHIEN_CUU.pptx) | Bộ slide PowerPoint chuẩn bị cho buổi báo cáo tiến độ. |
| **5** | **Thẩm định tính mới thuật toán** | [07_KIEM_TRA_TINH_MOI_V7.md](BAO_CAO_CHO_CO/07_KIEM_TRA_TINH_MOI_V7.md) | Rà soát học thuật: đối chiếu cải tiến với các công trình tiền nhiệm (Sridhar 2010, Zelnik-Manor 2004, Damle 2019). |

### 📖 Dành Cho Người Thực Hiện & Tái Lập Kỹ Thuật

| Thứ tự | Chủ đề | Tài liệu | Nội dung chi tiết |
| :---: | :--- | :--- | :--- |
| **1** | **Đọc hiểu bài báo nguồn Duckworth 2017** | [01_DOC_HIEU_DUCKWORTH.md](BAO_CAO_CHO_CO/01_DOC_HIEU_DUCKWORTH.md) | Phân tích chi tiết nhánh B1: biểu diễn QSR graphlet, mô hình túi từ (Bag-of-Words) và Gibbs LDA. |
| **2** | **Đọc hiểu LP-Mine & Rashidi** | [02_DOC_HIEU_LP_MINE_VA_RASHIDI.md](BAO_CAO_CHO_CO/02_DOC_HIEU_LP_MINE_VA_RASHIDI.md) | Khảo sát 2 hướng tiếp cận trong 3 bài báo được giao: khai phá chuỗi vị trí GPS và mẫu tuần tự. |
| **3** | **Sổ tay thuật toán & tính tay** | [05_SO_TAY_HIEU_THUAT_TOAN.md](BAO_CAO_CHO_CO/05_SO_TAY_HIEU_THUAT_TOAN.md) | Giải thích toán học: tính khoảng cách QSR, đồ thị tương quan, DTW và phân cụm phổ kèm ví dụ tính tay. |
| **4** | **Phương pháp TriG-LDA chi tiết** | [graph_topic_duration_study/METHODS.md](graph_topic_duration_study/METHODS.md) | Đặc tả mô hình xác suất MAP, generalized EM, giải hàng simplex, Gibbs khởi tạo hợp lệ và query. |
| **5** | **Kịch bản thuyết trình & Hỏi đáp (Q&A)** | [04_KICH_BAN_TRINH_BAY_VA_QA.md](BAO_CAO_CHO_CO/04_KICH_BAN_TRINH_BAY_VA_QA.md) | Bộ câu hỏi phản biện thường gặp của hội đồng và hướng dẫn trả lời tự tin, đúng bản chất khoa học. |

---

## 3. Cấu Trúc Repository

Kho mã nguồn được tổ chức module hóa, phân định rành mạch giữa điểm chạy duy nhất, các nhánh nghiên cứu và tài liệu báo cáo:

```text
.
├── CHAY_THUC_NGHIEM.py             # Điểm chạy duy nhất cho toàn bộ thực nghiệm khóa luận
├── PROTOCOL_THUC_NGHIEM.md         # Hướng dẫn chi tiết các chế độ chạy, kiểm tra và tái lập
├── README.md                       # [TÀI LIỆU NÀY] Hướng dẫn tổng thể, mục lục và bản đồ toàn dự án
├── .gitignore                      # Bộ lọc loại trừ môi trường (.venv), dữ liệu thô lớn và file tạm
├── .gitattributes                  # Cấu hình thuộc tính Git
│
├── thesis_protocol/                # Module giao thức thống nhất
│   ├── runner.py                   # Bộ điều phối thực nghiệm (replay, kiểm tra hash, fresh fit)
│   ├── setup_windows.ps1           # Script thiết lập môi trường Python 3.12 trên Windows
│   └── requirements.txt            # Danh sách gói phụ thuộc đã khóa phiên bản
│
├── graph_topic_duration_study/     # [NHÁNH CHÍNH] Mô hình TriG-LDA (Chương 3 & 4)
│   ├── gt_core.py                  # Lõi thuật toán MAP, Generalized EM, Solver Simplex, Inference
│   ├── gt_common.py                # Cấu hình 20 ứng viên tham số, nạp dữ liệu và đăng ký bằng chứng
│   ├── gt_evaluate.py              # Đánh giá V-measure, ARI, AMI, Nested selection và Bootstrap
│   ├── gt_test.py                  # Bộ 9 kiểm thử đơn vị cho thuật toán lõi
│   ├── METHODS.md                  # Văn bản đặc tả mô hình xác suất toán học
│   └── README.md                   # Hướng dẫn chạy và tái lập riêng cho nhánh TriG-LDA
│
├── final_temporal_study/           # Nghiên cứu phân đoạn thời gian (m = 1..8) & Phân cụm phổ
│   ├── core.py                     # Thuật toán phân đoạn thời gian và trích xuất đặc trưng đoạn
│   ├── run.py                      # Thực thi quét số đoạn và cấu hình tham số
│   └── evaluate.py                 # Đánh giá V-measure trên tập toàn thể và tập tách ngày
│
├── duckworth_reproduction/         # Tái lập công trình nền tảng Duckworth 2017 (Nhánh B1)
│   ├── src/                        # Mã nguồn biểu diễn QSR graphlets và Gibbs LDA
│   ├── configs/                    # Tham số thực nghiệm chuẩn của bài báo nguồn
│   ├── scripts/                    # Các kịch bản chạy đường ống trích xuất
│   └── tests/                      # Kiểm thử tính toàn vẹn của mô hình nền tảng
│
├── classical_sequence_study/       # Nghiên cứu chuỗi cổ điển (DTW, K-medoids, Skeleton)
├── adaptive_graphlet_study/        # Nghiên cứu chia đoạn thích nghi theo clip
├── soft_gaussian_centroid_study/   # Đối chứng gán tâm L2 và phân bố Gaussian mềm (PAM)
├── spectral_soft_transfer_study/   # Nghiên cứu chuyển tiếp phân cụm phổ sang cụm mềm
├── cross_day_generalization/       # Nghiên cứu đánh giá khái quát hóa qua ngày mới (Unseen Day)
├── history_transition_study/       # Nghiên cứu ma trận chuyển trạng thái và cập nhật gia tăng
├── lp_mine_reproduction/           # Nghiên cứu khảo sát hướng khai phá quỹ đạo di chuyển (LP-Mine)
├── v7_pre2018_validation/          # Thẩm định tiền lệ học thuật các kỹ thuật trước năm 2018
├── v8_predictive_structure/        # Nghiên cứu dự báo cấu trúc hành vi (Brier score, Phụ lục E)
│
├── BAO_CAO_CHO_CO/                 # Báo cáo định kỳ 01-17, slide thuyết trình và tài liệu thẩm định
├── KHUNG_KHOA_LUAN_2026_10_22/     # Đề cương chi tiết 5 chương, mã giả, sơ đồ giải thuật
└── QUAN_LY_DU_AN/                  # Phân loại vai trò tệp, từ điển thuật ngữ và danh mục kiểm kê
```

---

## 4. Bảng Kết Quả Thực Nghiệm Đối Sánh Cốt Lõi

Số liệu tổng hợp từ các lượt chạy chuẩn hóa trên bộ dữ liệu Leeds Kitchen (493 clip, 11 hành vi, 5 ngày ghi hình độc lập):

| Phương pháp nghiên cứu | V-measure Toàn tập | V-measure Tách ngày (Macro Unseen Day) | Vai trò trong Khóa luận |
| :--- | :---: | :---: | :--- |
| **LDA gốc (Duckworth 2017)** | 0,6149 | 0,5658 | Mô hình nền tảng tái lập (Baseline nguồn). |
| **PCA32 + K-means** | 0,6852 | 0,5958 | Baseline nén tuyến tính đối chứng. |
| **Histogram + K-medoids (L2)** | 0,6449 | **0,6580** | Baseline khoảng cách trực tiếp, bền vững trên ngày mới. |
| **Phân cụm phổ V7 (1 đoạn)** | 0,6811 | 0,5867 | Cải tiến phân cụm phổ không phân đoạn thời gian. |
| **Phân cụm phổ 3 đoạn ($m=3$)** | **0,7127** | 0,5903 | Mốc cực đại trên toàn tập, chứng minh giá trị chia 3 đoạn. |
| **PAM + Hellinger + L2 (3 đoạn)** | 0,6690 | **0,6903** | Mốc tách ngày mạnh nhất trên nhánh tâm cụm. |
| **TriG-LDA (Đề xuất chính)** | **0,7081** | **0,6150** | Mô hình chủ đề xác suất hoàn chỉnh, có điều chuẩn đồ thị và thời lượng. |
| **TriG-LDA (Bỏ điều chuẩn đồ thị)** | 0,6592 | 0,6249 | Thực nghiệm loại bỏ thành phần (Ablation study). |

---

## 5. Hướng Dẫn Tái Lập Qua Điểm Chạy Thống Nhất

Tất cả các nội dung số liệu trong khóa luận đều có thể kiểm tra trực tiếp qua lệnh:

```powershell
# 1. Kiểm tra môi trường và tính toàn vẹn của mã / dữ liệu đặc trưng đã khóa
python CHAY_THUC_NGHIEM.py --check

# 2. Chạy đối chiếu điểm số V-measure, ARI, AMI (Mục 4.4.2 & 4.4.4)
python CHAY_THUC_NGHIEM.py --section scores

# 3. Phân tích loại bỏ thành phần (Ablation study, Mục 4.4.3)
python CHAY_THUC_NGHIEM.py --section ablation

# 4. Kiểm tra phân bố và suy luận trên ngày mới (Chương 3.4 & 4.4.5)
python CHAY_THUC_NGHIEM.py --section query --query-day 2016-04-08

# 5. Chạy toàn bộ các bài kiểm tra đối chiếu
python CHAY_THUC_NGHIEM.py --section all
```

*Lưu ý:* Mặc định chế độ chạy là đối chiếu kết quả đã lưu (`replay`) để tiết kiệm thời gian. Để huấn luyện lại từ đầu trên đặc trưng đã chuẩn bị, sử dụng tùy chọn `--fresh` như được mô tả trong [PROTOCOL_THUC_NGHIEM.md](PROTOCOL_THUC_NGHIEM.md).
