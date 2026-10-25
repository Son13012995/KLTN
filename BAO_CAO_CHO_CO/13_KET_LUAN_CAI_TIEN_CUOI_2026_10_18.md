# Kết luận đợt cải tiến cuối — 18/10/2026

**Kết luận:** Giữ mô hình 3 đoạn + spectral làm kết quả chính cho bài toán phân cụm toàn tập: V = 0.71271. Có cơ sở thực nghiệm để chọn 3 trong dải 1–8, nhưng chưa đủ cơ sở nói 3 là số giai đoạn bản chất của hành vi hoặc tối ưu duy nhất. Ở bài toán ngày chưa học, Hellinger + medoids là cải tiến điểm số đáng ghi nhận; chưa xác nhận được một cải tiến bền vững so với đối chứng mạnh nhất.

Đợt này hoàn thành **37 cấu hình cố định, 5 seed, 2.110 lượt fit**: 1.110 lượt cho toàn tập và 5 phép tách ngày, 1.000 lượt cho vòng trong chọn cấu hình. Hai thủ tục chọn cấu hình lồng nhau dùng lại các mô hình đó, không phải hai cấu hình học cố định bổ sung. Dữ liệu: 493 clip, 210 lượt ghi hình, 5 ngày; K = 11 cụm. Các nhánh cũ được giữ nguyên.

## 1. Trả lời thẳng: tại sao 3 mà không phải con số khác?

### Căn cứ thực nghiệm

Giữ nguyên cách đưa mỗi graphlet vào đoạn theo trung điểm khoảng xuất hiện, ngưỡng xuất hiện 6 clip, TF–IDF, đồ thị spectral, số cụm và ngân sách khởi tạo; chỉ đổi số đoạn m. Mỗi điểm là trung bình 5 seed. Cột tách ngày là trung bình **đều 5 ngày**, không phải cộng chung các nhãn cụm của những mô hình khác nhau.

| Số đoạn m | V toàn tập, spectral | V tách ngày, spectral | V tách ngày, medoids |
|---|---|---|---|
| 1 | 0.68112 | 0.58671 | 0.65796 |
| 2 | 0.68024 | 0.58271 | 0.56421 |
| 3 | 0.71271 | 0.59030 | 0.55583 |
| 4 | 0.68239 | 0.57644 | 0.54365 |
| 5 | 0.69706 | 0.58531 | 0.53498 |
| 6 | 0.67924 | 0.57811 | 0.52217 |
| 7 | 0.66669 | 0.58059 | 0.51603 |
| 8 | 0.65847 | 0.57621 | 0.50155 |

3 đoạn đứng đầu trong tám số đoạn đã khảo sát ở cùng pipeline spectral. So với 1 đoạn, V toàn tập tăng **+0.03159**, khoảng bootstrap 95% [+0.00867; +0.05146]; cận dưới sau hiệu chỉnh 7 so sánh vẫn dương (+0.00097). Tuy nhiên, so với 5 đoạn, chênh lệch **+0.01565** có khoảng 95% [-0.00225; +0.03146]: chưa loại trừ khả năng khác biệt là do mẫu. Không được gọi 3 là tối ưu duy nhất hoặc tối ưu với mọi số nguyên chưa thử.

Trên ngày mới, 3 đoạn chỉ hơn 1 đoạn **+0,00360 V**, khoảng 95% [-0,01898; +0,02405]. Cả bảy so sánh số đoạn đều có khoảng hiệu chỉnh chứa 0. Hơn nữa, khi dùng medoids, 1 đoạn lại tốt nhất trong dải khảo sát. **Lựa chọn 3 phụ thuộc cả biểu diễn, bộ phân cụm và mục tiêu đánh giá.**

![Số đoạn, mất đặc trưng và ranh giới](../final_temporal_study/assets/why_three.png)

### Căn cứ về cơ chế — đã đo được điều gì?

Histogram toàn clip chỉ giữ số lần xuất hiện. Nối histogram của các phần thời gian giữ thêm thông tin một graphlet thường ở vùng đầu, giữa hay cuối. Ví dụ minh họa: hai chuỗi A→B→C và C→B→A có cùng histogram tổng nhưng biểu diễn theo các phần có thể khác. Mô hình vẫn bỏ qua thứ tự chi tiết bên trong từng phần; đây chưa phải mô hình đầy đủ của chuỗi hành vi.

Đối chứng đã tráo vị trí thời gian giữa các lần xuất hiện **trong từng clip**, bảo toàn số lượng của mỗi graphlet và tổng khối lượng mỗi phần; từ vựng/IDF vẫn được fit lại trên train như pipeline chính. V toàn tập giảm từ **0,71271 xuống 0,69037**; chênh lệch +0.02234, khoảng 95% [+0.00214; +0.03851]. Kết quả ủng hộ giá trị của liên hệ giữa nội dung graphlet và vị trí thời gian trong pipeline này. Đây không phải kiểm định hoán vị đầy đủ và không cô lập tác động của IDF khỏi tác động của vị trí. Trên ngày mới, đối chứng xáo đạt 0,59436 so với 0,59030 của ba đoạn thật, nên chưa chứng minh lợi ích vị trí chuyển được sang ngày khác.

Phân tích 198.230 lần xuất hiện cho thấy, **tính trung bình đều theo clip**:

- 45.16% graphlet có trung điểm trong khoảng 45–55% chiều dài clip.
- 67.04% có khoảng bao thời gian dài ít nhất nửa clip; 15.04% phủ toàn clip. Trung điểm của một khoảng dài không nhất thiết là thời điểm một động tác ngắn xảy ra.
- Với 2 đoạn, 35.54% trung điểm nằm cách ranh giới không quá một bước quan sát; với 3 đoạn chỉ 4.64%; 4 đoạn là 38.67%; 5 đoạn là 10.22%.
- Dịch riêng tọa độ trung điểm thêm một bước quan sát làm 15.80% graphlet đổi phần ở m=2, nhưng chỉ 2.37% ở m=3. Đây là thử độ nhạy của phép gán vị trí, không phải perturbation hoàn chỉnh của video hay mốc bắt đầu/kết thúc hành vi.

Vì vậy, một lời giải thích **phù hợp với phép đo nhưng chưa phải chứng minh nhân quả** là: 3 là số lẻ nhỏ nhất lớn hơn 1, giữ được một vùng giữa riêng, tránh đặt mép cắt ngay tâm clip như các số chẵn, đồng thời chưa chia quá nhỏ. Khi tăng m, đặc trưng theo cặp (graphlet, vị trí) thưa hơn; tỷ lệ khối lượng bị lọc ở ngày mới tăng từ khoảng 19.7% ở m=1, 26.9% ở m=3 lên 36.3% ở m=8. Đây là đặc tính của **cách mã hóa trung điểm và dữ liệu Leeds đang dùng**, chưa phải quy luật về hành vi người.

### Căn cứ học thuật

[Laptev, Marszałek, Schmid và Rozenfeld, CVPR 2008](https://www.cs.ucf.edu/courses/cap6412/fall2008/papers/LaptevMarszalekSchmidRozenfeld-CVPR08-HumanActions.pdf), mục 3.2 và 4.1, đã dùng 1, 2, 3 ô thời gian rồi nối histogram. Kết quả của họ cũng phụ thuộc dữ liệu và phối hợp đặc trưng. [Trang chính tác giả](https://www.di.ens.fr/~laptev/actions/) giải thích lưới ba ô được chọn thường xuyên hơn trên KTH có cấu trúc thời gian rõ, còn biểu diễn toàn clip phổ biến trên video phim. Đây là tiền lệ cho **cách biểu diễn**, không phải bằng chứng ba giai đoạn ngữ nghĩa, và không chứng minh trực tiếp kết quả Leeds của khóa luận.

## 2. Đã thử cải tiến gì và đạt được gì?

Các thay đổi có đối chứng: 1–8 đoạn; ngưỡng df=3; dùng chung từ vựng/IDF giữa ba đoạn; chia mềm giữa hai tâm đoạn lân cận; phân khối lượng theo phần giao của khoảng thời gian; IDF cân bằng ngày train; kết hợp toàn clip với ba đoạn ở tỷ trọng thời gian 25/50/75%; chuẩn hóa căn bậc hai; spectral và medoids. Giữ nguyên dữ liệu QSR nguồn, không thêm mạng nơ-ron hay nhãn vào bước fit.

| Phương pháp | V toàn tập | V tách ngày | ARI tách ngày |
|---|---|---|---|
| 3 đoạn cũ + spectral | 0.71271 | 0.59030 | 0.40039 |
| Histogram cũ + medoids | 0.64492 | 0.65796 | 0.50065 |
| 3 đoạn, chung từ vựng + spectral | 0.68997 | 0.60087 | 0.42007 |
| 3 đoạn mềm, chung từ vựng + spectral | 0.69531 | 0.60609 | 0.42626 |
| 3 đoạn, chung từ vựng + medoids | 0.64422 | 0.64988 | 0.48822 |
| Phương án chính đăng ký trước: 75% toàn clip + 25% ba đoạn mềm, medoids | 0.66242 | 0.57611 | 0.39609 |
| Hellinger toàn clip + medoids | 0.67671 | 0.67012 | 0.49735 |
| Hellinger 75% toàn clip + 25% ba đoạn mềm, medoids | 0.66903 | 0.67326 | 0.50206 |

Phương án chính đăng ký trước là **mix25_medoids**. Nó thất bại: V tách ngày chỉ 0,57611, thấp hơn histogram cũ 0,08186. Không thay phương án chính bằng cấu hình có điểm đẹp sau khi chấm. Toàn bộ điều kiện thành công ban đầu nằm ở `protocol.json`; kết quả `primary_success = false`.

Dùng chung từ vựng đúng là giảm mất đặc trưng ngày mới từ **26.9% xuống 19.7%**, và cải thiện ba đoạn + medoids từ 0,55583 lên 0,64988. Nhưng mức này vẫn dưới đối chứng histogram 0,65796. Khắc phục được một nhược điểm đo được chưa đồng nghĩa giải quyết hoàn toàn chuyển ngày.

Hai phương án căn bậc hai đáng giữ lại trong khóa luận:

- **Hellinger toàn clip + medoids:** V tách ngày 0.67012, tăng +0.01215; tốt hơn histogram cũ ở 4/5 ngày; khoảng 95% [-0.00769; +0.02656].
- **Hellinger 75% toàn clip + 25% ba đoạn mềm + medoids:** V tách ngày 0.67326, cao nhất trong 37 cấu hình; tăng +0.01529; tốt hơn ở 3/5 ngày; khoảng 95% [-0.00390; +0.02988].

Cả hai khoảng vẫn chứa 0, kể cả trước khi hiệu chỉnh thử nhiều cấu hình. Không đủ căn cứ khẳng định đã vượt đối chứng mạnh nhất một cách chắc chắn. Chênh lệch riêng giữa thêm ba đoạn và Hellinger toàn clip chỉ **+0,00314**, khoảng 95% [-0,00257; +0,01032] trong phân tích bổ sung sau chấm. Phần cải thiện đáng chú ý có vẻ chủ yếu liên quan cách chuẩn hóa histogram; chưa chứng minh ba đoạn là nguyên nhân.

Hellinger ở đây: lấy histogram nhân IDF học từ train, chuẩn hóa L1 rồi lấy căn bậc hai từng phần tử. Sau đó dùng cosine và medoids. Với bản phối hợp, chuẩn hóa riêng hai vector rồi nối `sqrt(0.75) × vector_toàn_clip` và `sqrt(0.25) × vector_ba_đoạn`; khi hai khối khác 0, tích vô hướng bằng 0,75 lần độ giống toàn clip cộng 0,25 lần độ giống ba đoạn. Đây là sửa cách đo độ giống, không thay nhãn hay dữ liệu. Căn bậc hai/Hellinger có tiền lệ, ví dụ [Arandjelović và Zisserman, CVPR 2012](https://www.robots.ox.ac.uk/~vgg/publications/2012/Arandjelovic12/arandjelovic12.pdf); nghiên cứu này áp dụng phép biến đổi cho histogram graphlet, không tái lập toàn bộ RootSIFT.

## 3. Tách ngày cho thấy vấn đề nằm ở đâu?

| Ngày | Clip | Hành vi có mặt | 3 đoạn cũ | Histogram cũ | Hellinger toàn clip | Hellinger + ba đoạn |
|---|---|---|---|---|---|---|
| 2016-04-05 | 146 | 8 | 0.68208 | 0.68489 | 0.68810 | 0.67737 |
| 2016-04-06 | 175 | 11 | 0.67646 | 0.63149 | 0.67142 | 0.67819 |
| 2016-04-07 | 36 | 5 | 0.73144 | 0.71877 | 0.71187 | 0.71586 |
| 2016-04-08 | 31 | 3 | 0.26001 | 0.66625 | 0.67788 | 0.67788 |
| 2016-04-11 | 105 | 7 | 0.60151 | 0.58842 | 0.60132 | 0.61698 |

![Kết quả từng ngày](../final_temporal_study/assets/cross_day.png)

Ngày 08/04 có 31 clip thuộc ba hành vi: `printing_interface` (15), `printing_take_printout` (10), `openning_double_doors` (6). Ba đoạn + spectral đạt 0,26001, histogram cũ đạt 0,66625. Phần chênh lệch lớn này ảnh hưởng mạnh đến trung bình đều năm ngày. Nó không chỉ là vấn đề số đoạn: bản spectral 1 đoạn cũng chỉ đạt 0,25204. Không bỏ ngày này, không đổi sang trọng số có lợi cho phương án đề xuất; vẫn báo cáo đủ từng ngày. Chỉ có năm ngày nên độ bền sang một ngày hoàn toàn khác còn bất định lớn.

Không diễn giải V=0,67326 thành độ chính xác 67,326%. V-measure là thước đo phân cụm, còn ARI là đối chứng bổ sung; chúng không thay thế kiểm thử trên robot hoặc nhận diện hành vi liên tục.

## 4. Kiểm tra chọn cấu hình mà không nhìn ngày kiểm tra

Với mỗi ngày ngoài cùng được giữ lại, mô hình vòng trong chỉ fit trên ba ngày trong bốn ngày còn lại; lần lượt chấm ngày thứ tư. Chọn theo trung bình bốn ngày và năm seed, sau đó dùng mô hình đã fit trên đủ bốn ngày để chấm ngày ngoài cùng. Các từ vựng, IDF, cụm và đại diện đều chỉ học từ train. Nhãn hành vi **có được dùng ở vòng trong để chọn siêu tham số**; không gọi toàn bộ quy trình chọn này là hoàn toàn không dùng nhãn.

| Ngày giữ lại | Số đoạn được chọn ở vòng trong | Cấu hình được chọn ở vòng trong |
|---|---|---|
| 2016-04-05 | phase1_spectral | mix25_spectral |
| 2016-04-06 | phase1_spectral | phase1_spectral |
| 2016-04-07 | phase8_spectral | phase8_spectral |
| 2016-04-08 | phase1_spectral | shared_soft3_spectral |
| 2016-04-11 | phase4_spectral | sqrt_mix25_medoids |

- Chỉ chọn m trong 1–8: V ngày ngoài cùng = **0.58187**. Không fold nào chọn 3 bằng tiêu chí ngày mới.
- Chọn trong 20 ứng viên đã khóa: V ngày ngoài cùng = **0.59223**. Đây là chất lượng của thủ tục chọn; không được thay bằng điểm tốt nhất của một cấu hình sau khi xem tất cả ngày.

Hai kết quả này củng cố việc **không tuyên bố đã tìm được cải tiến tổng quát hóa đáng tin cậy**. Khác biệt thứ hạng giữa train ba ngày và train bốn ngày cho thấy lựa chọn khá không ổn định. Toàn bộ Leeds đã được khảo sát ở các nghiên cứu trước; nested validation giảm một dạng chọn theo test trong đợt này nhưng không biến dữ liệu cũ thành kiểm chứng độc lập. Lý do tách bước chọn và bước chấm được trình bày trong [Cawley và Talbot, JMLR 2010](https://www.jmlr.org/papers/v11/cawley10a.html).

## 5. Chốt phạm vi để bắt đầu viết khóa luận

1. **Kết quả chính về phân cụm toàn tập:** giữ ba đoạn + spectral, V=0,71271. Đóng góp là biểu diễn graphlet theo vị trí thời gian và kiểm chứng có đối chứng trong phạm vi dữ liệu này; không tự nhận phát minh temporal binning hay chứng minh hành vi có ba giai đoạn.
2. **Kết quả chuyển ngày:** giữ histogram + medoids làm đối chứng mạnh. Trình bày Hellinger toàn clip (0,67012) như phương án đơn giản có mức tăng điểm ở 4/5 ngày, và Hellinger kết hợp ba đoạn (0,67326) như điểm cao nhất thăm dò. Báo cáo rõ các khoảng bất định, kết quả nested và thất bại của phương án chính đã đăng ký.
3. **Dừng quét thêm cấu hình trên cùng Leeds để lấy số đẹp.** Muốn xác nhận cải tiến chắc chắn, bước tiếp theo cần dữ liệu chưa từng dùng để chọn hướng hoặc thêm ngày ghi hình độc lập. Viết khóa luận với cả kết quả dương và âm hiện có là kết luận được dữ liệu hỗ trợ.

Đoạn có thể dùng sau khi điều chỉnh giọng văn khóa luận:

> Nghiên cứu biểu diễn mỗi clip bằng histogram graphlet theo các phần thời gian tương đối. Trong phạm vi khảo sát từ một đến tám phần với cùng cấu hình phân cụm phổ, ba phần cho V-measure toàn tập cao nhất (0,71271). Đối chứng tráo liên hệ giữa graphlet và vị trí thời gian làm giảm điểm xuống 0,69037. Phân tích dữ liệu cho thấy nhiều trung điểm graphlet tập trung quanh tâm clip, trong khi ba phần tránh đặt ranh giới ngay tâm và giữ độ phân giải tương đối thô. Tuy nhiên, chưa xác nhận khác biệt với năm phần, chưa có nhãn giai đoạn ngữ nghĩa, và lợi ích trên ngày chưa học không rõ. Vì vậy, ba phần được xem là lựa chọn thực nghiệm cho dữ liệu và pipeline này, không phải một giả định phổ quát về cấu trúc hành vi.

## 6. Bằng chứng và giới hạn kiểm chứng

- Tái lập đúng mọi phân hoạch của hai mốc cũ (ba đoạn + spectral và histogram + medoids), cho đủ 6 tập × 5 seed; ARI giữa phân hoạch cũ và mới = 1.
- 9 kiểm thử đã qua: bảo toàn khối lượng ở mọi m, miền interval hợp lệ, tính liên tục của chia mềm, đối chứng xáo bảo toàn hai biên, train-only vocabulary/IDF, IDF cân bằng ngày, bất biến khi đảo thứ tự các khối đồng loạt/lặp vector, trọng số phối hợp, dự đoán độc lập theo test batch.
- Nạp lại **2,110 mô hình**, phát lại **379,610 phép gán**; tính lại từ vựng/IDF bằng train; kiểm tra clip, ngày và lượt ghi hình không giao giữa train/test; kiểm tra hash mọi mô hình và dự đoán.
- V được tính độc lập từ bảng đếm đồng xuất hiện, sai số tối đa 6.66e-16. Kiểm tra lại đủ 10 quyết định chọn cấu hình ở vòng trong.
- Tất cả dự đoán vòng ngoài và vòng trong được lưu trước bước đọc nhãn để chấm của đợt này. Đây không phải tuyên bố nhãn Leeds chưa từng được nhìn trong các nghiên cứu trước.
- Bootstrap 5.000 lần, lấy lại mẫu theo lượt ghi hình trong từng ngày; dùng cùng mẫu cho hai phương pháp và trung bình mọi seed. Khoảng điều kiện theo mô hình đã học, không bao gồm bất định học lại hoặc toàn bộ lịch sử thử nghiệm. Bảng dữ liệu có khoảng hiệu chỉnh Bonferroni cho các họ so sánh. Với năm ngày, kiểm tra đổi dấu hai phía có độ phân giải rất thô; các fold còn dùng chung nhiều dữ liệu train nên không coi đó là năm nghiên cứu độc lập.
- Số cụm K=11 được biết trước; clip đã phân đoạn, bản đồ vật thể đã biết. Chưa chứng minh nhận dạng giai đoạn, phát hiện hành vi trực tuyến, chuyển người, chuyển bếp hoặc chạy robot thật.

Các tệp để kiểm tra và tái lập:

- [Thiết kế khóa trước fit](../final_temporal_study/protocol.json).
- [Hướng dẫn chạy và cấu trúc mô hình](../final_temporal_study/README.md).
- [Toàn bộ điểm mỗi lượt](../final_temporal_study/outputs/v1/runs.csv), [điểm từng ngày](../final_temporal_study/outputs/v1/per_day.csv), [vòng trong](../final_temporal_study/outputs/v1/inner_runs.csv).
- [So sánh và khoảng bất định](../final_temporal_study/outputs/v1/comparisons.csv), [kết quả tổng hợp](../final_temporal_study/outputs/v1/evaluation.json).
- [Bằng chứng kiểm chứng](../final_temporal_study/outputs/v1/verification.json), [chẩn đoán trung điểm](../final_temporal_study/outputs/v1/geometry_diagnosis.json).
- [Hình số đoạn PNG](../final_temporal_study/assets/why_three.png), [SVG](../final_temporal_study/assets/why_three.svg), [hình từng ngày PNG](../final_temporal_study/assets/cross_day.png), [SVG](../final_temporal_study/assets/cross_day.svg).

## Phụ lục: toàn bộ kết quả, không bỏ phương án kém

`mix25` nghĩa là **25% thông tin thời gian**, 75% toàn clip. `shared` là từ vựng/IDF dùng chung theo graphlet, được fit trên clip train. `sqrt` là chuẩn hóa Hellinger mô tả ở trên. `phase1_medoids` và `histogram_medoids` là hai tên đối chứng cho cùng biểu diễn, được giữ để xác nhận tương đương.

| Mã cấu hình | V toàn tập | V tách ngày | SD giữa seed của V tách ngày | ARI tách ngày |
|---|---|---|---|---|
| phase1_spectral | 0.68112 | 0.58671 | 0.00024 | 0.41372 |
| phase1_medoids | 0.64492 | 0.65796 | 0.00159 | 0.50065 |
| phase2_spectral | 0.68024 | 0.58271 | 0.00022 | 0.39968 |
| phase2_medoids | 0.61731 | 0.56421 | 0.00000 | 0.37093 |
| phase3_spectral | 0.71271 | 0.59030 | 0.00145 | 0.40039 |
| phase3_medoids | 0.63777 | 0.55583 | 0.00055 | 0.37675 |
| phase4_spectral | 0.68239 | 0.57644 | 0.00000 | 0.39598 |
| phase4_medoids | 0.63614 | 0.54365 | 0.00000 | 0.35557 |
| phase5_spectral | 0.69706 | 0.58531 | 0.00015 | 0.39812 |
| phase5_medoids | 0.63220 | 0.53498 | 0.00000 | 0.35649 |
| phase6_spectral | 0.67924 | 0.57811 | 0.00021 | 0.39734 |
| phase6_medoids | 0.62720 | 0.52217 | 0.00000 | 0.35338 |
| phase7_spectral | 0.66669 | 0.58059 | 0.00168 | 0.40197 |
| phase7_medoids | 0.62310 | 0.51603 | 0.00000 | 0.32748 |
| phase8_spectral | 0.65847 | 0.57621 | 0.00098 | 0.39354 |
| phase8_medoids | 0.61600 | 0.50155 | 0.00506 | 0.30847 |
| histogram_medoids | 0.64492 | 0.65796 | 0.00159 | 0.50065 |
| phase3_shuffle | 0.69037 | 0.59436 | 0.00620 | 0.41652 |
| phase3_df3 | 0.69041 | 0.58642 | 0.00053 | 0.39458 |
| shared_hard3_spectral | 0.68997 | 0.60087 | 0.00006 | 0.42007 |
| shared_hard3_medoids | 0.64422 | 0.64988 | 0.00300 | 0.48822 |
| shared_soft3_spectral | 0.69531 | 0.60609 | 0.00073 | 0.42626 |
| shared_soft3_medoids | 0.65448 | 0.57920 | 0.00033 | 0.39707 |
| shared_overlap3_spectral | 0.69292 | 0.58961 | 0.00103 | 0.39473 |
| shared_overlap3_medoids | 0.66469 | 0.58417 | 0.00218 | 0.39161 |
| shared_daysoft3_spectral | 0.69821 | 0.58913 | 0.00035 | 0.40124 |
| shared_daysoft3_medoids | 0.65686 | 0.56563 | 0.00020 | 0.36959 |
| mix25_spectral | 0.68507 | 0.59469 | 0.00116 | 0.41764 |
| mix25_medoids | 0.66242 | 0.57611 | 0.00000 | 0.39609 |
| mix50_spectral | 0.68855 | 0.59653 | 0.00082 | 0.41607 |
| mix50_medoids | 0.66442 | 0.59264 | 0.00056 | 0.41850 |
| mix75_spectral | 0.69914 | 0.60384 | 0.00000 | 0.42545 |
| mix75_medoids | 0.65695 | 0.57893 | 0.00024 | 0.39658 |
| sqrt_global_spectral | 0.67941 | 0.57753 | 0.00055 | 0.39146 |
| sqrt_mix25_spectral | 0.67524 | 0.58220 | 0.00070 | 0.39749 |
| sqrt_global_medoids | 0.67671 | 0.67012 | 0.00000 | 0.49735 |
| sqrt_mix25_medoids | 0.66903 | 0.67326 | 0.00000 | 0.50206 |
| nested_bins | — | 0.58187 | 0.00000 | 0.41110 |
| nested_family | — | 0.59223 | 0.00000 | 0.41560 |

SD giữa seed đo độ nhạy khởi tạo, không phải sai số tổng quát hóa. Toàn tập và tách ngày là hai giao thức khác nhau; không trừ trực tiếp chúng để quy toàn bộ chênh lệch cho ảnh hưởng đổi ngày.
