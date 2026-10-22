# Sơ đồ và mã giả để duyệt phương pháp

Tài liệu bổ sung cho Chương 3 của [đề cương](DE_CUONG_CHI_TIET.md). Các sơ đồ, mã giả và ví dụ dưới đây mô tả cấu hình TriG-LDA đã triển khai; chưa phải toàn văn chương. Chúng không bổ sung thuật toán mới hoặc thay đổi mô hình đã khóa.

## 1 Kịch bản và ranh giới hệ thống

![Kịch bản phân nhóm clip quan sát trong nhà](hinh/01_kich_ban.svg)

**Chú thích dự kiến cho Hình 1.1:** Robot/cảm biến quan sát người và đồ vật trong không gian bếp. Phương pháp tiếp nhận clip đã phân đoạn, mã hóa quan hệ và trả phân phối chủ đề cùng mã nhóm để người vận hành xem xét. Sơ đồ là minh họa chức năng, không phải ảnh hệ robot do khóa luận triển khai.

Ranh giới cần giữ: dữ liệu cảm nhận và ranh giới clip được cung cấp; phương pháp không tự đặt tên hành vi, không điều khiển robot và chưa xử lý nhân quả một clip chưa kết thúc. Nhãn hành vi tham chiếu chỉ phục vụ chấm điểm hoặc chọn cấu hình ở vòng validation được công bố.

## 2 Kiến trúc huấn luyện

![Hai nhánh số đếm và đồ thị trong huấn luyện TriG-LDA](hinh/02_huan_luyen.svg)

**Chú thích dự kiến cho Hình 3.1:** Số đếm toàn clip ghép với ba đoạn đi vào likelihood của mô hình chủ đề. Một bộ mã hóa hard3 TF-IDF riêng dựng đồ thị và cung cấp phân hoạch Spectral để khởi tạo. Θ và Φ tiếp tục được tối ưu; nhãn train lấy từ Θ cuối.

Hai bộ lọc từ vựng đều chỉ fit trên train nhưng có thể giữ các cột khác nhau. Đồ thị giữa clip khác với interval graph dùng tạo graphlet. Khi bỏ phạt đồ thị, nhánh Spectral vẫn có thể dùng để khởi tạo: “bỏ điều chuẩn” không đồng nghĩa “bỏ mọi thông tin từ đồ thị”.

## 3 Mã giả huấn luyện TriG-LDA

Đầu vào là dữ liệu biểu diễn và khoảng xuất hiện của các clip train; cấu hình gồm K, số đoạn m=3, ngưỡng df, seed, α, β, ρ và tiêu chí dừng. Nhãn hành vi không phải đối số của bộ học. Chương 3 dùng ký hiệu tổng quát; giá trị cấu hình đã chạy đặt ở bảng Chương 4.

```text
THUẬT TOÁN 3.1  FIT_TRIG_LDA
Đầu vào: dữ liệu clip train; cấu hình đã định trước
Đầu ra: Θ_train, Φ, nhãn train, bộ mã hóa, đồ thị và hồ sơ hội tụ

1. Học mask chủ đề từ df của counts toàn clip trên train.
   Dùng cùng mask graphword cho counts và ba kênh thời gian.
2. Với mỗi occurrence (v, s, e) trong clip dài T:
       t = (s + e) / (2T)
       b = min(2, floor(3t))
       C[v] += 1; H[b, v] += 1
   Tạo X = [C, H_0, H_1, H_2] sau mask.
   Kiểm tra X không âm và tổng hàng là 2 lần count được giữ.
3. Học mask và IDF riêng của nhánh graph từ hard3 train.
   G = L2_normalize(log(1 + hard3_kept) × IDF_train).
   Dựng W đối xứng bằng kernel tự điều chỉnh trên lân cận của G.
   Chuẩn hóa W về bậc có trọng số trung bình 1; đặt L = diag(W1) − W.
4. Chạy Spectral trên W với K cụm và seed đã cho.
   Chuẩn hóa tên cụm z theo thứ tự xuất hiện đầu tiên.
5. Khởi tạo Θ_d = 0,9 × one_hot(z_d) + 0,1/K.
   Đặt a = α − 1, b_prior = β − 1.
   Φ = row_normalize(Θᵀ X + b_prior).
   λ = ρ × mean_d(sum_w X_dw).
   Tính J ban đầu; stable = 0.
6. Lặp cho tới ngân sách tối đa:
   a. Với mỗi X_dw > 0:
          r_dwk = Θ_dk Φ_kw / sum_l(Θ_dl Φ_lw)
          N_DT[d,k] += X_dw r_dwk
          N_WT[k,w] += X_dw r_dwk
      Mỗi vòng phải khởi tạo lại N_DT và N_WT bằng 0.
   b. Φ_mới = row_normalize(N_WT + b_prior).
   c. A = N_DT + a.
      Nếu λ=0: Θ_mới = row_normalize(A).
      Nếu λ>0: cập nhật từng hàng Θ bằng SOLVE_ROW,
                theo Gauss–Seidel với số lượt hàng đã định trước.
   d. Tính J_mới với cùng X, W, λ và prior.
      Kiểm tra J không giảm quá dung sai số học.
      Đo ΔΘ = max_abs(Θ_mới − Θ), ΔJ_tương_đối.
      Tăng stable nếu cả hai dưới ngưỡng; ngược lại đặt stable=0.
      Nhận Θ_mới, Φ_mới; lưu trace.
   e. Dừng sớm chỉ khi đủ số vòng tối thiểu và stable đủ lớn.
7. Lưu converged theo tiêu chí dừng, kể cả khi hết ngân sách chưa hội tụ.
   Nhãn train = argmax_k Θ_train[d,k].
   Lưu encoder, G_train, W, Θ_train, Φ, cấu hình, seed và trace.
```

Trong mã thực tế, log-TF của nhánh kế thừa có phép đổi sang float32 trước log; giữ chi tiết này trong phụ lục tái lập nếu cần tái hiện từng điểm. Mã giả mô tả một fit; cơ chế tái dùng nghiệm MAP khi phân hoạch khởi tạo trùng nhau cần được mô tả riêng trong hồ sơ chạy, không tính bản sao thành các tối ưu độc lập.

### 3.1 Hàm giải một hàng chủ đề

Với A_k>0, độ lớn cạnh d và tổng láng giềng S_k, bài toán hàng là cực đại của `sum_k A_k log θ_k − λd ||θ||² + 2λ S·θ` trên simplex. Công thức sau tương ứng `quadratic_row` trong mã chính.

```text
SOLVE_ROW(A, S, d, λ)
1. Nếu λd ≤ 10^−15: trả A / sum(A).
2. Đặt q = 2λd, c_k = 2λS_k.
   lo = min(c) − q − sum(A); hi = max(c) + sum(A).
3. Lặp chia đôi 55 lần:
       ν = (lo + hi)/2
       B_k = ν − c_k; R_k = sqrt(B_k² + 4qA_k)
       θ_k = 2A_k/(R_k+B_k) nếu B_k≥0;
             (R_k−B_k)/(2q) nếu B_k<0.
       Nếu sum(θ)>1: lo=ν; ngược lại hi=ν.
4. Trả θ / sum(θ).
```

Hai cách viết nghiệm dương giảm triệt tiêu số học. Việc giải chính xác từng hàng không làm toàn bộ mục tiêu thành lồi; generalized EM vẫn không bảo đảm tối ưu toàn cục hoặc tăng V.

### 3.2 Cách dựng đồ thị

Với D clip train, chọn q=min(ceil(sqrt(D)),D−1). Tính khoảng cách Euclid trên G; loại chính clip khỏi tập láng giềng. σ_d là khoảng cách tới láng giềng thứ q. Nếu σ_d≤10⁻¹², thay bằng trung vị σ dương, hoặc 1 nếu không có σ dương.

Giữ cạnh d–j nếu d chọn j hoặc j chọn d. Trọng số ban đầu là exp(−dist(d,j)²/(σ_dσ_j)); đường chéo bằng 0. Chia W cho sum(W)/D. Không sử dụng nhãn hành vi để chọn cạnh. Cần đủ clip cho số chủ đề và phép phân cụm phổ; benchmark đang dùng thỏa điều kiện này.

## 4 Suy luận clip ngày giữ lại

![Suy luận clip mới bằng tham số train cố định](hinh/03_suy_luan.svg)

**Chú thích dự kiến cho Hình 3.2 bổ sung:** Clip đã hoàn tất đi qua encoder train. Mô hình giữ Φ và Θ train cố định, suy ra Θ query bằng liên kết query–train. Không học IDF mới và không tạo liên kết giữa các query.

```text
THUẬT TOÁN 3.2  INFER_CLIP
Đầu vào: mô hình đã fit; một hoặc nhiều clip mới đã hoàn tất
Đầu ra: Θ_query, mã topic và cờ hội tụ

1. Tạo biểu diễn mỗi clip bằng đúng mask và IDF của train.
   X_q đi vào topic model; G_q chỉ dùng tính liên kết đồ thị.
2. Nếu ρ>0:
       Tìm q láng giềng train trong G cho từng query.
       Tính kernel tự điều chỉnh bằng σ_query và σ_train.
       Chuẩn hóa trọng số từng query về tổng 1.
       S_query = links × Θ_train; d_query = sum(links theo hàng).
   Nếu ρ=0: S_query=0 và d_query=0.
3. Khởi tạo mỗi hàng Θ_query bằng phân phối đều 1/K.
4. Lặp tối đa 500 vòng:
       Tính N_query_topic từ X_q, Θ_query và Φ cố định.
       Θ_mới[q] = SOLVE_ROW(N_query_topic[q]+a,
                            S_query[q], d_query[q], λ_train).
       Đo thay đổi lớn nhất của Θ_query.
       Dừng nếu thay đổi < 10^−8 trong ba lần liên tiếp.
5. Trả Θ_query và argmax của mỗi hàng, cùng cờ hội tụ.
   Không cập nhật Φ, Θ_train, mask, IDF hoặc đồ thị train.
```

Các query không ảnh hưởng nghiệm của nhau qua dữ liệu hoặc cạnh; kiểm tra dừng của hiện thực dùng mức thay đổi lớn nhất trong batch. Vì vậy số vòng của một query khi chạy riêng và trong batch có thể khác, còn đầu ra cần khớp trong dung sai đã kiểm chứng. Đối với vector topic không còn count sau lọc, prior và graph vẫn quyết định suy luận; không tự loại clip đó khỏi đánh giá.

## 5 Ví dụ tính tay ba cách mã hóa khoảng

Đây là **ví dụ tự dựng**, không phải mẫu Leeds. Clip có T=12 bước; ba đoạn nửa mở là [0,4), [4,8), [8,12). Có ba graphword A, B, C, mỗi từ xuất hiện một lần. Đầu mút cache là inclusive.

| Từ | Khoảng inclusive | Hard3 theo midpoint | Overlap đơn vị theo ba đoạn | Duration thô theo ba đoạn |
|---|---|---|---|---|
| A | [0,11] | (0; 1; 0) | (1/3; 1/3; 1/3) | (4; 4; 4) |
| B | [2,5] | (1; 0; 0) | (1/2; 1/2; 0) | (2; 2; 0) |
| C | [8,8] | (0; 0; 1) | (0; 0; 1) | (0; 0; 1) |

C toàn clip bằng (1;1;1). Hard3 và overlap đều có khối lượng 3. Duration thô có khối lượng 17, nên nhân toàn khối thời gian với 3/17 trước khi ghép với counts; tổng ma trận ghép vẫn bằng 6. Sau chuẩn hóa, tổng trọng số thời gian của A là 36/17, B là 12/17, C là 3/17: duration thay tỷ trọng giữa các occurrence.

Ví dụ cho thấy midpoint và overlap giữ thông tin khác nhau. Nó không chứng minh duration/overlap có V cao hơn, cũng không xác nhận graphlet A tồn tại liên tục như một trạng thái vật lý trong cả 12 bước. Với một graphlet gồm nhiều episode, [s,e] là khoảng bao của chúng.

## 6 Quy trình thực nghiệm tách ngày

```text
LEAVE_ONE_DAY_OUT cho một cấu hình cố định
1. Với mỗi ngày h:
       train = các clip thuộc bốn ngày khác; test = các clip ngày h.
       Với mỗi seed trong cùng danh sách so sánh:
           fit encoder và mô hình trên train;
           suy luận test bằng tham số train cố định;
           tính V riêng trên ngày h từ nhãn tham chiếu và argmax Θ_test.
2. Lấy trung bình V qua seed cho mỗi ngày.
3. Lấy trung bình đều năm điểm ngày; đồng thời báo từng ngày và độ phân tán.
```

Nếu lựa chọn siêu tham số, thêm vòng validation chỉ bên trong bốn ngày train trước khi fit lại để chấm ngày ngoài. Nhãn validation được dùng chọn cấu hình, phải công bố. Không gộp mã topic của các fold thành một phân hoạch chung; tên topic giữa các mô hình có thể hoán vị. Đây là đánh giá giữ ngày hồi cứu, không bảo đảm train luôn xảy ra trước ngày test.

## 7 Kiểm tra tính khớp trước khi đưa vào toàn văn

| Nội dung | Bằng chứng cần đối chiếu |
|---|---|
| Hàm MAP, trách nhiệm, giải hàng, điều kiện dừng | [gt_core.py](../graph_topic_duration_study/gt_core.py), hàm `fit_map`, `quadratic_row`, `infer_map` |
| Tham số và ngân sách hiện tại | [gt_common.py](../graph_topic_duration_study/gt_common.py), [registration.json](../graph_topic_duration_study/outputs/v1/registration.json) |
| Midpoint, overlap và mã hóa TF-IDF | [core.py của nhánh temporal](../final_temporal_study/core.py) |
| Kernel và quy tắc đối xứng đồ thị | [pipeline.py của V7](../v7_pre2018_validation/pipeline.py), hàm `graph` |
| Mức kết quả, giới hạn và seed | [Báo cáo 17](../BAO_CAO_CHO_CO/17_TLDA_DO_THI_DURATION_2026_10_21.md) |

Số hình trong tài liệu này là gợi ý vị trí; khi ghép vào bản chính phải đánh số lại theo danh mục cuối. Các SVG kèm theo là bản vẽ có thể chỉnh sửa; chưa dùng hình minh họa để thay thế bằng chứng thực nghiệm.
