# V8 có học thêm nhưng chưa chứng minh được lợi ích của việc tách trạng thái

Báo cáo sơ bộ · Leeds Kitchen · dữ liệu ghi tháng04/2016 · phiên bản thực nghiệm v2

Thời điểm tổng hợp UTC: 2026-10-11T17:41:10.143770+00:00

## Kết luận sơ bộ gửi cô

**V8 đã được triển khai và chạy trên dữ liệu Leeds gốc, nhưng chưa chứng minh được cải tiến phương pháp theo tiêu chí đặt trước.**

- Brier V8 là **0.35899**, giảm **2.19%** so với V8 cố định (0.36702); chưa đạt mục tiêu giảm 5%.
- V8 có lỗi cao hơn **5.62%** so với V7 học lại (0.33989), đối chứng đã chọn trên ngày phát triển. V8 cũng kém bản chỉ cập nhật bộ giải mã (0.35079); chưa chứng minh giá trị bổ sung của việc tách trạng thái.
- Có **33 cập nhật được duyệt**, trong đó **23 lần tách trạng thái** cộng trên năm seed. Lỗi audit cũ thay đổi **-0.01314**, đạt ngưỡng bảo toàn trên bộ dữ liệu này.

Giá trị đã đạt được là một cơ chế thử–duyệt cập nhật có thể kiểm tra, cùng benchmark tái lập và bằng chứng định lượng về giới hạn của nó. Chưa nên trình bày V8 là thuật toán mới đã vượt V7 hoặc nghiên cứu trước. CAD-120 chưa có kết quả vì chưa lấy được dữ liệu gốc có thể xác minh.

## Kết quả chính đầy đủ

| Phương pháp | Brier ↓ | Khoảng 95% | Δ lỗi audit ↓ | Tách duyệt theo seed 101–105 |
|---|---|---|---|---|
| Giữ vùng hiện tại | 0.47299 | [0.39160; 0.55725] | +0.00000 | 0/0/0/0/0 |
| Phân phối vùng phổ biến | 0.81150 | [0.76058; 0.86222] | +0.02673 | 0/0/0/0/0 |
| Markov + thời gian lưu | 0.37142 | [0.31895; 0.42549] | -0.01630 | 0/0/0/0/0 |
| V7 cố định | 0.34508 | [0.29296; 0.39785] | +0.00000 | 0/0/0/0/0 |
| V7 học lại | 0.33989 | [0.28832; 0.39251] | -0.00388 | 0/0/0/0/0 |
| PCA + k-means | 0.34216 | [0.29015; 0.39613] | -0.00336 | 0/0/0/0/0 |
| Online LDA | 0.34455 | [0.29272; 0.39850] | +0.01279 | 0/0/0/0/0 |
| Gamma-GWR | 0.35022 | [0.29936; 0.40196] | -0.01521 | 0/0/0/0/0 |
| V8 cố định | 0.36702 | [0.31479; 0.42016] | +0.00000 | 0/0/0/0/0 |
| Chỉ cập nhật bộ giải mã | 0.35079 | [0.29930; 0.40335] | -0.01229 | 0/0/0/0/0 |
| V8 không tách | 0.35820 | [0.30747; 0.41067] | -0.01522 | 0/0/0/0/0 |
| V8 bỏ kiểm tra bảo toàn | 0.35899 | [0.30804; 0.41180] | -0.01314 | 5/4/6/3/5 |
| V8 xáo thứ tự | 0.36079 | [0.30955; 0.41427] | -0.01443 | 6/4/6/3/5 |
| V8 đầy đủ | 0.35899 | [0.30804; 0.41180] | -0.01314 | 5/4/6/3/5 |

## Cách chấm và độ bất định

Mục tiêu là tần suất15 vùng (14 vật thể + none) trong chân trời sau điểm cắt. Unknown bị loại riêng. Brier được tính như trung bình lỗi dự báo one-hot trên các frame tương lai: Σp² − 2p·y + 1, miền0–2. Đây không phải Σ(p−y)² với y là histogram. Trung bình cửa sổ trong từng lượt ghi hình rồi trung bình các lượt; Brier thấp hơn tốt hơn.

Khoảng95% dùng5.000 lần bootstrap theo lượt ghi hình, cùng chỉ số lấy mẫu cho hai phương pháp. Năm seed được trung bình trong từng lượt trước bootstrap, không được coi là năm bộ dữ liệu độc lập. Khoảng này không chứng minh khái quát sang người hoặc căn bếp mới. Chỉ số phụ/prefix/thí nghiệm phân cụm không dùng đổi quyết định chính.

Mức quên là Brier audit cuối trừ ban đầu. Giá trị âm là cải thiện, không phải thiếu dữ liệu. Kiểm tra cuối độc lập với anchor dùng duyệt cập nhật.

## Vì sao kết quả chưa thuyết phục

| Đối chứng | Brier đối chứng − V8 | Khoảng 95% chênh lệch | Cải thiện tương đối của V8 |
|---|---|---|---|
| V8 cố định | +0.00803 | [0.00368; 0.01273] | +2.19% |
| V7 học lại | -0.01910 | [-0.02881; -0.00820] | -5.62% |
| Gamma-GWR | -0.00877 | [-0.01180; -0.00606] | -2.50% |
| Chỉ cập nhật bộ giải mã | -0.00820 | [-0.01151; -0.00498] | -2.34% |
| V8 không tách | -0.00079 | [-0.00212; 0.00017] | -0.22% |
| V8 xáo thứ tự | +0.00180 | [-0.00004; 0.00450] | +0.50% |

Chênh lệch dương là có lợi cho V8. Khoảng của so sánh V8 với V7 học lại và decoder-only đều nằm phía bất lợi. Chênh lệch với no-split là nhỏ và khoảng95% chứa0: chưa có bằng chứng tách trạng thái mang lại lợi ích. Cải thiện so với bản cố định có thể đo được nhưng chỉ2,19%, chưa đạt5%.

V8 và bản bỏ kiểm tra anchor có **kết quả giống hệt nhau ở cả năm seed**: không có ứng viên nào bị loại do tăng lỗi anchor quá0,01 trong lượt đánh giá này. Vì vậy không được tuyên bố kiểm tra bảo toàn đã tạo lợi ích thực nghiệm. Trong80 quyết định đã kiểm chứng qua năm seed có33 được duyệt,32 không đạt mức giảm Brier và25 thiếu đủ năm lượt có mục tiêu chính; các lý do có thể cùng xuất hiện. 23/33 cập nhật được duyệt thực sự có tách.

Trên audit12 lượt độc lập, thay đổi Brier trung bình -0.01314, khoảng95% [-0.02444; -0.00353]. Seed có tăng lỗi lớn nhất là +0.00032, vẫn dưới0,01. Điều này đạt điều kiện bảo toàn trong tập đã đo, nhưng không bù cho việc chưa chứng minh ích lợi cấu trúc.

Không điều chỉnh ngưỡng, chọn seed hoặc thay đối chứng sau khi thấy các kết quả này.

## Kết quả từng ngày

| Phương pháp | 07/04 | 08/04 | 11/04 |
|---|---|---|---|
| V8 đầy đủ | 0.29536 | 0.30922 | 0.42183 |
| V8 cố định | 0.29275 | 0.33417 | 0.43001 |
| V7 học lại | 0.27911 | 0.28832 | 0.40157 |
| Gamma-GWR | 0.28928 | 0.29685 | 0.41274 |
| Chỉ cập nhật bộ giải mã | 0.28962 | 0.29438 | 0.41471 |
| V8 không tách | 0.29536 | 0.30705 | 0.42107 |

## Chân trời dài hơn và prefix

| Phương pháp | h32 grid | h16 prefix25% | h16 prefix50% | h16 prefix75% |
|---|---|---|---|---|
| V8 đầy đủ | 0.37631 | 0.38305 | 0.35352 | 0.30316 |
| V7 học lại | 0.34671 | 0.35055 | 0.34165 | 0.28641 |
| Chỉ cập nhật bộ giải mã | 0.36629 | 0.37224 | 0.34845 | 0.28318 |

Các cột có tập đủ điều kiện khác nhau, không so trực tiếp chúng như cùng một tập mẫu. Bảng đầy đủ14 phương pháp ×5 seed × từng ngày ×2 chân trời ×4 kiểu điểm cắt nằm trong stratified_metrics.csv.

## Giá trị cho robot còn hạn chế

| Phương pháp | Đúng vật thể khi có tương tác | Đúng vật thể mới khi chuyển vùng | Chọn none |
|---|---|---|---|
| Giữ vùng hiện tại | 69.42% | 0.00% | 37.05% |
| V7 học lại | 57.38% | 0.93% | 46.74% |
| Gamma-GWR | 58.12% | 2.12% | 46.78% |
| Chỉ cập nhật bộ giải mã | 58.11% | 1.57% | 46.58% |
| V8 đầy đủ | 57.27% | 0.84% | 47.31% |

Tỷ lệ đúng vật thể là tổng khối lượng mục tiêu trên vật thể được chọn chia khối lượng trên tất cả vật thể, tính từng lượt rồi trung bình. Chọn none được0 thành công vật thể. Cột chuyển vùng chỉ xét khối lượng tương lai thuộc vật thể khác vùng hiện tại; cửa sổ không có khối lượng đó bị loại khỏi mẫu số. Các cửa sổ có thể chồng lặp. Chọn none là một chỉ báo không đưa ra vật thể, chưa phải cơ chế từ chối theo độ tin cậy.

V8 chọn đúng vật thể khi có tương tác 57.27%, thấp hơn quy tắc giữ vùng hiện tại 69.42%. Với vật thể mới khi chuyển vùng, V8 chỉ đạt 0.84%. Do đó chưa chứng minh giá trị điều hướng quan sát cho robot, dù Brier thấp hơn quy tắc giữ vùng. Lỗi xác suất và quyết định argmax là hai tiêu chí khác nhau; không lấy dự báo none làm thành công quan sát vật thể.

## Dữ liệu, phạm vi và giao thức

Nguồn là [Leeds Kitchen của tác giả, DOI 10.5518/86](https://archive.researchdata.leeds.ac.uk/235/): **493 clip, 210 lượt ghi hình, 67.486 frame**, cùng 14 tâm vật thể tự động từ point cloud. Dùng skeleton và vị trí robot có sẵn; đây không phải hệ thống tự học trực tiếp từ video thô. Tâm vật thể mô tả vùng hình học, không cung cấp tên hành vi hay affordance cho mô hình.

Ngày 05/04 dùng phát triển, ngày 06/04 chọn đối chứng bằng Brier. Không tìm hyperparameter sau khi khóa. Khởi tạo lại từ phần được phép của 05+06/04; dự báo từng lượt 07, 08 và 11/04 trước khi học lượt đó. Năm seed cố định 101–105, không chọn seed tốt nhất. Leeds đã được xem xét ở V7, nên đây là đánh giá hồi cứu.

Trong 119 lượt ban đầu, 12 lượt (ceil 10%) dành riêng cho audit chống quên; 16 lượt khác dành riêng cho anchor; còn 91 lượt có thể huấn luyện. Phép chọn dùng SHA-256 mã lượt, không nhãn. Anchor thực có226 cửa sổ đủ điều kiện, dưới trần256; không dùng để cập nhật trọng số. Audit chỉ được chấm sau khi khóa; không tham gia chọn đối chứng hoặc duyệt cập nhật.

91 lượt thuộc các ngày đánh giá: 86 lượt có ít nhất một dự báo đủ chân trời; **chỉ 81 lượt, 147 clip và 2.397 cửa sổ** thuộc chỉ số chính h16/grid. Trên cả năm ngày, 18/493 clip không đủ chân trời ở các điểm cắt quy định. Mọi phương pháp dùng cùng mặt nạ; danh sách loại chi tiết được công bố trong cohort_audit.json. Không gán điểm0 cho mẫu không có mục tiêu.

Kiểm tra hữu hạn và độ sâu dương tìm được **0 frame unknown**, 33.667 frame none. Do đó không có bằng chứng mất bàn tay theo kiểm tra này gây thất bại V7/V8. Có4.579 bước timestamp giảm và717 bước bằng nhau khi đọc số thực; chưa xác định được nguyên nhân mã hóa. Dùng thứ tự chỉ số frame và **bước quan sát**, không quy đổi chân trời thành giây.

Grid: lịch sử16, stride8, dự báo16 bước là chính và32 bước là phụ. Prefix25%,50%,75% chấm riêng, giả định biết ranh giới và độ dài clip. Nếu clip kết thúc trước đủ chân trời thì loại. Bộ lọc QSR/pose chỉ dùng hiện tại/quá khứ; việc cắt prefix graphlet xảy ra trước lọc.

## Cơ chế đã triển khai

Quan hệ tay–vật thể gồm QDC, chiều biến thiên khoảng cách và pose tương đối; PCA32 học ở dữ liệu ban đầu rồi giữ cố định. Lõi Gamma-GWR không nhánh nhãn tạo prototype ngữ cảnh; context được đặt lại trong mỗi cửa sổ16 bước. Bộ giải mã chung đếm phân phối vùng tương lai theo trạng thái, vùng hiện tại, nhóm thời gian lưu; làm trơn về Markov rồi phân phối toàn cục.

Mỗi năm lượt đủ điều kiện tạo tối đa một ứng viên: cập nhật trọng số bằng dữ liệu vừa hoàn tất và replay, chọn trạng thái có lỗi cao với ít nhất20 cửa sổ từ3 lượt, rồi tách bằng k-means2 trên ngữ cảnh đã đến. Mỗi nhánh cần ít nhất5 cửa sổ. Tương lai đã hoàn tất chỉ dùng tính lỗi và học bộ giải mã, không nằm trong đặc trưng suy luận.

Ứng viên và mô hình hiện hành dự báo song song năm lượt tiếp theo. Chỉ duyệt khi Brier giảm ít nhất0,005 và lỗi anchor tăng không quá0,01. Thiếu năm lượt có mục tiêu grid thì từ chối; ứng viên cuối luồng chưa đủ kiểm chứng không được duyệt. Có thể duyệt một cập nhật trọng số/giải mã không có tách; hai loại được đếm riêng.

Tối đa64 trạng thái ban đầu,128 đang hoạt động; replay2048 cửa sổ, tối đa16 mỗi lượt. Mỗi đợt dùng tối đa80 cửa sổ mới và128 replay. API predict / update_completed_recording / snapshot có nhật ký phiên bản, mốc đã học, xác suất và quyết định. Đây là ngưỡng thực nghiệm, không phải bảo đảm lý thuyết chống quên.

Các nền tảng trước2018 và những thích nghi được ghi trong PRIOR_ART.md. Gamma-GWR ở đây là lõi thích nghi QSR/PCA, không tái lập toàn bộ tầng thị giác của bài gốc. Online LDA được chạy lại với alpha1,5, eta0,65, K12 và vocabulary cố định,14 vật thể tự động; khác điều kiện online với12 vật thể thủ công trong luận án. V7/PCA dùng lịch sử tăng dần không cùng ngân sách nhớ V8; no-split/decoder-only là đối chứng thành phần phù hợp hơn để xét đóng góp cấu trúc.

## Thời gian và bộ nhớ thực đo

V8 có 63–69 trạng thái cuối. Replay đạt2048 cửa sổ; anchor226; buffer cuối16. Snapshot đầy đủ khoảng44.09 MiB; riêng tham số mô hình199.8–217.9 KiB. Dung lượng lưu trữ không đồng nghĩa RAM.

Đo lại trên300 cửa sổ thực mỗi seed: trung vị dự báo một cửa sổ h16 là1.04–1.46 ms; p95 là1.57–1.92 ms. Bao gồm PCA, hồi quy ngữ cảnh GWR và bộ giải mã, chưa gồm thu skeleton/robot hay trích QSR. Không phải độ trễ robot đầu-cuối.

Khởi tạo GWR đo riêng3.86–4.98s; V8 chạy luồng đánh giá và ghi kết quả trung bình41.04s/seed, trong đó cập nhật và kiểm tra ứng viên khoảng31.67s. Một số biến thể dùng bản sao cùng mô hình khởi tạo nên initial_fit_seconds nhỏ trong runner không phải thời gian huấn luyện từ đầu.

Runner không đo được peak RSS (để null). Phép đo Windows riêng sau benchmark ghi peak working set458.8–468.3 MiB, gồm Python, thư viện, dữ liệu đã nạp và mô hình audit. Không gán số này thành peak huấn luyện riêng của từng phương pháp. Thời gian chịu ảnh hưởng máy và tải đồng thời; không có phép đo robot vật lý.

## Phân cụm clip: kết quả phụ thăm dò

Giao thức này được khai báo sau khi khóa benchmark dự báo; không dùng chọn V8. Toàn bộ493 clip tham gia học đầu phân cụm và chấm điểm (transductive), K=11 đã biết. V8 dùng biểu diễn cố định ở checkpoint ban đầu/cuối, histogram số lần trạng thái xuất hiện trong clip, chuẩn hóaL2, rồi k-means11 với20 khởi tạo. V7/PCA gọi lại mã lịch sử trên cùng493 clip. Mọi gán cụm được lưu trước khi đọc nhãn hành vi để chấm.

| Phương pháp | V-measure | ARI |
|---|---|---|
| V7-2017 | 0.68146 | 0.50139 |
| PCA32+k-means (giao thức clip) | 0.68817 | 0.49726 |
| V8 biểu diễn ban đầu → histogram trạng thái → k-means | 0.62749 | 0.45919 |
| V8 biểu diễn cuối → histogram trạng thái → k-means | 0.63180 | 0.44234 |

Đây là phép đánh giá clip riêng, không xem một trạng thái trung gian như một lớp hành vi hoàn chỉnh và không chứng minh tổng quát hóa trên clip mới. Toàn bộ kết quả từng seed và gán cụm đã lưu. Điểm V7 lịch sử thắng LDA ở phép phân cụm không có nghĩa V8 thắng trong dự báo.

## Trường hợp thất bại và phản ví dụ

| Loại so với V7 | Clip trong lượt | V8 | V7 học lại | V8 − V7 |
|---|---|---|---|---|
| Bất lợi | vid129, vid130, vid131 | 0.39529 | 0.21987 | +0.17542 |
| Bất lợi | vid342 | 0.59108 | 0.42497 | +0.16611 |
| Bất lợi | vid41, vid42, vid43 | 0.52697 | 0.40519 | +0.12178 |
| Có lợi | vid323 | 0.57902 | 0.80130 | -0.22228 |
| Có lợi | vid54 | 0.55084 | 0.63491 | -0.08407 |

Ví dụ được chọn hậu nghiệm theo chênh lệch Brier từng lượt, trung bình5 seed, để mô tả cả hai chiều; không dùng chọn tham số. Mã lượt đầy đủ và mọi trường hợp trong failure_cases.json. Chưa phân tích video bằng người đánh giá để kết luận nguyên nhân ngữ nghĩa; không tự gán câu chuyện “tay ở bồn rửa” cho các clip này.

## Kiểm chứng và giới hạn kết luận

Mười kiểm tra đạt: tính nhân quả, không dùng nhãn, ánh xạ unknown, khoảng cách GWR/vector hóa, lưu–chạy tiếp, không duyệt sớm, tách lượt, giới hạn nhớ và Brier. Tính lại **734,160 dự báo** của140 lượt chạy; sai lệch Brier lớn nhất 4.44e-16. Mục tiêu đã lưu cũng khớp lại chuỗi vùng nguồn; **560 quyết định** ứng viên được tính lại.35 checkpoint GWR được kiểm tra lại bộ nhớ và lỗi audit. Băm mã đã khóa vẫn khớp.

Các kiểm tra này giảm nguy cơ lỗi triển khai đã xét, không chứng minh mọi lỗi đều vắng mặt. Tập audit chỉ12 lượt; dữ liệu cùng môi trường, ranh giới clip được cho trước; mapping vùng từ khoảng cách không đồng nghĩa tiếp xúc vật thể hay hiểu affordance. Một số lượt quá ngắn không tham gia chấm chính, các cửa sổ chồng lặp. Chưa có thí nghiệm CAD-120, người mới hoặc robot thực.

Nguồn CAD-120 được lần theo [trang tác giả](https://cs.stanford.edu/~asaxena/projects-page.html): host pr.cs.cornell.edu không phân giải được ở môi trường này; đường dẫn Cornell được tác giả liên kết trả404. Không tải được archive gốc để kiểm tra, nên số lần chạy CAD-120 bằng0. Không dùng bản đóng gói không rõ nguồn, dữ liệu giả hoặc chuyển bounding box2D thành tọa độ3D.

V8 đầy đủ và các đối chứng dùng nền tảng trước2018. Bảng đối chiếu công trình trước/sau2018 trong PRIOR_ART.md phân biệt phần kế thừa và phần đề xuất; chưa có cơ sở tuyên bố không trùng với mọi nghiên cứu trước.

## Hướng nghiên cứu tiếp theo có căn cứ

Giữ V8 này làm kết quả âm và đường chuẩn. Vấn đề cần giải là học được dự báo chuyển sang vật thể mới mà chỉ cập nhật decoder hiện đã làm tốt hơn việc đổi prototype. Một phiên bản kế tiếp nên thử tách theo khác biệt phân phối chuyển tiếp của các lịch sử, với bộ định tuyến quá khứ ổn định và kiểm tra riêng đóng góp cấu trúc; các ý tưởng này còn cần thực nghiệm, không phải kết quả đã đạt.

Trước lượt đánh giá mới phải đăng ký lại cấu hình trên phần phát triển và đối chiếu mạnh với decoder-only/no-split, duy trì audit độc lập. Không tiếp tục chỉnh V8 theo điểm các ngày07/08/11 đã công bố rồi gọi chúng là kiểm tra chưa thấy. CAD-120 chỉ chạy khi có archive tác giả xác minh được và bộ chuyển đổi đúng hình học dữ liệu.

## Mã nguồn, bằng chứng và chạy lại

Mã và hướng dẫn: `D:\KLTN\v8_predictive_structure\README.md`. Dự báo, nhật ký và bảng số: `D:\KLTN\v8_predictive_structure\outputs\v2`. Tài liệu gốc, nguồn tải, mã băm: `references` và `cache/data_manifest.json`. V7 và lượt lỗi v1 được giữ nguyên. Báo cáo tương tác cùng số liệu: thư mục `report-app` cạnh tài liệu này. Chưa gửi báo cáo cho cô hoặc công bố bên ngoài.

## Đối chiếu thành phần V8 với nghiên cứu trước

Phạm vi: các nguồn dưới đây đã được đọc/đối chiếu. Đây là đối chiếu có trọng tâm, không phải bằng chứng rằng không tồn tại công trình tương tự ở nơi khác. V8 hiện là giả thuyết và một triển khai thực nghiệm; chưa đủ căn cứ tuyên bố một thuật toán mới hay kết quả vượt nghiên cứu trước.

| Thành phần | Nguồn và phần kế thừa | Phần V8 cần chứng minh |
|---|---|---|
| Quan hệ người–vật thể, graphlet, mô hình chủ đề | [Duckworth 2017, luận án](https://etheses.whiterose.ac.uk/18850/1/final_thesis_PDuckworth2017.pdf). QSR/graphlet và học hành vi không nhãn đã có. | Giữ thứ tự quan sát để dự báo; đổi biểu diễn không tự tạo ra tính mới. |
| Học tăng dần | Duckworth chương 7 đã dùng online LDA. [Hoffman, Blei, Bach 2010](https://www.cs.columbia.edu/~blei/papers/HoffmanBleiBach2010d.pdf) cung cấp online variational Bayes. | Không tuyên bố cập nhật dữ liệu theo thời gian là đóng góp mới. |
| Prototype có ngữ cảnh, tăng nút, habituation | [Parisi et al. 2017](https://www2.informatik.uni-hamburg.de/wtm/publications/2017/PTWW17/1-s2.0-S0893608017302034-main.pdf). Gamma-GWR là nền tảng trực tiếp. [Mã tham khảo tác giả](https://github.com/giparisi/gwr-tb) được công bố sau bài báo; chỉ đối chiếu lõi Gamma, không dùng mô hình episodic 2018 làm nền tảng trước 2018. | Tách ứng viên dựa ngữ cảnh thay cho chỉ chèn nút theo khoảng cách; phải vượt Gamma-GWR được chạy lại. |
| Trạng thái từ lịch sử dự báo tương lai | [CSSR, Shalizi & Shalizi, UAI 2004](https://www.bactra.org/CSSR/). Ý tưởng gom/tách lịch sử theo phân phối tương lai đã có. | V8 không phải bản tái lập CSSR: dùng prototype liên tục và kiểm tra lợi ích trên các lượt ghi hình đến sau. Không tuyên bố “phân cụm xét tương lai” là mới. |
| Ghi nhớ và học liên tục sau 2017 | [Parisi et al. 2018, Lifelong Learning of Spatiotemporal Representations With Dual-Memory Recurrent Self-Organization](https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2018.00078/full). Có kiến trúc hai bộ nhớ và replay trong học liên tục. | Replay/chống quên không phải đóng góp mới. Bài này chỉ dùng đối chiếu tính mới, không làm nền tảng mô hình của benchmark. |
| Cơ chế đang đề xuất | Tạo tối đa một tách đôi, chỉ dùng ngữ cảnh đã quan sát; chạy ứng viên song song năm lượt ghi hình; duyệt bằng Brier và anchor riêng. | Chứng minh lợi ích vượt frozen, đối chứng đã chọn và decoder-only/no-split, đồng thời không làm hỏng audit độc lập. Nếu không đạt, chỉ báo cáo cơ chế đã được kiểm chứng nhưng chưa tạo cải tiến. |

## Các thích nghi phải công khai

- Lõi Gamma-GWR được triển khai độc lập bằng phương trình và mã tham khảo; không phải tái lập toàn bộ tầng thị giác và nhánh gắn nhãn của Parisi. Đầu vào là QSR/pose qua PCA32, ngữ cảnh dài 16 bước, đặt lại ở mỗi cửa sổ. Hai context descriptors, beta=0,5; khoảng cách tổng có trọng số của bình phương L2. Dùng recurrence trong Algorithm 1/mã huấn luyện tác giả khi cách viết Eq.9 không đồng nhất; cô lập nút được dọn cuối epoch.
- QSR mới là QDC một-hot với ngưỡng 0,25/0,5/1 m, biến thiên khoảng cách ngưỡng ±0,1 và pose tương đối; phần biến thiên là mô tả lấy cảm hứng từ QTC, không phải QTC-B/TPCC nguyên bản. Lọc trung vị chỉ dùng năm quan sát đã đến. PCA được học ở phần dữ liệu ban đầu cho phép, sau đó cố định.
- Online LDA dùng K=12, alpha=1,5, eta=0,65, minibatch 5, rho=(2+t)^−0,7; vocabulary ban đầu cố định (df≥6), không tăng chủ đề/vocabulary như toàn bộ thí nghiệm gốc. Dùng 14 tâm vật thể tự động Leeds đang có, khác 12 vật thể thủ công của thí nghiệm online trong luận án. Không lấy điểm của luận án thay cho benchmark.
- V7 dùng graphlet gốc và cách TF-IDF/đồ thị cục bộ của V7-2017, dự báo prefix qua 5 láng giềng. Mọi prefix được cắt trước các bộ lọc; các graphlet clip hoàn tất được phép dùng khi học. Các bản dự báo dùng bộ giải mã mới của giao thức V8, không phải chính sách suffix của V7 cũ.
- PCA+k-means của benchmark dự báo dùng PCA đầy đủ 32 chiều trên TF-IDF rồi k-means11; khác biến thể PCA ngẫu nhiên + chuẩn hóa lại của bảng phân cụm V7 lịch sử. Phần phân cụm bổ sung gọi đúng mã lịch sử và ghi riêng giao thức.
- K=11 ở V7/PCA là số cụm đã biết từ đề tài trước; V8/Gamma không dùng nhãn hành vi. Các con số này không được xem như hệ thống tự tìm số loại hành vi thực tế.
- Chỉ chọn đối chứng trên ngày 06/04, không tìm hyperparameter. So sánh phương pháp công bố trước 2018 ở đây là các bản thích nghi chạy lại trên cùng mục tiêu hình học, không phải so với điểm gốc trong bài báo.

Nguồn tải và SHA-256: `references/source_checks_complete.json`; nguồn Leeds và các cặp skeleton/robot: `cache/data_manifest.json`. Những lần truy cập nguồn thất bại vẫn được giữ lại.

