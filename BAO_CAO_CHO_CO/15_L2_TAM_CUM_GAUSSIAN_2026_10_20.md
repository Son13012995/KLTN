# Kiểm chứng đề xuất chuẩn hóa L2 tâm cụm và ba cửa sổ Gaussian — 20/10/2026

**Kết luận:** Đã thực hiện đủ hai phần và đối chứng kết hợp. Chuẩn hóa L2 tâm **không cải thiện trực tiếp** `phase3_global_average`: V ngày trên 30 seed giảm từ 0.60659 xuống 0.60409. Nhưng trên nhánh Hellinger + ba đoạn mềm tuyến tính + medoids, thay phép gán bằng tâm L2 đưa V ngày từ **0.67068 lên 0.68687**, giữ V toàn tập **0.66903**. Gaussian hẹp + L2 đạt **0.68408**, dao động nhiều hơn và chưa tốt hơn tuyến tính + L2. Mức 0,69555 ở năm seed đầu không được dùng thay kết quả 30 seed.

Đề xuất vì vậy có một phần đáng giữ: **gán theo tâm đã chuẩn hóa trên nhánh Hellinger và ba đoạn mềm**. Chưa có căn cứ chốt Gaussian là thành phần làm tốt hơn, và chưa đạt đồng thời V toàn tập 0,71271 của spectral với V ngày của nhánh medoids. Khoảng bất định giữa các ngày vẫn chứa 0; đây là kết quả nghiên cứu hồi cứu trên cùng năm ngày, không phải xác nhận trên ngày mới độc lập.

## 1. Nhận xét về tâm cụm đúng đến đâu?

Với clip đã chuẩn hóa `||x||₂=1`, tâm trung bình có trọng số `μ_k`:

`xᵀ μ_k = ||μ_k||₂ × cos(x, μ_k)`.

Do đó, phép nhân vô hướng với tâm chưa chuẩn hóa kết hợp cả **hướng** lẫn **độ tập trung của cụm**. Chuẩn hóa `μ̂_k = μ_k / ||μ_k||₂` loại bỏ hệ số độ dài. Một cụm có vector phân tán thường có tâm ngắn; đây không phải quy luật “cụm nhỏ luôn được ưu tiên”, vì kích thước cụm không xuất hiện trực tiếp sau phép trung bình. Với trọng số đã chuẩn hóa `a_i`, có `||μ||² = Σᵢⱼ a_i a_j x_iᵀx_j`: độ dài tâm liên hệ với sự đồng hướng trong cụm.

Trong các tập train của phép tách ngày, tâm toàn clip của ba đoạn cứng có độ dài từ **0.474 đến 0.733**. Yếu tố độ dài thực sự khác nhau giữa các cụm. Sau L2, mọi tâm khác 0 có norm 1; kiểm tra đã xác nhận điều này. Nhưng bỏ yếu tố độ tập trung không bảo đảm tăng V: trong pipeline cũ nó có thể chứa tín hiệu hữu ích. Cách cũ là trung bình tương đồng cặp, cách mới là tương đồng theo hướng tâm; không gọi cách cũ là lỗi số học.

Phép `argmax xᵀμ̂_k` tương đương chọn hướng có cosine lớn nhất. Liên hệ với vMF chỉ đúng cho phép gán có cùng hệ số tập trung và cùng prior giữa các cụm. Đây **không phải** huấn luyện một hỗn hợp vMF tổng quát bằng EM; không ước lượng riêng κ cho từng cụm. Nền tảng học thuật: [Banerjee, Dhillon, Ghosh và Sra, JMLR 2005](https://www.jmlr.org/beta/papers/v6/banerjee05a.html).

## 2. Gaussian được cài đặt như thế nào?

Mốc 0,67326 trước đây dùng **nội suy tuyến tính giữa hai tâm đoạn kề nhau**, không dùng Gaussian. Nghiên cứu mới phân biệt rõ ba kiểu: cắt cứng, mềm tuyến tính, mềm Gaussian.

Với trung điểm chuẩn hóa `t=(start+end)/(2×frames)`, ba tâm cửa sổ `c=(1/6, 1/2, 5/6)`:

`w_j(t) = exp(−(t−c_j)²/(2σ²)) / Σ_l exp(−(t−c_l)²/(2σ²))`.

Đã cố định trước ba độ rộng **σ = 1/12, 1/6, 1/3**, không học từ nhãn hành vi. Mỗi lần xuất hiện được chia khối lượng vào ba phần; tổng trọng số bằng 1, nên tổng histogram ba phần khôi phục đúng histogram toàn clip. Sai số bảo toàn khối lượng lớn nhất đo được là 8.53e-14.

Gaussian có đuôi dương ở cả ba phần. Nếu dùng `count > 0` để tính df riêng từng phần thì ngay cả đuôi rất nhỏ cũng bị tính là hiện diện. Vì vậy Gaussian và các đối chứng cắt cứng/tuyến tính tương ứng dùng **từ vựng chung df≥6 và IDF chung, chỉ học từ train**. Bản gốc có từ vựng riêng từng phần vẫn được giữ để tái lập số liệu; không quy toàn bộ khác biệt với bản gốc cho cửa sổ Gaussian.

![Ba độ rộng Gaussian](../soft_gaussian_centroid_study/assets/gaussian_windows.png)

Nhánh Hellinger phối hợp dùng `z = [√0,75 × g; √0,25 × h]`, với `g` là histogram toàn clip và `h` là histogram ba đoạn, mỗi khối chuẩn hóa theo cách cũ. Học cụm bằng PAM K=11; phép gán mới lấy tâm có trọng số ngày trong **cùng không gian z**, chuẩn hóa L2 rồi chọn cosine lớn nhất. Không đổi cụm train sau khi chuẩn hóa tâm.

## 3. Thiết kế và kết quả chính

14 cấu hình học biểu diễn/cụm × 5 cách gán = **70 cấu hình đánh giá**. Năm cách gán gồm cách gốc (5NN hoặc medoid), tâm toàn clip chưa/có L2, tâm trong không gian học cụm chưa/có L2. Chạy 16 phép chia, 5 seed: **1.120 lượt fit cụm**, 5.600 biến thể gán. Cùng một fit được dùng cho cả tâm chưa L2 và đã L2, nên phép so sánh chuẩn hóa không lẫn thay đổi phân hoạch hay khởi tạo.

Sau khi chấm, giữ cố định các ứng viên theo quy tắc đã đăng ký và chạy thêm 25 seed: **750 lượt fit cụm** bổ sung, 3.750 biến thể gán. Kết quả chính cuối cùng dùng 30 seed cho các ứng viên kiểm tra độ bền. Không chọn seed có điểm cao nhất.

| Phương án | V toàn tập, 5 seed đầu | V ngày, 5 seed đầu | V toàn tập, 30 seed | V ngày, 30 seed |
|---|---|---|---|---|
| 3 đoạn cứng + spectral, gán 5NN | 0.71271 | 0.59030 | 0.71271 | 0.59078 |
| 3 đoạn cứng + spectral, tâm toàn clip chưa L2 | 0.71271 | 0.60634 | 0.71271 | 0.60659 |
| 3 đoạn cứng + spectral, tâm toàn clip có L2 | 0.71271 | 0.60426 | 0.71271 | 0.60409 |
| Gaussian vừa + spectral, tâm toàn clip có L2 | 0.68933 | 0.60462 | 0.68938 | 0.60514 |
| Hellinger + mềm tuyến tính + medoid | 0.66903 | 0.67326 | 0.66903 | 0.67068 |
| Hellinger + mềm tuyến tính + tâm L2 | 0.66903 | 0.68942 | 0.66903 | 0.68687 |
| Hellinger + Gaussian hẹp + tâm L2 | 0.66207 | 0.69555 | 0.66207 | 0.68408 |
| Hellinger + Gaussian vừa + tâm L2 | 0.66963 | 0.66927 | 0.66963 | 0.66760 |

Lưu ý hai đối chứng khác nhau: mô hình spectral ba đoạn có V toàn tập 0,71271; nhánh Hellinger + medoids có V toàn tập 0,66903. Nói “giữ nguyên V toàn tập” của cải tiến tâm L2 trên nhánh Hellinger là so với **0,66903 của chính nhánh đó**, không phải đã giữ được 0,71271 của spectral.

Hai phương án chính được xác định trước khi chấm (`gauss_medium_log_spectral__global_l2` và `gauss_medium_mix_medoids__feature_l2`) đều thất bại điều kiện thành công. Gaussian hẹp là ứng viên thăm dò chọn sau khảo sát, không được đổi thành giả thuyết chính đăng ký trước.

## 4. Tách hiệu ứng chuẩn hóa và hiệu ứng cửa sổ

| So sánh trên 30 seed | ΔV ngày | Khoảng bootstrap 95% |
|---|---|---|
| Chỉ L2 tâm của phase3_global_average | -0.00250 | [-0.01933; +0.00998] |
| L2 tâm trên cùng cụm mềm tuyến tính | +0.01904 | [-0.01389; +0.04521] |
| Tâm L2 tuyến tính so với medoid cũ | +0.01618 | [-0.00171; +0.02909] |
| Gaussian hẹp + L2 so với medoid cũ | +0.01340 | [-0.00757; +0.02680] |
| Gaussian hẹp so với mềm tuyến tính, cùng L2 | -0.00279 | [-0.01384; +0.00460] |

So với medoid cũ, tuyến tính + tâm L2 thay cả loại đại diện dùng khi gán: từ một clip medoid sang hướng trung bình của cụm. Dòng “L2 tâm trên cùng cụm” mới cô lập riêng phép chuẩn hóa. Chênh lệch tuyến tính + L2 so với medoid cũ là **+0.01618**, khoảng 95% **[-0.00171; +0.02909]**. Cận dưới hơi âm, nên chưa khẳng định ưu thế giữa ngày là chắc chắn.

Gaussian hẹp + L2 cao hơn mốc medoid cũ **+0.01340**, nhưng thấp hơn tuyến tính + L2 **-0.00279** trên 30 seed. Khoảng của cả hai so sánh đều chứa 0. Do đó dữ liệu chưa ủng hộ thêm Gaussian thay cho cửa sổ tuyến tính hiện có.

Độ nhạy độ rộng ở năm seed đầu, giữ cùng backend và cách cân bằng ngày:

| Cửa sổ | V toàn tập | V ngày, medoid | V ngày, tâm chưa L2 | V ngày, tâm L2 |
|---|---|---|---|---|
| Tuyến tính | 0.66903 | 0.67326 | 0.66967 | 0.68942 |
| Gaussian σ=1/12 | 0.66207 | 0.63432 | 0.67697 | 0.69555 |
| Gaussian σ=1/6 | 0.66963 | 0.65094 | 0.67170 | 0.66927 |
| Gaussian σ=1/3 | 0.66487 | 0.67012 | 0.66870 | 0.66551 |

Đây là bảng thăm dò. Không so V trung bình 30 seed của một dòng với V 5 seed của dòng khác rồi kết luận thắng.

## 5. Độ bền theo khởi tạo và theo ngày

| Nhóm khởi tạo | Mềm tuyến tính + medoid | Mềm tuyến tính + tâm L2 | Gaussian hẹp + tâm L2 |
|---|---|---|---|
| 501–505 | 0.67326 | 0.68942 | 0.69555 |
| 601–605 | 0.67452 | 0.69116 | 0.67847 |
| 701–705 | 0.67326 | 0.68942 | 0.66126 |
| 801–805 | 0.67326 | 0.68942 | 0.67834 |
| 901–905 | 0.67326 | 0.68942 | 0.69543 |
| 1001–1005 | 0.65654 | 0.67234 | 0.69543 |

Tuyến tính + tâm L2 cao hơn medoid tương ứng ở **cả sáu nhóm khởi tạo** và cao hơn ở **4/5 ngày**, nhưng các nhóm này vẫn dùng lại cùng năm ngày. Gaussian hẹp có nhóm chỉ đạt 0,66126, cho thấy điểm ban đầu 0,69555 chưa mô tả đầy đủ độ nhạy. Một số seed làm cả đối chứng medoid và biến thể giảm; vì vậy luôn so cặp cùng seed, không lấy đối chứng cố định rồi chỉ thay seed của phương án mới.

| Ngày giữ lại | Mềm tuyến tính + medoid | Mềm tuyến tính + tâm L2 | Gaussian hẹp + tâm L2 |
|---|---|---|---|
| 2016-04-05 | 0.67737 | 0.72245 | 0.71060 |
| 2016-04-06 | 0.67819 | 0.66876 | 0.67362 |
| 2016-04-07 | 0.71586 | 0.72650 | 0.72650 |
| 2016-04-08 | 0.66395 | 0.68475 | 0.64204 |
| 2016-04-11 | 0.61803 | 0.63186 | 0.66763 |

![Độ ổn định theo nhóm seed và theo ngày](../soft_gaussian_centroid_study/assets/stability_and_days.png)

Các khoảng bootstrap lấy mẫu theo **lượt ghi hình**, phân tầng ngày, giữ nguyên mô hình đã fit. Trung bình ngày được tính đều, không gộp mã cụm từ các mô hình khác nhau. Các khoảng trên 30 seed vẫn không bao gồm toàn bộ bất định do lựa chọn thuật toán sau khảo sát hoặc lấy thêm ngày mới.

Ở năm seed đầu, Gaussian hẹp + L2 so với mốc 0,67326 có khoảng 95% dương, nhưng cận dưới sau hiệu chỉnh 69 so sánh đã âm. Trên 30 seed, ngay cả khoảng chưa hiệu chỉnh cũng chứa 0. Không dùng kết quả ban đầu để tuyên bố đã vượt mốc một cách xác nhận.

## 6. Chọn cấu hình bằng các ngày train

Vòng ngoài giữ một ngày; vòng trong lần lượt học trên ba ngày và chấm ngày thứ tư trong bốn ngày còn lại. Hai chính sách chọn trong toàn bộ 70 cấu hình đạt V ngày **0.60482** và **0.60035**; chính sách thứ hai thêm điều kiện V train không giảm quá 0,005 so với ba đoạn gốc. Nhãn hành vi chỉ được dùng để chấm/chọn vòng trong, không dùng fit cụm hoặc tâm. Các lựa chọn và mức điểm thấp này được giữ nguyên trong báo cáo, không loại vì không thuận lợi.

Vòng trong không tái hiện được điểm của cấu hình chọn sau khi xem toàn bộ năm ngày. Đây là giới hạn quan trọng của tuyên bố tổng quát hóa. Các ngày đã được xem nhiều lần trong nghiên cứu trước; cả kết quả tốt lẫn lựa chọn lồng nhau đều cần được trình bày là nghiên cứu hồi cứu, chưa phải tập kiểm tra cuối độc lập.

## 7. Quyết định và mã dùng lại

Đề xuất **giữ `linear_mix_medoids__feature_l2` như biến thể cải tiến cho nhánh ưu tiên tách ngày**: vẫn dùng ba đoạn mềm, giữ phân hoạch PAM cũ và dùng hướng tâm chuẩn hóa để gán clip mới. Điểm 30 seed là **V toàn tập 0.66903, V ngày 0.68687, ARI ngày 0.51527**. Nêu rõ mức tăng chưa được xác nhận về thống kê giữa các ngày.

Giữ Gaussian hẹp như đối chứng đã nghiên cứu, không mặc định thay thế cửa sổ tuyến tính. Không sửa mặc định `phase3_global_average`, vì chỉ thêm L2 vào nhánh đó làm điểm giảm. Những mô hình lịch sử và báo cáo trước được giữ nguyên; báo cáo này bổ sung kết quả kiểm chứng đề xuất mới.

Mã và hướng dẫn: [soft_gaussian_centroid_study/README.md](../soft_gaussian_centroid_study/README.md). Đã xuất **90 mô hình** của ba biến thể: Gaussian hẹp + L2, tuyến tính + L2, và L2 trực tiếp trên nhánh spectral cũ. Có **18 phép fit lại qua API** khớp đúng dự đoán đã chấm. Các file export dùng cho tái lập/khảo sát; xuất mô hình không có nghĩa đã xác nhận triển khai robot.

Đã kiểm chứng:

- Tái lập đúng cả ba đối chứng lịch sử: ba đoạn spectral, `phase3_global_average`, và mốc Hellinger + mềm tuyến tính 0,67326; ARI giữa phân hoạch tương ứng bằng 1.
- Tạo lại toàn bộ Gaussian từ 493 file khoảng xuất hiện; bảo toàn khối lượng và tách biệt nội suy tuyến tính.
- Fit lại mask từ vựng và IDF từ train; train/test không giao ngày hoặc lượt ghi hình; tính lại mọi tâm, kiểm tra norm bằng 1 và quan hệ `tâm_raw = norm × tâm_unit`.
- Phát lại 1,035,300 lần gán vòng đầu và 616,250 lần gán kiểm tra khởi tạo. Sai số V tính độc lập tối đa khoảng 6,7×10⁻¹⁶. Dự đoán riêng từng clip khớp theo batch.
- Bảy kiểm tra thuật toán, mười quyết định chọn cấu hình vòng trong, mọi số tổng hợp ở vòng kiểm tra khởi tạo và các mô hình đã xuất.

Nguồn số liệu: [khảo sát ban đầu](../soft_gaussian_centroid_study/outputs/v1/evaluation.json), [30 seed](../soft_gaussian_centroid_study/outputs/robustness/evaluation.json), [kiểm chứng lần đầu](../soft_gaussian_centroid_study/outputs/v1/verification.json), [kiểm chứng đổi khởi tạo](../soft_gaussian_centroid_study/outputs/robustness/verification.json).

### Phụ lục — công bố toàn bộ 70 cấu hình, năm seed ban đầu

| Cấu hình | V toàn tập | V ngày | ARI ngày |
|---|---|---|---|
| hard_legacy_spectral__native | 0.71271 | 0.59030 | 0.40039 |
| hard_legacy_spectral__global_mean | 0.71271 | 0.60634 | 0.42011 |
| hard_legacy_spectral__global_l2 | 0.71271 | 0.60426 | 0.41808 |
| hard_legacy_spectral__feature_mean | 0.71271 | 0.60329 | 0.42948 |
| hard_legacy_spectral__feature_l2 | 0.71271 | 0.60566 | 0.42699 |
| hard_shared_spectral__native | 0.68997 | 0.60087 | 0.42007 |
| hard_shared_spectral__global_mean | 0.68997 | 0.60848 | 0.43105 |
| hard_shared_spectral__global_l2 | 0.68997 | 0.60382 | 0.42454 |
| hard_shared_spectral__feature_mean | 0.68997 | 0.60806 | 0.43746 |
| hard_shared_spectral__feature_l2 | 0.68997 | 0.60941 | 0.43653 |
| linear_log_spectral__native | 0.69531 | 0.60609 | 0.42626 |
| linear_log_spectral__global_mean | 0.69531 | 0.60526 | 0.42778 |
| linear_log_spectral__global_l2 | 0.69531 | 0.60887 | 0.43107 |
| linear_log_spectral__feature_mean | 0.69531 | 0.60835 | 0.43869 |
| linear_log_spectral__feature_l2 | 0.69531 | 0.61535 | 0.44188 |
| gauss_narrow_log_spectral__native | 0.68923 | 0.60592 | 0.41968 |
| gauss_narrow_log_spectral__global_mean | 0.68923 | 0.60735 | 0.43048 |
| gauss_narrow_log_spectral__global_l2 | 0.68923 | 0.60395 | 0.42383 |
| gauss_narrow_log_spectral__feature_mean | 0.68923 | 0.60398 | 0.43576 |
| gauss_narrow_log_spectral__feature_l2 | 0.68923 | 0.61361 | 0.44321 |
| gauss_medium_log_spectral__native | 0.68933 | 0.60593 | 0.42457 |
| gauss_medium_log_spectral__global_mean | 0.68933 | 0.60419 | 0.42704 |
| gauss_medium_log_spectral__global_l2 | 0.68933 | 0.60462 | 0.42804 |
| gauss_medium_log_spectral__feature_mean | 0.68933 | 0.60635 | 0.43625 |
| gauss_medium_log_spectral__feature_l2 | 0.68933 | 0.62114 | 0.44879 |
| gauss_wide_log_spectral__native | 0.68405 | 0.59097 | 0.39945 |
| gauss_wide_log_spectral__global_mean | 0.68405 | 0.60744 | 0.43252 |
| gauss_wide_log_spectral__global_l2 | 0.68405 | 0.60080 | 0.41878 |
| gauss_wide_log_spectral__feature_mean | 0.68405 | 0.60623 | 0.43488 |
| gauss_wide_log_spectral__feature_l2 | 0.68405 | 0.61244 | 0.43623 |
| linear_root_spectral__native | 0.68175 | 0.59311 | 0.40053 |
| linear_root_spectral__global_mean | 0.68175 | 0.60710 | 0.42919 |
| linear_root_spectral__global_l2 | 0.68175 | 0.59746 | 0.40899 |
| linear_root_spectral__feature_mean | 0.68175 | 0.60582 | 0.43531 |
| linear_root_spectral__feature_l2 | 0.68175 | 0.60272 | 0.43046 |
| linear_mix_medoids__native | 0.66903 | 0.67326 | 0.50206 |
| linear_mix_medoids__global_mean | 0.66903 | 0.64713 | 0.50254 |
| linear_mix_medoids__global_l2 | 0.66903 | 0.68658 | 0.51628 |
| linear_mix_medoids__feature_mean | 0.66903 | 0.66967 | 0.52139 |
| linear_mix_medoids__feature_l2 | 0.66903 | 0.68942 | 0.51864 |
| gauss_narrow_root_spectral__native | 0.68329 | 0.59614 | 0.40621 |
| gauss_narrow_root_spectral__global_mean | 0.68329 | 0.60720 | 0.43556 |
| gauss_narrow_root_spectral__global_l2 | 0.68329 | 0.59899 | 0.41854 |
| gauss_narrow_root_spectral__feature_mean | 0.68329 | 0.60833 | 0.43687 |
| gauss_narrow_root_spectral__feature_l2 | 0.68329 | 0.60539 | 0.43764 |
| gauss_narrow_mix_medoids__native | 0.66207 | 0.63432 | 0.47111 |
| gauss_narrow_mix_medoids__global_mean | 0.66207 | 0.67233 | 0.53198 |
| gauss_narrow_mix_medoids__global_l2 | 0.66207 | 0.69303 | 0.52516 |
| gauss_narrow_mix_medoids__feature_mean | 0.66207 | 0.67697 | 0.53842 |
| gauss_narrow_mix_medoids__feature_l2 | 0.66207 | 0.69555 | 0.52714 |
| gauss_medium_root_spectral__native | 0.69121 | 0.59426 | 0.40789 |
| gauss_medium_root_spectral__global_mean | 0.69121 | 0.60464 | 0.42776 |
| gauss_medium_root_spectral__global_l2 | 0.69121 | 0.59719 | 0.40816 |
| gauss_medium_root_spectral__feature_mean | 0.69121 | 0.60793 | 0.43116 |
| gauss_medium_root_spectral__feature_l2 | 0.69121 | 0.61122 | 0.42649 |
| gauss_medium_mix_medoids__native | 0.66963 | 0.65094 | 0.48116 |
| gauss_medium_mix_medoids__global_mean | 0.66963 | 0.66848 | 0.51496 |
| gauss_medium_mix_medoids__global_l2 | 0.66963 | 0.66640 | 0.50152 |
| gauss_medium_mix_medoids__feature_mean | 0.66963 | 0.67170 | 0.52203 |
| gauss_medium_mix_medoids__feature_l2 | 0.66963 | 0.66927 | 0.50457 |
| gauss_wide_root_spectral__native | 0.67567 | 0.58308 | 0.40007 |
| gauss_wide_root_spectral__global_mean | 0.67567 | 0.60877 | 0.42541 |
| gauss_wide_root_spectral__global_l2 | 0.67567 | 0.59340 | 0.40367 |
| gauss_wide_root_spectral__feature_mean | 0.67567 | 0.60991 | 0.42646 |
| gauss_wide_root_spectral__feature_l2 | 0.67567 | 0.59819 | 0.41142 |
| gauss_wide_mix_medoids__native | 0.66487 | 0.67012 | 0.49735 |
| gauss_wide_mix_medoids__global_mean | 0.66487 | 0.66870 | 0.51575 |
| gauss_wide_mix_medoids__global_l2 | 0.66487 | 0.66551 | 0.50201 |
| gauss_wide_mix_medoids__feature_mean | 0.66487 | 0.66870 | 0.51575 |
| gauss_wide_mix_medoids__feature_l2 | 0.66487 | 0.66551 | 0.50201 |
| nested_day | — | 0.60482 | 0.42307 |
| nested_preserve | — | 0.60035 | 0.42127 |
