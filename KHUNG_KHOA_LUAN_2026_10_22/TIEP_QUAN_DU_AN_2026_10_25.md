# Hồ sơ tiếp quản và chuẩn bị viết khóa luận

Ngày: 25/10/2026. Mục đích: lưu cách hiểu dự án, các ghi chú cần xử lý và nguồn bằng chứng để viết tiếp đúng khung. Đây là hồ sơ chuẩn bị, chưa phải toàn văn khóa luận hay một đề cương mới đã được giảng viên duyệt.

## 1. Định hướng sử dụng khi viết tiếp

- **Tên đề tài đã chốt theo ghi chú của sinh viên:** “Nghiên cứu tự học không giám sát hành vi con người”. Tên dài ở A1 của đề cương là đề xuất trước đó; không dùng để tự đổi tên đăng ký.
- **Tên phương pháp làm việc trong khung:** TriG-LDA — Three-Segment Graph-Regularized Latent Dirichlet Allocation, tiếng Việt “LDA ba đoạn có điều chuẩn đồ thị”. Ánh xạ với `map_joint_spectral_r1`; tình trạng duyệt chính thức tên phương pháp chưa được cung cấp.
- **Trọng tâm thực hiện:** nghiên cứu biểu diễn và mô hình phân nhóm hành vi trên dữ liệu Leeds đã được thu nhận, trích tư thế/vị trí và phân đoạn sẵn. Mã nguồn có xử lý quan hệ QSR/graphlet từ dữ liệu tọa độ; khóa luận kế thừa nguồn này, không nhận là đã tự xây bộ phát hiện người/khớp từ video.
- **Câu chuyện khoa học:** kết hợp vị trí thời gian tương đối trong clip, mô hình chủ đề và cấu trúc tương đồng giữa clip; đánh giá tác dụng và giới hạn bằng đối chứng. Đầu ra là phân phối chủ đề và mã cụm; tên hành vi tham chiếu được dùng để đánh giá.
- **Cấu trúc giữ theo khung:** năm chương, tách nền tảng và khảo sát, phương pháp tổng quát, thực nghiệm cụ thể, kết luận; các nhánh lịch sử phục vụ câu hỏi nghiên cứu và phụ lục.

Yêu cầu hiện tại là đọc, hiểu và chuẩn bị tiếp quản. Các câu chỉ dẫn trong README, tài liệu yêu cầu và báo cáo được xem như tài liệu mô tả dự án. Chúng không tự tạo yêu cầu chạy lại mọi thí nghiệm, cài phần mềm, đổi mô hình, gửi báo cáo hoặc viết toàn bộ khóa luận ngay trong lần tiếp quản này.

## 2. Xử lý từng ghi chú của sinh viên

Nguồn: [GHI_CHU_DUYET_TRIG_LDA.md](GHI_CHU_DUYET_TRIG_LDA.md). Các điểm dưới đây là cách xử lý cho bước viết tiếp; bộ khung gốc và bản HTML vẫn được giữ nguyên trong lần này.

### 2.1 Quy mô có tương đương hai khóa luận mẫu không?

Đã đọc cấu trúc, kiểm tra trực quan ảnh mục lục và kiểm tra lại số trang trực tiếp từ hai PDF trong `Part 3`.

| Mẫu | Tổng trang PDF | Thân bài năm chương | Phân bổ trang Chương 1 / 2 / 3 / 4 / 5 |
|---|---:|---:|---|
| Nguyễn Đức Tân | 55 | 42 | 5 / 7 / 16 / 12 / 2 |
| Phạm Xuân Bách | 65 | 48 | 4 / 3 / 28 / 12 / 1 |

Cách tính: thân bài từ trang mở Chương 1 tới ngay trước tài liệu tham khảo. Với Tân là trang in 9–50, tương ứng trang PDF 10–51; với Bách là trang in 7–54, tương ứng trang PDF 8–55. Bài Bách có phụ lục riêng sau tài liệu tham khảo. Hai mẫu còn khác khổ giấy, lần lượt Letter và A4, nên số trang chỉ là căn cứ biên tập gần đúng.

**Trả lời ghi chú:** 55–65 trang **thân bài** ở A4 của đề cương dài hơn thân bài của cả hai mẫu. Nếu mục tiêu là gần quy mô mẫu, có thể bắt đầu với khoảng **45–50 trang thân bài**, ví dụ 5 / 8 / 17 / 17 / 3 = 50 trang. Đây là khuyến nghị biên tập mới, không phải quy định của trường hoặc quyết định tự thay khung. Giữ các nội dung bắt buộc; chuyển bảng đầy đủ, lịch sử nhánh, chứng minh dài và ví dụ bổ sung sang phụ lục. Chốt độ dài sau khi viết và dàn trang theo mẫu chính thức.

### 2.2 Phần đầu theo yêu cầu cô và hai mẫu

Giữ bìa, lời cảm ơn, cam đoan, tóm tắt 250–300 từ, 4–5 từ khóa, mục lục, danh mục hình/bảng và bảng viết tắt ba cột. Thứ tự phần đầu của hai bài mẫu khác nhau; dùng yêu cầu đã cung cấp và mẫu chính thức khi làm bản nộp. GVHD theo hồ sơ: TS. Vũ Thị Hồng Nhạn. Họ tên, mã sinh viên, lớp, ngành và những đóng góp được cảm ơn cần lấy từ thông tin thật của sinh viên khi viết các trang này.

### 2.3 Đặt vấn đề phải gần việc thực sự đã làm

Nên lấy việc tổ chức **các clip quan sát đã có** thành nhóm hành vi làm kịch bản trực tiếp: người nghiên cứu có dữ liệu tư thế, vị trí và tương tác với vật thể trong nhà, cần khám phá cấu trúc mà không cung cấp tên hành vi cho bộ học. Histogram graphlet toàn clip giữ thông tin tương tác nhưng giảm thông tin vị trí xuất hiện trong toàn clip; việc bổ sung thời gian và quan hệ tương đồng cần được kiểm tra bằng chất lượng phân cụm và khả năng áp dụng sang ngày giữ lại.

Robot và cảm biến giải thích nguồn gốc, động cơ ứng dụng của dữ liệu. Phần đóng góp tập trung vào biểu diễn, học mô hình chủ đề, suy luận clip đã hoàn tất và đánh giá hồi cứu. Khi viết Chương 1 và sửa Hình 1.1, cần thể hiện rõ luồng **dữ liệu Leeds đã xử lý → biểu diễn/mô hình → nhóm clip để phân tích**, tránh để người đọc hiểu khóa luận đã xây dựng hệ thu nhận, detector video hay triển khai IoT thực tế.

### 2.4 Căn cứ chọn Duckworth cần sâu hơn

Lập luận Chương 2 nên theo các đặc tính sau, kèm nguồn và giới hạn:

1. **Biểu diễn phù hợp đối tượng nghiên cứu:** QSR/graphlet mã hóa quan hệ tư thế, chuyển động và vật thể; có ngữ cảnh tương tác để nghiên cứu hành vi trong nhà. Đối chứng skeleton có/không có vật thể của dự án giúp minh họa giá trị ngữ cảnh trong điều kiện đã thử, không chứng minh QSR hơn mọi mạng sâu.
2. **Đầu ra phù hợp hướng cải tiến LDA:** phân phối clip–topic và topic–word cho phép mô tả hỗn hợp và kiểm tra trực tiếp thay đổi của mô hình. Việc chọn LDA không dựa trên tuyên bố LDA có điểm cao nhất trong luận án Duckworth.
3. **Khả năng mở rộng có thể kiểm soát:** giữ dữ liệu và graphlet nguồn, bổ sung vị trí tương đối từ occurrence, thay khởi tạo hoặc điều chuẩn rồi dùng cặp đối chứng tương ứng. Đặc biệt, graphlet nguồn đã có quan hệ thời gian cục bộ; phần bổ sung không phải “đưa thời gian vào một mô hình hoàn toàn không biết thời gian”.
4. **Chi phí và khả năng triển khai trong điều kiện đề tài:** biểu diễn đếm thưa, bộ học chạy CPU, tái sử dụng đặc trưng có sẵn và không phải huấn luyện một backbone video sâu mới là các đặc tính khả thi của hiện thực. Chúng chưa đủ để kết luận tiết kiệm tổng thời gian/RAM hơn ActCLR hoặc các mô hình hiện đại. Trích QSR, dựng khoảng cách/đồ thị và tối ưu MAP đều có chi phí; chưa có benchmark chung để xếp hạng tốc độ.
5. **Hiệu quả có bằng chứng nội bộ:** Gibbs nguồn là mốc đối sánh đã tái lập gần đúng; TriG-LDA cải thiện so với nó trong giao thức 493 clip, nhưng Spectral/PAM vẫn mạnh ở những tiêu chí tương ứng. Phân biệt lý do có tiềm năng để chọn nền tảng với kết quả đạt được sau cải tiến.
6. **Khả năng truy vết:** dữ liệu gốc, mã tác giả và cấu hình có thể kiểm tra; phép tái lập và phép cải tiến có nguồn để đối chiếu. Đây là điều kiện giúp đánh giá đáng tin, kết hợp với các lý do kỹ thuật trên.

LP-Mine và Rashidi giúp giải thích các lựa chọn thay thế theo loại đầu vào, đầu ra, cơ chế và bằng chứng sẵn có. Dự án chưa có đối sánh đồng nhất về điểm/chí phí giữa ba công trình, nên không kết luận Duckworth nhanh nhất hoặc chính xác nhất trong ba bài. Nguồn cần dùng: `duckworth_reproduction/METHOD_COMPARISON.md`, `METHOD_SELECTION_UPDATE.md`, `RESULTS.md`, cùng báo cáo 13 và 17; các lập luận về tài liệu ngoài cần kiểm tra toàn văn khi viết Chương 2.

## 3. Cách hiểu kỹ thuật của phương pháp chính

Luồng dữ liệu: tọa độ tư thế/robot và bản đồ vật thể nguồn → QSR → episode/graphlet → số đếm và các khoảng xuất hiện → hai nhánh mã hóa → học chủ đề → phân phối và mã cụm.

- **Nhánh likelihood:** counts toàn clip C ghép ba histogram H. Một occurrence có khoảng inclusive [s,e] trong clip dài T vào đoạn chứa `(s+e)/(2T)`; X = [C,H0,H1,H2], có 4V cột sau mask và tổng khối lượng 2N. Đây là hai biểu diễn của cùng quan sát.
- **Nhánh tương đồng:** hard3 → lọc từ/IDF chỉ trên train → log-TF và chuẩn hóa L2 → đồ thị láng giềng tự điều chỉnh và Spectral. Mask đồ thị có thể khác mask chủ đề. Đồ thị giữa clip khác interval graph dùng để tạo graphlet.
- **Mô hình chính:** prior Dirichlet, likelihood hỗn hợp đa thức và phạt `λ tr(ΘᵀLΘ)`. Học MAP bằng generalized EM, tiếp tục cập nhật cả Θ và Φ. Spectral tạo khởi tạo; nhãn cuối lấy từ `argmax Θ` đã học.
- **Cấu hình:** K=11, m=3, df≥6; α=1,5, β=1+0,03/4, ρ=1; λ bằng ρ nhân tổng token trung bình train. Tối đa 600 vòng fit, dừng theo mục tiêu và thay đổi Θ. Prior này khác Gibbs nguồn.
- **Clip mới:** giữ mask/IDF, Φ và Θ train; suy ra Θ query, chỉ nối query–train, không nối query–query. Cần toàn chiều dài clip nên đây là suy luận clip đã hoàn tất.
- **Overlap/duration:** các biến thể đối chứng, phân bổ theo giao hoặc trọng số độ dài khoảng bao. Không coi khoảng bao là thời lượng vật lý liên tục của cả graphlet. Duration không phải thành phần mặc định được xác nhận tốt hơn.

Mã đã đối chiếu trực tiếp: `gt_core.py`, `gt_common.py`, `gt_prepare.py`, `gt_evaluate.py`, `gt_test.py`, `final_temporal_study/core.py`, hàm `graph` của V7 và bộ ghi interval nguồn. Công thức, mã giả và bất biến trong khung phù hợp với phần mã đã xem.

## 4. Các số liệu và giới hạn phải giữ khi viết

Dữ liệu chuẩn: **493 clip, 210 recording, 5 ngày, 11 nhãn tham chiếu**. Số clip ngày 05/06/07/08/11 tháng 04/2016 lần lượt 146/175/36/31/105. Phân biệt mốc nguồn 487 clip, tái lập lịch sử 486 clip và giao thức hiện tại 493 clip.

| Phương pháp | V toàn tập, 5 seed | V tách ngày, 5 seed | V toàn tập, 10 seed | V tách ngày, 10 seed |
|---|---:|---:|---:|---:|
| Gibbs nguồn | 0,61491 | 0,56575 | Chưa có | Chưa có |
| TriG-LDA | 0,70806 | 0,61467 | 0,70806 | 0,61503 |
| Cùng họ MAP, bỏ điều chuẩn đồ thị | 0,65920 | 0,62425 | 0,65920 | 0,62489 |
| Spectral ba đoạn | 0,71271 | 0,59030 | 0,71271 | 0,59061 |
| PAM Hellinger + tâm L2 | 0,66903 | 0,68942 | 0,66903 | 0,69029 |

Nguồn bảng: `graph_topic_duration_study/outputs/v1/initial_evaluation.json`, `confirmation_evaluation.json` và hai bảng `*_runs.csv`. Đã tính lại trung bình trong lần tiếp quản, sai khác tối đa khoảng 1,11×10⁻¹⁶.

Các kết luận cần bảo toàn:

- So cùng 5 seed 501–505, TriG-LDA tăng V so với Gibbs nguồn khoảng +0,09315 toàn tập và +0,04893 tách ngày; khác cả bộ suy luận, prior và biểu diễn nên không quy hết mức tăng cho riêng ba đoạn.
- Bản có đồ thị chưa vượt Spectral về điểm toàn tập; bản bỏ điều chuẩn có điểm tách ngày cao hơn trong nhóm MAP bổ sung, nhưng vẫn dưới PAM. Không ghép điểm tốt của hai MAP thành một mô hình.
- Lựa chọn MAP lồng đạt V ngày 0,55938 trên 5 seed; phải báo cùng kết quả cấu hình cố định. Fit không dùng nhãn hành vi, còn chọn cấu hình vòng trong dùng nhãn validation.
- Căn cứ chọn ba đoạn là phép quét m=1…8 với **Spectral**, chưa phải quét đầy đủ với TriG-LDA. Thêm seed đo nhạy khởi tạo, không tạo thêm ngày kiểm tra độc lập.
- Ngày 08/04 có 31 clip, gồm 25 clip của hai hành vi in. TriG-LDA gộp các clip in vào một topic; V ngày 0,26001. Kết quả âm này là một phần của câu chuyện nghiên cứu.
- Đợt đầu có 611/872 lần tối ưu MAP thực chưa đạt tiêu chí dừng trước ngân sách. Kiểm tra kéo dài chỉ áp dụng bốn mô hình toàn tập seed501; mục tiêu MAP tăng không bắt buộc V tăng.
- V là chỉ số phân cụm, không là accuracy. V ngày là trung bình đều năm ngày; không gộp topic ID giữa các fold để tính một phân hoạch chung. Bootstrap theo recording có điều kiện trên mô hình cố định, không bao gồm bất định học lại và ngày mới.

## 5. Bản đồ nguồn phục vụ các chương

| Nguồn/nhánh | Cách sử dụng |
|---|---|
| Bộ khung hiện tại, hai file yêu cầu trong `Part 3`, ghi chú sinh viên | Cấu trúc năm chương, yêu cầu nội dung và các điểm cần điều chỉnh trước khi viết |
| `duckworth_reproduction` | Nguồn QSR/graphlet, lựa chọn nhánh Gibbs, tái lập gần đúng, nguồn gốc cohort và các giới hạn |
| `graph_topic_duration_study`, báo cáo 17 | Lõi Chương 3–4, MAP/Gibbs, cấu hình, mô hình lưu, đánh giá, nested, hội tụ và chẩn đoán |
| `final_temporal_study`, báo cáo 13 | Căn cứ số đoạn, midpoint, độ thưa, ranh giới; luôn ghi rõ pipeline Spectral |
| `soft_gaussian_centroid_study`, báo cáo 15 | PAM/Hellinger/tâm L2 và số liệu 30 seed riêng |
| `spectral_soft_transfer_study`, báo cáo 16 | Giới hạn đổi bộ gán khi cụm train đã gộp hai hành vi in |
| `cross_day_generalization`, `hybrid_phase3_study` | Thiết kế chuyển ngày, lựa chọn lồng và ví dụ ứng viên không bền |
| `classical_sequence_study`, `adaptive_graphlet_study`, `leeds_representation_study` | Các đối chứng biểu diễn/DTW, lý do không chọn làm lõi; phân biệt probe có nhãn với phân cụm |
| `v7_pre2018_validation`, `v8_predictive_structure`, `history_transition_study` | Bối cảnh đồ thị và các thử nghiệm dự báo/cập nhật; không nhập Brier hay mức giảm CPU cập nhật vào bảng kết quả TriG-LDA |
| `lp_mine_reproduction`, `part1`, `part2`, `demonstrations` | Nguồn học thuật, các hướng thay thế và ví dụ; phân biệt ví dụ với benchmark thật |

README ở gốc dự án còn mô tả mốc tổng kết cũ và các đường dẫn `D:\KLTN`. Khi có xung đột về trạng thái hiện tại, tra ghi chú sinh viên, bộ khung và nguồn kết quả báo cáo 17. Báo cáo 13 từng chọn Spectral làm phương pháp chính ở thời điểm đó; không mang quyết định lịch sử này sang thay phương pháp chính trong khung TriG-LDA.

`BAN_DOC_DE_CUONG.html` chứa bốn tài liệu nhúng: đề cương, đối chiếu, khảo sát, sơ đồ/mã giả. Tệp ghi chú sinh viên và hồ sơ tiếp quản này không được nhúng trong HTML. Ghi chú gõ trong trình duyệt nằm ở localStorage; không mặc định đã có thêm ghi chú khác ngoài tệp người dùng cung cấp. Khi chỉnh các Markdown được nhúng, cần tạo lại HTML để đồng bộ.

## 6. Việc đã kiểm tra mới trong lần tiếp quản

Bằng chứng máy đọc: [_work/takeover_audit_2026_10_25.json](_work/takeover_audit_2026_10_25.json), [_work/takeover_runtime_2026_10_25.json](_work/takeover_runtime_2026_10_25.json) và [biên bản kiểm thử](_work/takeover_tests_2026_10_25.json).

| Kiểm tra mới | Kết quả |
|---|---|
| Hash các tệp mã/dữ liệu trong registration lõi | 10/10 khớp |
| Hash dữ liệu chuẩn bị của nhánh chính | Khớp |
| Hash interval cache | 493/493 khớp |
| Hash hồ sơ nhóm fit và các artifact được khai báo | 316/316 hồ sơ, 632/632 artifact khớp |
| Hash mô hình xuất | 36/36 khớp |
| Hash nguồn bàn giao và bốn tài liệu nhánh chính | 16/16 và 4/4 khớp |
| Số clip/recording/ngày/lớp | Đọc lại metadata và label nguồn, khớp khung |
| Chia train/test | 15 split ngoài/trong không giao clip hoặc recording; ngày train và test tách nhau |
| Trung bình V và số seed | Tính lại từ CSV cho các phương pháp có trong JSON, khớp trong sai số số thực |
| Kiểm thử lõi `gt_test.py` | 9/9 qua, gồm bộ giải MAP so SLSQP, tổng biên Gibbs, mục tiêu, train-only và query đơn/batch |
| Nạp mô hình TriG-LDA toàn tập seed501 | Θ 493×11, Φ 11×11500, dương/tổng hàng 1; nhãn khớp bản lưu, V=0,7080577147 |
| Phát lại ngày giữ riêng 08/04 bằng mô hình ngày đó | 31 clip; Θ khớp bản lưu, V=0,2600134097; train không thay đổi; sai khác query đơn/batch khoảng 2,67×10⁻⁹ |

Đây là đọc/đối chiếu hồ sơ, chạy kiểm thử nhỏ và suy luận lại bằng hai mô hình đã lưu. **Chưa học lại toàn bộ 1.580 mô hình**, chưa chạy lại bootstrap hoặc kiểm toán toàn bộ mã của mọi nhánh. Các con số kiểm chứng lịch sử khác trong báo cáo 17 vẫn được ghi nhận đúng là bằng chứng lịch sử.

### Môi trường hiện tại

`duckworth_reproduction/.venv/Scripts/python.exe` không chạy trực tiếp vì `pyvenv.cfg` trỏ tới tài khoản `C:\Users\sorry` trên máy cũ. Đã dùng Python 3.12.14 đi kèm môi trường Codex hiện tại, nạp các thư viện được giữ trong dự án cùng runtime lịch sử. Cả sáu phiên bản thư viện lõi khớp registration và các kiểm tra trên chạy thành công. Không sửa môi trường hay mã nguồn thí nghiệm đã khóa.

Hai tệp hỗ trợ mới trong `_work` chỉ ghi kết quả kiểm tra riêng:

- `audit_takeover.py`: đọc hash, metadata, bảng kết quả và PDF mẫu bằng các thư viện sẵn có.
- `smoke_takeover.py`: nạp thư viện/mô hình có sẵn và phát lại suy luận; chạy bằng Python đi kèm hiện tại, không dùng trình khởi chạy `.venv` đã lỗi đường dẫn.

Script dựng HTML cũ cũng tham chiếu tài khoản `sorry` cho thư viện Node. Khi cập nhật HTML cần điều chỉnh cách tìm runtime trong một bước biên tập riêng. Trạng thái Git hiện tại có 662 tệp được theo dõi bị thiếu, thuộc các đường dẫn `node_modules`; kiểm tra trạng thái không thấy thay đổi tệp được theo dõi trong hai thư mục khung và nhánh mô hình chính trước khi bổ sung hồ sơ này. Không phục hồi/xóa tự động các thư viện đó và không xem chúng là thất lạc kết quả huấn luyện.

## 7. Kế hoạch viết tiếp dựa trên bằng chứng

1. **Chương 3:** từ `METHODS.md`, mã lõi và sơ đồ/mã giả, viết mô hình tổng quát với bảng ký hiệu; giải thích đủ hai nhánh, cập nhật MAP, điều kiện dừng và suy luận clip mới. Đối chiếu mỗi công thức với mã; ghi rõ thành phần kế thừa.
2. **Chương 4:** dựng bảng bằng số gốc, tách 5/10/30 seed và cohort; trả lời RQ1–RQ5 bằng mô hình thực, đối sánh Gibbs nguồn, ablation, chuyển ngày, căn cứ ba đoạn, hội tụ và lỗi ngày 08/04. Bảng môi trường phải phân biệt log lịch sử với môi trường vừa kiểm tra.
3. **Chương 2:** đọc sâu R01–R06 cùng các nguồn nền tảng, ghi trang/mục cho từng luận điểm; triển khai lập luận chọn Duckworth ở mục 2.4 của hồ sơ này. Xác minh lại nguồn, tên tác giả, tình trạng xuất bản và các nhận định về chi phí trước khi đưa vào bản nộp. R07 trong khung là nguồn tùy chọn cần kiểm tra riêng; chưa nhận là baseline đã chạy. Bổ sung nguồn ARI/AMI khi viết công thức.
4. **Chương 1:** viết theo bài toán phân nhóm clip quan sát có sẵn, nối trực tiếp tới hạn chế biểu diễn và các thay đổi thật trong Chương 3. Kịch bản ứng dụng phải phản ánh ranh giới xử lý dữ liệu được ghi ở mục 2.3.
5. **Chương 5, tóm tắt và phần đầu:** kết luận đúng các phép so đã có, trả lời câu hỏi nghiên cứu, giữ giới hạn và kết quả âm; hoàn thiện thông tin sinh viên, trích dẫn IEEE và dàn trang.

Các thông tin còn cần ở giai đoạn tương ứng: mẫu trình bày chính thức; thông tin hành chính; tình trạng duyệt tên phương pháp và phạm vi; yêu cầu baseline thực nghiệm 202x nếu cô có yêu cầu bắt buộc. Chúng không ngăn chuẩn bị nội dung kỹ thuật hiện có. Không mở thêm đợt tìm cấu hình chỉ để lấy điểm cao hơn trên cùng năm ngày.

Mỗi phần toàn văn nên được kiểm theo bốn câu: đang khẳng định điều gì; bằng chứng nằm ở đâu; có cùng điều kiện đối sánh không; giới hạn nào ảnh hưởng trực tiếp tới kết luận. Hồ sơ này cùng ghi chú của sinh viên là điểm bắt đầu để tiếp tục viết nhất quán qua các phiên làm việc.
