# Nghiên cứu cuối: giữ ba phân đoạn và cải thiện khả năng tách ngày — 18/10/2026

**Kết luận:** Chưa tìm được phương án tăng bền vững cả V toàn tập và V tách ngày. Có một sửa đổi nhỏ, giữ nguyên cụm học bằng ba đoạn, đưa V tách ngày từ **0,59030 lên 0,60634**, V toàn tập giữ **0,71271**. Mức tăng này ổn định hơn khi đổi khởi tạo, nhưng khoảng bootstrap theo lượt ghi hình vẫn chứa 0. Một phương án kết hợp hai phân hoạch từng đạt **0,71184 / 0,68451**, song V tách ngày tụt còn **0,59992–0,60677** trên năm nhóm khởi tạo mới. Không chọn điểm 0,68451 làm kết quả chính của khóa luận.

Đây là phần bổ sung sau [khảo sát số đoạn và căn cứ chọn ba đoạn](13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md). Mục tiêu của đợt này là **cùng một cấu hình** phải có kết quả tốt ở cả hai phép đánh giá; không lấy V toàn tập của một phương pháp ghép với V tách ngày của phương pháp khác. Mỗi phép tách ngày vẫn học lại mô hình trên bốn ngày còn lại.

## 1. Đã khảo sát gì?

Giữ dữ liệu QSR nguồn, 493 clip, 210 lượt ghi hình, 5 ngày, K = 11. Trong mỗi phép tách, từ vựng, ngưỡng df, IDF, đồ thị, cụm và bộ gán clip mới chỉ được fit từ train. Không dùng các clip khác của ngày kiểm tra khi dự đoán một clip. V toàn tập chấm phân hoạch của toàn bộ tập; V tách ngày chấm các clip được gán vào cụm đã học từ ngày khác. Hai cột phản ánh hai bài toán khác nhau, không phải hai cách đo accuracy.

- **Vòng 1:** 44 cấu hình, 16 tập train/validation, 5 seed = **3.520 mô hình cuối**, cộng **720 lượt PAM phụ trợ** cho các nhánh đồng thuận. Có trộn đồ thị, trộn khoảng cách, ghép đồ thị với phân hoạch toàn clip; các cách gán 5NN, Nyström, ridge vào mã cụm, ridge vào tọa độ phổ, và trung bình tương đồng toàn clip.
- **Vòng 2:** 15 cấu hình kết hợp phân hoạch, **240 mô hình cuối**; dùng lại các phân hoạch vòng 1. Phân hoạch đại diện và average linkage là tất định khi các phân hoạch thành viên đã cố định. Vòng này được đăng ký sau khi xem kết quả vòng 1, nên là khảo sát hồi cứu.
- **Kiểm tra độ bền:** giữ nguyên cấu hình đồng thuận, huấn luyện lại sáu nhóm, mỗi nhóm năm seed, trên sáu cohort: **36 mô hình đồng thuận**, 360 lượt fit thành viên. Năm nhóm mới không phải dữ liệu mới. Đồng thời kiểm tra lại hai cách gán của ba đoạn trên toàn bộ 30 seed, dùng lại các cụm đã fit.
- **Bỏ thành phần:** 7 cấu hình cố định × 6 cohort = **42 bộ gán/phân hoạch**, dùng lại biểu diễn và phân hoạch thành viên, để giải thích cơ chế. Không dùng các điểm này thay thế cấu hình đã chọn cho kiểm tra độ bền.

Trước đó có nhánh riêng `cross_day_generalization` thử 47 cấu hình histogram/ngày. Kết quả đó được lưu riêng, không dùng thay thế câu hỏi về ba đoạn. Mọi điểm trong báo cáo này đều có dự đoán, dấu vết mô hình và mã tái lập.

## 2. Kết quả hai mục tiêu

| Phương pháp | V toàn tập | V tách ngày | ARI tách ngày |
|---|---|---|---|
| 3 đoạn gốc + spectral | 0.71271 | 0.59030 | 0.40039 |
| Giữ cụm 3 đoạn; gán clip mới bằng histogram | 0.71271 | 0.60634 | 0.42011 |
| Hellinger + 3 đoạn mềm + medoids (mốc cũ) | 0.66903 | 0.67326 | 0.50206 |
| Đồng thuận hai phân hoạch 50/50, bộ seed ban đầu | 0.71184 | 0.68451 | 0.51390 |
| Trộn đồ thị 3 đoạn với đồng thuận toàn clip | 0.67854 | 0.68755 | 0.50477 |

Các dòng vòng 1 là trung bình năm seed; dòng đồng thuận vòng 2 dùng một phân hoạch kết hợp từ năm thành viên mỗi loại. Đây không phải năm lần thử độc lập của toàn bộ thuật toán đồng thuận. Bảng kiểm tra sáu nhóm seed bên dưới mới đánh giá thay đổi khởi tạo của thuật toán đó.

Không cấu hình nào trong 59 cấu hình khảo sát tăng nghiêm ngặt cả hai điểm so với ba đoạn gốc. Phương án chính đã đăng ký ở vòng 1 (`graph0.25_nystrom`) thất bại: V toàn tập 0,69389, V ngày 0,60171. Phương án chính vòng 2 (`coassociation0.15_global_average`) giữ V toàn tập 0,71271 và V ngày 0,60803; nó cũng không đạt điều kiện tăng cả hai có cận dưới dương. Không đổi giả thuyết chính sang cấu hình có điểm cao sau khi chấm.

![Hai mục tiêu và độ nhạy khởi tạo](../hybrid_phase3_study/assets/joint_and_stability.png)

## 3. Cải thiện nhỏ có thể giữ lại: đổi cách gán ngày mới

Giữ nguyên cách mã hóa trung điểm thành ba phần, TF–IDF và spectral. Khi có clip mới, bản cũ lấy năm láng giềng trong không gian ba đoạn rồi bỏ phiếu. Bản bổ sung dùng histogram toàn clip đã nhân IDF, chuẩn hóa L1 và lấy căn bậc hai; tính **độ tương đồng trung bình với các clip trong từng cụm đã học**, rồi chọn cụm có điểm lớn nhất. Cân bằng tổng trọng số giữa các ngày train để ngày nhiều clip không chi phối phép trung bình.

Với `g(x)` là vector Hellinger toàn clip, `z_i` là cụm của clip train i, `w_i = 1/n_day(i)` đến một hệ số chung:

`score_k(x) = Σ[i: z_i=k] w_i · <g(x), g(x_i)> / Σ[i: z_i=k] w_i`

`predict(x) = argmax_k score_k(x)`.

Các tâm trung bình này không chuẩn hóa L2 lại: chuẩn hóa lại sẽ thành một thuật toán khác. Không học nhãn hành vi; mã cụm là kết quả spectral. Toàn bộ phân hoạch train giữ nguyên, nên V toàn tập không đổi theo thiết kế. Histogram đóng vai trò giúp chuyển cụm sang clip mới, còn ba đoạn vẫn quyết định cụm được học.

Với năm seed ban đầu: ΔV ngày **+0.01604**, khoảng bootstrap 95% **[-0.01091; +0.03712]**. Với toàn bộ 30 seed: gốc **0.59078**, bản bổ sung **0.60659**, chênh lệch **+0.01581**, khoảng 95% **[-0.01111; +0.03716]**. Như vậy, mức tăng không chỉ xuất hiện ở một nhóm khởi tạo, nhưng **chưa đủ chứng cứ về ưu thế trên các ngày mới khác**.

Đã đóng gói API `Phase3AverageModel.fit/predict` và 30 mô hình đối chứng. Đã đối chiếu toàn bộ dự đoán sau xuất/đọc lại, và fit lại qua API trên cả sáu cohort. Có thể dùng như biến thể phụ trong khóa luận; chưa thay mô hình gốc bằng một tuyên bố cải tiến đã được xác nhận.

## 4. Vì sao không chốt mức 0,68451?

Phương án này tạo năm phân hoạch bằng ba đoạn + spectral và năm phân hoạch bằng Hellinger toàn clip + PAM. Với từng cặp clip, tính tỷ lệ cùng cụm trong mỗi nhóm, lấy trung bình hai ma trận đó với tỷ trọng 50/50. Gom lại bằng average linkage, K = 11. Học ridge vào mã cụm mới, dùng kernel bằng trung bình tích vô hướng của hai biểu diễn, λ = 1. Clip mới đi qua bộ ridge đã học, không phân cụm lại cùng ngày kiểm tra.

Cách kết hợp phân hoạch có tiền lệ trong [Strehl và Ghosh, JMLR 2002](https://jmlr.org/papers/v3/strehl02a.html). Đây là triển khai riêng cho hai biểu diễn QSR của khóa luận, không phải một thuật toán nền tảng mới hoặc tái lập nguyên xi bài báo. Bằng chứng về ghép nhiều biểu diễn và mở rộng spectral cho điểm mới được tham khảo từ [Kumar, Rai và Daumé, 2011](https://papers.nips.cc/paper_files/paper/2011/hash/31839b036f63806cba3f47b93af8ccb5-Abstract.html) và [Bengio và cộng sự, 2003/2004](https://proceedings.neurips.cc/paper/2003/file/cf05968255451bdefe3c5bc64d550517-Paper.pdf); các nhánh trộn đồ thị ở đây không phải bản tái lập co-regularization của Kumar.

| Nhóm seed | 3 đoạn gốc: V ngày | 3 đoạn + gán histogram: V ngày | Đồng thuận: V toàn tập | Đồng thuận: V ngày |
|---|---|---|---|---|
| 501–505 | 0.59030 | 0.60634 | 0.71184 | 0.68451 |
| 601–605 | 0.59092 | 0.60513 | 0.71184 | 0.60510 |
| 701–705 | 0.59038 | 0.60659 | 0.71184 | 0.60664 |
| 801–805 | 0.59104 | 0.60749 | 0.70911 | 0.60677 |
| 901–905 | 0.59097 | 0.60662 | 0.71184 | 0.59992 |
| 1001–1005 | 0.59107 | 0.60740 | 0.71184 | 0.60677 |

Với bộ khởi tạo đầu, chênh lệch V ngày so với ba đoạn gốc là **+0.09421**, khoảng điều kiện 95% **[+0.04841; +0.15087]**. Ngay cả cận dưới hiệu chỉnh 58 so sánh trong họ khảo sát cũng dương (+0.02387). Nhưng khoảng này **giữ nguyên mô hình đã fit**, chỉ lấy mẫu lại lượt ghi hình trong năm ngày. Nó không đo bất định do huấn luyện lại, do chọn cấu hình sau nhiều khảo sát, hay do lấy một ngày hoàn toàn mới. Kiểm tra khởi tạo đã trực tiếp cho thấy giới hạn đó.

Ở ngày 08/04, các phân hoạch toàn clip giữa các nhóm seed trùng nhau (ARI = 1); các phân hoạch ba đoạn chỉ thay đổi nhẹ (ARI trung bình so với nhóm gốc khoảng 0,993–0,996). Sau kết hợp, ARI train còn khoảng 0,979, nhưng V ngày thay đổi từ 0,69899 xuống 0,27186. Đây là bằng chứng mô hình chuyển ngày nhạy với những thay đổi nhỏ trong cụm train. Chưa cô lập được nguyên nhân duy nhất giữa các bước ghép phân hoạch, liên kết trung bình và bộ gán; không gán toàn bộ lỗi cho một bước chỉ từ quan sát này.

Trên toàn tập, mức giảm ban đầu chỉ −0,00087, nhưng khoảng 95% **[-0.02486; +0.02447]**. Do đó chỉ được nói **điểm quan sát gần nhau**; chưa chứng minh tương đương hay không thua kém trong một biên định trước. So với mốc Hellinger + ba đoạn cũ 0,67326, tăng V ngày ban đầu chỉ **+0.01126**, khoảng 95% **[-0.00885; +0.02568]**, cũng chưa xác nhận vượt mốc mạnh nhất.

## 5. Kết quả từng ngày và phép bỏ thành phần

| Ngày giữ lại | 3 đoạn gốc | 3 đoạn + gán histogram | Đồng thuận, seed ban đầu | Chênh lệch đồng thuận − gốc |
|---|---|---|---|---|
| 2016-04-05 | 0.68208 | 0.69600 | 0.68389 | +0.00181 |
| 2016-04-06 | 0.67646 | 0.66344 | 0.70851 | +0.03205 |
| 2016-04-07 | 0.73144 | 0.77295 | 0.72650 | -0.00494 |
| 2016-04-08 | 0.26001 | 0.27186 | 0.69899 | +0.43898 |
| 2016-04-11 | 0.60151 | 0.62747 | 0.60467 | +0.00315 |

Ngày 08/04 đóng góp **93.2%** mức tăng trung bình của đồng thuận ở nhóm khởi tạo đầu. Nếu chỉ mô tả bốn ngày còn lại, chênh lệch trung bình là **+0.00802**. Đây là phân tích độ tập trung của kết quả, không thay metric chính hay loại ngày bất lợi. Ngày 08/04 có 31 clip và ba hành vi, nên vài thay đổi phân nhóm có thể tác động mạnh đến V. Báo cáo luôn giữ đủ năm ngày và trọng số bằng nhau.

![Từng ngày giữ lại](../hybrid_phase3_study/assets/per_day.png)

Phép bỏ thành phần dưới đây giữ nguyên nhóm seed ban đầu, không phải xác nhận độc lập:

| Cách tạo cụm | Cách gán clip mới | V toàn tập | V tách ngày |
|---|---|---|---|
| Cụm 3 đoạn | Kernel 3 đoạn | 0.71271 | 0.60545 |
| Cụm 3 đoạn | Kernel hai biểu diễn | 0.71271 | 0.60442 |
| Đồng thuận 50/50 | Kernel 3 đoạn | 0.71184 | 0.68917 |
| Đồng thuận 50/50 | Kernel toàn clip | 0.71184 | 0.68502 |
| Cụm toàn clip | Kernel toàn clip | 0.67671 | 0.68168 |
| Cụm toàn clip | Kernel hai biểu diễn | 0.67671 | 0.68677 |
| Đồng thuận 50/50 | Kernel hai biểu diễn | 0.71184 | 0.68451 |

Trong nhóm khởi tạo này, bỏ ba đoạn khỏi bước tạo cụm làm V toàn tập giảm từ 0,71184 xuống 0,67671. Bỏ toàn clip khỏi bước tạo cụm giữ V toàn tập 0,71271 nhưng V ngày trở lại khoảng 0,604–0,605. Điều này giải thích vì sao ý tưởng kết hợp đáng khảo sát. Tuy nhiên, V ngày 0,68917 của biến thể gán chỉ bằng kernel ba đoạn là kết quả bỏ thành phần sau lựa chọn; không thay nó thành một “kỷ lục” mới và không cho rằng nó đã vượt kiểm tra khởi tạo.

## 6. Chọn cấu hình chỉ từ các ngày train có giải quyết được không?

Với mỗi ngày ngoài cùng, vòng trong huấn luyện trên ba ngày và chấm ngày thứ tư trong bốn ngày được phép dùng. Thử hai chính sách: tối đa V ngày vòng trong; hoặc tối đa V ngày với điều kiện V train không thấp hơn ba đoạn quá 0,005. Tất cả 59 cấu hình cùng tham gia. Nhãn hành vi được dùng ở vòng trong để chọn siêu tham số, nhưng không dùng để fit cụm hay để nhìn ngày ngoài cùng.

| Ngày | Chọn theo V ngày vòng trong | Chọn kèm ràng buộc V train |
|---|---|---|
| 2016-04-05 | representative0_global_average | representative0_global_average |
| 2016-04-06 | graph0.75_ridge_embedding | graph0.75_ridge_embedding |
| 2016-04-07 | consensus0.5_ridge_labels | consensus0.5_ridge_labels |
| 2016-04-08 | distance0.5_ridge_labels | distance0.5_ridge_labels |
| 2016-04-11 | consensus0.25_knn5 | graph0.1_global_average |

Hai chính sách đạt lần lượt **0.59035** và **0.59660**, không tái hiện mức 0,68451. Cũng không được gọi đây là kiểm chứng hoàn toàn độc lập: cả họ thuật toán đã được thiết kế sau nhiều lần xem cùng năm ngày. Kết quả cho thấy việc chọn được cấu hình phù hợp trước khi biết ngày mới vẫn chưa giải quyết xong. [Cawley và Talbot, JMLR 2010](https://www.jmlr.org/papers/v11/cawley10a.html) là tài liệu nền về thiên lệch do chọn mô hình; báo cáo này giữ riêng điểm khảo sát và điểm của thủ tục lựa chọn.

## 7. Trả lời lại “tại sao 3, không phải số khác?”

**Có căn cứ thực nghiệm cho ba đoạn trong pipeline này; không có căn cứ để khẳng định mọi hành vi có đúng ba giai đoạn.** Khảo sát có kiểm soát m = 1…8 cho V toàn tập lần lượt 0,68112; 0,68024; **0,71271**; 0,68239; 0,69706; 0,67924; 0,66669; 0,65847. Ba đoạn đứng đầu, nhưng chênh lệch với năm đoạn chưa rõ về thống kê. Khi đổi bộ phân cụm sang medoids, một đoạn lại tốt hơn trên ngày mới.

Cách mã hóa hiện tại dùng trung điểm khoảng xuất hiện graphlet. Khoảng 45,16% trung điểm tập trung trong vùng 45–55% clip; chia hai hoặc bốn phần đặt ranh giới ngay giữa vùng này. Ba là số lẻ nhỏ nhất lớn hơn một, có vùng giữa riêng và chưa chia biểu diễn quá thưa. Đây là giải thích phù hợp với phép đo, chưa là chứng minh nhân quả. [Laptev và cộng sự, CVPR 2008](https://www.cs.ucf.edu/courses/cap6412/fall2008/papers/LaptevMarszalekSchmidRozenfeld-CVPR08-HumanActions.pdf) là tiền lệ cho cách nối histogram trên các ô thời gian; không chứng minh trực tiếp rằng ba là tối ưu cho Leeds. Toàn bộ đối chứng, tráo vị trí thời gian và khoảng bất định nằm trong báo cáo 13.

## 8. Quyết định cho khóa luận và bằng chứng tái lập

Giữ **ba đoạn + spectral** làm mô hình chính của phần phân cụm toàn tập. Giữ **cách gán bằng histogram trung bình có cân bằng ngày** làm một cải tiến nhỏ có đối chứng: không đổi cụm train, mức tăng điểm ngày nhất quán hơn qua 30 seed, nhưng chưa đủ bằng chứng khẳng định vượt trội giữa các ngày. Dùng các mô hình đồng thuận để trình bày nghiên cứu và giới hạn; không lấy riêng 0,68451 hoặc 0,68917 làm kết quả cuối đã được xác nhận.

Cách diễn đạt được số liệu hỗ trợ: “Biểu diễn ba phân đoạn đạt kết quả tốt nhất trong dải phân đoạn khảo sát đối với phân cụm toàn tập. Bổ sung phép gán dựa trên histogram toàn clip cải thiện điểm trung bình trong kiểm tra tách ngày mà giữ nguyên phân hoạch huấn luyện; tuy vậy, ưu thế giữa các ngày chưa được xác nhận chắc chắn. Kết hợp phân hoạch có thể cho điểm cao ở một số khởi tạo nhưng còn nhạy, cho thấy giới hạn của dữ liệu và thủ tục chuyển cụm.”

Đã kiểm tra:

- Tái lập đúng phân hoạch mô hình gốc, ARI = 1; không dùng nhãn giả từ cả dòng ngày + hành vi.
- Phát lại **3520** mô hình vòng 1, **650,760** lần gán; **240** mô hình vòng 2, **44,370** lần gán. Sai số V tính độc lập tối đa khoảng 6,7×10⁻¹⁶.
- Tính lại từ vựng/IDF trên train, cân bằng ngày, đồng thuận; ngày và lượt ghi hình train/test không giao nhau; dự đoán một clip khớp với dự đoán theo batch.
- 7 kiểm tra thuật toán vòng 1 và 4 kiểm tra đồng thuận; kiểm tra lại các lựa chọn vòng trong và mọi metric tổng hợp.
- 30 mô hình xuất cho biến thể gán histogram đã khớp dự đoán, sáu phép fit qua API công khai khớp mô hình đã chấm. Các mô hình đồng thuận thất bại độ bền vẫn được giữ để kiểm toán, không gắn trạng thái sẵn sàng triển khai.

Mã, lệnh tái lập và vị trí mô hình: [hybrid_phase3_study/README.md](../hybrid_phase3_study/README.md). Kết quả máy đọc: [tổng hợp 59 cấu hình](../hybrid_phase3_study/outputs/ensemble_v2/evaluation.json), [đổi nhóm seed](../hybrid_phase3_study/outputs/frozen_candidate/evaluation.json), [độ ổn định của phép gán histogram](../hybrid_phase3_study/outputs/frozen_candidate/phase_transfer_stability.json). Số cụm 11 được biết trước và ranh giới clip được cung cấp; đây chưa phải kết quả nhận diện liên tục trên robot.

### Phụ lục: công bố toàn bộ điểm khảo sát

Các điểm này mô tả những cấu hình đã thử trên năm ngày đã được xem nhiều lần; không coi mỗi dòng là một kiểm định độc lập. Hai thủ tục chọn cấu hình không có cột toàn tập tương ứng và được ghi “—”.

| Cấu hình | V toàn tập | V tách ngày | ARI tách ngày |
|---|---|---|---|
| phase3_baseline | 0.71271 | 0.59030 | 0.40039 |
| phase3_nystrom | 0.71271 | 0.59411 | 0.40811 |
| phase3_global_average | 0.71271 | 0.60634 | 0.42011 |
| graph0.1_knn5 | 0.69376 | 0.58970 | 0.40028 |
| graph0.1_nystrom | 0.69376 | 0.59481 | 0.41001 |
| graph0.1_ridge_labels | 0.69376 | 0.60021 | 0.41368 |
| graph0.1_ridge_embedding | 0.69376 | 0.59997 | 0.41048 |
| graph0.1_global_average | 0.69376 | 0.60435 | 0.42033 |
| graph0.25_knn5 | 0.69389 | 0.59599 | 0.41088 |
| graph0.25_nystrom | 0.69389 | 0.60171 | 0.41506 |
| graph0.25_ridge_labels | 0.69389 | 0.60005 | 0.41694 |
| graph0.25_ridge_embedding | 0.69389 | 0.59811 | 0.40947 |
| graph0.25_global_average | 0.69389 | 0.60576 | 0.42701 |
| graph0.5_knn5 | 0.68772 | 0.59448 | 0.41270 |
| graph0.5_nystrom | 0.68772 | 0.59508 | 0.40687 |
| graph0.5_ridge_labels | 0.68772 | 0.60623 | 0.42711 |
| graph0.5_ridge_embedding | 0.68772 | 0.59000 | 0.39451 |
| graph0.5_global_average | 0.68772 | 0.60688 | 0.42425 |
| graph0.75_knn5 | 0.67450 | 0.58894 | 0.40010 |
| graph0.75_nystrom | 0.67450 | 0.58790 | 0.39837 |
| graph0.75_ridge_labels | 0.67450 | 0.60302 | 0.42007 |
| graph0.75_ridge_embedding | 0.67450 | 0.58769 | 0.38432 |
| graph0.75_global_average | 0.67450 | 0.60714 | 0.42512 |
| distance0.1_nystrom | 0.69292 | 0.59843 | 0.41999 |
| distance0.1_ridge_labels | 0.69292 | 0.60758 | 0.42894 |
| distance0.1_knn5 | 0.69292 | 0.58972 | 0.40422 |
| distance0.25_nystrom | 0.68556 | 0.59817 | 0.41918 |
| distance0.25_ridge_labels | 0.68556 | 0.60688 | 0.42886 |
| distance0.25_knn5 | 0.68556 | 0.59592 | 0.41366 |
| distance0.5_nystrom | 0.69119 | 0.59323 | 0.40992 |
| distance0.5_ridge_labels | 0.69119 | 0.59666 | 0.41541 |
| distance0.5_knn5 | 0.69119 | 0.59746 | 0.41269 |
| consensus0.1_nystrom | 0.70252 | 0.60362 | 0.42385 |
| consensus0.1_ridge_labels | 0.70252 | 0.60013 | 0.41457 |
| consensus0.1_knn5 | 0.70252 | 0.58520 | 0.40670 |
| consensus0.25_nystrom | 0.68882 | 0.58415 | 0.38453 |
| consensus0.25_ridge_labels | 0.68882 | 0.59645 | 0.40125 |
| consensus0.25_knn5 | 0.68882 | 0.59119 | 0.40024 |
| consensus0.5_nystrom | 0.67854 | 0.67012 | 0.49735 |
| consensus0.5_ridge_labels | 0.67854 | 0.68755 | 0.50477 |
| consensus0.5_knn5 | 0.67854 | 0.64809 | 0.48623 |
| graph0.25_rootridge0.1 | 0.69389 | 0.59097 | 0.40630 |
| graph0.25_rootridge1 | 0.69389 | 0.59778 | 0.41278 |
| graph0.25_rootridge10 | 0.69389 | 0.60399 | 0.42711 |
| representative0_knn5 | 0.71271 | 0.59104 | 0.40150 |
| representative0_global_average | 0.71271 | 0.60803 | 0.42198 |
| representative0_ridge_labels | 0.71271 | 0.60442 | 0.41922 |
| coassociation0_knn5 | 0.71271 | 0.59104 | 0.40150 |
| coassociation0_global_average | 0.71271 | 0.60803 | 0.42198 |
| coassociation0_ridge_labels | 0.71271 | 0.60442 | 0.41922 |
| coassociation0.15_knn5 | 0.71271 | 0.59369 | 0.40456 |
| coassociation0.15_global_average | 0.71271 | 0.60803 | 0.42198 |
| coassociation0.15_ridge_labels | 0.71271 | 0.60442 | 0.41922 |
| coassociation0.3_knn5 | 0.71271 | 0.59507 | 0.40714 |
| coassociation0.3_global_average | 0.71271 | 0.60803 | 0.42198 |
| coassociation0.3_ridge_labels | 0.71271 | 0.60442 | 0.41922 |
| coassociation0.5_knn5 | 0.71184 | 0.65260 | 0.49072 |
| coassociation0.5_global_average | 0.71184 | 0.67529 | 0.52164 |
| coassociation0.5_ridge_labels | 0.71184 | 0.68451 | 0.51390 |
| global_root_reference | 0.67671 | 0.67012 | 0.49735 |
| global_mix_reference | 0.66903 | 0.67326 | 0.50206 |
| nested_joint_day | — | 0.59035 | 0.40102 |
| nested_joint_preserve | — | 0.59660 | 0.40446 |
