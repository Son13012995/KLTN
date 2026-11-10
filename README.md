# Khóa luận tốt nghiệp: Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người

Kho lưu trữ này chứa mã nguồn thực nghiệm, dữ liệu tiền xử lý, kết quả tái lập, bản thảo khóa luận chính thức (`Pre_final.docx`), slide bảo vệ và tài liệu kiểm toán của khóa luận tốt nghiệp đại học:

> **Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người**
> *(A Study on Unsupervised Self-Learning Techniques for Human Behavior Analysis)*

---

## 1. Mục tiêu nghiên cứu và cấu trúc phương pháp trong khóa luận chính thức (`Pre_final.docx`)

Nghiên cứu giải quyết bài toán **phân tích và gom cụm không giám sát hành vi sinh hoạt con người từ quan sát khung xương RGB-D và vật thể trong nhà thông minh** trên bộ dữ liệu chuẩn Leeds/QSR (**493 đoạn quan sát**, **11 lớp hành vi tham chiếu**, **14 tâm vật thể học tự động**, từ điển **2.875 mã đồ thị không gian–thời gian / graphword** sau lọc ngưỡng tần suất tài liệu $\tau_{\mathrm{df}} = 6$). Ranh giới các đoạn quan sát và số cụm $K = 11$ được cho trước theo giao thức chuẩn; nhãn hành vi thực **không** được sử dụng trong quá trình học mà chỉ dùng để tính độ đo đánh giá sau khi thuật toán hội tụ.

Khóa luận chính thức ([`KHOA_LUAN_TSSC_2026_10_29/Pre_final.docx`](KHOA_LUAN_TSSC_2026_10_29/Pre_final.docx)) trình bày hai đóng góp phương pháp gắn kết chặt chẽ và khớp tuyệt đối với mã nguồn thực nghiệm:

1. **Nhánh phân cụm chính — TSSC (`Three-Segment Spectral Clustering` / Phân cụm phổ ba phân đoạn thời gian)**:
   - Chia mỗi đoạn quan sát thành $m = 3$ phân đoạn thời gian chuẩn hóa $[0, 1/3), [1/3, 2/3), [2/3, 1]$ dựa trên trung điểm thời gian xuất hiện của mỗi quan hệ bộ ba QSR $t(\tau) = \frac{t_{\mathrm{start}}(\tau) + t_{\mathrm{end}}(\tau)}{2 T_d} \in [0, 1]$, tạo biểu diễn ghép nối 3 phân đoạn $H \in \mathbb{N}_0^{D \times 3V}$ ($3V = 8.625$ chiều).
   - Áp dụng trọng số TF-IDF dưới tuyến tính $\mathrm{tf}_{d,f} = 1 + \ln(H_{d,f})$ khi $H_{d,f} > 0$, chuẩn hóa $\ell_2$ theo hàng và xây dựng đồ thị tương đồng tự hiệu chỉnh thang đo cục bộ Zelnik-Manor & Perona với số láng giềng $q = \lceil\sqrt{D}\rceil = 23$ trên $D = 493$ đoạn.
   - Phân cụm phổ chuẩn hóa đối xứng $L_{\mathrm{sym}} = I - D_\delta^{-1/2} W D_\delta^{-1/2}$ với tọa độ phổ tái tỷ lệ bậc nút $Y = D_\delta^{-1/2} U$. Trên toàn tập 493 đoạn (trung bình 5 hạt giống ngẫu nhiên `501..505`), **TSSC đạt $V\text{-measure} = 0,71271 \pm 0,00000$, $\text{ARI} = 0,51038$, $\text{AMI} = 0,69795$**, tăng **$+0,09780$ điểm V-measure** so với mô hình cơ sở Gibbs LDA tái lập cùng giao thức ($V = 0,61491$).

2. **Nhánh mở rộng chủ đề xác suất — TriG-LDA (`Tri-segment Graph-regularized LDA` / Mô hình chủ đề LDA điều chuẩn đồ thị ba phân đoạn)**:
   - Kết hợp ma trận đếm toàn đoạn $C$ và 3 phân đoạn thời gian $X = [C, H_0, H_1, H_2] \in \mathbb{N}_0^{D \times 4V}$ ($F = 4V = 11.500$ đặc trưng), khởi tạo ấm (warm-start) tỷ lệ $(1-\varepsilon, \varepsilon/(K-1)) = (0,9;\; 0,01)$ từ nhãn phân cụm TSSC.
   - Tối ưu mục tiêu hậu nghiệm cực đại (MAP) có phạt trơn Laplace đồ thị tự hiệu chỉnh với tiên nghiệm Dirichlet $\alpha = 1,5$ ($a = \alpha - 1 = 0,5$), $\beta = 1 + 0,03/4 = 1,0075$ và hệ số điều chuẩn $\lambda = \rho D^{-1} \sum_{d,w} x_{dw}$ ($\rho = 1$) bằng thuật toán EM tổng quát kết hợp giải phương trình bậc hai lồi có ràng buộc từng hàng (3 lượt quét Gauss–Seidel $\times$ 55 bước chia đôi trên biên dịch JIT Numba).
   - Bảo toàn cấu trúc phân cụm (**$V\text{-measure} = 0,70806 \pm 0,00000$, độ đầy đủ $c = 0,75567$**, hội tụ tại vòng lặp 580 trên cả 5 hạt giống) đồng thời cung cấp phân phối xác suất chủ đề–từ vựng $\Phi_{kw}$ và tài liệu–chủ đề $\Theta_{dk}$ phục vụ diễn giải ngữ nghĩa và truy vấn hành vi.

---

## 2. Chạy và kiểm tra toàn bộ dự án từ một lệnh duy nhất

Tất cả thao tác kiểm tra tính toàn vẹn, đối chiếu kết quả khóa luận và chạy lại thực nghiệm đều đi qua tệp điểm vào gốc [`CHAY_THUC_NGHIEM.py`](CHAY_THUC_NGHIEM.py). Quy trình chi tiết được mô tả trong [`PROTOCOL_THUC_NGHIEM.md`](PROTOCOL_THUC_NGHIEM.md).

### Cấu hình biến môi trường (`.env_example`)

Kho lưu trữ cung cấp sẵn tệp cấu hình mẫu [`.env_example`](.env_example) chứa các biến môi trường đảm bảo tính tất định đa luồng (`OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`), mã hóa `PYTHONUTF8=1` và thư mục đệm biên dịch JIT (`NUMBA_CACHE_DIR`). Toàn bộ thực nghiệm chạy cục bộ (offline) và không yêu cầu khóa API bên ngoài:

```powershell
Copy-Item .env_example .env
```

### Lệnh chạy chuẩn (PowerShell trên Windows)

1. Kiểm tra nhanh môi trường, mã băm SHA-256 dữ liệu đóng băng và đối chiếu toàn bộ số liệu trong khóa luận (~2 giây):
   ```powershell
   .\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py
   ```
2. Chỉ kiểm tra điều kiện tiên quyết và mã băm SHA-256 của 10 tệp nguồn/dữ liệu đăng ký:
   ```powershell
   .\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --check
   ```
3. Chạy lại toàn bộ thực nghiệm từ đầu (tính lại điểm TSSC, TriG-LDA, bảng cắt bỏ thành phần, khảo sát số đoạn $m$, kiểm định lồng nhau 5-fold, hội tụ MAP, truy vấn chủ đề và 9 bài kiểm thử đơn vị; ~25–30 giây):
   ```powershell
   .\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section all
   ```
4. Chạy riêng từng phần thực nghiệm:
   ```powershell
   .\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section scores
   .\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section ablation
   .\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section nested
   .\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section tests
   ```

Mỗi lần chạy tạo một thư mục biên bản độc lập tại `thesis_protocol/results/<run_id>/` (gồm `protocol_summary.json` và `BAO_CAO_CHAY.md`) mà **không ghi đè** các kết quả đóng băng trong kho lưu trữ.

---

## 3. Cấu trúc kho lưu trữ

| Đường dẫn | Vai trò |
|---|---|
| [`CHAY_THUC_NGHIEM.py`](CHAY_THUC_NGHIEM.py) | Điểm vào duy nhất để kiểm tra môi trường, xác thực dữ liệu và chạy lại toàn bộ thực nghiệm khóa luận. |
| [`PROTOCOL_THUC_NGHIEM.md`](PROTOCOL_THUC_NGHIEM.md) | Quy trình thực nghiệm từng bước, giải thích các phần chạy, đầu vào, đầu ra và tiêu chí đạt. |
| [`.env_example`](.env_example) | Tệp mẫu cấu hình biến môi trường tái lập tất định (`PYTHONUTF8`, giới hạn luồng BLAS/OpenMP, đường dẫn cache Numba). |
| [`thesis_protocol/`](thesis_protocol/) | Trình điều phối thực nghiệm hợp nhất (`runner.py`), kiểm tra mã băm SHA-256 và xuất báo cáo kiểm định. |
| [`KHOA_LUAN_TSSC_2026_10_29/`](KHOA_LUAN_TSSC_2026_10_29/) | **Khóa luận tốt nghiệp chính thức** ([`Pre_final.docx`](KHOA_LUAN_TSSC_2026_10_29/Pre_final.docx)), bản thảo chương 1–5 (`_work/chuong1.md`..`chuong5.md`), phụ lục toán học (`_work/appendices_v2.py`), đồ thị chuẩn xuất bản (`figures/`) và biên bản kiểm định (`_work/QA_*.json`). |
| [`Trinh_chieu_10_phut_2026_11_08_v2/`](Trinh_chieu_10_phut_2026_11_08_v2/) | Bộ slide bảo vệ khóa luận 10 phút chuẩn UET-FIT (bản hiện hành `V5` trong `output/` và bản cập nhật mới nhất `V6_2026_11_10/output/`), kèm kịch bản thuyết trình và biên bản rà soát. |
| [`graph_topic_duration_study/`](graph_topic_duration_study/) | Mã nguồn và kết quả đóng băng của mô hình mở rộng chủ đề **TriG-LDA** (`gt_core.py`, `gt_common.py`, `gt_run.py`, `outputs/v1/`). |
| [`final_temporal_study/`](final_temporal_study/) | Mã nguồn và dữ liệu tiền xử lý chuẩn của nhánh phân cụm chính **TSSC** (`core.py`, `common.py`, `outputs/v1/prepared.joblib`, `splits.json`). |
| [`v7_pre2018_validation/`](v7_pre2018_validation/) | Kiểm định đối chứng tiền-2018: đồ thị tự hiệu chỉnh Zelnik-Manor & Perona, kiểm định chéo lồng nhau 5-fold (`pipeline.py`, `outputs/v1/`). |
| [`duckworth_reproduction/`](duckworth_reproduction/) | Tái lập cơ sở bộ mã hóa QSR và mô hình Gibbs LDA theo công trình của Duckworth et al. (AAAI 2017 / Luận án Tiến sĩ 2017). |
| [`KHOA_LUAN_CHINH_THUC_2026_10_28/`](KHOA_LUAN_CHINH_THUC_2026_10_28/) & [`KHOA_LUAN_MOI_2026_10_25/`](KHOA_LUAN_MOI_2026_10_25/) | Các phiên bản bản thảo khóa luận giai đoạn trước (lưu trữ đối chứng lịch sử phát triển). |
| [`QUAN_LY_DU_AN/`](QUAN_LY_DU_AN/) & [`tools/`](tools/) | Báo cáo kiểm toán kho lưu trữ (`BAO_CAO_KIEM_TOAN_DU_AN.md`), phân loại tệp và tập lệnh xác minh tự động (`tools/verify_project.py`). |

---

## 4. Kết quả thực nghiệm chính và đối chiếu Mã nguồn – Khóa luận (`Pre_final.docx`)

### 4.1. Bảng đối chiếu toàn tập 493 đoạn quan sát (Bảng 4.6 trong `Pre_final.docx`, 5 hạt giống `501..505`)

| Phương pháp / Cấu hình | Homogeneity ($h$) | Completeness ($c$) | V-measure ($V$) | ARI | AMI | Độ lệch chuẩn $V$ (5 seed) |
|---|---:|---:|---:|---:|---:|---:|
| **Gibbs LDA cơ sở tái lập** ($C$, 1 phân đoạn) | 0,58209 | 0,65178 | **0,61491** | 0,41829 | 0,59463 | 0,03142 |
| **TSSC — Phân cụm phổ 3 phân đoạn (Phương pháp chính)** | **0,68386** | 0,74409 | **0,71271** | **0,51038** | **0,69795** | **0,00000** |
| **TriG-LDA ($\rho = 1$, Mở rộng chủ đề từ TSSC)** | 0,66609 | **0,75567** | **0,70806** | 0,47228 | 0,69255 | **0,00000** |
| Khởi tạo TSSC + EM chủ đề không đồ thị ($\rho = 0$) | 0,68077 | 0,74208 | 0,71010 | 0,50567 | 0,69520 | 0,00000 |
| Đồ thị + LDA trên đếm toàn đoạn $C$ (không chia 3 đoạn) | 0,65458 | 0,74903 | 0,69863 | 0,45551 | 0,68265 | 0,00000 |
| Đồ thị đồng nhất bán kính cố định (không tự hiệu chỉnh $\sigma_i$) | 0,57503 | 0,72255 | 0,64041 | 0,38866 | 0,62101 | 0,00000 |
| Tự hiệu chỉnh + phân cụm bình phương tối thiểu (K-means trực tiếp) | 0,58815 | 0,65963 | 0,62184 | 0,42097 | 0,60187 | 0,00000 |

*(Ghi chú giao thức: Con số V-measure $\approx 0,63$ trên 487 đoạn với ngưỡng hậu nghiệm $> 0,3$ và SVM tuyến tính có giám sát 5-fold CV $V = 0,71$ trong luận án Duckworth thuộc giao thức đánh giá khác; bảng trên so sánh trực tiếp các phương pháp không giám sát trên cùng toàn bộ 493 đoạn mà không loại mẫu).*

### 4.2. Ánh xạ công thức trong `Pre_final.docx` sang mã nguồn thực thi

| Thành phần trong Khóa luận (`Pre_final.docx`) | Công thức / Thuật toán | Tệp mã nguồn và hàm hiện thực chính xác |
|---|---|---|
| Chia 3 phân đoạn theo trung điểm thời gian $t(\tau) = \frac{t_{\mathrm{start}} + t_{\mathrm{end}}}{2 T_d}$ | Công thức (3.1)–(3.3) | [`final_temporal_study/core.py`](final_temporal_study/core.py) (`build_mid_segment_counts`, `m = 3`) |
| Lọc ngưỡng tần suất tài liệu $\tau_{\mathrm{df}} = 6$ ($V = 2.875$) và TF-IDF dưới tuyến tính chuẩn hóa $\ell_2$ | Công thức (3.4)–(3.5) | [`final_temporal_study/core.py`](final_temporal_study/core.py) (`sublinear_tfidf`) |
| Đồ thị láng giềng tự hiệu chỉnh thang đo cục bộ Zelnik-Manor & Perona ($q = \lceil\sqrt{D}\rceil = 23$) | Công thức (3.6)–(3.8) | [`v7_pre2018_validation/pipeline.py`](v7_pre2018_validation/pipeline.py) (`self_tuning_affinity`) |
| Phân cụm phổ chuẩn hóa đối xứng **TSSC** ($L_{\mathrm{sym}}$, tọa độ phổ $Y = D_\delta^{-1/2}U$, ARPACK + K-means) | Công thức (3.9), Thuật toán 3.1 | [`v7_pre2018_validation/pipeline.py`](v7_pre2018_validation/pipeline.py) (`spectral_cluster`) |
| Ghép đặc trưng toàn cục & 3 phân đoạn $X = [C, H_0, H_1, H_2] \in \mathbb{N}_0^{D \times 4V}$ ($F = 11.500$) | Công thức (3.10) | [`graph_topic_duration_study/gt_core.py`](graph_topic_duration_study/gt_core.py) (`run_trig_lda`) |
| Khởi tạo ấm từ TSSC ($\varepsilon = 0,1$) & cập nhật EM có điều chuẩn đồ thị Laplace (**TriG-LDA**) | Công thức (3.11)–(3.16), Thuật toán 3.2–3.3 | [`graph_topic_duration_study/gt_core.py`](graph_topic_duration_study/gt_core.py) (`warm_theta`, `quadratic_row`, `run_trig_lda`) |

---

## 5. Xác minh tự động

Để kiểm tra độc lập toàn bộ mã băm SHA-256 và đối chiếu số liệu khóa luận từ dòng lệnh:

```powershell
.\.venv-thesis\Scripts\python.exe .\tools\verify_project.py
```

Hoặc sử dụng điểm vào chính:

```powershell
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --check
```
