# 17. Kiểm chứng T-LDA khởi tạo Spectral, điều chuẩn đồ thị và duration

Ngày hoàn tất: 21/10/2026. Tiếp nối hai hướng đề xuất; dữ liệu và kết quả lịch sử được giữ nguyên.

## Kết quả chính

Đã triển khai hai bộ học có phân phối Θ/Φ thực: Gibbs T-LDA với khởi tạo token hợp lệ và MAP T-LDA với prior Dirichlet cùng phạt Laplacian. Kết quả cuối là argmax Θ đã học. Chưa có ứng viên T-LDA được kiểm tra bổ sung vượt mốc Spectral toàn tập 0.71271.

Trong các cấu hình được kiểm tra thêm tới 10 seed, V ngày cao nhất là **0.62489** của `map_joint_spectral`, với V toàn tập **0.65920**. V toàn tập cao nhất trong nhóm này là **0.70806** của `map_joint_spectral_r1`. Đây là so sánh các ứng viên đã định trước/thăm dò rồi đóng băng; không phải ước lượng không thiên lệch cho cấu hình tốt nhất trên ngày mới.

| Mã mô hình | V toàn tập, 5 seed | V ngày, 5 seed | V toàn tập, 10 seed | V ngày, 10 seed |
|---|---|---|---|---|
| `source_gibbs` | 0.61491 | 0.56575 | — | — |
| `spectral_native` | 0.71271 | 0.59030 | 0.71271 | 0.59061 |
| `spectral_global_mean` | 0.71271 | 0.60634 | 0.71271 | 0.60573 |
| `pam_l2` | 0.66903 | 0.68942 | 0.66903 | 0.69029 |
| `gibbs_joint_random` | 0.63843 | 0.59778 | 0.63180 | 0.59909 |
| `gibbs_joint_spectral` | 0.64649 | 0.55465 | 0.64433 | 0.54347 |
| `map_joint_spectral` | 0.65920 | 0.62425 | 0.65920 | 0.62489 |
| `map_joint_spectral_r1` | 0.70806 | 0.61467 | 0.70806 | 0.61503 |
| `map_overlap_spectral_r1` | 0.69856 | 0.58727 | 0.69856 | 0.58784 |
| `map_duration_spectral_r1` | 0.69802 | 0.60023 | 0.69802 | 0.60005 |

Gibbs nguồn chỉ có năm seed đầu. Dấu “—” nghĩa là không chạy thêm, không phải điểm bằng 0. Spectral, PAM và các ứng viên bổ sung được so cùng seed501–505,601–605. V ngày là trung bình đều của năm ngày; V không phải accuracy. `hard` chỉ dùng hard3; `joint` ghép counts với hard3; các biến thể overlap/duration đều ghép counts với ba kênh thời gian.

![Kết quả toàn tập và tách ngày](../graph_topic_duration_study/assets/topic_results.png)

### Tác dụng của từng thay đổi trên cùng 10 seed

- **Warm-start Gibbs trên joint:** ΔV toàn tập +0.01254; ΔV ngày -0.05561, khoảng 95% [-0.09382; -0.02015]. Khoảng V ngày không chứa 0.
- **Thêm graph vào MAP warm:** ΔV toàn tập +0.04886; ΔV ngày -0.00986, khoảng 95% [-0.07599; +0.04530]. Khoảng V ngày chứa 0.
- **Đổi midpoint thành overlap:** ΔV toàn tập -0.00949; ΔV ngày -0.02719, khoảng 95% [-0.06893; -0.00250]. Khoảng V ngày không chứa 0.
- **Thêm trọng số duration so với overlap:** ΔV toàn tập -0.00054; ΔV ngày +0.01222, khoảng 95% [-0.00022; +0.02483]. Khoảng V ngày chứa 0.

Các chênh lệch trên là ứng viên trừ đúng đối chứng cùng bộ học/biểu diễn phù hợp; khoảng 95% ở đây mang tính thăm dò. Các khoảng điều chỉnh và V toàn tập nằm trong bảng so sánh đầy đủ phía dưới.

### Ý nghĩa thực tế và lựa chọn cho khóa luận

**Đề xuất chốt để viết khóa luận:** giữ hai cấu hình MAP với hai vai trò rõ ràng. `map_joint_spectral_r1` là kết quả chính nếu cần mô hình chủ đề có đồ thị và V toàn tập cao; `map_joint_spectral` là đối chứng bỏ phạt đồ thị và là ứng viên MAP đang có V tách ngày cao nhất trong nhóm kiểm tra bổ sung. Không ghép hai điểm tốt nhất thành kết quả của một cấu hình.

- **Đã nối được ba đoạn với mô hình chủ đề thực.** MAP có đồ thị đạt 0.70806, thấp hơn Spectral 0.00465; khoảng 95% của chênh lệch là [-0.02502; +0.01582]. Khoảng chứa 0 không chứng minh tương đương hay không thua kém. Đóng góp có thể bảo vệ là mô hình, cách suy luận và kết quả đối chứng; chưa thể tuyên bố vượt 0,71271.
- **Chưa nâng được kỷ lục tách ngày.** MAP tốt nhất có 0.62489, trong khi PAM + Hellinger + L2 cùng 10 seed có 0.69029; chênh lệch -0.06541. Quy trình chọn MAP lồng chỉ đạt 0.55938, thấp hơn điểm chọn cấu hình tốt nhất sau khi đã xem kết quả outer. Vì vậy chưa có bằng chứng vững rằng việc chọn MAP này sẽ tốt trên ngày chưa thấy.
- **Không chọn warm-start Gibbs làm cải tiến chính.** Trên cùng biểu diễn joint, V ngày giảm 0.05561 so với Gibbs random. Khởi tạo theo cụm có V cao không bảo đảm lấy mẫu tiếp sẽ tăng V.
- **Duration nên để ở phần thí nghiệm loại trừ/giới hạn.** Nó tăng V ngày +0.01222 so với overlap, nhưng khoảng 95% [-0.00022; +0.02483] vẫn chứa 0; điểm còn dưới hard3 + graph. Không đủ căn cứ đưa duration thành thành phần mặc định tốt hơn.

Với ưu tiên tách ngày, PAM + L2 vẫn là đối chứng mạnh cần giữ trong khóa luận và phải gọi đúng là phương pháp phân cụm, không gọi thành LDA. Nên dừng mở thêm cấu hình trên năm ngày đã khảo sát nhiều lần và chuyển sang trình bày mô hình, ablation, điểm thất bại và giới hạn tổng quát hóa.

## Triển khai đúng hai giả thuyết

1. **Gibbs warm-start:** từ ma trận đếm nguyên hard3 hoặc [counts, hard3], gán 90% token theo cụm Spectral và 10% ngẫu nhiên, dựng lại hai bảng đếm với tổng biên đúng, chạy cùng bộ lấy mẫu nguồn 1.000 sweep. Đối chứng mới dùng khởi tạo token ngẫu nhiên; nguồn cũ dùng khởi tạo tuần hoàn nên được chấm riêng.
2. **MAP có đồ thị:** likelihood hỗn hợp đa thức, prior Dirichlet α=1,5 và β=1+0,03/số kênh, phạt `λ tr(ΘᵀLΘ)`. Giải Θ trên simplex bằng generalized EM; Φ vẫn được học từ dữ liệu. Đây là MAP, không phải Gibbs hoặc VB. Đồ thị và IDF chỉ học từ train; ngày mới chỉ nối tới train, không nối test với test.
3. **Overlap và duration:** đầu mút inclusive được đổi thành [start,end+1). Overlap chia tổng trọng số 1 theo ba đoạn. Duration dùng độ dài khoảng làm trọng số; căn bậc hai duration là đối chứng giảm sức chi phối của khoảng dài. Sau lọc từ vựng train, chuẩn hóa tổng phần thời gian về N để mọi phương án joint có tổng 2N. Số đếm thực dùng weighted likelihood ở MAP; không đưa số thực vào Gibbs như token nguyên.

Phân hoạch Spectral chỉ là khởi tạo. Không lấy V của nhãn Spectral rồi gọi đó là V của LDA. Mỗi fit lưu Θ, Φ, nhãn đầu/cuối, trace mục tiêu và cờ hội tụ. Thuật toán, công thức cập nhật và nguồn học thuật ở [METHODS](../graph_topic_duration_study/METHODS.md).

## Mọi cấu hình đợt đầu

| Cấu hình (5 seed đầu) | V toàn tập | V tách ngày | ARI ngày | AMI ngày |
|---|---|---|---|---|
| `map_joint_spectral` | 0.65920 | 0.62425 | 0.41344 | 0.57473 |
| `map_duration_spectral_r0` | 0.63128 | 0.62414 | 0.40815 | 0.57758 |
| `map_joint_spectral_r1` | 0.70806 | 0.61467 | 0.40696 | 0.56757 |
| `map_sqrt_duration_spectral_r1` | 0.69551 | 0.60779 | 0.38144 | 0.55877 |
| `map_hard_spectral` | 0.65425 | 0.60194 | 0.40769 | 0.54737 |
| `map_overlap_spectral_r0` | 0.65422 | 0.60123 | 0.38657 | 0.54845 |
| `map_duration_spectral_r1` | 0.69802 | 0.60023 | 0.38891 | 0.56033 |
| `gibbs_joint_random` | 0.63843 | 0.59778 | 0.42847 | 0.53884 |
| `gibbs_hard_spectral` | 0.62553 | 0.59419 | 0.39906 | 0.53613 |
| `map_duration_shuffle_spectral_r1` | 0.69739 | 0.59270 | 0.36170 | 0.54164 |
| `map_joint_random_r1` | 0.70282 | 0.59077 | 0.38294 | 0.54624 |
| `gibbs_hard_random` | 0.62509 | 0.59055 | 0.42658 | 0.52907 |
| `map_overlap_spectral_r1` | 0.69856 | 0.58727 | 0.35827 | 0.54156 |
| `map_overlap_shuffle_spectral_r1` | 0.70204 | 0.57994 | 0.35280 | 0.53407 |
| `map_joint_spectral_r0.1` | 0.66940 | 0.56896 | 0.36432 | 0.51460 |
| `map_hard_random` | 0.62899 | 0.56242 | 0.37778 | 0.50947 |
| `map_global_random` | 0.61198 | 0.55561 | 0.36516 | 0.49473 |
| `gibbs_joint_spectral` | 0.64649 | 0.55465 | 0.37716 | 0.48740 |
| `map_joint_random` | 0.62180 | 0.54278 | 0.36202 | 0.48425 |
| `map_joint_spectral_r10` | 0.62504 | 0.51086 | 0.28095 | 0.44364 |

Các so sánh đúng để quy tác dụng: Gibbs warm so với Gibbs random cùng biểu diễn; MAP warm so với MAP random; MAP có graph so với MAP không graph; duration so với overlap cùng graph/priors; biểu diễn thật so với hoán vị khoảng trong clip. Không quy toàn bộ khác biệt Gibbs → MAP hoặc global → joint cho riêng thời gian.

Đối chứng hoán vị chỉ đổi các khoảng trong phần likelihood, vẫn giữ khởi tạo/đồ thị từ hard3 thật. Vì thế nó kiểm tra thông tin bổ sung của overlap/duration, không phải loại bỏ mọi thông tin thời gian khỏi mô hình.

Toàn bộ ΔV và các khoảng bootstrap 95%/98,33% được lưu trong [bảng so sánh](../graph_topic_duration_study/COMPARISONS.md), [CSV 5 seed](../graph_topic_duration_study/outputs/v1/initial_comparisons.csv) và [CSV 10 seed](../graph_topic_duration_study/outputs/v1/confirmation_comparisons.csv). Khoảng theo bản ghi có điều kiện trên mô hình đã fit, không bao gồm chọn cấu hình hoặc ngày mới. 98,33% chỉ điều chỉnh được một họ ba giả thuyết trên một tiêu chí/đối chứng định trước, không phải mọi phép thử ở đây.

## V tách ngày và lựa chọn cấu hình lồng

| Ngày | `spectral_native` | `pam_l2` | `gibbs_joint_spectral` | `map_joint_spectral_r1` | `map_duration_spectral_r1` | `map_joint_spectral` |
|---|---|---|---|---|---|---|
| 2016-04-05 | 0.68208 | 0.72245 | 0.65102 | 0.72570 | 0.72878 | 0.67899 |
| 2016-04-06 | 0.67637 | 0.66876 | 0.63568 | 0.68414 | 0.68211 | 0.63261 |
| 2016-04-07 | 0.73144 | 0.72650 | 0.60783 | 0.72650 | 0.72650 | 0.70591 |
| 2016-04-08 | 0.26001 | 0.69899 | 0.25362 | 0.26001 | 0.18224 | 0.53008 |
| 2016-04-11 | 0.60315 | 0.63476 | 0.56920 | 0.67878 | 0.68064 | 0.57685 |

Để không chọn cấu hình bằng chính ngày kiểm tra, với mỗi ngày outer, dùng bốn ngày còn lại cho bốn lượt inner: học ba ngày và chấm ngày thứ tư. Chọn trong 16 cấu hình MAP cố định bằng trung bình V inner. Gibbs chưa nằm trong lựa chọn lồng này.

| Ngày outer | Cấu hình chọn bằng inner | V inner | V outer (5 seed) |
|---|---|---|---|
| 2016-04-05 | `map_joint_spectral_r0.1` | 0.62585 | 0.63831 |
| 2016-04-06 | `map_overlap_spectral_r1` | 0.53364 | 0.62997 |
| 2016-04-07 | `map_duration_spectral_r0` | 0.59560 | 0.72650 |
| 2016-04-08 | `map_joint_random_r1` | 0.68893 | 0.19779 |
| 2016-04-11 | `map_duration_spectral_r0` | 0.61154 | 0.60434 |

V ngày của quy trình chọn MAP lồng là **0.55938**, năm seed đầu. Giá trị này khác “lấy cấu hình có điểm outer cao nhất rồi báo điểm đó”. Việc chọn siêu tham số dùng nhãn validation, dù bản thân bộ học chủ đề không dùng nhãn hành vi khi fit. Vẫn chỉ có năm ngày cũ đã được nghiên cứu nhiều lần; đây là bằng chứng hồi cứu.

### Vì sao tách ngày vẫn yếu ở ngày 08/04?

| Cấu hình (10 seed) | V ngày 08/04 | V riêng hai hành vi in | Seed có cùng topic chiếm đa số (train/test) |
|---|---|---|---|
| `gibbs_joint_spectral` | 0.25362 | 0.00000 | 10/10; 10/10 |
| `map_joint_spectral_r1` | 0.26001 | 0.00000 | 10/10; 10/10 |
| `map_duration_spectral_r1` | 0.18224 | 0.00000 | 10/10; 10/10 |
| `map_joint_spectral` | 0.53008 | 0.04991 | 10/10; 10/10 |
| `gibbs_joint_random` | 0.46351 | 0.01996 | 10/10; 10/10 |
| `map_overlap_spectral_r1` | 0.18224 | 0.00000 | 10/10; 10/10 |

Ngày này có 31 clip, trong đó 25 clip thuộc `printing_interface` và `printing_take_printout`. Với MAP hard3 + graph, overlap + graph và duration + graph, cả 25 clip in vẫn chung một topic trong cả 10 seed; hai hành vi in của train cũng chung một topic. Bỏ graph nâng V cả ngày lên 0.53008, nhưng V riêng hai hành vi in chỉ 0.04991: phần tăng không có nghĩa là đã phân biệt tốt hai hành vi in. PAM + L2 đạt 0.69899 trên cùng ngày và seed.

Đây là chẩn đoán sau thí nghiệm, không dùng để chọn thêm tham số. Quan sát phù hợp với giả thuyết rằng đồ thị giữ lại sự nhập nhằng sẵn có của biểu diễn/khởi tạo và có thể kéo các phân phối chủ đề gần nhau; chưa phải chứng minh đây là nguyên nhân duy nhất. Đổi khởi tạo hoặc trọng số khoảng chưa tạo được dấu hiệu đủ mạnh để tách hai hành vi này. [Chi tiết phân bố theo topic và seed](../graph_topic_duration_study/outputs/v1/diagnostics.json).

Ở toàn tập, các mô hình bổ sung vẫn dùng đủ 11 topic làm nhãn trội. ARI giữa phân hoạch Spectral ban đầu và kết quả MAP hard3 + graph chỉ 0.52276; đầu ra đã thay đổi qua học, không phải sao chép nhãn Spectral.

## Ngữ nghĩa khoảng và kiểm tra số học

Đã dựng lại độc lập bằng công thức vô hướng cả 5 biểu diễn trên 493 clip và 198,230 occurrence. Sai khác phần tử lớn nhất là 1.09e-11; overlap cộng lại đúng count toàn clip. Overlap đơn vị tái hiện `overlap3` đã có ở báo cáo 13, nên không coi đây là kỹ thuật mới lần đầu xuất hiện.

Cache start/end là khoảng bao các episode QSR được chọn, không chứng minh graphlet đồng thời tồn tại liên tục trong cả khoảng đó. Có 14,790 khoảng bao trọn clip; trung vị độ dài tương đối là 0.524. Vì thế tên đúng là “trọng số độ dài khoảng bao”; không khẳng định “khôi phục thời lượng vật lý chính xác 100%”. Luận án Duckworth §4.3.1 giữ đầu mút interval; mất thông tin xảy ra ở phép trừu tượng hóa/đếm histogram phía sau.

## Hội tụ, độ bền và kiểm chứng

| Mô hình | Số seed | SD V toàn tập | SD V ngày theo seed | V ngày riêng seed601–605 |
|---|---|---|---|---|
| `source_gibbs` | 5 | 0.00570 | 0.00947 | — |
| `spectral_native` | 10 | 0.00000 | 0.00103 | 0.59092 |
| `spectral_global_mean` | 10 | 0.00000 | 0.00170 | 0.60513 |
| `pam_l2` | 10 | 0.00000 | 0.00275 | 0.69116 |
| `gibbs_joint_random` | 10 | 0.01416 | 0.02091 | 0.60040 |
| `gibbs_joint_spectral` | 10 | 0.00844 | 0.02819 | 0.53229 |
| `map_joint_spectral` | 10 | 0.00000 | 0.00217 | 0.62553 |
| `map_joint_spectral_r1` | 10 | 0.00000 | 0.00160 | 0.61538 |
| `map_overlap_spectral_r1` | 10 | 0.00000 | 0.00525 | 0.58840 |
| `map_duration_spectral_r1` | 10 | 0.00000 | 0.00084 | 0.59987 |

SD V ngày được tính trên trung bình năm ngày của từng seed, không coi 50 điểm ngày–seed là 50 ngày độc lập. Đây là độ dao động khởi tạo mô tả; các nghiệm MAP trùng nhau không phải những mẫu dữ liệu độc lập.

Đợt đầu có 280 nhóm, 1.400 mô hình theo seed nhưng chỉ 992 lần tối ưu thực. Trong 872 lần tối ưu MAP thực, 611 chưa đạt tiêu chí dừng trước ngân sách 600 vòng. Có 0/1200 lượt suy luận query theo seed chưa đạt ngưỡng thay đổi Θ ở 500 vòng. Đây là giới hạn phải công bố; không gọi tất cả kết quả là nghiệm đã hội tụ hoàn toàn.

Kiểm tra bổ sung cố định trước khi chấm nhãn, tối đa 2.000 vòng, chỉ áp dụng bốn MAP toàn tập seed501 (năm seed ban đầu có cùng nghiệm khởi tạo). Cả bốn đạt tiêu chí dừng; kết quả này được báo riêng:

| Mô hình, toàn tập seed501 | Vòng ban đầu → cuối | V ban đầu → cuối | Clip đổi cụm |
|---|---|---|---|
| `map_joint_spectral` | 600 → 991 | 0.65920 → 0.65222 | 11 |
| `map_joint_spectral_r1` | 580 → 580 | 0.70806 → 0.70806 | 0 |
| `map_overlap_spectral_r1` | 526 → 526 | 0.69856 → 0.69856 | 0 |
| `map_duration_spectral_r1` | 600 → 669 | 0.69802 → 0.69802 | 0 |

Mục tiêu likelihood/posterior tăng không bảo đảm V tăng. Gibbs 1.000 sweep cũng không phải chứng minh chuỗi đã trộn hoàn toàn. Thêm seed kiểm tra tính ổn định khởi tạo, không tạo ra ngày dữ liệu mới. MAP warm có cùng phân hoạch Spectral sẽ cho cùng phép tối ưu xác định; không coi các bản sao đó là bằng chứng độc lập.

Tổng hai đợt: **316 nhóm, 1580 mô hình theo seed, 1064 lần tối ưu thực**. Đã phát lại 285,940 nhãn dự đoán; kiểm tra Θ/Φ dương, tổng hàng bằng 1; kiểm tra bảng đếm Gibbs và mục tiêu MAP bằng công thức độc lập; xác minh train/test tách ngày/bản ghi, mask/IDF chỉ fit trên train, query đơn lẻ khớp batch. Sai số V độc lập lớn nhất 6.66e-16; sai số mục tiêu lớn nhất 5.17e-08. Kiểm tra thêm 210 dòng điểm đối chứng và năm quyết định nested.

Công thức Φ Gibbs tính độc lập có sai khác tối đa 2.28e-14 do thứ tự cộng số thực sau khi thêm prior, so với cộng số nguyên trước rồi thêm tổng prior. Bộ kiểm tra dùng rtol=1e−11, atol=1e−14 cho phép so này; bảng đếm và tổng biên nguyên vẫn yêu cầu khớp tuyệt đối.

Phần chạy tiếp dùng [gt_resume.py](../graph_topic_duration_study/gt_resume.py) để chỉ suy luận query một lần khi Θ/Φ và tham số MAP giống từng bit, rồi dùng lại cho các seed trùng nghiệm. Ba nhóm đối chứng kiểm tra khớp từng bit trước khi áp dụng; bước kiểm chứng cuối phát lại bằng hàm lõi gốc. Mã lõi, điều kiện dừng, cấu hình và kết quả đã hoàn tất không bị sửa. Đây là tiết kiệm tính toán, không tăng số phép học độc lập.

Đã xuất 36 mô hình seed501 có thể nạp lại và kiểm tra 6 lượt fit mới qua giao diện công khai. Seed501 cố định, không chọn seed đẹp nhất. [Bằng chứng kiểm chứng](../graph_topic_duration_study/outputs/v1/confirmation_verification.json), [manifest mô hình](../graph_topic_duration_study/outputs/export/manifest.json), [hướng dẫn tái lập](../graph_topic_duration_study/README.md).

## Vì sao vẫn dùng ba đoạn?

Ba đoạn là lựa chọn thực nghiệm đang tốt nhất cho nhánh Spectral toàn tập trong phép so 1–8 đoạn ở [báo cáo 13](13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md), không có định lý nói hành vi nào cũng gồm đúng ba pha. Đợt này cố định ba đoạn để kiểm tra bộ học chủ đề và trọng số khoảng; nó không chứng minh ba là tối ưu cho mọi T-LDA hoặc mọi bộ dữ liệu. Không chuyển bảo đảm của các thuật toán spectral moments cho LDA sang khởi tạo bằng Spectral Clustering.

Trong phép so lịch sử đó, V toàn tập của 1/2/3/4/5 đoạn lần lượt là 0,68112 / 0,68024 / 0,71271 / 0,68239 / 0,69706. Ba đoạn có bằng chứng tốt hơn một đoạn trong khoảng kiểm tra đã báo; so với năm đoạn thì khoảng chênh lệch còn chứa 0. Lập luận về cân bằng độ phân giải thời gian và độ thưa chỉ là cách giải thích hợp lý, chưa chứng minh ba pha đầu–giữa–cuối là cấu trúc ngữ nghĩa phổ quát.

Cơ chế được báo cáo 13 đo trực tiếp: tính trung bình đều theo clip, 45,16% trung điểm graphlet nằm trong vùng 45–55% chiều dài clip. Chia hai hoặc bốn đoạn đặt một ranh giới đúng tại tâm, dễ làm các khoảng gần nhau rơi sang hai phía. Ba là số lẻ nhỏ nhất lớn hơn một, giữ một vùng giữa riêng mà chưa chia nhỏ quá nhiều. Tỷ lệ trung điểm sát ranh giới trong một bước quan sát là 35,54% ở hai đoạn và 4,64% ở ba đoạn; dịch trung điểm một bước làm 15,80% đổi đoạn ở m=2 nhưng chỉ 2,37% ở m=3. Tuy nhiên, đây là đặc tính của mã hóa trung điểm trên dữ liệu này. Trên tách ngày, ba so với một chỉ tăng 0,00360, khoảng 95% [−0,01898; +0,02405]; chưa có bằng chứng ba là tối ưu cho mục tiêu ưu tiên này.
