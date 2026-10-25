# Ghi chú đọc luận án Duckworth (2017)

Nguồn chính: **PDF cô gửi**, [Duckworth 2017](<D:/KLTN/part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf>), 213 trang PDF. Văn bản tra cứu nằm ở `../part1/analysis/thesis_extracted.txt`. Hồ sơ thư viện: [White Rose eTheses](https://etheses.whiterose.ac.uk/id/eprint/18850/).

Đây là tài liệu đọc hiểu toàn bộ hướng nghiên cứu của luận án, gồm cả các nhánh chưa tái lập. Kết quả do dự án chạy được ghi riêng trong [báo cáo thực nghiệm hiện tại](../duckworth_reproduction/TOM_TAT_CHO_CO.md). Các chương 1–2 đặt vấn đề và tổng quan; chương 3 xây đầu vào; chương 4 biểu diễn; chương 5 học; chương 6–7 thực nghiệm; chương 8 kết luận. Bản ghi chú không chứng nhận người trình bày đã tự đọc hết nguồn: cần đọc các trang dẫn chiếu và giải thích lại các phép biến đổi bằng lời của mình.

**Đối chiếu khi xem code:** mô tả của luận án và mã công khai có những khác biệt. Nhánh thực nghiệm hiện tại dùng log-TF/log-IDF theo mã nguồn, TPCC gồm cả đầu gối, và các tham số graphlet có hiệu lực được kiểm tra tại nơi gọi. Các mục dưới mô tả bản in; cấu hình tái lập nằm ở `../duckworth_reproduction/configs/author_2017.json` và `BENCHMARK_PROTOCOL.md`.

**Quy ước trích dẫn:** “tr. x / PDF y” là số trang in trong luận án và số trang khi mở file, đếm từ 1. Trong phần nội dung chính, **y = x + 24**. Những kết quả dưới đây là tác giả báo cáo, không phải kết quả chúng ta chạy lại. Phần “Nhận định” là phân tích của người lập báo cáo. Không dùng số dòng trình soạn thảo để định danh dữ liệu.

## 1. Research problem — Vấn đề nghiên cứu

Robot di động chỉ quan sát được những đoạn hành vi ngắn, nhiễu, bị che khuất và thay đổi góc nhìn. Luận án nghiên cứu cách biểu diễn các quan sát đó để phát hiện các mẫu hoạt động lặp lại mà không cần cung cấp trước nhãn hoạt động cho thuật toán học. Câu hỏi nghiên cứu ở §1.1 có thể diễn đạt: **Có thể học các mô hình hoạt động người bằng quan sát thụ động từ robot di động, thông qua tương tác quan hệ định tính và học không giám sát hay không?** Đây là bài toán khám phá hoạt động từ tri giác, không phải trực tiếp học lịch sinh hoạt theo giờ/ngày. Nguồn: Ch.1, tr.1–5 / PDF 25–29.

## 2. Definition of human activity — Hoạt động là gì?

Tác giả xem hoạt động là cấu hình biến đổi theo thời gian của người tương tác với các vật thể có chức năng. Trong Ch.3, hoạt động được biểu diễn bằng chuỗi có thứ tự bộ phận của các mẫu quan hệ giữa khớp cơ thể và vật thể chủ chốt. Khi chỉ có vị trí người trong mặt phẳng, tác giả dùng khái niệm *human motion behaviour*: hành vi chuyển động dựa trên quỹ đạo 2D. Độ chi tiết của lớp hoạt động bị giới hạn bởi chất lượng cảm nhận. Ví dụ, chỉ thấy người đứng gần máy in không đảm bảo phân biệt được mọi thao tác với máy in. Nguồn: §1.2, tr.3–4; §3.1, tr.35–38 / PDF 27–28, 59–62.

## 3. Main challenges — Thách thức

- Tầm nhìn cảm biến hữu hạn; người/vật che nhau; quan sát không đầy đủ.
- Sai số định vị robot làm nhiễu tọa độ người trong hệ bản đồ.
- Cùng một hoạt động có nhiều cách thực hiện và nhiều góc quan sát.
- Đoạn quan sát dài ngắn tùy ý, có thể chứa nhiều hoạt động hoặc không chứa hoạt động được người gán nhãn quan tâm.
- Không có nhãn để hướng dẫn việc hình thành lớp; phải đánh giá ý nghĩa của lớp sau khi học.
- Lưu trữ và học lại toàn bộ dữ liệu không thích hợp cho robot chạy dài hạn.

Nguồn: §1.3, tr.4–5; §3.3, tr.45–50; Ch.7, tr.137–151 / PDF 28–29, 69–74, 161–175.

## 4. Contributions — Đóng góp

Hai đóng góp phương pháp chính là biểu diễn vector không–thời gian định tính và cách học biểu diễn ít chiều của các mẫu lặp lại. Luận án còn công bố hai bộ dữ liệu robot (quỹ đạo sáu tuần; tư thế một tuần) và đóng góp thư viện QSRLib. Ch.7 mở rộng sang quan sát chưa phân đoạn thủ công và cập nhật tăng dần. “Không giám sát” ở đây mô tả bước học lớp hoạt động: toàn hệ thống vẫn dùng bộ ước lượng tư thế có sẵn, ngưỡng định tính do người chọn, và một số cấu hình vật thể thủ công. Nguồn: §1.4, tr.5 / PDF 29; §8.1–8.2, tr.153–155 / PDF 177–179.

## 5. Robot and sensors — Robot và cảm biến

Nền tảng STRANDS Metralabs Scitos A5 có laser SICK S300, hai camera ASUS Xtion Pro-Live RGB-D, đầu pan–tilt, máy tính chạy ROS. Camera ở đầu phục vụ quan sát người; camera ngực hỗ trợ tránh vật cản. Bản đồ gồm occupancy grid 2D và lớp ngữ nghĩa SOMa. Phát hiện người dùng laser leg detector và upper-body detector trên ảnh; Bayes Tracker nối các phát hiện theo thời gian. Với bộ Leeds, robot di chuyển giữa các vị trí nhưng **đứng yên khi ghi tư thế** để giảm sai số định vị. Nguồn: §3.2–3.3, tr.38–49 / PDF 62–73; §6.2.2, tr.119 / PDF 143.

## 6. Human trajectory representation — Quỹ đạo

Một pose quỹ đạo là tọa độ `(x,y)` trong hệ bản đồ; một quỹ đạo là chuỗi `T=[t1,...,tm]`, m thay đổi. Đây chỉ là phần đường đi lọt vào cảm biến, không phải hành trình hoàn chỉnh. Tập G4S còn lọc chuyển động gần như đứng yên và các bước nhảy không hợp lý. Không được hiểu nhãn cluster quỹ đạo là ý định thật đã xác minh của con người. Nguồn: §3.3.1, tr.45–47 / PDF 69–71; §6.1.1, tr.104–107 / PDF 128–131.

## 7. Human body pose representation — Tư thế

Một khớp lưu ID và tọa độ 3D trong hệ camera cùng hệ bản đồ. Một pose gồm tập khớp; một quan sát là chuỗi pose dài tùy ý. OpenNI phát hiện người/ước lượng ban đầu từ depth; Convolutional Pose Machines cải thiện vị trí khớp 2D bằng RGB, sau đó kết hợp depth để có 3D. Ch.3 mô tả cấu trúc 15 khớp; không phải mọi khớp đều dùng trong từng thí nghiệm. Median filter làm mượt tọa độ, rồi có bước làm mượt quan hệ định tính. Nguồn: §3.3.2, tr.47–50 / PDF 71–74; §6.2.2–6.2.3, tr.121–123 / PDF 145–147.

## 8. Object representation — Vật thể

Robot ghép các lần quét RGB-D thành point cloud, tạo supervoxel, xây đồ thị lân cận rồi phân đoạn theo tính lồi/màu. Các cụm ứng viên được chấm theo việc người thường dừng và tương tác bằng tay. Vật thể chủ chốt có thể lưu bằng tâm `(x,y,z)` trong bản đồ; SOMa cũng biểu diễn vùng quan tâm. Không phải mọi vật thể đều đã được nhận dạng thành tên ngữ nghĩa. Leeds so sánh vật thể tự trích với vật thể định vị thủ công; CAD120 có các track vật thể động và loại vật thể. Nguồn: §3.2.3, tr.41–44 / PDF 65–68; §6.2, tr.116–124 / PDF 140–148.

## 9. QDC — Quan hệ khoảng cách

*Qualitative Distance Calculus* biến khoảng cách Euclid thành nhãn theo các ngưỡng tăng dần, ví dụ touch/near/medium/far/ignore. Nó trả lời “người hoặc tay cách vật thể ở mức nào?”, không cho nhãn hoạt động trực tiếp. Ngưỡng tùy dữ liệu: thí nghiệm quỹ đạo dùng `[1,2,4,8]` mét; body pose Leeds dùng `[0.25,0.5,1.0]` mét. Không áp nguyên ngưỡng quỹ đạo cho tay. Nguồn: §4.2.2, tr.59–60 / PDF 83–84; tr.107 / PDF 131; tr.124 / PDF 148.

## 10. QTC — Quan hệ chuyển động

*Qualitative Trajectory Calculus*, biến thể QTC-B cơ bản rời rạc, mô tả tiến lại gần `−`, ra xa `+`, hoặc không thay đổi khoảng cách theo hướng đó `0`. Với một vật thể đứng yên, chỉ còn các cặp `(−,0)`, `(0,0)`, `(+,0)`. QTC cần hai thời điểm liên tiếp; vì thế số cột ít hơn QDC một cột, và khi ghép có thể bỏ cột QDC đầu. Không đồng nhất `0` với toàn bộ cơ thể đứng yên: chuyển động giữ khoảng cách cũng có thể cho `0`. Nguồn: §4.2.1, tr.58–59 / PDF 82–83; §4.2.4, tr.62–64 / PDF 86–88.

## 11. TPCC — Cấu hình ba điểm

*Ternary Point Configuration Calculus* mô tả vị trí một điểm so với hai điểm tạo hệ tham chiếu trên mặt phẳng ảnh. Luận án cố định đầu–thân làm origin–relatum và mô tả khớp khác theo gần/xa, trước/sau, trái/phải/thẳng. Nó bổ sung cấu hình cơ thể tương đối, khác với quan hệ tay–vật thể trong hệ bản đồ. Thí nghiệm dùng tay và vai trái/phải; nhánh quỹ đạo một điểm không áp TPCC. Không nên tuyên bố TPCC bất biến tuyệt đối với mọi góc nhìn 3D. Nguồn: §4.2.3–4.2.4, tr.60–65 / PDF 84–89; tr.123 / PDF 147.

## 12. Temporal abstraction — Trừu tượng thời gian

Mỗi hàng ma trận QSR là chuỗi quan hệ của một cặp/bộ thực thể. Các quan hệ giống nhau liên tiếp được nén thành interval có thực thể, giá trị quan hệ, thời điểm bắt đầu/kết thúc. Sau đó dùng Allen Interval Algebra để biểu diễn thứ tự và chồng lấn giữa interval, bỏ thời lượng chính xác. Mục đích là so sánh hai lần thực hiện nhanh/chậm khác nhau. Đổi lại, thông tin độ dài định lượng không còn trong mô tả đồ thị. Nguồn: §4.3.1–4.3.2, tr.67–70 / PDF 91–94.

## 13. Interval graph — Cách dựng

1. Tạo một node cho mỗi interval, giữ bộ thực thể và nhãn QSR, bỏ timestamp khỏi node.
2. Tính tập interval chạm đầu quan sát `I−` và cuối quan sát `I+`.
3. Xét các cặp interval có chồng lấn hoặc tiếp giáp theo thời gian rời rạc; không tạo cạnh before/after khi có khoảng trống.
4. Không gán quan hệ giữa hai interval cùng thuộc `I−` hoặc cùng thuộc `I+`, vì đầu/cuối thật có thể nằm ngoài cửa sổ quan sát.
5. Tạo cạnh có hướng, nhãn Allen; chuẩn hóa chiều nếu gặp quan hệ nghịch đảo.

Đây là semantic interval graph theo định nghĩa của luận án, không chỉ là ma trận chuyển trạng thái hoạt động theo phút. Nguồn: §4.3.3, tr.70–73 / PDF 94–97; Hình 4.9.

## 14. Qualitative descriptors / graph paths — Mô tả định tính

Từ mỗi node, trích các đường đi có hướng giới hạn chiều dài và số bộ thực thể. Đường đi chứa nhãn QSR ở node và nhãn thời gian trên cạnh. Theo §4.4.1, `η` giới hạn độ dài đường đi, `ρ` giới hạn số bộ thực thể. Ví dụ ở tr.74–75: path dài 0 gồm một node, dài 1 gồm hai node/một cạnh, dài 2 gồm ba node/hai cạnh. Các path chồng lấn, vì vậy vẫn giữ được cấu trúc thứ tự cục bộ, dù tập path cuối cùng là một “bag”. **Không giữ toàn bộ thứ tự toàn cục.** Nguồn: tr.73–76 / PDF 97–100.

## 15. Codebook / activity histogram — Từ vựng và vector đếm

Mỗi path quan sát được là một token; mỗi cấu trúc path riêng biệt là một code word. Hợp các code word qua tập quan sát tạo codebook, không phải danh sách tên hoạt động. Luận án dùng graph hashing trong QSRLib để hỗ trợ so sánh cấu trúc. Mỗi quan sát thành vector đếm số lần mỗi code word xuất hiện; các vector xếp thành ma trận `M × N` với M quan sát và N code word. Lọc từ hiếm và chuẩn hóa/TF-IDF phụ thuộc thuật toán. Nguồn: §5.1, tr.78–81 / PDF 102–105.

## 16. k-means — Vì sao dùng?

Baseline đơn giản, tính toán tương đối hiệu quả, gán histogram vào tâm cụm gần nhất. Chuẩn hóa giúp so sánh tỷ lệ code word giữa các quan sát độ dài khác nhau; silhouette hỗ trợ chọn k trong thí nghiệm quỹ đạo. Hạn chế: nhạy khởi tạo, khoảng cách trong không gian thưa nhiều chiều, gán cứng một cluster cho mỗi quan sát, cách học batch trong triển khai của luận án. Không phải bước bắt buộc để tạo codebook: codebook ở đây lấy từ graph paths. Nguồn: §5.2, tr.81–85 / PDF 105–109.

## 17. LSA — Vì sao dùng?

*Latent Semantic Analysis* sử dụng TF-IDF và SVD để tìm biểu diễn hạng thấp của ma trận quan sát–code word. Các tổ hợp đặc trưng khai thác cấu trúc đồng xuất hiện và giảm ảnh hưởng của không gian nhiều chiều. Luận án dùng Boolean TF và log-IDF trong công thức §5.3.1. Các concept là tổ hợp tuyến tính, không phải phân phối xác suất. Hạn chế tác giả nêu: chọn hạng, học batch, ràng buộc trực giao. **Lưu ý toán học của người đọc:** trực giao không đồng nghĩa hai vector bắt buộc có hỗ trợ rời nhau; phát biểu “không chia sẻ descriptor” của tác giả nên hiểu là lập luận động cơ, không phải định lý tổng quát. Nguồn: §5.3, tr.85–91 / PDF 109–115.

## 18. LDA — Vì sao dùng?

*Latent Dirichlet Allocation*, không phải Linear Discriminant Analysis. Mỗi topic là phân phối trên code word; mỗi quan sát là phân phối trộn trên topic. Một đoạn có thể chứa nhiều hoạt động, nên cách biểu diễn này phù hợp hơn giả thiết một đoạn–một cụm. Dùng prior Dirichlet và suy luận xấp xỉ: Collapsed Gibbs Sampling trong học batch, Variational Bayes trong Ch.7. Topic được diễn giải và đối chiếu nhãn sau khi học, không mặc nhiên có tên “rửa cốc”. Hạn chế: số topic/siêu tham số, khó diễn giải, giả thiết bag/exchangeability và chi phí suy luận. Nguồn: §5.4, tr.91–101 / PDF 115–125.

## 19. Human trajectory experiments — Thí nghiệm quỹ đạo

G4S: hơn 42.000 quỹ đạo thu trong sáu tuần, lọc còn **3.981**; vùng thí nghiệm có **1.232**. QDC+QTC → histogram → k-means; đánh giá:

- **A1:** phân loại tăng dần khi nhận thêm đoạn quỹ đạo; đối chiếu với cluster của quỹ đạo đầy đủ. Dùng 6-fold theo tuần; đây là độ nhất quán gán cluster, không phải độ chính xác ý định người có ground truth.
- **A2:** so cluster nhận dạng với lựa chọn mô hình occupancy likelihood phù hợp nhất với các pose quan sát; kiểm tra vùng đích dự đoán.
- **A3:** tăng tập huấn luyện theo tuần. Bảng 6.3 cho F1 từ 0,29 (tuần 0) lên 0,53 (tuần 0–4), nhưng có dao động ở các bước trung gian. Không suy diễn tăng đơn điệu hay đảm bảo thành công với mọi môi trường.
- So sánh EM/GMM từ tài liệu không hội tụ trong thiết lập thử này; không chứng minh mọi phương pháp định lượng đều thua phương pháp định tính.

Nguồn: §6.1, tr.104–115 / PDF 128–139; Bảng 6.1–6.3.

## 20. Body-pose experiments — Thí nghiệm tư thế

**CAD120:** 124 video, 4 người diễn, 10 lớp hoạt động; camera cố định, hành vi có kịch bản, có track vật thể động. **Leeds:** quan sát thực từ robot trong một tuần, 287 chuỗi ở phần mô tả thí nghiệm, 493 clip có nhãn hoạt động sau phân đoạn, 11 lớp; 77 quan sát không chứa lớp hoạt động quan tâm, tổng 570 khi tính nhóm N/A theo Bảng 6.4. Tập Leeds mất cân bằng, không được mô tả như 493 người khác nhau.

B1 so sánh random, k-means, LSA, LDA và SVM có giám sát trên cùng biểu diễn. Các V-measure tác giả báo cáo:

| Thiết lập | k-means | LSA | LDA | SVM | Nguồn |
|---|---:|---:|---:|---:|---|
| CAD120 | 0,63 | 0,76 | 0,74 | 0,84 | Bảng 6.5, tr.129 / PDF 153 |
| Leeds, vật thể tự trích | 0,30 | 0,68 | 0,63 | 0,71 | Hình 6.13a, tr.131 / PDF 155 |
| Leeds, vật thể SOMa thủ công | 0,41 | 0,65 | 0,71 | 0,73 | Hình 6.13b, tr.131 / PDF 155 |

**V-measure không phải accuracy.** LDA chỉ gán trên ngưỡng cho 487/493 và 486/493 clip ở hai thiết lập Leeds; không nên bỏ qua khác biệt coverage. SVM dùng nhãn huấn luyện và ở B1 dùng 5-fold CV; codebook được xây một lần trên toàn tập theo tr.129. Do đó không gọi đây là so sánh hoàn toàn tương đương một hệ thống triển khai trên test chưa từng xuất hiện. LDA không tốt nhất trong mọi cấu hình. Nguồn: §6.2, tr.116–136 / PDF 140–160.

## 21. Continuous-video experiments — Video liên tục

**C1:** ghép các clip đã phân đoạn thành 210 chuỗi chứa nhiều hoạt động. Topic LDA giữa cấu hình phân đoạn và ghép được ghép cặp bằng Hungarian rồi so cosine: trung bình **0,90**; LSA **0,56**. Đây là độ tương đồng topic, không phải 90% nhận dạng. C1 vẫn loại các đoạn ngoài hoạt động quan tâm, nên chưa tương đương video thô không phân đoạn.

**C2:** dùng toàn bộ 287 chuỗi, kể cả 77 chuỗi N/A. Codebook ban đầu 48.172 từ; các ngưỡng lọc cho 6.521 hoặc 4.531 từ. Topic có tương quan với nhãn nhưng không ánh xạ một–một: lớp mở cửa đôi không học được, các hoạt động gần nhau về không gian có thể bị trộn. Chưa chứng minh định vị chính xác ranh giới mọi hoạt động theo frame. Nguồn: §7.1, tr.138–147 / PDF 162–171, đặc biệt tr.142–146 / PDF 166–170.

## 22. Incremental/lifelong-learning experiments — Học tăng dần

**D1:** khởi tạo từ 146 quan sát đầu bằng Gibbs Sampling rồi cập nhật Variational Bayes với mini-batch 5. Codebook mở rộng khi gặp từ mới; số topic bắt đầu theo 12 vật thể, tăng theo ngày và loại topic ít dùng. Kết quả cuối 13 topic; V-measure **0,66** so LDA batch **0,71**, SVM **0,73**. Có phân tích nhạy α/β. Đây là bằng chứng khả thi cập nhật tăng dần trên tập quan sát hữu hạn, chưa phải chứng minh hệ thống ổn định nhiều năm. Tác giả thảo luận thiếu quan sát để hội tụ, ảnh hưởng thứ tự dữ liệu, và từ vựng tăng đến 22.829 từ. Nguồn: §7.2, tr.147–151 / PDF 171–175, Bảng 7.1 ở PDF 173.

## 23. Evaluation metrics — Chỉ số

| Chỉ số | Dùng ở đâu | Cần hiểu đúng |
|---|---|---|
| Silhouette | Chọn số cụm quỹ đạo | Nội tại theo cấu trúc dữ liệu, không cần nhãn thật |
| Precision/recall/F1 | A1–A3 | Đọc đúng nhãn tham chiếu của từng thí nghiệm, không mặc định nhãn ý định người |
| Occupancy likelihood | Dự đoán vùng của quỹ đạo | Đánh giá hỗ trợ vị trí/pose, không nhận dạng ngữ nghĩa đầy đủ |
| Homogeneity, completeness, V-measure | B1, D1 | Mức phù hợp cluster–nhãn; không phụ thuộc tên/hoán vị cluster |
| MI, NMI | B1, D1 | Thông tin chung giữa hai phép phân hoạch |
| Accuracy | Random/SVM trong bảng | Không đổi cột V-measure của LDA thành accuracy |
| Cosine similarity + Hungarian | C1 | So độ tương đồng topic giữa hai cách phân đoạn |
| Ma trận topic–nhãn và xem thủ công | C2 | Bằng chứng diễn giải, không phải điểm phân loại kiểm thử độc lập |

Nguồn: tr.82–83, 110–114, 125–132, 143–149 / PDF 106–107, 134–138, 149–156, 167–173.

## 24. Main experimental conclusions — Kết luận được hỗ trợ

Biểu diễn quan hệ định tính cho phép gom các quan sát khác biệt về tọa độ/độ dài thành các mẫu tương đối nhất quán. LSA/LDA cho cluster phù hợp nhãn hơn k-means trong các bảng B1; kết quả giữa LSA và LDA phụ thuộc cấu hình. LDA xử lý quan sát trộn nhiều hoạt động tốt hơn LSA trong C1 theo cosine topic. VB cho cách cập nhật online khả thi, nhưng điểm D1 thấp hơn batch. Đây là kết luận trong các bộ dữ liệu và thiết lập được báo cáo, không phải chứng minh nhận dạng tổng quát, bất biến góc nhìn tuyệt đối hay không cần thiết kế thủ công.

## 25. Limitations — Giới hạn và lưu ý khi đọc nguồn

**Tác giả nêu:** độ chi tiết bị giới hạn bởi tri giác; vật thể nhỏ/động khó theo dõi trên robot; ngưỡng QSR đặt trước; chọn góc quan sát chưa tối ưu; bag mất thứ tự toàn cục; topic khó diễn giải; số topic/siêu tham số cần chọn; online phụ thuộc thứ tự dữ liệu và tăng codebook. Nguồn: tr.35–38, 84–85, 90–101, 135–136, 150–157.

**Nhận định từ cách đánh giá:** Ch.6 chủ yếu học/phân cụm corpus và đối chiếu nhãn, khác đánh giá supervised trên test thời gian tương lai. SVM dùng codebook toàn bộ dữ liệu; cần xây codebook chỉ bằng train nếu thiết kế thử nghiệm dự đoán mới. Một số LDA kết quả loại quan sát dưới ngưỡng; báo cả coverage khi so sánh.

**Bất nhất trong bản gốc cần tránh chép máy móc:**

- §4.4.1 định nghĩa `η` là độ dài, `ρ` là số bộ thực thể; đoạn Leeds tr.124 đổi cách gọi hai ký hiệu. Nếu tái lập phải kiểm tra mã nguồn/cấu hình, không tự sửa rồi coi là thông số chắc chắn.
- Tr.124/148 nêu 3.594 từ sau lọc; B1 tr.131/155 dùng 3.543. D1 tr.148/172 lại nêu 3.594. Ghi đúng từng thiết lập, không hợp nhất thành một số duy nhất.
- Tr.119 và C1/C2 dùng 287 chuỗi; đoạn tr.139 có 293. Báo cáo này dùng 287 theo phần thiết lập thực nghiệm, đồng thời ghi nhận bất nhất.
- Phương trình tập kết thúc tại tr.69 có biểu thức trùng tập bắt đầu; dùng diễn giải bằng endpoint và thuật toán tr.73 để hiểu đúng. Đoạn ví dụ CAD120 tr.124 cũng có lỗi khoảng “medium” không khớp dãy ngưỡng.

Các điểm này là kiểm tra của người đọc, không phải kết luận mới của tác giả.

## 26. Explicit future work — Hướng tương lai tác giả nêu

| Hướng | Nội dung | Nguồn trang in / PDF |
|---|---|---|
| Chọn góc nhìn | Học vị trí quan sát tốt từ chất lượng quan sát thay vì heuristic ngẫu nhiên | 155 / 179 |
| Khái quát vật thể | Affordance/loại vật thể để chuyển hoạt động sang phòng khác; hành động độc lập danh tính vật thể | 155–156 / 179–180 |
| Học biểu diễn định tính | Học/cập nhật cả sự phân chia không gian đặc trưng và concept | 156 / 180 |
| Bỏ giả thiết hoán đổi | Dùng thứ tự để mô hình hóa khả năng quan hệ/hoạt động tiếp theo | 156 / 180 |
| Dữ liệu nhiều tháng | Topic biến thiên theo thời gian; đổi learning rate và “quên” | 151, 157 / 175, 181 |
| Quan sát dài và giàu hơn | Transition giữa hoạt động, phân cấp hoạt động, vật thể nhỏ/động | 157 / 181 |
| Gắn với điều khiển | Robot hỗ trợ hoạt động và ứng dụng xe lăn thông minh | 157 / 181 |

**Hướng đang thực hiện:** tái lập nhánh B1 trên quan sát Leeds Kitchen và kiểm chứng thay đổi bước phân nhóm graphlet. Các phần A1–A3, C1–C2 và D1 trong ghi chú là nội dung nguồn để đọc hiểu, chưa được tính là những thí nghiệm dự án đã tái lập.

## Pipeline tổng hợp

```mermaid
flowchart TD
    A[Quan sát laser / RGB-D] --> B[Quỹ đạo 2D hoặc chuỗi tư thế 3D]
    O[Vật thể: point cloud / SOMa / tracks] --> C[Quan hệ người hoặc khớp với vật thể]
    B --> C
    C --> D[QDC khoảng cách + QTC chuyển động]
    B --> E[TPCC cấu hình cơ thể: chỉ nhánh pose]
    D --> F[Làm mượt QSR và nén thành intervals]
    E --> F
    F --> G[Interval graph: quan hệ Allen]
    G --> H[Graph paths giới hạn độ dài và số thực thể]
    H --> I[Codebook: các path riêng biệt]
    I --> J[Histogram / ma trận quan sát - code word]
    J --> K[k-means hoặc LSA hoặc LDA]
    K --> L[Lớp hoạt động nổi lên; đối chiếu nhãn để đánh giá]
    K --> M[LDA online: cập nhật bằng Variational Bayes]
```

Dạng một dòng: sensor observations → trajectory/body pose → human–object relations → QSR → temporal intervals → interval graph → graph paths → qualitative vocabulary → activity histogram → k-means / LSA / LDA → emergent activity classes. Ba thuật toán là các lựa chọn/đối chứng, không phải ba tầng luôn nối tiếp nhau.
