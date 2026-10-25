# Giải thích từng phương pháp trong benchmark V8

Ngày 12/10/2026. Đối chiếu trực tiếp `models.py`, `runner.py`, `protocol.json` của V8 v2. Đây là giải thích phương pháp đã chạy, không phải thí nghiệm mới. Các tình huống A/B/C và tỷ lệ trong ví dụ là giả định minh họa, không phải số đo Leeds.

## Phương pháp gốc nào?

Nguồn chính của đề tài là luận án **Unsupervised Human Activity Analysis for Intelligent Mobile Robots**, Paul Duckworth, 2017. Bài báo tương ứng với nhánh LDA là **Latent Dirichlet Allocation for Unsupervised Activity Analysis on an Autonomous Mobile Robot**, Duckworth, Alomari, Charles, Hogg và Cohn, AAAI 2017. [Bài gốc tại AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/11043).

Nhánh gốc được chọn để tái lập trong workspace là **QSR → graphlet → histogram → LDA**, thí nghiệm B1, chương 6.2 của luận án, điều kiện vật thể tự động. LDA ở đây là Latent Dirichlet Allocation, mô hình chủ đề ẩn; không phải Linear Discriminant Analysis. V7 và V8 là tên phiên bản trong đề tài đang làm, không phải tên phương pháp của Duckworth.

Chuỗi xử lý gốc có thể đọc như sau:

1. Quan sát chuyển động, skeleton và quan hệ với vật thể.
2. **QSR** mã hóa quan hệ không gian/thời gian định tính: gần, xa, tiến gần, và các quan hệ khác theo biểu diễn của nguồn.
3. **Graphlet** là mẫu đồ thị nhỏ chứa các quan hệ đó; mỗi mẫu được coi như một từ trong vốn từ hành vi.
4. **Histogram** đếm số lần các mẫu xuất hiện trong một đoạn quan sát.
5. **LDA** tìm các chủ đề ẩn và tỷ lệ chủ đề trong từng đoạn. Một đoạn có thể chứa nhiều chủ đề; chủ đề chưa có tên hành vi thủ công.

Ví dụ giả định: một đoạn có nhiều mẫu tay gần A và ít mẫu tay gần B; mô hình biểu diễn đoạn đó bằng hỗn hợp chủ đề `[0,8; 0,2]`. Đây không phải xác suất “pha trà đúng 80%” nếu chưa có bước đối chiếu ngữ nghĩa. Nhãn hành vi được dùng để đánh giá sự phù hợp của các nhóm sau khi học.

LDA trong nhánh batch của luận án dùng **collapsed Gibbs sampling**, một cách lấy mẫu lặp để xấp xỉ biến ẩn. Chương 7 còn có **online LDA bằng variational Bayes (VB)**: tối ưu một phân phối xấp xỉ và cập nhật theo minibatch. Không được coi học tăng dần là điểm mới của V8. [Luận án](https://etheses.whiterose.ac.uk/18850/1/final_thesis_PDuckworth2017.pdf), [Hoffman, Blei, Bach 2010](https://www.cs.columbia.edu/~blei/papers/HoffmanBleiBach2010d.pdf).

Bài AAAI trình bày cả khả năng không cần phân đoạn thời gian bên ngoài. Benchmark dự báo hiện tại của đề tài dùng clip Leeds đã phân đoạn và các prefix biết ranh giới clip, nên chưa tái lập mọi điều kiện của toàn bộ phương pháp gốc.

## Khối chung: biểu diễn và bộ giải mã là hai việc khác nhau

Một phương pháp trong benchmark thường làm hai việc:

`Quan sát đã thấy → mã nhóm/trạng thái → xác suất vùng tương tác ở khoảng tương lai`.

**Bộ biểu diễn** trả lời: quan sát hiện tại giống kiểu nào? Mã trạng thái là chỉ số, chưa phải tên hành vi.

**Bộ giải mã dự báo — decoder** trả lời: những lần trước gặp kiểu đó, vùng nào thường xuất hiện sau đó? Trong benchmark này decoder là bảng thống kê có làm trơn, không phải mạng sinh video hoặc bộ giải mã ngôn ngữ.

Ví dụ giả định: trạng thái S gặp 10 lần, tổng tần suất tương lai cộng lại là 7 đơn vị ở A và 3 ở B. Dự báo chưa làm trơn là `[0,7;0,3]`. Decoder thật còn xét vùng hiện tại và thời gian đã ở vùng, kéo thống kê ít mẫu về Markov rồi phân phối toàn cục. Công thức mức trạng thái là `(C + 10 p_Markov)/(N + 10)`; mỗi cửa sổ đóng góp tổng trọng lượng 1.

Tất cả phương pháp được chấm cùng mục tiêu: phân phối 14 vùng vật thể và `none` trong 16 bước quan sát tiếp theo, thêm phép đo 32 bước. Vùng được suy ra từ khoảng cách hình học, không dùng nhãn pha trà/rửa bát. `none` là không gần vùng nào; `unknown` là chưa xác định được và bị loại khỏi chấm. Dự báo một khoảng không đồng nghĩa dự báo đầy đủ thứ tự các hành động tương lai.

Mỗi lượt ghi hình phải được dự báo xong trước khi được dùng cập nhật. Một lượt có thể gồm nhiều clip. Minibatch năm clip của online LDA và đợt cập nhật sau năm lượt ghi hình là hai đơn vị khác nhau.

## 1. Online LDA thích nghi — `online_lda`

**Bản chất:** LDA được cập nhật dần, sau đó nối với decoder chung của benchmark.

**Đầu vào và học ban đầu:** histogram graphlet của các clip học đã hoàn tất. Mô hình học 12 chủ đề, mỗi chủ đề là phân phối trên vốn từ graphlet. Trong bản này vốn từ ban đầu và số chủ đề được cố định. Khi dự báo chỉ tính graphlet từ phần clip đã quan sát; không dùng histogram toàn clip tương lai.

**Tạo dự báo:** LDA suy ra tỷ lệ chủ đề của prefix. Mã hiện tại lấy chủ đề có tỷ lệ lớn nhất làm mã trạng thái, rồi decoder tra phân phối vùng tương lai. Nếu không có từ hợp lệ, dự báo rơi về Markov. Lấy chủ đề lớn nhất làm mất phần mềm của hỗn hợp, là một hạn chế của adapter.

**Học dữ liệu mới:** cứ sau đợt năm lượt ghi hình đủ điều kiện, các clip mới có đại diện trong phần cập nhật được xử lý bằng online VB, chia minibatch tối đa năm clip. Thống kê mới được trộn vào chủ đề đã học; decoder được ước lượng lại trên bộ nhớ giới hạn. Không chạy lại LDA từ đầu trên toàn bộ lịch sử, không chờ cổng duyệt năm lượt tương lai như V8.

**Vì sao gọi “thích nghi”:** điều chỉnh phương pháp công bố cho bài đo này. Dùng 14 tâm vật thể tự động thay cho 12 vật thể của thí nghiệm online trong luận án; giữ K=12 và vốn từ cố định, trong khi luận án có bổ sung từ và thay đổi số chủ đề; thêm decoder dự báo hình học. “Thích nghi” không phải một thuật toán mới có tên chính thức trong paper.

**Ví dụ:** chủ đề T từng chủ yếu có các mẫu gần A. Clip mới làm các mẫu liên quan B xuất hiện nhiều hơn; phân phối từ của T có thể thay đổi. Decoder cũng học rằng T hiện thường dẫn tới B hơn trước. Bản này không tự thêm chủ đề thứ 13.

**Câu hỏi kiểm tra:** một phương pháp học tăng dần đã có trước có giải quyết tốt mục tiêu dự báo chung không? Brier thực đo: **0,34455**.

## 2. Chỉ cập nhật bộ giải mã — `decoder_only`

**Bản chất:** học mô hình Gamma-GWR ban đầu giống V8, rồi giữ nguyên PCA, prototype, cạnh và cách gán quan sát vào trạng thái. Chỉ cập nhật bảng thống kê dự báo tương lai.

**Đầu vào:** chuỗi 16 bước quan hệ tay–vật thể và tư thế, qua PCA32. **Prototype** là mẫu vector đại diện; Gamma-GWR so sánh cả hiện tại lẫn ngữ cảnh quá khứ với các prototype.

**Học dữ liệu mới:** sau mỗi năm lượt ghi hình đủ điều kiện, cập nhật bộ nhớ tối đa 2.048 cửa sổ, tối đa 16 mỗi lượt, và ước lượng lại decoder. Áp dụng ngay sau đợt; không tách nút, không di chuyển prototype và không có cổng duyệt V8.

**Ví dụ:** S vẫn đại diện cho cùng kiểu “tay gần A sau diễn biến X”. Trước đây S dự báo A/B với tỷ lệ 70/30. Dữ liệu mới cho thấy B xảy ra thường hơn, nên decoder đổi thành tỷ lệ khác. S không được chia thành S1/S2.

**Câu hỏi kiểm tra:** chỉ cập nhật hiểu biết về tương lai đã đủ chưa, hay cần thay cả cấu trúc biểu diễn? Brier: **0,35079**. Nó tốt hơn V8 đầy đủ trong lượt đo này. Tuy nhiên hai bản khác cả phần cập nhật và cách duyệt, nên không thể quy toàn bộ chênh lệch chỉ cho phép tách.

## 3. V8 cố định — `v8_frozen`

**Bản chất:** bản V8/Gamma-GWR học ban đầu, sau đó không cập nhật các tham số dự báo trong luồng đánh giá.

**Phần học ban đầu:** PCA32, mạng prototype có ngữ cảnh và decoder. Cùng seed, các bản V8, decoder-only và Gamma-GWR thông thường xuất phát từ cùng mô hình ban đầu được sao chép.

**Khi dữ liệu mới đến:** vẫn tính trạng thái từ quan sát mới và sinh xác suất; không sửa PCA/prototype/decoder, không đề xuất tách. “Cố định” không có nghĩa mọi thời điểm đều cho cùng một dự báo: đầu vào khác nhau vẫn có thể cho xác suất khác nhau.

**Ví dụ:** đã học rằng S thường dẫn tới B. Sau nhiều lượt mới, người đổi thói quen sang C; bản cố định vẫn dùng thống kê cũ cho cùng trạng thái S và điều kiện hiện tại.

**Câu hỏi kiểm tra:** học tiếp đem lại lợi ích gì so với dừng học sau giai đoạn đầu? Brier: **0,36702**. Đây không phải mô hình không được huấn luyện và cũng không phải LDA cố định.

## 4. V8 đầy đủ — `v8`

**Bản chất:** Gamma-GWR ban đầu, decoder, replay và cơ chế tạo/duyệt ứng viên có thể tách trạng thái. Tên “đầy đủ” nghĩa là bật đủ các thành phần đã đề xuất, không có nghĩa đã chứng minh tốt nhất.

**Đầu vào và dự báo:** chuỗi quan sát có thứ tự → PCA cố định → prototype/ngữ cảnh → trạng thái → decoder. Không có nhãn hành vi làm đầu vào.

**Mỗi đợt cập nhật:** tạo bản sao của mô hình hiện hành; cập nhật prototype bằng dữ liệu vừa hoàn tất và một phần mẫu cũ (**replay**); ước lượng lại decoder; đề xuất tối đa một tách đôi. Trạng thái được đề xuất phải có ít nhất 20 cửa sổ từ ba lượt, được chọn theo lỗi cao nhất trong các trạng thái đủ điều kiện. K-means chia các ngữ cảnh thành hai nhóm, mỗi nhóm ít nhất năm mẫu. Tương lai không được đưa vào đặc trưng suy luận.

**Điểm phân biệt với Gamma-GWR thông thường:** tăng cấu trúc V8 bằng đề xuất tách theo ngữ cảnh và duyệt dự báo; không cho ứng viên tự chèn nút theo quy tắc khoảng cách của GWR trong các đợt này. Các prototype và cạnh vẫn có thể thay đổi.

**Duyệt:** ứng viên và mô hình hiện hành cùng dự báo năm lượt tiếp theo, ứng viên không học thêm trong khoảng đó. Chấp nhận nếu có đủ năm lượt chấm chính, Brier giảm ít nhất 0,005 và Brier trên bộ kiểm soát cũ (**anchor**) tăng không quá 0,01. Anchor không dùng học trọng số; tập **audit** khác được giữ riêng để đo quên cuối. Không đủ bằng chứng thì giữ mô hình đang dùng. Có thể nhận cập nhật không tách nếu đề xuất tách không đủ điều kiện nhưng cập nhật khác có ích.

**Ví dụ:** S gom cả “tay gần A sau khi đi qua B” lẫn “tay gần A sau khi đi qua C”. Ứng viên chia thành hai mẫu để dự báo hai tương lai khác nhau. Chỉ khi dữ liệu tiếp theo chứng minh ứng viên tốt hơn và anchor đạt điều kiện thì mới đưa vào sử dụng. Phép chia k-means hiện tối ưu độ gần ngữ cảnh, chưa trực tiếp tối ưu khác biệt phân phối tương lai.

**Câu hỏi kiểm tra:** thay đổi cấu trúc có kiểm chứng có giá trị hơn các cách cập nhật đơn giản không? Brier: **0,35899**. Có 23 tách được nhận qua năm seed nhưng chưa chứng minh cải tiến cấu trúc vượt đối chứng.

## 5. V7 học lại — `v7_refit`

**Bản chất:** pipeline biểu diễn của V7 được huấn luyện lại theo đợt trên lịch sử tích lũy được phép dùng. Nó không phải LDA.

**Học biểu diễn:** đếm graphlet → **TF-IDF** → đồ thị tương đồng → **spectral clustering** thành 11 cụm. TF-IDF điều chỉnh số đếm để các mã xuất hiện ở gần như mọi clip không lấn át những mã phân biệt clip. Đồ thị nối clip với các clip tương tự; độ tương đồng dùng thang khoảng cách cục bộ. Spectral clustering dùng cấu trúc đồ thị để chia cụm. Số 11 là cấu hình đã biết từ đề tài trước, không phải tự phát hiện hoàn toàn số lớp hành vi.

**Dự báo prefix:** tạo đặc trưng từ phần đã thấy, tìm năm clip học gần nhất và bỏ phiếu để gán cụm. Decoder dùng cụm đó cùng vùng hiện tại và thời gian lưu lại để dự báo. Prefix không có đặc trưng dùng được rơi về Markov.

**Học dữ liệu mới:** sau năm lượt đủ điều kiện, chạy lại việc xây vốn từ/trọng số, đồ thị, phân cụm và decoder trên lịch sử đã tích lũy. Ban đầu là dữ liệu học cho phép; dữ liệu mới được thêm qua phần cửa sổ được chọn. Không cần giữ nghĩa của từng số cụm qua các lần học lại, vì decoder cũng được ước lượng lại.

**Ví dụ:** cụm cũ chứa các đoạn A→B và A→C. Khi thêm clip mới, dựng lại toàn bộ đồ thị có thể nhóm chúng theo cách khác; không chỉ sửa một bảng xác suất của cụm cũ.

**Câu hỏi kiểm tra:** một phương pháp phân cụm có sẵn, được học lại, có mạnh hơn cơ chế tự cập nhật V8 không? Brier: **0,33989**. Nó tốt nhất trong bảng chính hiện tại, nhưng lịch sử tích lũy không có cùng giới hạn bộ nhớ học 2.048 cửa sổ như V8; cần công khai khác biệt tài nguyên.

## 6. Giữ vùng hiện tại — `current_region`

**Đầu vào:** vùng gần tay ở mốc dự báo. **Dự báo:** xác suất 1 cho chính vùng đó ở khoảng tương lai, 0 cho các vùng khác. Nếu không có vùng hiện tại hợp lệ thì dùng phân phối dự phòng. **Cập nhật:** không học mô hình hành vi.

**Ví dụ:** hiện tại gần A thì dự báo tiếp tục A; hiện tại `none` thì dự báo `none`. Không phân tích lịch sử tay đã đi từ đâu.

**Mục đích:** kiểm tra phương pháp phức tạp có vượt được giả định tương tác thường kéo dài không. Có thể chọn đúng vật thể nhiều nhưng bị phạt Brier mạnh khi chuyển vùng vì quá chắc chắn. Brier: **0,47299**.

## 7. Phân phối vùng phổ biến — `global_prior`

**Đầu vào khi học:** các mục tiêu hình học đã quan sát trong bộ nhớ. **Dự báo:** cùng một phân phối phổ biến cho các quan sát ở cùng horizon, không xét tư thế, vùng hiện tại hay trạng thái.

**Ví dụ:** nếu lịch sử trong bộ nhớ nghiêng về A/B/none theo 20/30/50 thì dự báo tỷ lệ đó cho mọi cửa sổ, có làm trơn. **Cập nhật:** sau mỗi đợt, tính lại thống kê trên bộ nhớ giới hạn; vì vậy phân phối có thể thay đổi theo thời gian dù không phụ thuộc người đang làm gì ở mốc cụ thể.

**Mục đích:** kiểm tra mô hình có học được điều gì hơn mức phổ biến chung của dataset. Brier: **0,81150**.

## 8. Markov có thời gian lưu lại — `markov_duration`

**Đầu vào:** vùng hiện tại, số bước đã ở liên tục trong vùng và horizon. Số bước lưu lại được chia thành ≤4, 5–16, >16. **Dự báo:** tra thống kê tương lai theo các điều kiện này, làm trơn về phân phối toàn cục khi ít mẫu. Không dùng trạng thái Gamma-GWR hay cụm graphlet.

**Ví dụ:** mới vào A hai bước có thể thường còn ở A, nhưng đã ở A hơn 16 bước có thể sắp chuyển B. Hai trường hợp cùng hiện tại A nhưng dự báo khác nhau. **Cập nhật:** tính lại bảng theo bộ nhớ mỗi đợt năm lượt.

**Mục đích:** kiểm tra mạng biểu diễn phức tạp có thêm giá trị ngoài vùng hiện tại và thời gian lưu lại không. Brier: **0,37142**. Đây là đối chứng có điều kiện theo duration, không chỉ bảng chuyển vùng đơn giản.

## 9. V7 cố định — `v7_frozen`

**Học ban đầu:** cùng pipeline TF-IDF, đồ thị, spectral clustering, gán prefix bằng năm láng giềng và decoder như V7 học lại. **Cập nhật:** giữ nguyên biểu diễn, tập tham chiếu và tham số decoder trong luồng đánh giá.

**Ví dụ:** dữ liệu mới xuất hiện kiểu quan hệ khác, mô hình vẫn cố gán vào các cụm ban đầu rồi dùng bảng dự báo đã học. Khác V8 cố định vì lõi ở đây là cụm graphlet, không phải prototype chuỗi Gamma-GWR.

**Mục đích:** tách lợi ích của bản thân biểu diễn V7 khỏi lợi ích học lại theo dữ liệu mới. Brier: **0,34508**. Đây là V7 trong giao thức dự báo mới có decoder chung, không phải lấy nguyên điểm phân cụm lịch sử đưa vào bảng Brier.

## 10. PCA + k-means — `pca_kmeans`

**Đầu vào:** TF-IDF của graphlet, giống họ V7. **PCA — Principal Component Analysis** nén vector bằng các trục tuyến tính giữ nhiều biến thiên; cấu hình dùng tối đa 32 chiều. **k-means** tìm 11 tâm và gán mỗi clip vào tâm gần nhất, thay cho đồ thị/spectral clustering.

**Dự báo:** prefix → TF-IDF → PCA → cụm có tâm gần nhất → decoder. **Cập nhật:** học lại PCA, các tâm và decoder trên lịch sử tích lũy theo đợt như V7-refit.

**Ví dụ:** các đoạn quan sát có đặc trưng gần nhau sau phép nén được gom quanh cùng một tâm; không cần xây mạng prototype có ngữ cảnh.

**Mục đích:** kiểm tra giải pháp giảm chiều và phân cụm thông dụng đã đủ mạnh chưa. Brier: **0,34216**. PCA ở đây áp lên histogram graphlet; PCA trong V8 áp lên đặc trưng từng frame, hai vị trí khác nhau.

## 11. Gamma-GWR cập nhật thông thường — `gamma_gwr`

**Nguồn:** phần không giám sát của Gamma-GWR, Parisi và cộng sự 2017. GWR là **Growing When Required**, mạng tăng nút khi cần. Mỗi nút là prototype, phần Gamma bổ sung ngữ cảnh thời gian. [Bài Parisi](https://www2.informatik.uni-hamburg.de/wtm/publications/2017/PTWW17/1-s2.0-S0893608017302034-main.pdf).

**Đầu vào và khởi tạo:** cùng chuỗi QSR/pose, PCA và mô hình ban đầu như V8 cùng seed. **Cập nhật:** sau mỗi đợt, dịch chuyển prototype/cạnh; được phép thêm nút theo quy tắc GWR khi mẫu chưa được đại diện tốt và nút thắng đã đủ quen. **Habituation** là mức thích nghi của nút, ảnh hưởng tốc độ học và điều kiện tăng nút. Sau đó tính lại decoder, áp dụng trực tiếp.

**Ví dụ:** xuất hiện kiểu tư thế/ngữ cảnh cách xa các mẫu cũ, GWR có thể thêm prototype để biểu diễn kiểu đó; nó không chờ chứng minh nút mới cải thiện dự báo trên năm lượt tiếp theo.

**Mục đích:** V8 phải chứng minh việc tăng cấu trúc theo lợi ích dự báo có giá trị hơn tăng nút theo độ phù hợp biểu diễn. Brier: **0,35022**. Đây là lõi Gamma-GWR thích nghi với đầu vào/decoder của nghiên cứu, không tái lập toàn bộ hệ thống thị giác và nhánh gắn nhãn của bài gốc.

## 12. V8 không tách trạng thái — `v8_no_split`

**Giữ lại:** đầu vào, replay, cập nhật prototype/decoder, ứng viên, chờ dữ liệu tiếp theo và kiểm tra anchor giống V8. **Bỏ:** đề xuất tách đôi trạng thái; cũng không bật tăng nút kiểu Gamma-GWR thông thường trong các đợt ứng viên.

**Ví dụ:** mẫu S được dịch tới vị trí mới phù hợp hơn và decoder đổi xác suất, nhưng không tạo thêm S2 từ S. Không nên gọi đây là “giữ nguyên toàn bộ cấu trúc”: prototype và cạnh vẫn thay đổi, nút cô lập có thể được dọn.

**Mục đích:** kiểm tra vai trò của riêng phép tách sát hơn so sánh V8 với decoder-only. Brier: **0,35820**. Điểm trung bình nhỉnh hơn V8 đầy đủ, nhưng chênh lệch nhỏ và khoảng bất định qua 0; chưa chứng minh tách có lợi.

## 13. V8 bỏ kiểm tra bảo toàn kiến thức cũ — `v8_no_guard`

**Giữ lại:** cập nhật prototype/decoder, replay, đề xuất tách và kiểm tra ứng viên trên năm lượt tiếp theo. **Bỏ:** điều kiện lỗi anchor không tăng quá 0,01 khi quyết định nhận ứng viên. Mã vẫn có thể tính/lưu điểm anchor để quan sát, nhưng điểm đó không ngăn chấp nhận.

**Ví dụ:** một ứng viên giảm lỗi mới 0,02 nhưng làm lỗi anchor tăng 0,03. V8 đầy đủ từ chối theo guard; bản này có thể nhận nếu đủ các điều kiện dự báo khác. Bộ nhớ replay vẫn tồn tại, nên không nên gọi là bỏ mọi cơ chế liên quan chống quên.

**Mục đích:** đo giá trị tăng thêm của điều kiện anchor. Brier: **0,35899**, giống V8 đầy đủ ở cả năm seed trong lượt đo này; guard không tạo khác biệt quyết định, chưa chứng minh được ích lợi riêng.

## 14. V8 xáo thứ tự lúc học — `v8_shuffle`

**Giữ lại:** dữ liệu, mô hình, decoder, tách và duyệt giống V8. **Thay đổi:** xáo thứ tự frame trong từng cửa sổ khi huấn luyện mạng Gamma-GWR, dùng phép xáo xác định theo seed/mẫu. Không xáo lịch sử các lượt ghi hình, không đưa frame tương lai vào đầu vào.

**Ví dụ:** chuỗi A→B→C ở đầu vào huấn luyện có thể thành C→A→B. Tần suất các quan sát giữ lại nhưng diễn biến bị phá. Khi mã hóa để dự báo và ước lượng decoder, mã hiện tại vẫn dùng chuỗi đúng thứ tự.

**Mục đích:** xem việc học thứ tự trong biểu diễn có giúp ích không. Brier: **0,36079**. Cách làm cũng tạo khác biệt phân phối thứ tự giữa học mạng và sử dụng mạng; do đó phải hiểu đây là phép thử cụ thể, không phải chứng minh hoàn toàn rằng mọi lợi ích đến riêng từ thông tin thời gian. Chênh lệch với V8 có khoảng bất định qua 0.

## Bảng đối chiếu phần nào được cập nhật

| Phương pháp | Cập nhật biểu diễn | Cập nhật decoder | Thêm/tách trạng thái | Chờ năm lượt tương lai để duyệt | Dùng anchor để chặn cập nhật |
|---|---|---|---|---|---|
| Online LDA thích nghi | Chủ đề cập nhật dần | Có | Không thêm topic trong bản này | Không | Không |
| Decoder-only | Không | Có | Không | Không | Không |
| V8 cố định | Không | Không | Không | Không | Không |
| V8 đầy đủ | Prototype/cạnh | Có | Đề xuất tách | Có | Có |
| V7 học lại | Học lại đồ thị/cụm | Có | Phân cụm lại, K cố định 11 | Không | Không |
| Gamma-GWR thông thường | Prototype/cạnh | Có | Tăng nút theo quy tắc GWR | Không | Không |
| V8 không tách | Prototype/cạnh | Có | Không đề xuất tách | Có | Có |
| V8 bỏ guard | Prototype/cạnh | Có | Đề xuất tách | Có | Không |
| V8 xáo thứ tự | Prototype/cạnh, học với chuỗi xáo | Có | Đề xuất tách | Có | Có |

PCA của họ Gamma-GWR/V8 giữ cố định sau khởi tạo, kể cả ở bản đầy đủ. Điều này khác PCA+k-means học lại.

## Cách đọc kết quả mà không nhầm kết luận

**Brier** đo sai số xác suất vùng tương lai, thấp hơn tốt hơn. Điểm được trung bình trong lượt ghi hình rồi qua các lượt, sau đó tổng hợp năm seed. Không so trực tiếp Brier với V-measure phân cụm.

- V8 đầy đủ so với V8 cố định: kiểm tra tổng lợi ích học tiếp, gồm nhiều thành phần.
- V8 đầy đủ so với decoder-only: kiểm tra liệu hệ thống phức tạp có hơn việc cập nhật bảng dự báo; còn khác chính sách duyệt.
- V8 đầy đủ so với no-split: kiểm tra phép tách sát hơn, dù các quyết định và mô hình về sau có thể diễn biến khác nhau.
- V8 đầy đủ so với Gamma-GWR: đối chiếu với cách học biểu diễn tăng dần đã công bố.
- V8 đầy đủ so với online LDA và V7-refit: đối chiếu các hướng biểu diễn/cập nhật khác, với những khác biệt tài nguyên đã công khai.

Kết quả hiện tại: V8 học tiếp tốt hơn V8 cố định nhưng chưa vượt các đối chứng mạnh. Chưa thể nói V8 cải tiến LDA hoặc đã chứng minh một phương pháp mới hiệu quả hơn. Một biến thể mang tên “đầy đủ” hoàn toàn có thể kém biến thể đơn giản hơn.

Nguồn kiểm tra: [mã các mô hình](D:/KLTN/v8_predictive_structure/models.py), [mã điều phối cập nhật](D:/KLTN/v8_predictive_structure/runner.py), [cấu hình đã khóa](D:/KLTN/v8_predictive_structure/protocol.json), [bảng kết quả thực đo](D:/KLTN/v8_predictive_structure/outputs/v2/evaluation.json), [hồ sơ phương pháp gốc đã chọn](D:/KLTN/duckworth_reproduction/source_manifest.json).
