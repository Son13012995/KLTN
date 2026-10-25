# Kiểm chứng ghép cụm Spectral với tâm Hellinger mềm — 20/10/2026

**Kết luận:** Đã triển khai đúng phép ghép trong kế hoạch, cả chuẩn hóa giảm chấn và nhánh làm mềm TF giữ IDF riêng từng đoạn. Phép ghép chính **giữ nguyên V toàn tập 0.71271 nhưng chỉ đạt V ngày 0.60662**, gần như bằng tâm toàn clip cũ 0.60659. Biến thể giảm chấn **γ=0,5 đạt 0.61431**, là mức tăng nhỏ đáng ghi nhận, chưa được xác nhận về thống kê. Không đạt kỳ vọng V ngày 0,66–0,68.

Nguyên nhân thực nghiệm rõ nhất nằm ở **phân hoạch cụm train**. Khi giữ lại ngày 08/04, Spectral gộp toàn bộ hai hành vi in của tập train vào cùng một cụm; cách gán mới tiếp tục gộp chúng. Cùng biểu diễn và công thức tâm L2, PAM dùng một phân hoạch khác nên đạt V ngày cao hơn. Không thể ghép hai điểm số tốt của hai mô hình bằng cách ghép hai bước rồi mặc định giữ cả hai lợi ích.

## 1. Những gì đã thực hiện

- Giữ đúng `hard_legacy_spectral`: `hard3`, df≥6 và IDF riêng từng vị trí graphlet–đoạn, `log1p` float32, L2, đồ thị Spectral và K=11 cũ.
- Dùng nguyên phân hoạch cũ ở nhánh `preserve`: **230 phân hoạch trùng từng nhãn cụm**, nên ARI=1. Kiểm tra fit mới qua API cũng khớp, không chỉ chép điểm số.
- Fit encoder gán riêng chỉ bằng train: Hellinger toàn clip `g` và Hellinger mềm tuyến tính `h`, cùng mask/IDF toàn clip ở nhánh gán. `z=[√(1−λ)g; √λh]`, L2 sau ghép. Với λ=0,25, biểu diễn khớp chính xác encoder của `linear_mix_medoids`; **nhãn cụm vẫn lấy từ Spectral**.
- Tính tâm có trọng số cân bằng ngày train, chuẩn hóa trọng số bên trong mỗi cụm; gán bằng `argmax zᵀμ_k / ||μ_k||^γ`. Kiểm tra γ∈{0; 0,5; 1}. λ=0,25 là chính; λ∈{0; 0,5; 1} là độ nhạy.
- Nhánh đổi cách học cụm dùng `TF=(1−α)hard3+α soft3` trước `log1p`, α=0,25/0,5; mask và IDF vẫn fit từ `hard3` train. Thử df6 và df5, kèm cứng df5 để tách ảnh hưởng ngưỡng. Có đối chứng Gaussian σ=1/6 dùng mask/IDF cứng, không đếm đuôi Gaussian để fit df.

Tổng cộng **43 cấu hình học/gán**: 13 cách gán trên cụm giữ nguyên và 6 cấu hình học thay đổi × 5 cách gán. Đã chạy **780 fit Spectral mới**, dùng lại **230 fit lịch sử**, tạo 6,890 biến thể gán theo split/seed. Không cộng các cách gán chung cụm thành những lần fit độc lập. Hai đối chứng PAM được lấy từ báo cáo 15, không huấn luyện lại.

Vòng đầu dùng 16 split × 5 seed: toàn tập, 5 ngày giữ lại, 10 cặp ngày loại khỏi train để chọn vòng trong. Nhánh giữ cụm, TF mềm 25% df6 và TF mềm 50% df6 được cố định trước khi chấm để kiểm tra thêm 25 seed ở toàn tập và 5 ngày. Các cấu hình df5 và Gaussian chỉ có 5 seed, được ghi riêng. Dữ liệu vẫn là 493 clip, 210 lượt ghi hình, 5 ngày; các ngày có trọng số bằng nhau khi tính V ngày.

## 2. Kết quả chính

| Phương án | V toàn tập, 30 seed | V ngày, 5 seed đầu | V ngày, 30 seed |
|---|---|---|---|
| Spectral cũ, gán 5NN | 0.71271 | 0.59030 | 0.59078 |
| Spectral cũ, tâm toàn clip chưa chuẩn hóa | 0.71271 | 0.60634 | 0.60659 |
| Spectral cũ, ghép mềm 25%, tâm thô | 0.71271 | 0.60888 | 0.60879 |
| Spectral cũ, ghép mềm 25%, L2 đầy đủ | 0.71271 | 0.60659 | 0.60662 |
| Spectral cũ, ghép mềm 25%, γ=0,5 | 0.71271 | 0.61405 | 0.61431 |
| Spectral cũ, chỉ toàn clip, γ=0,5 | 0.71271 | 0.61327 | 0.61333 |
| TF mềm 25%, df6, ghép 25%, γ=0,5 | 0.69422 | 0.61576 | 0.61530 |
| TF mềm 50%, df6, ghép 25%, L2 | 0.69573 | 0.61334 | 0.61359 |
| Đối chứng PAM + Hellinger mềm + L2 | 0.66903 | 0.68942 | 0.68687 |

V toàn tập là V của **phân hoạch tạo bởi fit trên toàn bộ 493 clip**. V ngày là V của **predict trên ngày bị giữ lại**, với mask/IDF/cụm/tâm chỉ học từ ngày train. Một phương pháp có hai phép đo khác nhau; không lấy `predict(train)` thay cho phân hoạch toàn tập.

![Độ nhạy tham số và điểm theo ngày](../spectral_soft_transfer_study/assets/transfer_results.png)

Chuẩn hóa giảm chấn có ý nghĩa toán học:

`zᵀ μ_k / ||μ_k||^γ = ||μ_k||^(1−γ) × cos(z, μ_k)` khi `||z||=1`.

γ=0 giữ toàn bộ hệ số độ tập trung của cụm, γ=1 bỏ hệ số này, γ=0,5 giữ căn bậc hai của nó. Tâm thô không phải lỗi số học, và L2 đầy đủ không có bảo đảm làm V tăng.

Đối chứng chỉ toàn clip với γ=0,5 đã đạt **0.61333**, rất gần 0.61431 của ghép mềm. Chênh lệch ghép thêm thời gian trong cặp này chỉ **+0.00099**; không nên quy toàn bộ mức tăng cho ba đoạn mềm.

## 3. Điểm nghẽn ngày 08/04: vì sao không thừa hưởng 0,68687 của PAM?

| Ngày giữ lại | Tâm toàn clip cũ | Ghép mềm + L2 | Ghép mềm + γ=0,5 | PAM + L2 |
|---|---|---|---|---|
| 2016-04-05 | 0.69585 | 0.68360 | 0.72096 | 0.72245 |
| 2016-04-06 | 0.66495 | 0.68573 | 0.68718 | 0.66876 |
| 2016-04-07 | 0.77295 | 0.77295 | 0.77295 | 0.72650 |
| 2016-04-08 | 0.27186 | 0.27186 | 0.27186 | 0.68475 |
| 2016-04-11 | 0.62736 | 0.61897 | 0.61862 | 0.63186 |

Ngày 08/04 chỉ có 31 clip: 15 `printing_interface`, 10 `printing_take_printout`, 6 `openning_double_doors`. Đây là ngày kiểm tra nhỏ nhưng vẫn có cùng trọng số với bốn ngày khác theo giao thức đã cố định.

Trong **cả 30/30 seed**, toàn bộ 20 clip `printing_interface` và 14 clip `printing_take_printout` ở train bị Spectral gộp vào cùng một cụm. Với seed 501:

| Hành vi | Cụm train Spectral | Cụm test, ghép mềm γ=0,5 |
|---|---|---|
| printing_interface | 20/20 vào cụm 0 | 15/15 vào cụm 0 |
| printing_take_printout | 14/14 vào cụm 0 | 10/10 vào cụm 0 |
| openning_double_doors | 4 vào cụm 0, 1 vào cụm 8 | 3 vào cụm 0, 3 vào cụm 1 |

PAM ở cùng seed chia `printing_interface` train thành 13 clip ở cụm 6 và 7 ở cụm 4; `printing_take_printout` thành 5 clip ở cụm 6 và 9 ở cụm 4. Khi gán test bằng tâm L2, 14/15 clip giao diện in vào cụm 6, còn 10/10 clip lấy bản in vào cụm 4. Số hiệu cụm chỉ có nghĩa trong từng mô hình, không so sánh trực tiếp số 0 với số 4.

Đây là bằng chứng về **khác biệt cấu trúc cụm**, không chỉ là chọn không gian gán. Mỗi cụm Spectral bị gộp chỉ có một tâm chung; đổi chuẩn hóa tâm không tạo thêm hai tâm để đại diện riêng hai hành vi đó. Với γ=0,5, V ngày 08/04 vẫn 0.27186, so với 0.68475 của PAM. Đây là chẩn đoán sau chấm, không dùng nhãn ngày này để sửa mô hình hay chọn lại tham số.

Chỉ để định vị vấn đề: trung bình bốn ngày còn lại là 0.69993 với Spectral giảm chấn và 0.68739 với PAM. **Điểm chính vẫn giữ đủ năm ngày**. Không xem 30 seed là 30 ngày mới.

Cũng không thể khẳng định đơn giản rằng tâm Hellinger không mô tả được cụm Spectral: trên toàn tập, gán lại bằng tâm L2 khớp 95.94% nhãn cụm, ARI=0.90046. Đây là kiểm tra khả năng tái hiện train, không phải bằng chứng tổng quát hóa. Kết quả ngày mới mới là phép đo cần ưu tiên.

## 4. Giữ IDF cứng rồi làm mềm TF có cứu V toàn tập không?

| Cách học cụm | V toàn tập, 5 seed | ΔV toàn tập | V ngày, γ=0,5 | V ngày, γ=1 |
|---|---|---|---|---|
| Cứng, df6 | 0.71271 | 0.00000 | 0.61405 | 0.60659 |
| Cứng, df5 | 0.69294 | -0.01977 | 0.60511 | 0.60528 |
| TF mềm 25%, df6 | 0.69469 | -0.01803 | 0.61576 | 0.61011 |
| TF mềm 50%, df6 | 0.69602 | -0.01669 | 0.60797 | 0.61334 |
| TF mềm 25%, df5 | 0.68654 | -0.02617 | 0.60421 | 0.60560 |
| TF mềm 50%, df5 | 0.69125 | -0.02146 | 0.60869 | 0.60352 |
| Gaussian vừa, mask/IDF cứng df6 | 0.69894 | -0.01378 | 0.60989 | 0.60429 |

**Không cấu hình TF mềm nào trong phạm vi đã thử vượt 0.71271.** Với df6, TF mềm 25% và 50% đạt toàn tập lần lượt 0.69469 và 0.69602; kết quả 30 seed cũng không đảo ngược nhận định này. Gaussian với IDF cứng đạt 0.69894, chưa khôi phục mốc cứng gốc. Không có căn cứ hứa mốc 0,72–0,73 từ thay đổi này.

Kế hoạch đúng khi yêu cầu tách vai trò biểu diễn ở fit và predict, cũng như thử giữ mask/IDF riêng từng đoạn. Nhưng một số khẳng định ban đầu cần sửa:

1. Chênh lệch `hard_legacy` → `hard_shared` ở báo cáo 15 là tác động kết hợp của **mask, IDF và nhánh tính số**, chưa phải thí nghiệm cô lập riêng IDF. Vì vậy không thể kết luận toàn bộ 0,02274 bị mất là do gộp IDF, hoặc chắc chắn lấy lại được bằng giữ IDF.
2. df toàn clip là số clip trong **hợp** các lần xuất hiện qua đoạn; ví dụ 150 và 6 không mặc nhiên thành 156 vì có thể trùng clip.
3. `soft3` hiện tại nội suy giữa các tâm 1/6, 1/2, 5/6. Việc chia khối lượng diễn ra trên khoảng giữa tâm, không chỉ trong một dải hẹp sát biên 1/3 và 2/3. Nhánh mới dùng đúng `soft3` theo công thức kế hoạch, không gọi nó là cửa sổ chỉ làm mềm một vùng biên rất nhỏ.
4. Ghép bộ gán vẫn đưa vào lựa chọn λ và γ cùng giả thiết mỗi cụm đại diện được bằng tâm. Điểm tốt trên cụm PAM không bảo đảm điểm tốt trên cụm Spectral. Dữ liệu lần này trực tiếp bác bỏ kỳ vọng tự động thừa hưởng V ngày 0,68687.

## 5. Độ bền và bất định

| Nhóm 5 seed | Tâm toàn clip cũ | Ghép mềm + L2 | Ghép mềm + γ=0,5 |
|---|---|---|---|
| 501–505 | 0.60634 | 0.60659 | 0.61405 |
| 601–605 | 0.60513 | 0.60642 | 0.61381 |
| 701–705 | 0.60659 | 0.60652 | 0.61430 |
| 801–805 | 0.60749 | 0.60649 | 0.61477 |
| 901–905 | 0.60662 | 0.60693 | 0.61447 |
| 1001–1005 | 0.60740 | 0.60678 | 0.61449 |

| Thay đổi so với tâm toàn clip cũ | ΔV ngày, 30 seed | Khoảng bootstrap 95% |
|---|---|---|
| Ghép mềm 25% + L2 | +0.00003 | [-0.01042; +0.01024] |
| Ghép mềm 25% + γ=0,5 | +0.00772 | [-0.00062; +0.01614] |
| Làm mềm TF 25% + γ=0,5 | +0.00871 | [-0.00048; +0.01847] |

Khoảng trên dùng 5.000 bootstrap ghép cặp theo lượt ghi hình, phân tầng theo ngày, trung bình 30 seed. Đây là **khoảng có điều kiện trên các mô hình đã fit**, không bao gồm fit lại, lựa chọn tham số hoặc bất định của một quần thể ngày mới. Các ứng viên tốt nhất sau khi xem kết quả được ghi rõ là thăm dò.

Phép thử chính λ=0,25/γ=1 chỉ tốt hơn mốc tâm toàn clip ở 1/5 ngày, ΔV≈0.00003. Phương án γ=0,5 tốt hơn ở 2/5 ngày, bằng ở 2 ngày, kém ở 1 ngày; ΔV=+0.00772, khoảng 95% [-0.00062; +0.01614] vẫn chứa 0. Cả hai không đạt quy tắc cố định: tăng ít nhất 0,01, thắng ≥4/5 ngày và cận dưới khoảng 97,5% dương.

Lựa chọn cấu hình bằng các ngày ở vòng trong, không dùng nhãn ngày ngoài:

| Chính sách chọn vòng trong | V ngày, 5 seed |
|---|---|
| Chỉ giữ phân hoạch Spectral cũ | 0.61372 |
| Cho phép cả TF mềm/df5/Gaussian | 0.61258 |
| Có ràng buộc V train giảm tối đa 0,005 | 0.61258 |

Vòng trong có dùng nhãn để chọn siêu tham số, nên toàn bộ quy trình lựa chọn không hoàn toàn không giám sát; riêng fit và predict không nhận nhãn hành vi. Tách ngày lồng nhau ở lần nghiên cứu hồi cứu này cũng không xóa được việc cùng năm ngày đã được thăm dò qua nhiều đợt.

## 6. Kết luận để đưa vào khóa luận

Nếu giữ tuyệt đối phân hoạch ba đoạn Spectral, **γ=0,5 với ghép mềm 25% là biến thể thăm dò hợp lý nhất trong lưới đã thử**, đạt toàn tập 0.71271 và ngày 0.61431. Hãy báo cáo song song đối chứng 5NN 0.59078 và tâm toàn clip 0.60659; chưa gọi mức tăng nhỏ là cải thiện được xác nhận.

Nếu ưu tiên tách ngày, **PAM + Hellinger toàn clip/ba đoạn mềm + tâm L2 của báo cáo 15 vẫn tốt hơn về điểm quan sát**, ngày 0.68687, toàn tập 0.66903. Đó là một phân hoạch khác; không trình bày như đã đạt đồng thời 0.71271 và 0.68687 trong cùng mô hình.

Đợt này đủ để chốt phạm vi của đề xuất: đổi không gian gán và giữ IDF khi làm mềm TF **chưa giải quyết được điểm yếu tách ngày của phân hoạch Spectral**. Kết quả âm có chẩn đoán cụ thể này nên trở thành phần thảo luận giới hạn. Số ba vẫn là lựa chọn được hỗ trợ bằng khảo sát thực nghiệm đã báo cáo ở [báo cáo 13](13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md), không phải quy luật rằng hành vi có đúng ba giai đoạn.

## 7. Bằng chứng triển khai và kiểm chứng

- Sáu kiểm tra thuật toán ban đầu đã qua, gồm tái hiện encoder cũ ở α=0, giữ mask/IDF khi làm mềm, TF trộn trước log, khớp encoder Hellinger cũ, công thức γ và train-only.
- Kiểm tra lại **202 nhóm mô hình**, **1,202,920 lần gán**, mọi mask/IDF và tâm bằng tính lại độc lập. Sai số V so với công thức entropy độc lập tối đa 6.66e-16.
- 230 phân hoạch giữ nguyên khớp chính xác; ba đối chứng gán cũ tái hiện đúng. Train/test không trùng ngày/lượt ghi hình; dự đoán riêng từng clip khớp theo batch.
- 15 quyết định vòng trong được kiểm tra lại; 18 fit mới qua API tái hiện kết quả; 24 mô hình seed 501 được xuất và nạp lại kiểm chứng.
- Mã và dữ liệu huấn luyện có hash đóng băng. Các nghiên cứu cũ không bị chỉnh sửa. Không có `README_2.md` trong workspace khi tìm kiếm; đã đối chiếu mã thực và [README của báo cáo 15](../soft_gaussian_centroid_study/README.md).

Xem [mã và cách dùng](../spectral_soft_transfer_study/README.md), [kết quả đầy đủ](../spectral_soft_transfer_study/outputs/v1/evaluation.json), [kiểm chứng số học](../spectral_soft_transfer_study/outputs/v1/verification.json), [chẩn đoán ngày 08/04](../spectral_soft_transfer_study/outputs/v1/april8_diagnostic.json), [danh mục mô hình xuất](../spectral_soft_transfer_study/outputs/export/manifest.json).

### Phụ lục — toàn bộ cấu hình và đối chứng

Dấu “—” ở cột 30 seed nghĩa là không chạy 30 seed cho cấu hình đó. Ba chính sách vòng trong không có một mô hình full duy nhất nên không gán điểm full.

| Cấu hình | V toàn tập 5 seed | V ngày 5 seed | V ngày 30 seed |
|---|---|---|---|
| blend25_df5__mix0_g0 | 0.68654 | 0.60479 | — |
| blend25_df5__mix25_g0 | 0.68654 | 0.60842 | — |
| blend25_df5__mix25_g100 | 0.68654 | 0.60560 | — |
| blend25_df5__mix25_g50 | 0.68654 | 0.60421 | — |
| blend25_df5__native | 0.68654 | 0.59630 | — |
| blend25_df6__mix0_g0 | 0.69469 | 0.61179 | 0.61147 |
| blend25_df6__mix25_g0 | 0.69469 | 0.61156 | 0.61135 |
| blend25_df6__mix25_g100 | 0.69469 | 0.61011 | 0.60984 |
| blend25_df6__mix25_g50 | 0.69469 | 0.61576 | 0.61530 |
| blend25_df6__native | 0.69469 | 0.59393 | 0.59401 |
| blend50_df5__mix0_g0 | 0.69125 | 0.60830 | — |
| blend50_df5__mix25_g0 | 0.69125 | 0.61129 | — |
| blend50_df5__mix25_g100 | 0.69125 | 0.60352 | — |
| blend50_df5__mix25_g50 | 0.69125 | 0.60869 | — |
| blend50_df5__native | 0.69125 | 0.59583 | — |
| blend50_df6__mix0_g0 | 0.69602 | 0.61030 | 0.61002 |
| blend50_df6__mix25_g0 | 0.69602 | 0.60956 | 0.60963 |
| blend50_df6__mix25_g100 | 0.69602 | 0.61334 | 0.61359 |
| blend50_df6__mix25_g50 | 0.69602 | 0.60797 | 0.60794 |
| blend50_df6__native | 0.69602 | 0.59118 | 0.59133 |
| gauss_medium_hardidf__mix0_g0 | 0.69894 | 0.60831 | — |
| gauss_medium_hardidf__mix25_g0 | 0.69894 | 0.60861 | — |
| gauss_medium_hardidf__mix25_g100 | 0.69894 | 0.60429 | — |
| gauss_medium_hardidf__mix25_g50 | 0.69894 | 0.60989 | — |
| gauss_medium_hardidf__native | 0.69894 | 0.59749 | — |
| hard_df5__mix0_g0 | 0.69294 | 0.60661 | — |
| hard_df5__mix25_g0 | 0.69294 | 0.60737 | — |
| hard_df5__mix25_g100 | 0.69294 | 0.60528 | — |
| hard_df5__mix25_g50 | 0.69294 | 0.60511 | — |
| hard_df5__native | 0.69294 | 0.59474 | — |
| nested_all | — | 0.61258 | — |
| nested_preserve | — | 0.61372 | — |
| nested_train_guard | — | 0.61258 | — |
| pam_l2 | 0.66903 | 0.68942 | 0.68687 |
| pam_native | 0.66903 | 0.67326 | 0.67068 |
| preserve__mix0_g0 | 0.71271 | 0.60634 | 0.60659 |
| preserve__mix0_g100 | 0.71271 | 0.60426 | 0.60409 |
| preserve__mix0_g50 | 0.71271 | 0.61327 | 0.61333 |
| preserve__mix100_g0 | 0.71271 | 0.61339 | 0.61308 |
| preserve__mix100_g100 | 0.71271 | 0.60983 | 0.60960 |
| preserve__mix100_g50 | 0.71271 | 0.60807 | 0.60852 |
| preserve__mix25_g0 | 0.71271 | 0.60888 | 0.60879 |
| preserve__mix25_g100 | 0.71271 | 0.60659 | 0.60662 |
| preserve__mix25_g50 | 0.71271 | 0.61405 | 0.61431 |
| preserve__mix50_g0 | 0.71271 | 0.60623 | 0.60687 |
| preserve__mix50_g100 | 0.71271 | 0.60938 | 0.60912 |
| preserve__mix50_g50 | 0.71271 | 0.61112 | 0.61128 |
| preserve__native | 0.71271 | 0.59030 | 0.59078 |
