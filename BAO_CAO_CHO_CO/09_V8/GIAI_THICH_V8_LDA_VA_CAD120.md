# Giải thích V8, đối chiếu LDA và điều tra nguồn CAD-120

Ngày cập nhật: 12/10/2026. Tài liệu giải thích **mã V8 v2 đã chạy**, kèm kiểm tra nguồn CAD-120 mới. Không có benchmark V8 mới trong lần cập nhật này. Các ví dụ giả định được ghi rõ; những mục ghi “thực đo” được lấy từ dữ liệu và nhật ký đã lưu.

## 1. Những kết luận cần nắm trước

1. **V8 là một hệ thống khác lõi LDA**, không phải chỉ sửa vài tham số của LDA. Nó thay mô hình chủ đề bằng các mẫu đại diện có ngữ cảnh thời gian của Gamma-GWR, thêm bộ dự báo vùng tương tác và cơ chế duyệt cập nhật cấu trúc.
2. **Online LDA đã có trước V8.** Duckworth đã nghiên cứu cập nhật mô hình theo dữ liệu mới trong chương 7. Gamma-GWR, trạng thái dự báo và replay cũng có nghiên cứu trước. Phần đề xuất của V8 là cách kết hợp một lần tách trạng thái với kiểm chứng dự báo trên dữ liệu đến sau và kiểm tra kiến thức cũ.
3. **V8 đã chạy nhưng chưa chứng minh được cải tiến đáng thuyết phục.** Nó giảm lỗi 2,19% so với bản V8 cố định, chưa đạt mục tiêu 5%; vẫn kém V7 học lại và kém phương án chỉ cập nhật bộ giải mã.
4. **CAD-120 chưa có kết quả thực nghiệm.** Các máy chủ cũ trong liên kết tác giả không phân giải được DNS; các đường dẫn thay thế đã kiểm tra trả về 404. Kho mã tác giả tải được, nhưng các gói dữ liệu gốc cần thiết chưa tải được. Chưa có căn cứ nói dữ liệu bị hỏng hoặc đã biến mất vĩnh viễn.

Nguồn số liệu V8: [evaluation.json](D:/KLTN/v8_predictive_structure/outputs/v2/evaluation.json). Báo cáo benchmark đầy đủ: [BAO_CAO_V8.md](D:/KLTN/BAO_CAO_CHO_CO/09_V8/BAO_CAO_V8.md).

## 2. CAD-120 đang mắc ở đâu?

### 2.1. Đã tìm đúng nguồn tác giả

Trang dự án của Ashutosh Saxena có liên kết tới CAD-60/CAD-120. Kho `human_activity_labeling` của Hema Koppula cũng trỏ tới trang dự án Cornell. Kho `human_activity_anticipation` còn ghi rõ hai tên tệp tải cho Subject 1:

- `Subject1_rgbd_rawtext.tar.gz`: dữ liệu RGB-D dạng văn bản, liên kết trên `web3.cs.cornell.edu`.
- `Subject1_annotations.tar.gz`: gói chú giải và các tệp liên quan, liên kết trên `pr.cs.cornell.edu`.

Đây là các liên kết có trong mã tác giả; không phải tên tệp tự đoán. Nguồn: [trang Saxena](https://cs.stanford.edu/~asaxena/projects-page.html), [mã labeling](https://github.com/hemakoppula/human_activity_labeling), [mã anticipation và hướng dẫn tải](https://github.com/hemakoppula/human_activity_anticipation).

### 2.2. Kết quả kiểm tra lại ngày 12/10/2026

| Đường truy cập | Quan sát thực tế | Ý nghĩa được phép kết luận |
|---|---|---|
| `pr.cs.cornell.edu/humanactivities/data.php`, HTTP và HTTPS | Không phân giải được tên miền; curl mã lỗi 6 | Chưa kết nối tới máy chủ dữ liệu được |
| `web3.cs.cornell.edu/pr/CAD-120/data/Subject1_rgbd_rawtext.tar.gz`, HTTP và HTTPS | Không phân giải được tên miền | Liên kết tải trực tiếp của tác giả cũng chưa dùng được |
| Tra DNS công cộng cho cả `pr.cs.cornell.edu` và `web3.cs.cornell.edu` | Google DNS trả `Status=3`, tức NXDOMAIN | Lỗi không chỉ xuất hiện ở bộ phân giải DNS trên máy đang làm việc; tại lúc kiểm tra, dịch vụ công cộng cũng báo tên miền không tồn tại |
| Liên kết HTTP `www.cs.cornell.edu/~asaxena/humanactivities/data.php` từ trang tác giả | Chuyển sang HTTPS rồi trả 404 | Đổi HTTP/HTTPS không giải quyết đường dẫn này |
| `www.cs.cornell.edu/~hema/CAD120/` | 404, xác thực TLS qua Windows thành công | Lỗi chứng chỉ từng gặp không phải trở ngại duy nhất; lần kiểm tra này máy chủ báo không có tài nguyên ở đường dẫn đó |
| Trang chính `www.cs.cornell.edu` | 200 | Không phải toàn bộ Cornell không truy cập được |
| Trang dự án Saxena trên Stanford; README tác giả trên GitHub | 200 | Vẫn đọc được bằng chứng nguồn gốc và hướng dẫn |
| Hai đường dẫn thử trên máy chủ `www.cs.cornell.edu`, giữ cấu trúc thư mục cũ | 404 | Các phép thử chuyển máy chủ này thất bại; chúng là đường thử suy luận, không phải liên kết mới được tác giả xác nhận |
| Tra bản lưu Internet Archive cho trang tải và gói annotations | 429, giới hạn yêu cầu | Chưa xác định được bản lưu có tồn tại hay không; không được diễn giải 429 thành “không có bản lưu” |

DNS giống “danh bạ” chuyển tên máy chủ thành địa chỉ mạng. Không tra được tên thì chưa tới bước tải tệp. HTTP 404 nghĩa là đã tới máy chủ nhưng tài nguyên ở đường dẫn đó không được tìm thấy. TLS là bước kiểm tra chứng chỉ của kết nối HTTPS. Ba loại lỗi này khác nhau.

Những lần trước Python có báo lỗi chứng chỉ và một đường truy cập từng trả 421. Lần kiểm tra mới dùng curl với kho chứng chỉ Windows, **không tắt kiểm tra chứng chỉ**, đã tới được máy chủ `www` và nhận 404. Vì thế, không nên tiếp tục mô tả tình trạng hiện tại đơn thuần là “lỗi SSL”. Chưa có đủ chứng cứ để xác định nguyên nhân phía quản trị của lỗi 421 trước đó.

Nhật ký có URL, trạng thái, chuyển hướng, thời điểm có múi giờ, headers và mã băm các phản hồi: [diagnostics.json](D:/KLTN/v8_predictive_structure/cad120_investigation_20261012/diagnostics.json). Script chạy lại: [cad120_followup_20261012.py](D:/KLTN/v8_predictive_structure/cad120_followup_20261012.py).

### 2.3. Đã tải được gì, còn thiếu gì?

Đã tải được kho mã `human_activity_labeling`, commit `1a6cfa5c2dddf91a06fce02aeee6a65bf9f28553`, gồm 239 tệp được Git theo dõi. Đối chiếu cây tệp không thấy các gói dữ liệu Subject cần thiết. Lần kiểm tra API GitHub bị giới hạn yêu cầu 403; tải kho mã công khai bằng Git thành công. Lỗi API đó không phải nguyên nhân khiến các archive Cornell không tải được.

**Tải được mã không đồng nghĩa tải được dataset.** Hiện số gói dữ liệu CAD-120 gốc tải và xác minh trong nghiên cứu này vẫn là 0; số lượt benchmark CAD-120 vẫn là 0.

README phần tạo đặc trưng của tác giả mô tả: dùng RGB-D, skeleton và phép biến đổi tọa độ; với vật thể, lấy các điểm trong bounding box ảnh rồi xử lý point cloud. Vì vậy, một hình chữ nhật 2D tự nó chưa cung cấp vị trí vật thể 3D. Chưa thể lấy khoảng cách pixel rồi áp ngưỡng 0,5 mét của Leeds. [Hướng dẫn hình học của tác giả](https://github.com/hemakoppula/human_activity_labeling/blob/master/feature_generation/README).

Muốn kiểm chứng ngoài trên CAD-120 còn cần:

1. Có archive từ tác giả, kho lưu trữ truy nguyên được về tác giả, hoặc bản sao có căn cứ đối chiếu nguồn gốc.
2. Kiểm tra tải đủ, giải nén được, số người/lượt ghi hình, skeleton, object tracks, frame index và các phép biến đổi tọa độ. Tính SHA-256 để nhận diện chính xác bản đã dùng.
3. Viết bộ chuyển đổi hình học đúng định dạng CAD-120; lựa chọn rõ dữ liệu theo dõi vật thể tự động hay được cung cấp bằng chú giải. Không đưa nhãn hành vi/affordance vào học V8.
4. Chạy bốn lượt giữ riêng một người, giữ cấu hình đã khóa từ Leeds, báo cáo riêng.

**SHA-256 là dấu vân tay tệp, không tự chứng minh tính chính chủ.** Tính mã băm của một bản đóng gói bất kỳ chỉ giúp nhận diện bản đó; cần thêm chuỗi nguồn gốc hoặc mã băm đối chiếu đáng tin cậy.

Kết luận điều tra có giới hạn: các đường gốc đã tìm được hiện không dùng được trong những phép kiểm tra trên; chưa tìm được archive thay thế đáp ứng điều kiện xác minh. Không có cơ sở nói CAD-120 không còn tồn tại ở mọi nơi. Bước thực tế tiếp theo là lấy đường lưu trữ mới/bản gốc từ nhóm tác giả hoặc người giữ dữ liệu kèm bằng chứng nguồn. Chưa liên hệ hay gửi thư cho ai.

## 3. “LDA gốc” ở đây có ba nghĩa cần tách rõ

**LDA — Latent Dirichlet Allocation**, có thể hiểu là mô hình phân bổ chủ đề ẩn với phân phối Dirichlet. Đây không phải Linear Discriminant Analysis, một phương pháp khác cũng viết tắt là LDA.

| Tầng so sánh | Nội dung |
|---|---|
| LDA của Blei, Ng, Jordan 2003 | Mô hình xác suất về các chủ đề ẩn trong tập dữ liệu rời rạc; bài gốc có suy luận xấp xỉ bằng phương pháp biến phân |
| LDA trong luận án Duckworth 2017 | Chuyển quan sát người–vật thể thành các “từ” graphlet, dùng hỗn hợp chủ đề để biểu diễn hành vi; các phần luận án dùng Gibbs hoặc online VB |
| Online LDA chạy trong benchmark V8 | Bản thích nghi được viết và chạy lại trên dữ liệu/đầu ra dự báo chung; có khác biệt công khai với toàn bộ thí nghiệm Duckworth |

Nguồn nền tảng: [Blei, Ng, Jordan 2003](https://jmlr.org/papers/v3/blei03a.html), [Hoffman, Blei, Bach 2010](https://www.cs.columbia.edu/~blei/papers/HoffmanBleiBach2010d.pdf), [luận án Duckworth, đặc biệt chương 5 và 7](https://etheses.whiterose.ac.uk/18850/1/final_thesis_PDuckworth2017.pdf).

## 4. Hiểu LDA bằng một ví dụ nhỏ

### 4.1. Từ tài liệu văn bản sang clip hành vi

Trong văn bản, LDA dùng từ xuất hiện trong tài liệu để suy ra các chủ đề ẩn. Trong pipeline hành vi Duckworth, có thể liên hệ như sau:

| Văn bản | Bài toán hành vi |
|---|---|
| Một tài liệu | Một đoạn quan sát/clip |
| Một từ trong từ điển | Một mã graphlet quan hệ |
| Số lần xuất hiện từ | Histogram đếm các mã graphlet |
| Chủ đề ẩn | Một mẫu thống kê hành vi tìm được |
| Hỗn hợp chủ đề của tài liệu | Tỷ lệ các chủ đề mô tả clip |

**Graphlet** là một cấu trúc đồ thị nhỏ biểu diễn quan hệ. Ở đây, các quan hệ định tính giữa người, vật thể và diễn biến thời gian được mã hóa thành mẫu nhỏ, sau đó đếm số lần xuất hiện. Các tên dễ đọc dưới đây chỉ là minh họa, không phải mã graphlet thật:

- `w1`: tay gần vùng A;
- `w2`: tay chuyển từ xa sang gần vùng B;
- `w3`: một quan hệ tư thế xuất hiện trong lúc ở gần vùng A.

Giả sử một clip có histogram `[8, 1, 5]`. LDA có thể biểu diễn nó bằng hỗn hợp `[0,8; 0,2]` trên hai chủ đề. Điều đó có nghĩa clip mang nhiều mẫu thống kê của chủ đề 1 hơn chủ đề 2. **Các số này hoàn toàn giả định để giải thích.** Mô hình không được cho trước tên “pha trà” của chủ đề 1.

### 4.2. Các ký hiệu thường gặp

Trong cách ký hiệu dùng để giải thích baseline đang triển khai:

- `K`: số chủ đề, ví dụ 12 trong online LDA của benchmark.
- `V`: số từ/mã graphlet trong vốn từ.
- `θ_d` (theta): vector tỷ lệ chủ đề của clip `d`; các phần tử không âm, cộng lại bằng 1.
- `Φ_k` (phi): phân phối các từ của chủ đề `k`; cho biết chủ đề đó thường đi với graphlet nào.
- `z`: chủ đề ẩn gắn với một lần xuất hiện của từ; “ẩn” vì dữ liệu không cho sẵn.
- `α` (alpha): tham số prior cho hỗn hợp chủ đề. Với prior đối xứng, alpha nhỏ hơn 1 thiên về hỗn hợp tập trung vào ít chủ đề; alpha lớn hơn 1 thiên về hỗn hợp đều hơn. Đây là xu hướng của prior, không phải quy tắc buộc dữ liệu phải theo.
- `η` (eta): prior cho phân phối từ trong chủ đề. Luận án thường dùng `β` cho vai trò tương ứng. Ký hiệu beta trong các bài không luôn có cùng nghĩa; beta của Gamma-GWR lại là tham số ngữ cảnh, không phải prior LDA.

**Phân phối Dirichlet** là một phân phối trên các vector xác suất. Ví dụ, mỗi lần lấy một vector ba thành phần sẽ được các tỷ lệ như `[0,7; 0,2; 0,1]`. Prior là giả định thống kê trước khi xét dữ liệu; posterior là phân phối sau khi cập nhật bằng dữ liệu. Prior không phải nhãn hành vi.

Một cách đọc trực giác của mô hình: clip chọn một hỗn hợp chủ đề; mỗi lần xuất hiện từ chọn một chủ đề theo hỗn hợp đó, rồi chọn từ theo phân phối của chủ đề. Khi học, thuật toán suy luận ngược từ các từ đã quan sát để ước lượng hỗn hợp và chủ đề.

### 4.3. Gibbs, VB và “online” khác nhau ở đâu?

**Gibbs sampling** là phương pháp lấy mẫu lặp để xấp xỉ các biến ẩn. **Variational Bayes — VB**, hay suy luận biến phân, thay bằng việc tối ưu một họ phân phối xấp xỉ. Chúng là cách suy luận cho mô hình, không phải tên hai loại hành vi. Không nên gọi Gibbs là định nghĩa bắt buộc của “LDA gốc”: bài LDA 2003 đã trình bày suy luận biến phân.

**Batch** thường học trên một khối dữ liệu đã tập hợp. **Online/minibatch** cập nhật khi có một nhóm quan sát mới. “Online” trong nghĩa này không yêu cầu kết nối Internet.

Trong mã `OnlineVB` của benchmark, thống kê mới được trộn vào tham số chủ đề theo dạng:

`λ_mới = (1 − ρ) λ_cũ + ρ × thống_kê_ước_lượng_từ_batch_mới`.

`λ` là tham số biến phân cho chủ đề; `ρ = (2 + t)^−0,7` là tốc độ cập nhật ở lần `t`. Tốc độ nhỏ nghĩa là mỗi batch mới làm mô hình thay đổi ít hơn. Minibatch đang dùng là 5 clip mới đủ điều kiện. Mã thực: [OnlineVB](D:/KLTN/v8_predictive_structure/models.py:48).

### 4.4. Không nên nói LDA của Duckworth “không biết thời gian” một cách tuyệt đối

Histogram làm mất thứ tự toàn cục giữa các lần xuất hiện mã. Nhưng **bản thân graphlet của Duckworth đã chứa quan hệ thời gian cục bộ**. Vì vậy, hai chuỗi hành vi khác thứ tự không nhất thiết tạo ra cùng histogram graphlet.

Ví dụ giả định với các ký hiệu đã có sẵn: `A→B→A→C` và `A→C→A→B` đều có đếm đơn `[A:2, B:1, C:1]`, nhưng lịch sử ngay trước C khác nhau. Ví dụ này minh họa giới hạn của việc đếm ký hiệu; nó không chứng minh hai video thật có graphlet giống hệt nhau. V8 giữ thứ tự trong 16 bước gần nhất, còn chưa giữ trí nhớ liên tục vô hạn của cả video.

## 5. Duckworth đã học tăng dần như thế nào, baseline hiện tại khác gì?

Chương 7.2, trang in 147–150, đã mô tả cập nhật chủ đề bằng online VB, bổ sung từ mới, dùng minibatch và điều chỉnh số chủ đề. Do đó V8 không thể lấy riêng khả năng “học khi dữ liệu mới đến” làm tính mới.

| Nội dung | Thí nghiệm tăng dần trong luận án | Bản chạy lại trong V8 v2 |
|---|---|---|
| Vật thể tham chiếu | 12 vật thể SOMa | 14 tâm cụm vật thể tự động từ dữ liệu gốc đang có |
| Khởi tạo | Gibbs trên ngày đầu, rồi VB | Online VB trên phần dữ liệu ban đầu được phép, có loại audit/anchor |
| Số chủ đề | Bắt đầu 12, có tăng/loại chủ đề | Cố định `K=12` |
| Vốn từ | Có bổ sung từ mới | Vốn từ ban đầu cố định, chọn từ có `df≥6` |
| Prior của phần VB | Alpha 1,5; beta 0,65 | Alpha 1,5; eta 0,65 |
| Câu hỏi đánh giá | Chủ đề có phù hợp nhóm hành vi không? | Biểu diễn có giúp dự báo vùng hình học sắp tới không? |
| Đầu ra chấm chính | Thước đo phân cụm | Brier dự báo trên cùng cohort với V8 |

`df` là số clip chứa một từ. `df≥6` nghĩa là một mã phải xuất hiện ở ít nhất sáu clip học để vào vốn từ ban đầu. `K=12` không phải tuyên bố dataset thực sự có 12 lớp hành vi.

Có một hạn chế khác trong adapter dự báo: LDA suy ra một **hỗn hợp** chủ đề, nhưng mã benchmark lấy chủ đề có xác suất lớn nhất làm mã trạng thái cho decoder. Cách này thuận tiện dùng decoder thống nhất, đồng thời làm mất phần mềm của hỗn hợp. Vì vậy, kết quả chỉ kiểm tra bản thích nghi đã mô tả, không phải năng lực tốt nhất có thể đạt của mọi cách dùng LDA.

Giao thức không lấy điểm V-measure trong luận án thay cho số đo chạy lại. Các chi tiết và khác biệt đã được lưu trong [PRIOR_ART.md](D:/KLTN/v8_predictive_structure/PRIOR_ART.md). Từ khóa “reproduction” cần đi cùng mức độ tái lập: ở đây là **đối chứng thích nghi**, không trùng mọi điều kiện công bố.

## 6. V8 nhận dữ liệu gì và dự báo chính xác điều gì?

### 6.1. Đầu vào

V8 dùng skeleton và vị trí/góc quay robot được cung cấp trong Leeds, cùng 14 tâm vật thể. Skeleton là tập tọa độ khớp cơ thể như tay, vai, thân, gối; pose là cấu hình tư thế từ các tọa độ đó. Đây chưa phải hệ thống tự học toàn bộ từ pixel video thô.

Vị trí bàn tay trong hệ tọa độ camera được đổi sang hệ tọa độ bản đồ bằng pose robot. Không đổi đúng hệ tọa độ thì khoảng cách tay–vật thể không có ý nghĩa.

### 6.2. Vùng tương tác là một mục tiêu hình học tự tạo

Ở mỗi frame hợp lệ, mã tìm tâm vật thể gần nhất xét cả hai tay. Nếu khoảng cách gần nhất không quá 0,5 m thì gán vùng của vật thể đó. Nếu cả hai tay hợp lệ nhưng đều xa mọi tâm quá 0,5 m, gán `none`. Nếu thiếu điều kiện hữu hạn/độ sâu dương của một trong hai tay, gán `unknown`.

- `none`: đã quan sát được, nhưng không gần vùng vật thể nào theo quy tắc hiện tại.
- `unknown`: chưa xác định được mục tiêu; loại khỏi chấm điểm, không tính là dự báo đúng.

**Gần tâm vật thể không đồng nghĩa đã cầm, sử dụng hoặc có ý định sử dụng vật thể.** Đây là mục tiêu thay thế có thể đo tự động, cần ghi rõ khi nói về giá trị cho robot. Không có nhãn affordance như “có thể rót”, “có thể mở” tham gia mục tiêu này.

Trong toàn bộ 67.486 frame Leeds đã kiểm tra có 0 frame `unknown` theo tiêu chí trên và 33.667 frame `none`. Điều này không chứng minh skeleton hoàn hảo; nó chỉ bác bỏ việc quy ngay lỗi cho tay mất độ sâu theo phép kiểm tra đã dùng.

### 6.3. Dự báo tương lai là phân phối vùng, không phải tên hành động

Đầu vào tại một mốc gồm 16 quan sát gần nhất. Đầu ra là 15 xác suất: 14 vùng vật thể và `none`, cho khoảng 16 quan sát tiếp theo; 32 bước là đánh giá bổ sung.

Giả sử — **minh họa, không phải dữ liệu thật** — 16 frame tương lai có 12 frame ở A và 4 ở B. Mục tiêu là `[0,75; 0,25; 0; ...]`. Có thể hiểu dự báo là xác suất vùng của một frame được chọn đều trong khoảng tương lai.

Nó không nói “sau đúng 16 bước người sẽ ở A”; cũng không dự báo đầy đủ thứ tự A rồi B. Việc gọi tắt là “vùng tiếp theo” phải đi kèm định nghĩa này, vì hiện tại mục tiêu vẫn là tần suất trong một khoảng.

Timestamp số thực của Leeds có bước không tăng chưa giải thích được, nên 16 bước không được tự đổi thành 16/30 giây. `Prefix 25%` nghĩa là dự báo khi đã quan sát một phần tư clip; phép đo này giả định đã biết ranh giới/độ dài clip.

Mã nguồn tạo đặc trưng và mục tiêu: [data.py](D:/KLTN/v8_predictive_structure/data.py:15).

## 7. V8 biểu diễn lịch sử ra sao?

### 7.1. QSR và tư thế

**QSR — Qualitative Spatial Relations** là các quan hệ không gian định tính. Thay vì chỉ đưa một khoảng cách chính xác như 0,37 m, có thể đưa loại quan hệ “gần”.

Trong mã V8:

- **QDC — Qualitative Distance Calculus:** khoảng cách tay–tâm vật thể được chia bởi các ngưỡng 0,25; 0,5; 1 m, cùng một loại không biết.
- Biến thiên khoảng cách được chia bởi −0,1 và +0,1 giữa hai bước quan sát: tiến gần, thay đổi nhỏ, ra xa; thêm loại không biết. Đây là mô tả lấy cảm hứng từ **QTC — Qualitative Trajectory Calculus**, không phải tái lập đầy đủ QTC-B. Nó cũng không phải tốc độ m/s vì chưa chuẩn hóa bằng thời gian thật.
- Tọa độ hai tay, hai vai, hai gối được biểu diễn tương đối so với thân và chia theo độ rộng vai. Cách này giảm ảnh hưởng của vị trí tuyệt đối và kích thước cơ thể.
- **One-hot:** mã loại thành vector chỉ có một phần tử bằng 1; ví dụ bốn loại thì loại thứ hai là `[0,1,0,0]`.

Tổng đầu vào mỗi frame là 272 thành phần: 140 cho QDC, 112 cho biến thiên, 18 cho tư thế và 2 cờ hợp lệ. Các khối được chia tỷ lệ trước khi ghép.

### 7.2. Lọc nhân quả và PCA

**Lọc trung vị nhân quả** chỉ dùng tối đa năm quan sát đã đến để giảm nhiễu. Ví dụ giá trị `[2,3,100]` có trung vị 3, ít bị kéo bởi giá trị lớn bất thường. Đây là ví dụ toán học; mã dùng cửa sổ tối đa năm và xử lý từng tọa độ. Nó không nhìn frame phía sau mốc dự báo.

**PCA — Principal Component Analysis** tìm các trục tuyến tính giữ nhiều biến thiên của dữ liệu. Ở V8, PCA giảm từ 272 xuống 32 thành phần, học trên phần dữ liệu ban đầu cho phép rồi giữ cố định. PCA không biết trục nào là “pha trà”; nó cũng không bảo đảm giữ mọi thông tin hữu ích cho dự báo.

### 7.3. Gamma-GWR: các mẫu đại diện có ngữ cảnh

**GWR — Growing When Required** là mạng có thể bổ sung nút khi cần biểu diễn dữ liệu mới. Mỗi nút giữ một **prototype**, tức mẫu vector đại diện. Gamma-GWR bổ sung các mô tả ngữ cảnh để việc chọn nút có xét diễn biến gần đây. Nền tảng này được kế thừa từ [Parisi và cộng sự 2017](https://www2.informatik.uni-hamburg.de/wtm/publications/2017/PTWW17/1-s2.0-S0893608017302034-main.pdf).

Trong V8, một prototype có phần hiện tại và hai phần ngữ cảnh. Mỗi bước so sánh đầu vào/ngữ cảnh với các prototype, chọn nút có tổng khoảng cách bình phương nhỏ nhất. Ba phần được gán trọng số giảm dần. Ngữ cảnh được cập nhật từ prototype thắng ở bước trước, với hệ số beta 0,5.

**Habituation** là mức thích nghi khi một nút được kích hoạt nhiều lần: nút đã quen dữ liệu sẽ bớt thay đổi mạnh. Các cạnh nối nút ghi lại quan hệ láng giềng của mạng; tuổi cạnh tăng khi không được củng cố, cạnh quá cũ bị bỏ.

Khởi tạo được giới hạn tối đa 64 nút, sau đó tối đa 128. “Trạng thái 11” chỉ là mã của một nút đại diện, không phải “hành vi số 11”. Một hành vi dài có thể đi qua nhiều trạng thái; một trạng thái có thể xuất hiện trong nhiều hành vi.

Mã dùng phần không giám sát của Gamma-GWR và một adapter QSR/PCA; không tái lập đầy đủ kiến trúc thị giác phân tầng hay nhánh gắn nhãn trong bài Parisi. Ngữ cảnh đặt lại đầu mỗi cửa sổ 16 bước. Mã lõi: [GammaGWR](D:/KLTN/v8_predictive_structure/models.py:80).

## 8. Từ trạng thái sang dự báo: bộ giải mã chung

**Decoder — bộ giải mã dự báo** ở đây là các bảng thống kê, không phải mạng sinh ảnh. Nó học phân phối vùng tương lai từ các cửa sổ đã hoàn tất.

Ba mức thông tin được dùng:

1. Phân phối vùng phổ biến trên toàn bộ bộ nhớ học.
2. Phân phối có điều kiện theo vùng hiện tại, thời gian đã ở vùng và độ dài khoảng dự báo — đối chứng Markov có xét thời gian lưu lại.
3. Phân phối có thêm trạng thái Gamma-GWR/V8.

**Markov** ở đây nghĩa là dùng mô tả hiện tại rút gọn để dự báo. Thời gian lưu lại được chia thành ≤4, 5–16, hoặc >16 bước. Vì có thời gian lưu lại, đây không chỉ là bảng chuyển vùng bậc một thông thường.

Khi một ô thống kê có ít mẫu, **smoothing — làm trơn xác suất** kéo phân phối về mức tổng quát hơn. Mã thực dùng:

`p_trạng_thái = (C_trạng_thái + 10 × p_Markov) / (N_trạng_thái + 10)`.

`C` là vector cộng các tần suất mục tiêu của những cửa sổ trong ô đó; `N` là tổng của vector này. Mỗi cửa sổ đóng góp tổng trọng lượng 1. Vì vậy không nên đọc C như số frame thô. Markov cũng được làm trơn với phân phối toàn cục; phân phối toàn cục có thêm một đơn vị tổng khối lượng prior đều.

**Ví dụ giả định với ba vùng:** `C=[6,1,1]`, `N=8`, `p_Markov=[0,4;0,4;0,2]`. Kết quả là `[10/18;5/18;3/18]`, tức khoảng `[0,556;0,278;0,167]`. Nếu chưa có thống kê cho trạng thái đó, dự báo rơi về Markov. Con số 10 là mức làm trơn đã khóa, không phải xác suất 10%.

Mọi biến thể Gamma-GWR/V8 dùng cùng loại decoder để so sánh có ý nghĩa hơn. Các adapter V7/PCA/LDA cũng được nối vào decoder này. Mã: [Decoder](D:/KLTN/v8_predictive_structure/models.py:29).

## 9. Phần V8 đề xuất thêm: tạo ứng viên và duyệt thay đổi

### 9.1. “Tự cải tiến cấu trúc” nghĩa là gì trong mã đã chạy?

Sau mỗi năm lượt ghi hình mới đủ điều kiện, hệ thống tạo bản sao của mô hình hiện hành làm **ứng viên**. Dữ liệu được cập nhật chỉ sau khi đã dự báo xong cả lượt ghi hình.

- Bộ nhớ học giữ tối đa 2.048 cửa sổ, tối đa 16 cửa sổ mỗi lượt. Việc chọn dùng mã băm xác định, giúp chạy lại được.
- Mỗi đợt có tối đa 80 cửa sổ mới và tối đa 128 cửa sổ replay dùng để cập nhật prototype. **Replay** là học lại một phần trải nghiệm cũ; không phải lưu vô hạn dữ liệu.
- Decoder được ước lượng lại từ bộ nhớ học.
- Mỗi ứng viên chỉ được đề xuất tối đa một lần tách đôi.

### 9.2. Đề xuất tách đôi

Mã tìm các trạng thái có ít nhất 20 cửa sổ thuộc ít nhất ba lượt ghi hình. Trong số đủ điều kiện, nó chọn trạng thái có Brier trung bình trên bộ nhớ cao nhất. Đây là xếp hạng lỗi tương đối, **không có một ngưỡng “lỗi cao” tuyệt đối riêng**.

Lấy các vector ngữ cảnh đã quan sát của trạng thái đó, dùng **k-means với k=2** để chia thành hai nhóm. k-means tìm hai tâm để các điểm trong mỗi nhóm gần tâm của mình. Mỗi nhóm con phải có ít nhất năm mẫu. Hai tâm thay thế prototype cha và tạo thêm một prototype; decoder được ước lượng lại.

Tương lai được dùng để tính lỗi và đánh giá ứng viên, không được ghép vào đặc trưng suy luận. Nhưng cần nói đúng mức độ: **mã hiện tại chia hai nhóm theo khoảng cách ngữ cảnh**, chưa tối ưu trực tiếp khoảng cách giữa hai phân phối tương lai. Nó cũng chưa xây một cây định tuyến quá khứ ổn định độc lập với mạng prototype.

Ví dụ giả định: hai lịch sử cùng kết thúc với tay gần bồn rửa, nhưng một lịch sử vừa đi qua khu pha chế, lịch sử kia vừa đi qua chỗ xếp bát. Có thể tách nếu hai nhóm giúp dự báo tương lai tốt hơn. “Bồn rửa”, “khu pha chế” chỉ là diễn giải minh họa; không phải tên các `object_*` đã được xác minh trong Leeds.

Mã thực: [GWRModel.propose_split](D:/KLTN/v8_predictive_structure/models.py:169).

### 9.3. Vì sao phải chờ năm lượt ghi hình tiếp theo?

Nếu đánh giá một lần tách trên chính dữ liệu dùng để tạo nó, mô hình có thể chỉ khớp dữ liệu cũ. V8 cho ứng viên và mô hình đang dùng cùng dự báo các lượt tiếp theo; hai mô hình chưa được học các lượt đó trước khi dự báo.

Ví dụ dòng thời gian — các số thứ tự dưới đây là minh họa:

`Hoàn tất lượt 1–5 → tạo ứng viên → cả hai dự báo lượt 6–10 → chấm và duyệt → mô hình được duyệt dùng từ lượt 11`.

Ứng viên không được huấn luyện thêm trong khoảng duyệt. Các clip chung một lượt ghi hình luôn ở cùng phía của phép kiểm tra. Nếu có lượt chỉ đủ mẫu prefix nhưng không có mẫu chính, năm lượt đi qua chưa chắc có năm lượt chấm Brier chính; mã yêu cầu đủ năm lượt có điểm chính.

Điều kiện chấp nhận:

`Brier_hiện_hành − Brier_ứng_viên ≥ 0,005`

và

`Brier_anchor_ứng_viên − Brier_anchor_hiện_hành ≤ 0,01`.

Đây là ngưỡng chênh lệch Brier **tuyệt đối**. Mục tiêu giảm 5% toàn benchmark là điều kiện nghiên cứu khác, tính **tương đối**. Ví dụ Brier 0,4 giảm 0,005 chỉ là giảm tương đối 1,25%, chưa phải 5%.

**Anchor** là bộ nhớ kiểm soát cũ dành riêng để duyệt ứng viên, không dùng cập nhật trọng số. Giới hạn đặt ra 256 cửa sổ; dữ liệu đủ điều kiện thực tế có 226. **Audit** là tập kiểm tra quên cuối cùng độc lập, không dùng để học, chọn cấu hình hay duyệt cập nhật. Anchor có tham gia quyết định chọn mô hình nên không thể thay cho audit.

Nếu hết giới hạn trạng thái hoặc thiếu bằng chứng, mã giữ mô hình đang dùng và ghi lý do. Ứng viên còn chờ ở cuối luồng không được tự chấp nhận. Khi không có đề xuất tách hợp lệ, một ứng viên chỉ thay prototype/decoder vẫn có thể được duyệt: vì thế **số cập nhật được nhận khác số lần tách được nhận**.

### 9.4. Một lần tách được duyệt thật

Seed 101, nhật ký final:

- Trạng thái cha 1 có 50 cửa sổ; hai nhóm con có 26 và 24 cửa sổ; thêm trạng thái 62.
- Ứng viên học dữ liệu đến lượt `2016-04-07/13:19:28_428b982e-ffe8-5c3a-948d-b8b63d2c1e1d`.
- Duyệt sau dữ liệu đến lượt `2016-04-07/13:37:13_b9ae5cdb-9fcc-54b9-907d-60bfc4807cb8`.
- Brier hiện hành `0,0837818260`; ứng viên `0,0760188209`; cải thiện `0,0077630052`, vượt 0,005.
- Anchor tăng từ `0,3507567807` lên `0,3522763227`; tăng `0,0015195421`, dưới 0,01.
- Có đủ lượt chấm chính, nên được chấp nhận.

Một lần trước đó bị từ chối: Brier hiện hành `0,1248934826`, ứng viên `0,1257827270`. Ứng viên làm tệ hơn nên không được nhận dù kiểm tra anchor vẫn trong giới hạn.

Đây là bằng chứng **cơ chế duyệt đã hoạt động**. Một lần tách được nhận trên một nhóm nhỏ chưa chứng minh lợi ích trung bình trên toàn bộ luồng hoặc trên dataset khác. Nhật ký đầy đủ: [updates.json](D:/KLTN/v8_predictive_structure/outputs/v2/final/v8_101/updates.json).

## 10. Brier được tính thế nào? Một ví dụ giả định và một mẫu thật

### 10.1. Công thức đúng đang dùng

Với mỗi frame tương lai, vector đúng là one-hot `e_r`, bằng 1 tại vùng thật. Brier đa lớp là tổng `(p_j − e_r,j)²`. Sai với độ tin cậy cao sẽ bị phạt lớn hơn. Mã không chia tổng này cho số lớp; giá trị nằm trong khoảng 0–2.

Một dự báo p được dùng cho cả h frame tới. Gọi y là tần suất vùng trong h frame hợp lệ, điểm trung bình trên các frame là:

`Brier(p,y) = Σ p_j² − 2 Σ p_j y_j + 1`.

**Đây không phải chỉ `Σ(p_j − y_j)²`.** Hai đại lượng chênh nhau `1 − Σy_j²`, thể hiện việc tương lai có nhiều vùng khác nhau. Khi chấm cùng mẫu thì phần chênh này giống nhau giữa các phương pháp, nhưng không được đổi công thức khi báo điểm tuyệt đối.

Ví dụ giả định: `p=[0,5;0,3;0,2]`, tương lai có tỷ lệ `y=[0,75;0,25;0]`. Khi đó:

`Brier = 0,38 − 2×0,45 + 1 = 0,48`.

Khoảng cách bình phương trực tiếp tới y chỉ là 0,105, không phải điểm đang báo cáo. Nếu dự báo đúng phân phối y, điểm vẫn có thể dương khi các frame tương lai không cùng một vùng; đó không tự động là lỗi triển khai.

### 10.2. Dự báo thực đo: `vid12:16`, seed 101

Đây là mẫu đầu tiên trong thứ tự nhật ký thỏa điều kiện minh họa: horizon 16, cửa sổ chính, mô hình đã cập nhật ít nhất một lần, tương lai có nhiều hơn một vùng. Không chọn theo tiêu chí “đẹp nhất” và không xem nó là mẫu đại diện toàn bộ dataset.

- Mốc đã thấy: frame 16, thuộc lượt ghi hình 07/04/2016 lúc 14:01:12.
- Mô hình phiên bản 1; trạng thái 11; vùng hiện tại `object_13_13`.
- Dữ liệu huấn luyện gần nhất tới lượt 13:19:28 trước đó. Những lượt dùng để duyệt cũng đã hoàn tất trước lượt dự báo này.

| Vùng | Xác suất dự báo | Tần suất thật ở 16 frame sau |
|---|---:|---:|
| `object_13_13` | 0,7829499027 | 10/16 = 0,625 |
| `object_19_19` | 0,1386179364 | 1/16 = 0,0625 |
| `none` | 0,0519801885 | 5/16 = 0,3125 |
| 12 vùng vật thể còn lại, cộng chung | 0,0264519723 | 0 |

Mô hình tin quá nhiều rằng tay tiếp tục gần `object_13_13`, trong khi thực tế có năm frame không gần vật thể nào. Brier được tính lại trực tiếp từ 16 frame là **0,6065318352**, khớp nhật ký trong sai số số thực. Khoảng cách tới vector tần suất là 0,0987193352; phần nội tại của mục tiêu là 0,5078125; tổng bằng Brier nói trên.

Không gán tên “bồn rửa” hay “ấm nước” cho các mã vật thể này vì chưa có ánh xạ ngữ nghĩa được xác minh. Chi tiết toàn bộ 15 xác suất và 16 mã vùng: [explanation_evidence.json](D:/KLTN/v8_predictive_structure/cad120_investigation_20261012/explanation_evidence.json). Nguồn dự báo: [predictions.jsonl.gz](D:/KLTN/v8_predictive_structure/outputs/v2/final/v8_101/predictions.jsonl.gz).

## 11. V8 thay đổi gì so với LDA và V7?

| Khía cạnh | LDA trong hướng Duckworth | V7-2017 của đề tài | V8 đã triển khai |
|---|---|---|---|
| Đặc trưng chính | Histogram graphlet QSR | Graphlet, TF-IDF | Chuỗi quan hệ tay–vật thể và tư thế |
| Lõi biểu diễn | Hỗn hợp chủ đề xác suất | Đồ thị tương đồng và spectral clustering | Prototype có ngữ cảnh Gamma-GWR |
| Đơn vị trạng thái | Chủ đề giải thích clip | Cụm clip | Trạng thái trung gian của cửa sổ |
| Thông tin thời gian | Có trong graphlet cục bộ; histogram không giữ mọi thứ tự | Chủ yếu qua graphlet đã đếm | Giữ thứ tự 16 bước; ngữ cảnh đặt lại mỗi cửa sổ |
| Cập nhật | Online VB đã có ở chương 7 | Bản gốc cố định; benchmark có bản học lại | Ứng viên cập nhật prototype/decoder, đề xuất tách, chờ duyệt |
| Tiêu chuẩn chọn thay đổi | Cập nhật mô hình thống kê chủ đề | Khớp/phân cụm lại biểu diễn | Lợi ích dự báo đến sau và giới hạn suy giảm anchor |
| Kết quả chính của benchmark mới | Cần adapter dự báo chung | Cần adapter dự báo chung | Phân phối vùng tương lai |
| Chống quên được kiểm tra | Không dùng chính cơ chế duyệt V8 | Bản refit giữ lịch sử để học lại | Replay, anchor và audit độc lập; không bảo đảm toán học |

**TF-IDF** tăng trọng lượng những mã hữu ích để phân biệt clip: xuất hiện trong clip nhưng không phổ biến ở mọi clip. Trong mã có log số đếm và trọng số theo số clip chứa từ. **Spectral clustering** phân cụm dựa trên cấu trúc đồ thị tương đồng. **k-means** gom các điểm quanh các tâm. Chúng đã là phương pháp có trước, không phải thuật toán mới do V7 tạo ra.

V8 không giữ các chủ đề LDA rồi “tách topic”. Nó tách prototype trong mạng Gamma-GWR. Do đó nếu viết tên đề tài là “cải tiến LDA bằng V8” sẽ dễ gây hiểu sai; diễn đạt sát hơn là **phát triển phương pháp học trạng thái hành vi không nhãn có kiểm chứng dự báo, đối chiếu với pipeline LDA**.

## 12. Thực nghiệm đã chứng minh được gì?

### 12.1. Thiết kế đo

Đã chạy 14 phương pháp × 5 seed × 2 giai đoạn = 140 lượt. Giai đoạn chính có 2.397 cửa sổ thuộc 147 clip, 81 lượt ghi hình. Seed 101–105 là các trạng thái khởi tạo ngẫu nhiên; không phải năm dataset độc lập.

Ngày 05/04 dùng khởi tạo phần phát triển, 06/04 chọn đối chứng mạnh nhất. Không có tìm kiếm siêu tham số trong lượt benchmark này. Sau đó khởi tạo lại trên phần được phép của hai ngày, đánh giá 07, 08 và 11/04 theo thứ tự dự báo trước–học sau. 12 lượt ghi hình cũ được giữ riêng cho audit; anchor cũng tách khỏi dữ liệu học.

Điểm được lấy trung bình các cửa sổ trong từng lượt ghi hình, rồi trung bình các lượt. Cách này tránh việc một lượt rất dài lấn át toàn bộ điểm. **Bootstrap theo lượt ghi hình** là lấy mẫu lại các lượt để ước lượng khoảng bất định; ghép cặp phương pháp trên cùng lượt, lấy trung bình seed bên trong lượt trước khi lấy mẫu lại. Các cửa sổ chồng nhau không được coi là các quan sát độc lập.

Leeds đã được xem xét trong các vòng V7, nên đây là đánh giá **hồi cứu**, không phải tập kiểm tra chưa từng nhìn thấy trong toàn bộ quá trình nghiên cứu. Hiện chưa có kiểm chứng ngoài CAD-120.

### 12.2. Bảng điểm chính thực đo

Brier thấp hơn tốt hơn, trung bình năm seed:

| Phương pháp | Brier |
|---|---:|
| Giữ vùng hiện tại | 0,47299 |
| Phân phối vùng phổ biến | 0,81150 |
| Markov có thời gian lưu lại | 0,37142 |
| V7 cố định | 0,34508 |
| **V7 học lại** | **0,33989** |
| PCA + k-means | 0,34216 |
| Online LDA thích nghi | 0,34455 |
| Gamma-GWR cập nhật thông thường | 0,35022 |
| V8 cố định | 0,36702 |
| Chỉ cập nhật decoder | 0,35079 |
| V8 không tách trạng thái | 0,35820 |
| V8 bỏ kiểm tra anchor | 0,35899 |
| V8 xáo thứ tự lúc học | 0,36079 |
| **V8 đầy đủ** | **0,35899** |

V8 giảm 2,19% Brier tương đối so với V8 cố định, nhưng tăng lỗi 5,62% so với V7 học lại. So với online LDA thích nghi trong bảng này, V8 cũng chưa tốt hơn. Không thể dùng việc V7 từng thắng LDA ở một giao thức phân cụm để suy ra V8 thắng LDA ở dự báo.

Chênh lệch Brier `cố định − V8` là 0,00803, khoảng bootstrap 95% `[0,00368; 0,01273]`. Chênh lệch `V7 học lại − V8` là −0,01910, khoảng `[-0,02881; -0,00820]`. Khoảng này mô tả bất định trên các lượt Leeds hồi cứu, chưa cho phép suy rộng sang người/môi trường mới.

### 12.3. Cập nhật, quên và đóng góp cấu trúc

Tổng năm seed có **33 cập nhật được chấp nhận**, trong đó **23 lần có tách trạng thái**. Vì vậy hệ thống có thực hiện thay đổi, không phải từ chối mọi thứ rồi gọi đó là tự học.

Mức quên được định nghĩa là `Brier_audit_sau − Brier_audit_trước`. Trung bình là −0,01314, tức điểm audit cải thiện; seed xấu nhất tăng khoảng 0,000324, vẫn dưới giới hạn 0,01. Nhưng điều này không chứng minh sẽ không quên ở mọi dữ liệu tương lai.

**Ablation — loại bỏ thành phần** trả lời: bỏ một bộ phận thì điều gì thay đổi? Kết quả hiện tại gây bất lợi cho giả thuyết cải tiến cấu trúc:

- Chỉ cập nhật decoder tốt hơn V8 đầy đủ. Một phần lợi ích học thêm có thể đến từ việc cập nhật thống kê tương lai, chưa cần thay cấu trúc.
- V8 không tách có điểm trung bình nhỉnh hơn V8 đầy đủ. Chênh lệch nhỏ và khoảng bất định qua 0; chưa chứng minh tách có ích.
- Bỏ kiểm tra anchor cho kết quả giống V8 đầy đủ ở cả năm seed. Không có trường hợp nào bị loại chỉ vì điều kiện anchor trong lượt đo này, nên chưa đo được giá trị tăng thêm của guard.
- Bản xáo thứ tự kém hơn trung bình một chút, nhưng khoảng bất định của chênh lệch vẫn qua 0. Chưa nên khẳng định đã chứng minh mạnh giá trị riêng của thứ tự thời gian.

Đổi prototype đồng thời đổi cách các mẫu cũ được gán vào trạng thái, nên một lần chia tốt về hình học có thể không làm dự báo tốt hơn. Ngoài ra, điều kiện ít nhất 20 mẫu/ba lượt vẫn có thể chứa nhiều tương lai tự nhiên khác nhau. Đây là những **giải thích khả dĩ từ cấu trúc mã**, chưa phải nguyên nhân đã được chứng minh bằng thí nghiệm nhân quả riêng.

### 12.4. Giá trị cho robot chưa được chứng minh bằng một điểm phân cụm

Tỷ lệ chọn đúng vật thể khi có tương tác thực sự của V8 khoảng 57,27%; quy tắc giữ vùng hiện tại khoảng 69,42%. Khi chỉ xét chuyển sang vật thể khác vùng hiện tại, V8 khoảng 0,84%; Gamma-GWR khoảng 2,12%. Tỷ lệ chọn `none` của V8 khoảng 47,31%.

Các tỷ lệ trên được tổng hợp theo lượt ghi hình trên phần mẫu hợp lệ. Chọn `none` không được nhận điểm thành công một vật thể; tỷ lệ chọn `none` chỉ là đại diện hạn chế cho việc không đưa ra lựa chọn, chưa phải một cơ chế từ chối dựa trên độ tin cậy.

Giữ vùng hiện tại có thể tốt về lựa chọn vật thể nhưng Brier tổng thể kém hơn, vì nó đặt xác suất 1 vào vùng hiện tại và bị phạt mạnh khi tương lai đổi vùng. Hai chỉ số đo hai khía cạnh khác nhau.

Độ trễ gọi dự báo một cửa sổ V8 h16 có trung vị khoảng 1,04–1,46 ms trong phép đo riêng, chưa gồm lấy skeleton và tạo đặc trưng. Đây không phải thử nghiệm robot chạy trực tiếp ngoài đời.

### 12.5. V-measure và ARI đứng ở đâu?

**V-measure** kết hợp mức độ thuần nhất của cụm và mức độ một lớp thật được gom trọn. **ARI — Adjusted Rand Index** so sánh việc các cặp mẫu được gom chung hay tách ra, có hiệu chỉnh mức trùng hợp ngẫu nhiên. Cả hai dùng nhãn để đánh giá, không có nghĩa nhãn được dùng khi huấn luyện.

Trong thí nghiệm phân cụm clip bổ sung, V7 có V-measure khoảng 0,68146; V8 cuối khoảng 0,63180. Đây là đánh giá khám phá riêng, có dùng số cụm K=11 đã biết và thông tin toàn bộ clip; không thay thế benchmark dự báo theo thời gian. Trạng thái tức thời của V8 cũng không đồng nhất với một lớp hành vi hoàn chỉnh.

## 13. Phần nào kế thừa, phần nào có thể gọi là đề xuất?

| Thành phần | Cách ghi nhận phù hợp |
|---|---|
| QSR, graphlet và khám phá hành vi bằng LDA | Kế thừa hướng Duckworth |
| Cập nhật tăng dần | Đã có ở online LDA, không mới |
| Prototype thời gian, tăng nút, habituation | Kế thừa Gamma-GWR 2017 |
| Xây trạng thái từ khả năng dự báo tương lai | Có tiền lệ CSSR; không tuyên bố ý tưởng tổng quát là mới |
| Replay và hạn chế quên | Có nghiên cứu trước; đối chiếu cả các công trình sau 2017 khi bàn tính mới |
| Chọn trạng thái lỗi cao, tách theo ngữ cảnh, chạy ứng viên trên dữ liệu tiếp theo, duyệt kèm anchor | Cơ chế cụ thể được đề xuất và triển khai trong V8; cần chứng minh hiệu quả và đối chiếu sâu thêm |

Nguồn đối chiếu: [CSSR, Shalizi & Shalizi](https://www.bactra.org/CSSR/), [Gamma-GWR 2017](https://www2.informatik.uni-hamburg.de/wtm/publications/2017/PTWW17/1-s2.0-S0893608017302034-main.pdf), [Parisi và cộng sự 2018 về hai bộ nhớ và học liên tục](https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2018.00078/full).

V8 không phải tái lập CSSR: không chạy thuật toán dựng trạng thái từ chuỗi ký hiệu theo đúng CSSR. Nó dùng prototype liên tục và kiểm tra cải thiện dự báo. Cũng không được kết luận cơ chế này “chưa từng ai làm” chỉ từ vài nguồn đã kiểm tra.

Từ “tự học không giám sát” nên viết đầy đủ: **học biểu diễn và trạng thái không dùng nhãn hành vi thủ công, kèm mục tiêu dự báo tự tạo từ quan sát tương lai**. Phần dự báo có tính chất tự giám sát. Hệ thống vẫn có các lựa chọn do người thiết kế đặt ra: skeleton đầu vào, tâm vật thể, ngưỡng khoảng cách, độ dài cửa sổ và quy tắc duyệt.

## 14. Những giới hạn triển khai phải công khai khi trình bày

- Tách prototype theo k-means ngữ cảnh chưa trực tiếp tối ưu sự khác biệt giữa các phân phối tương lai.
- Mỗi cửa sổ đặt lại ngữ cảnh; chưa học bộ nhớ hành vi dài xuyên toàn bộ phiên.
- Đầu ra là tần suất vùng trong khoảng, chưa biểu diễn thứ tự chuyển vùng hoặc thời điểm tương tác tiếp theo.
- V7-refit/PCA được học lại với lịch sử tích lũy; V8 giới hạn replay. So sánh hiện tại không cân bằng tuyệt đối ngân sách bộ nhớ của mọi phương pháp.
- Online LDA cố định vốn từ/số chủ đề và dùng chủ đề argmax cho decoder; chưa tái lập mọi ưu điểm của bản tăng dần đầy đủ trong luận án.
- Kiểm tra `unknown` hiện chưa phát hiện thiếu dữ liệu, nhưng không đủ đánh giá mọi lỗi tracking.
- Anchor là điều kiện thực nghiệm, không phải bảo đảm chống quên; bản bỏ guard cho kết quả giống hệt trong benchmark này.
- Giao thức hiện có cung cấp ranh giới clip, skeleton và vật thể; chưa chứng minh hệ thống khám phá hành vi trọn vẹn từ video liên tục chưa phân đoạn.
- Kết quả âm của V8 cần giữ nguyên. Mọi phiên bản tiếp theo phải có cấu hình/giao thức mới, không chỉnh theo tập final đã biết rồi gọi là kiểm tra chưa thấy.

Hướng tiếp theo có cơ sở để thử là dự báo **sự kiện chuyển vùng/vật thể mới**, xây cách gán lịch sử vào trạng thái ổn định hơn, và chỉ tách khi có bằng chứng rằng hai nhóm có phân phối chuyển tiếp khác nhau ngoài dữ liệu dùng để đề xuất. Cần so với decoder-only và no-split, cùng ngân sách dữ liệu/bộ nhớ. Đây là hướng nghiên cứu tiếp theo, chưa có kết quả để khẳng định.

## 15. Từ điển đọc nhanh

| Thuật ngữ | Nghĩa trong công việc này |
|---|---|
| Dataset | Tập dữ liệu; ở đây Leeds đã có và CAD-120 còn thiếu archive |
| Clip / recording | Clip là đoạn được cắt; recording là lượt ghi hình nguồn. Nhiều clip có thể thuộc cùng lượt |
| Frame / observation step | Một quan sát theo chỉ số; chưa mặc định một khoảng giây cố định |
| Window / history | Cửa sổ quan sát, ở V8 thường lấy 16 bước quá khứ |
| Stride | Khoảng dịch cửa sổ; đang dùng 8 bước nên các cửa sổ có thể chồng nhau |
| Horizon | Độ dài khoảng tương lai cần dự báo, 16 hoặc 32 bước |
| Prefix | Phần đầu clip đã quan sát; 25%, 50%, 75% là các mốc riêng |
| Feature / representation | Đặc trưng / cách mã hóa dữ liệu thành vector để mô hình xử lý |
| Pose / skeleton | Tư thế / các tọa độ khớp cơ thể |
| RGB-D / point cloud | Ảnh màu kèm độ sâu / tập điểm trong không gian 3D |
| Bounding box / object track | Khung chữ nhật ảnh / chuỗi vị trí hoặc khung vật thể theo thời gian |
| Affordance | Khả năng tương tác với vật thể, như mở hoặc rót; nhãn này không dùng để học V8 |
| QSR / QDC / QTC | Quan hệ không gian định tính / khoảng cách định tính / diễn biến quỹ đạo định tính |
| Graphlet / vocabulary | Mẫu đồ thị nhỏ / tập mã mẫu mà mô hình coi như từ |
| Histogram / bag of words | Vector số đếm / biểu diễn đếm từ không giữ toàn bộ thứ tự xuất hiện |
| LDA / topic / latent | Mô hình chủ đề Dirichlet / chủ đề / biến không quan sát trực tiếp |
| Prior / posterior | Phân phối trước / sau khi điều kiện hóa bằng dữ liệu |
| Gibbs / VB | Hai cách suy luận xấp xỉ: lấy mẫu / tối ưu phân phối xấp xỉ |
| Minibatch / learning rate | Nhóm mẫu cập nhật / mức độ tiếp nhận thống kê mới |
| PCA / TF-IDF | Giảm chiều tuyến tính / trọng số từ theo tần suất và độ phổ biến |
| Prototype / state | Mẫu đại diện / mã trạng thái; không mặc nhiên là tên hành vi |
| Context / recurrent | Thông tin từ diễn biến trước / cập nhật có phụ thuộc bước trước |
| Habituation | Mức thích nghi của nút, ảnh hưởng tốc độ thay đổi |
| Decoder / smoothing | Bảng chuyển biểu diễn sang xác suất dự báo / làm trơn để tránh quá tin vào ô ít dữ liệu |
| Markov / dwell time | Dự báo từ trạng thái hiện tại rút gọn / số bước đang lưu tại vùng |
| Continual / incremental | Học liên tục / cập nhật thêm khi có dữ liệu |
| Replay / anchor / audit | Mẫu cũ để học lại / mẫu cũ để duyệt / mẫu độc lập để đo quên cuối |
| Candidate / gate | Mô hình ứng viên / điều kiện cho phép đưa ứng viên vào sử dụng |
| Catastrophic forgetting | Mất mạnh khả năng xử lý dữ liệu cũ sau khi học dữ liệu mới |
| Causal / leakage | Chỉ dùng thông tin đã có tại mốc dự báo / rò rỉ dữ liệu lẽ ra chưa được thấy |
| Prequential | Dự báo trước, chấm sau, rồi mới cho phép học quan sát đó |
| Baseline / ablation | Đối chứng / thử bỏ thành phần để xác định đóng góp |
| Cohort / mask / macro | Tập mẫu cùng được chấm / điều kiện chọn mẫu hợp lệ / trung bình theo từng đơn vị nhóm |
| Seed | Giá trị khởi tạo bộ sinh số ngẫu nhiên để chạy lại |
| Bootstrap / CI 95% | Lấy mẫu lại / khoảng bất định 95% theo cách lấy mẫu đã chọn |
| Brier / V-measure / ARI | Chất lượng dự báo xác suất / hai cách đánh giá phân cụm so với nhãn tham chiếu |
| Retrospective / transductive | Hồi cứu trên dữ liệu đã được xem trước / dùng cấu trúc của cả tập mẫu trong bài phân cụm riêng |
| Leave-one-subject-out | Mỗi lượt giữ toàn bộ một người để kiểm tra, học bằng những người còn lại |
| Checkpoint / watermark | Tệp lưu trạng thái để chạy tiếp / mốc dữ liệu huấn luyện đã được thấy |
| Latency / RAM / snapshot bytes | Độ trễ / bộ nhớ vận hành / kích thước tệp lưu; ba đại lượng khác nhau |
| DNS / TLS / HTTP 404 / 429 | Tra tên máy chủ / xác thực kết nối / không có tài nguyên ở đường dẫn / giới hạn yêu cầu |
| Provenance / SHA-256 | Chuỗi nguồn gốc / mã băm nhận diện nội dung tệp |

## 16. Kiểm chứng và hồ sơ đi kèm

Trong lần bổ sung này đã tính lại Brier của mẫu thật bằng cả công thức tần suất và trung bình trên 16 frame; hai cách khớp nhật ký. Sáu tệp lõi `common.py`, `data.py`, `graphlets.py`, `models.py`, `runner.py`, `protocol.json` đều khớp SHA-256 trong registration v2. Không sửa mô hình, không thay số đo đã công bố, không chạy lại benchmark với tham số mới.

- [Bằng chứng của các ví dụ và mã băm](D:/KLTN/v8_predictive_structure/cad120_investigation_20261012/explanation_evidence.json).
- [Mã tính lại ví dụ từ dự báo thật](D:/KLTN/v8_predictive_structure/explain_v8_evidence.py).
- [Nhật ký điều tra nguồn CAD-120 mới](D:/KLTN/v8_predictive_structure/cad120_investigation_20261012/diagnostics.json).
- [Mã tác giả CAD-120 đã tải](D:/KLTN/v8_predictive_structure/cad120_investigation_20261012/author_code/README.md).
- [Báo cáo đầy đủ của benchmark V8](D:/KLTN/BAO_CAO_CHO_CO/09_V8/BAO_CAO_V8.md).
- [Hướng dẫn chạy lại](D:/KLTN/v8_predictive_structure/README.md).

Phát biểu phù hợp để trình bày với cô: **Đã triển khai và kiểm chứng một cơ chế cập nhật/tách trạng thái có duyệt bằng dự báo tương lai và kiểm tra kiến thức cũ. Thực nghiệm Leeds cho thấy cơ chế vận hành được và chưa gây tăng lỗi audit vượt ngưỡng, nhưng chưa đem lại cải thiện cấu trúc vượt đối chứng. CAD-120 chưa được đánh giá vì chưa lấy được archive gốc có thể xác minh; điều tra mới đã xác định cụ thể các lỗi truy cập và phần triển khai còn thiếu.**
