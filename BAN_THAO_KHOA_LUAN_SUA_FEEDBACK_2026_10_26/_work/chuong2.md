# Chương 2 Các nghiên cứu liên quan

Phân tích hành vi trong môi trường trong nhà cần kết hợp chuyển động của con người với ngữ cảnh tương tác và diễn biến theo thời gian. Chương này khảo sát các hướng biểu diễn và học từ dữ liệu chưa gán nhãn, tập trung vào sáu công trình giai đoạn 2021–2025. Trên cơ sở đó, chương trình bày phương pháp QSR–LDA của Duckworth và xác định vấn đề vị trí tương đối của mẫu quan hệ trong toàn clip, làm cơ sở phát triển TriG-LDA.

## 2.1 Tổng quan phân tích hành vi trong nhà

### 2.1.1 Bài toán và mức độ biểu diễn hành vi

Một hành vi trong nhà thường gồm nhiều thao tác diễn ra quanh các đồ vật. Động tác đưa tay về phía trước có thể xuất hiện khi lấy cốc, mở tủ hoặc sử dụng thiết bị. Chỉ quan sát chuyển động cơ thể có thể chưa đủ để phân biệt ý nghĩa của thao tác; vật thể, vị trí và những diễn biến trước hoặc sau cũng cung cấp thông tin. Vì vậy, cách biểu diễn quan sát quyết định loại quy luật mà mô hình có thể học.

Ba bài toán gần nhau là nhận dạng clip, phân đoạn chuỗi và phân cụm clip. Nhận dạng gán một lớp hành vi cho đoạn quan sát; phân đoạn đồng thời xác định ranh giới và trạng thái trong chuỗi dài; phân cụm tìm những nhóm clip tương đồng. Trong phân cụm, số hiệu nhóm chưa có tên ngữ nghĩa cố định. Việc giải thích nhóm cần dựa thêm vào đặc trưng tiêu biểu và quan sát thực tế.

Bảng 2.1 Các bài toán liên quan đến phân tích hành vi

| Bài toán | Đầu vào và đầu ra | Vấn đề trọng tâm |
|---|---|---|
| Nhận dạng clip | Clip có ranh giới → lớp hành vi | Học đặc trưng phân biệt giữa các lớp |
| Phân đoạn hành vi | Chuỗi quan sát dài → ranh giới và trạng thái | Kết hợp tính nhất quán ngữ nghĩa với diễn biến thời gian |
| Phân cụm clip | Tập clip → nhóm hoặc phân phối chủ đề | Phát hiện cấu trúc tương đồng khi chưa có nhãn học |

Khóa luận tập trung vào phân cụm clip đã có ranh giới. Mô hình chủ đề cung cấp phân phối của mỗi clip trên các chủ đề ẩn; chủ đề có xác suất lớn nhất được dùng để tạo phân hoạch khi đánh giá. Những nghiên cứu phân đoạn vẫn có giá trị tham khảo vì chỉ ra cách khai thác thời gian, nhưng cần phân biệt mục tiêu gán trạng thái cho từng khung hình với mục tiêu phân nhóm toàn clip.

### 2.1.2 Các nguồn dữ liệu và ngữ cảnh tương tác

Ảnh RGB thể hiện hình dáng và bối cảnh, trong khi độ sâu bổ sung cấu trúc hình học. Chuỗi khớp cơ thể cô đọng tư thế và chuyển động, thuận lợi cho việc phân tích quan hệ giữa các bộ phận. Tuy nhiên, các thao tác có tư thế gần nhau có thể mang ý nghĩa khác khi tương tác với những đồ vật khác nhau. Kết hợp người với vật thể giúp mô hình tiếp cận mức hoạt động có ngữ cảnh, như cách Duckworth sử dụng quan hệ định tính trong quan sát của robot [@duckworth2017].

Cảm biến môi trường cung cấp một hướng bổ sung: sự kiện được gắn với địa điểm hoặc thiết bị trong nhà. Cách tiếp cận này phù hợp với việc học quy luật sinh hoạt và cập nhật thói quen, nhưng độ chi tiết phụ thuộc vị trí đặt cảm biến. Công trình của Chua và cộng sự cho thấy vai trò của thời gian và địa điểm khi học hoạt động tăng dần [@chua2022]. Như vậy, biểu diễn hành vi cần phù hợp với thông tin mà hệ cảm nhận thực sự cung cấp.

Biểu diễn định tính chuyển các đại lượng hình học thành quan hệ, chẳng hạn gần, xa hoặc chuyển động tương đối. Ưu điểm là gắn được mẫu học với tương tác có thể giải thích; hạn chế là ngưỡng lượng tử hóa có thể làm mất khác biệt nhỏ và tạo biến đổi rời rạc khi đo đạc nhiễu. Đặc trưng học sâu có khả năng thích nghi biểu diễn từ dữ liệu, nhưng chất lượng phụ thuộc tín hiệu học và phân bố quan sát. Lựa chọn giữa hai hướng cần xét đồng thời khả năng phân biệt, dữ liệu sẵn có và yêu cầu diễn giải.

### 2.1.3 Học có giám sát và học không giám sát theo thời gian

Học có giám sát dùng các lớp đã biết để định hướng biểu diễn. Cách học này phù hợp khi nhãn đủ nhất quán, nhưng tập nhãn có thể không bao quát những hoạt động mới hoặc những cách thực hiện khác nhau. Trong học không giám sát, cấu trúc được tìm từ quan hệ giữa quan sát, tính lặp lại hoặc tính liên tục theo thời gian. Mô hình vì vậy có thể khám phá mẫu chưa đặt tên, đồng thời phải xử lý nguy cơ gom nhóm theo người, địa điểm hoặc điều kiện ghi nhận thay vì theo hành vi.

Thời gian có thể tham gia ở nhiều mức: thứ tự trong chuỗi, khoảng cách giữa khung hình, sự liên tục của phân đoạn, hoặc vị trí của một mẫu trong toàn hoạt động. Các nghiên cứu tiếp theo được lựa chọn để làm rõ những cơ chế này. Chúng cung cấp cơ sở thiết kế cho biểu diễn và mô hình học, đồng thời cho thấy việc đưa thời gian vào hệ thống cần gắn với đúng đơn vị đầu ra.

## 2.2 Các nghiên cứu gần đây về cấu trúc thời gian và học biểu diễn

### 2.2.1 Phân cụm phân cấp có trọng số thời gian TW-FINCH

Sarfraz và cộng sự đề xuất TW-FINCH cho phân đoạn hành vi không giám sát. Phương pháp xây dựng đồ thị láng giềng gần nhất từ đặc trưng khung hình, trong đó độ gần kết hợp thông tin biểu diễn với khoảng cách thời gian đã chuẩn hóa theo chiều dài video. Các thành phần liên thông tạo thành phân hoạch và tiếp tục được tổng hợp theo phân cấp [@twfinch2021].

Ưu điểm của TW-FINCH là khai thác trực tiếp cấu trúc thời gian mà không cần huấn luyện thêm một mô hình phân đoạn trên video đích. Tuy nhiên, chất lượng vẫn phụ thuộc đặc trưng đầu vào; những khung hình gần nhau về thời gian chưa chắc thuộc cùng một thao tác, nhất là quanh ranh giới. Công trình gợi ý rằng quan hệ tương đồng cần kết hợp vị trí quan sát. Với phân cụm clip, ý tưởng này dẫn đến việc xét một mẫu xuất hiện ở phần nào của hoạt động, thay vì chỉ đếm số lần xuất hiện.

### 2.2.2 Học đồng thời biểu diễn và phân cụm trực tuyến

Kumar và cộng sự kết hợp học biểu diễn với phân cụm trực tuyến cho phân đoạn hành vi. Các biểu diễn hiện tại được dùng để tạo nhãn giả; nhãn giả lại hướng dẫn bước cập nhật biểu diễn. Phương pháp sử dụng vận tải tối ưu có ràng buộc thời gian để tạo phép gán phù hợp với cấu trúc diễn tiến trong video [@kumar2022].

Cơ chế tương tác giữa hai bước giúp biểu diễn thích nghi với mục tiêu phân nhóm, thay vì giữ nguyên đặc trưng trong suốt quá trình. Đổi lại, nhãn giả không chính xác có thể ảnh hưởng trở lại không gian biểu diễn, và kết quả chịu tác động của các giả định thời gian. Thuật ngữ trực tuyến ở đây gắn với cập nhật phân cụm trong quá trình học theo lô nhỏ. Đối với khóa luận, điểm đáng chú ý là vai trò của một cấu trúc hỗ trợ việc học nhóm; cấu trúc đó cần phản ánh tương đồng hành vi và không đồng nhất với nhãn đã biết.

### 2.2.3 Vận tải tối ưu không cân bằng có nhất quán thời gian ASOT

Xu và Gould đề xuất ASOT để phân đoạn hành vi không giám sát bằng vận tải tối ưu không cân bằng có xét tính nhất quán thời gian. Phương pháp kết hợp chi phí gán khung hình với cấu trúc quan hệ thời gian trong bài toán vận tải tối ưu, từ đó tạo nhãn giả cho quá trình học. Cơ chế không cân bằng cho phép xử lý sự khác biệt về tỷ trọng xuất hiện của các hành động [@asot2024].

ASOT phù hợp với tình huống thời lượng và thành phần hành động không phân bố đều; phương pháp cũng không đòi hỏi cung cấp trước một thứ tự hành động cố định. Tuy nhiên, sự hợp lý của phép gán vẫn phụ thuộc đặc trưng và giả định nhất quán thời gian. Bài học thiết kế là không nên ép mọi mẫu vào một cấu trúc đồng đều chỉ vì thuận tiện tối ưu. Với biểu diễn theo ba phần clip, cần xem các phần là tọa độ thời gian tương đối, tránh diễn giải chúng thành ba giai đoạn ngữ nghĩa có thời lượng bằng nhau.

### 2.2.4 Học vòng kín bằng vận tải tối ưu CLOT

CLOT của Bueno-Benito và Dimiccoli mở rộng hướng phân đoạn không giám sát bằng một vòng học kết hợp biểu diễn và nhãn giả. Phương pháp sử dụng vận tải tối ưu ở nhiều mức, kết nối đặc trưng khung hình với biểu diễn đoạn và cơ chế chú ý chéo. Thông tin ở mức đoạn hỗ trợ việc tinh chỉnh biểu diễn, sau đó biểu diễn mới tiếp tục cải thiện phân đoạn [@clot2025].

Điểm mạnh là kết hợp bằng chứng cục bộ với cấu trúc dài hơn, giảm sự phụ thuộc vào từng khung hình riêng lẻ. Mặt khác, sai lệch của các đoạn ước lượng có thể lan truyền qua vòng học, nên chất lượng của cơ chế ghép và cập nhật có vai trò quan trọng. Công trình cho thấy sự cần thiết của nhiều mức thời gian. Trong phạm vi mô hình chủ đề, điều này gợi ý kết hợp mẫu quan hệ cục bộ với thông tin phân bố của chúng trong toàn clip.

### 2.2.5 Học tương phản phụ thuộc actionlet ActCLR

Lin và cộng sự đề xuất ActCLR cho học biểu diễn hành động từ chuỗi khớp cơ thể chưa gán nhãn. Phương pháp chú trọng các vùng chuyển động mang thông tin hành động, gọi là actionlet, và sử dụng chúng trong thiết kế biến đổi dữ liệu cùng tổng hợp biểu diễn cho học tương phản. Đặc trưng học được được đánh giá thông qua các giao thức nhận dạng sau tiền huấn luyện [@actclr2023].

ActCLR cho thấy việc lựa chọn thành phần chuyển động có ý nghĩa có thể cải thiện biểu diễn, thay vì coi mọi khớp và mọi thời điểm quan trọng như nhau. Hạn chế đối với bài toán tương tác trong nhà là tư thế cơ thể chưa trực tiếp mô tả ngữ nghĩa của vật thể được sử dụng. Công trình bổ sung góc nhìn về chất lượng đặc trưng đầu vào; QSR–graphlet tiếp cận một khía cạnh khác bằng cách đưa quan hệ người–vật thể vào từ vựng. Hai hướng nhấn mạnh những nguồn thông tin khác nhau và có thể bổ sung cho nhau trong các hệ thống mở rộng.

### 2.2.6 Học tăng dần hoạt động trong nhà thông minh

Chua và cộng sự nghiên cứu học tăng dần hoạt động trong nhà thông minh bằng mô hình dự đoán theo khớp từng phần, kết hợp ngữ cảnh thời gian, địa điểm và hoạt động. Nghiên cứu sử dụng các bộ dữ liệu nhà thông minh để xem xét khả năng học và thích nghi khi quan sát được bổ sung theo thời gian [@chua2022].

Ưu điểm của hướng này là chú ý trực tiếp đến sự thay đổi trong sinh hoạt, thay vì giả định tập huấn luyện luôn đại diện cho tương lai. Tuy nhiên, thiết lập sử dụng thông tin hoạt động và loại cảm biến riêng, nên khác với khám phá chủ đề từ quan hệ hình học chưa gán nhãn. Công trình giúp phân biệt hai yêu cầu: suy luận cho một quan sát mới với mô hình đã học và cập nhật mô hình khi thói quen thay đổi. Khóa luận trước hết xem xét yêu cầu suy luận nhất quán cho clip mới; học thích nghi là một hướng phát triển tiếp theo.

### 2.2.7 Tổng hợp các hướng tiếp cận

Bảng 2.2 Cơ chế chính và ý nghĩa đối với thiết kế phương pháp

| Nghiên cứu | Cơ chế nổi bật | Ý nghĩa đối với phân tích clip |
|---|---|---|
| TW-FINCH, 2021 | Đồ thị láng giềng có trọng số thời gian | Vị trí thời gian góp phần xác định tương đồng |
| Kumar và cộng sự, 2022 | Học biểu diễn kết hợp nhãn giả theo thời gian | Cấu trúc hỗ trợ có thể hướng dẫn quá trình học nhóm |
| ASOT, 2024 | Vận tải tối ưu không cân bằng, nhất quán thời gian | Cần xét sự khác nhau về thời lượng và thành phần hoạt động |
| CLOT, 2025 | Kết hợp mức khung hình và mức đoạn trong vòng học | Cấu trúc cục bộ và toàn cục cung cấp thông tin bổ sung |
| ActCLR, 2023 | Học tương phản tập trung vào actionlet | Thành phần chuyển động quan trọng cần được làm nổi bật |
| Chua và cộng sự, 2022 | Học tăng dần có ngữ cảnh | Phân biệt suy luận mới với thích nghi mô hình |

Các hướng trên cho thấy thời gian có thể tác động vào biểu diễn, quan hệ tương đồng hoặc hàm mục tiêu. Chi phí và dữ liệu cần thiết phụ thuộc từng thiết kế; riêng TW-FINCH minh họa một cách khai thác thời gian không đòi hỏi học lại bộ phân đoạn. Đối với dữ liệu quan hệ của khóa luận, vấn đề phù hợp là làm giàu biểu diễn clip và học chủ đề từ cấu trúc tương đồng giữa các clip.

## 2.3 Phương pháp cơ sở QSR–LDA của Duckworth

### 2.3.1 Từ quan sát hình học đến từ vựng graphlet

Duckworth nghiên cứu phân tích hành vi không giám sát từ quan sát của robot di động. Phương pháp sử dụng lập luận không gian định tính, gọi tắt là QSR, để biểu diễn tương tác, sau đó trích các cấu trúc quan hệ làm từ vựng cho mô hình chủ đề [@duckworth2017]. Đây là hướng cơ sở gần với khóa luận vì cùng khai thác quan hệ người–vật thể và cùng mô tả clip bằng hỗn hợp những mẫu hoạt động.

Trong quá trình mã hóa, khoảng cách, chuyển động tương đối hoặc cấu hình tư thế được chuyển thành các giá trị định tính. Các thời điểm liên tiếp có cùng quan hệ được gộp thành một khoảng quan hệ. Tiếp theo, quan hệ thời gian giữa các khoảng, như xảy ra trước hoặc chồng lấp, được đưa vào cấu trúc đồ thị. Một graphlet là cấu trúc con được chọn từ đồ thị này; những graphlet tương đương về cấu trúc dùng chung một định danh từ, gọi là graphword.

Mỗi lần một graphword xuất hiện được gọi là một lần xuất hiện. Với clip $d$, gọi $\mathcal{O}_d$ là tập các lần xuất hiện và $v_o$ là định danh từ của lần xuất hiện $o$. Histogram toàn clip có dạng:

$$x_{dv}=\sum_{o\in\mathcal{O}_d}\mathbf{1}(v_o=v),\qquad v=1,\ldots,V.$$

Ở đây, $V$ là kích thước từ vựng và $\mathbf{1}(\cdot)$ là hàm chỉ báo. Histogram cho biết những cấu trúc quan hệ nào xuất hiện và tần suất của chúng. Do graphlet đã mã hóa quan hệ giữa các khoảng, biểu diễn nguồn chứa thông tin thời gian cục bộ. Tuy nhiên, phép cộng trên toàn clip không giữ vị trí tương đối của từng lần xuất hiện. Phân biệt hai mức thông tin này là cơ sở xác định hướng bổ sung của khóa luận.

### 2.3.2 Mô hình sinh LDA cho clip hành vi

LDA xem mỗi tài liệu là hỗn hợp chủ đề và mỗi chủ đề là một phân phối trên từ vựng [@blei2003]. Trong bài toán hành vi, clip tương ứng với tài liệu; graphword tương ứng với từ; các lần xuất hiện tạo thành chuỗi quan sát của tài liệu. Gọi $D$ là số clip, $K$ là số chủ đề và $N_d=\sum_v x_{dv}$ là số lần xuất hiện trong clip $d$. Ma trận $\Theta$ chứa phân phối clip–chủ đề, còn $\Phi$ chứa phân phối chủ đề–từ.

Với hai siêu tham số đối xứng $\alpha>0$ và $\beta>0$, mô hình đặt prior Dirichlet như sau:

$$\boldsymbol{\theta}_d\sim\operatorname{Dir}(\alpha\mathbf{1}_K),\qquad \boldsymbol{\phi}_k\sim\operatorname{Dir}(\beta\mathbf{1}_V).$$

Đối với lần xuất hiện thứ $i$ trong clip $d$, mô hình chọn chủ đề ẩn $z_{di}$ rồi sinh từ quan sát $w_{di}$:

$$z_{di}\sim\operatorname{Cat}(\boldsymbol{\theta}_d),\qquad w_{di}\sim\operatorname{Cat}(\boldsymbol{\phi}_{z_{di}}).$$

Do đó, xác suất quan sát một từ trong clip là tổng đóng góp của các chủ đề:

$$p(w_{di}=v\mid\boldsymbol{\theta}_d,\Phi)=\sum_{k=1}^{K}\theta_{dk}\phi_{kv}.$$

Cách biểu diễn hỗn hợp phù hợp khi một clip chứa nhiều thành phần tương tác. Chẳng hạn, một hoạt động có thể đồng thời chứa mẫu tiếp cận đồ vật, thao tác và rời khỏi vị trí. Mô hình không bắt buộc mọi từ trong clip thuộc cùng một chủ đề. Ý nghĩa của chủ đề được phân tích thông qua các graphword có xác suất cao và các clip tiêu biểu.

### 2.3.3 Suy luận bằng lấy mẫu Gibbs thu gọn

Trong nhánh mô hình chủ đề cơ sở, Duckworth sử dụng lấy mẫu Gibbs thu gọn để suy luận biến gán chủ đề. Phương pháp lấy tích phân loại $\Theta$ và $\Phi$, sau đó lần lượt lấy mẫu chủ đề của từng lần xuất hiện theo các phép gán còn lại. Cơ chế này được trình bày ở Chương 5 của luận án nguồn [@duckworth2017].

Gọi $n_{dk}$ là số lần xuất hiện trong clip $d$ được gán vào chủ đề $k$, $n_{kv}$ là số lần từ $v$ được gán vào chủ đề $k$ trên toàn tập, và $n_{k\cdot}=\sum_v n_{kv}$. Chỉ số trên −di biểu thị bộ đếm đã loại lần xuất hiện đang xét. Khi $w_{di}=v$, phân phối điều kiện là:

$$p(z_{di}=k\mid\mathbf{z}_{-di},\mathbf{w},\alpha,\beta)\propto\frac{n_{dk}^{-di}+\alpha}{N_d-1+K\alpha}\,\frac{n_{kv}^{-di}+\beta}{n_{k\cdot}^{-di}+V\beta}.$$

Thừa số thứ nhất ưu tiên chủ đề đang phổ biến trong clip; thừa số thứ hai ưu tiên chủ đề thường sinh ra từ đang quan sát. Các hạng $K\alpha$ và $V\beta$ xuất phát từ tổng tham số của prior đối xứng. Sau khi tính trọng số cho $K$ chủ đề, thuật toán chuẩn hóa tổng bằng một rồi lấy mẫu một chủ đề mới.

Từ một trạng thái gán chủ đề được giữ lại, trung bình hậu nghiệm có điều kiện của hai phân phối được ước lượng bằng bộ đếm làm trơn:

$$\widehat{\theta}_{dk}=\frac{n_{dk}+\alpha}{N_d+K\alpha},\qquad \widehat{\phi}_{kv}=\frac{n_{kv}+\beta}{n_{k\cdot}+V\beta}.$$

Có thể tổng hợp các ước lượng từ nhiều trạng thái sau giai đoạn bỏ đầu để giảm phụ thuộc vào một mẫu đơn lẻ. Các bộ đếm trong quy trình này là số nguyên của những lần xuất hiện. Khi xây dựng một biến thể sử dụng trọng số liên tục, cần xác lập riêng mô hình và phương pháp tối ưu tương ứng.

```algorithm
Thuật toán 2.1 Xây dựng histogram QSR–graphlet và học LDA bằng Gibbs
Đầu vào: Các clip quan sát; cấu hình quan hệ và graphlet; số chủ đề $K$; prior $\alpha,\beta$; số vòng lấy mẫu $S$.
Đầu ra: Histogram $X$; phân phối clip–chủ đề $\widehat{\Theta}$ và chủ đề–từ $\widehat{\Phi}$.
1: Mã hóa chuỗi quan sát của từng clip thành các quan hệ định tính.
2: Gộp quan hệ không đổi thành khoảng; xây dựng cấu trúc quan hệ thời gian giữa các khoảng.
3: Trích graphlet, lập từ vựng chung và đếm các lần xuất hiện để tạo $x_{dv}$.
4: Khởi tạo ngẫu nhiên $z_{di}$ cho mỗi lần xuất hiện; lập các bộ đếm $n_{dk},n_{kv},n_{k\cdot}$.
5: Với mỗi vòng $s=1,\ldots,S$, duyệt lần lượt các clip và các lần xuất hiện trong clip.
6: Loại phép gán hiện tại khỏi ba bộ đếm; tính phân phối điều kiện cho $k=1,\ldots,K$.
7: Chuẩn hóa, lấy mẫu chủ đề mới và cập nhật các bộ đếm tương ứng.
8: Sau các vòng lấy mẫu, tính $\widehat{\Theta},\widehat{\Phi}$ bằng các công thức hậu nghiệm làm trơn.
9: Trả về $X,\widehat{\Theta},\widehat{\Phi}$ để phân tích chủ đề và phân nhóm clip.
```

### 2.3.4 Đặc điểm và giới hạn của phương pháp cơ sở

QSR–LDA kết nối biểu diễn tương tác với mô hình xác suất có khả năng diễn giải. Các từ xác suất cao giúp nhận biết mẫu quan hệ đặc trưng của chủ đề; phân phối của clip cho thấy mức độ pha trộn thay vì chỉ một nhãn cứng. Tuy vậy, chủ đề thống kê không tự động tương ứng một–một với tên hành vi: một chủ đề có thể phản ánh thao tác chung cho nhiều hoạt động, hoặc một hoạt động được biểu diễn bởi nhiều chủ đề.

Khả năng phân biệt còn phụ thuộc từ vựng, số chủ đề và suy luận. Từ vựng lớn có thể tạo histogram thưa; các cấu trúc quan hệ phổ biến xuất hiện trong nhiều hoạt động có thể gây nhập nhằng. Lấy mẫu Gibbs có tính ngẫu nhiên nên việc đánh giá cần xét biến thiên giữa những lần khởi tạo. Đặc biệt, histogram toàn clip không thể phân biệt hai quan sát có cùng số đếm graphword nhưng khác phân bố vị trí của các lần xuất hiện.

## 2.4 Khoảng trống nghiên cứu và định hướng phát triển

### 2.4.1 Vị trí tương đối trong toàn clip

Khoảng trống được xem xét là thông tin vị trí tương đối bị mất khi tổng hợp các graphword thành histogram. Một graphlet vẫn có thể phân biệt hai quan hệ cục bộ diễn ra trước–sau hoặc chồng lấp; nhưng khi cùng graphlet xuất hiện ở đầu hoặc cuối clip, histogram toàn clip nhận cùng một đơn vị đếm. Đây là hai cấp thời gian khác nhau: cấu trúc bên trong mẫu và phân bố của mẫu trong hoạt động hoàn chỉnh.

Chẳng hạn, hai clip có cùng số lần xuất hiện của các từ $A$, $B$, $C$ có thể khác nhau ở việc $A$ chủ yếu nằm đầu hay cuối clip. Nếu khác biệt đó gắn với cách thực hiện hành vi, bổ sung vị trí sẽ tăng thông tin cho phân cụm. Việc chia histogram thành các ô thời gian đã có tiền lệ trong biểu diễn hành động [@laptev2008]. Khóa luận kế thừa ý tưởng tổng hợp theo vùng thời gian và áp dụng vào các lần xuất hiện graphlet, với ba phần tương đối của clip. Số phần là lựa chọn cần được đánh giá thực nghiệm.

### 2.4.2 Cấu trúc tương đồng giữa các clip

Histogram thời gian làm tăng số chiều và có thể làm dữ liệu thưa hơn. Bên cạnh mô hình hóa từng clip qua chủ đề, có thể khai thác quan hệ giữa những clip có biểu diễn gần nhau. Cai và cộng sự đưa cấu trúc đa tạp tài liệu vào mô hình chủ đề thông qua điều chuẩn đồ thị; Mei và cộng sự nghiên cứu mô hình chủ đề có điều chuẩn mạng [@cai2008; @mei2008]. Các hướng này cung cấp cơ sở cho giả thiết rằng những quan sát liên kết mạnh nên có biểu diễn chủ đề tương thích.

Trong thiết kế đề xuất, đồ thị tương đồng có hai vai trò: cung cấp phân hoạch ban đầu qua phân cụm phổ và khuyến khích sự gần nhau của các phân phối chủ đề trong quá trình tối ưu. Khởi tạo chỉ xác định điểm bắt đầu; điều chuẩn tiếp tục tác động lên nghiệm khi học. Lợi ích phụ thuộc chất lượng lân cận: nếu những clip khác hoạt động có biểu diễn gần nhau, điều chuẩn quá mạnh có thể làm giảm khả năng phân biệt. Vì vậy, cường độ điều chuẩn cần được phân tích cùng chất lượng phân cụm.

### 2.4.3 Định vị phương pháp TriG-LDA

TriG-LDA được định vị là một phương pháp phát triển từ QSR–LDA cho phân cụm clip hành vi trong nhà. Phương pháp giữ các mẫu quan hệ cục bộ, bổ sung phân bố của chúng trong ba phần clip, đồng thời kết hợp mô hình chủ đề với cấu trúc tương đồng giữa các clip. Sự kết hợp này hướng đến hai vấn đề liên quan: khả năng phân biệt các clip có histogram toàn cục tương tự và việc học biểu diễn chủ đề từ dữ liệu quan hệ thưa.

Khi áp dụng cho clip mới, bộ mã hóa và mô hình đã học cần được sử dụng nhất quán để so sánh quan sát với các chủ đề hiện có. Yêu cầu này nối bài toán phân cụm với kịch bản phân tích hoạt động được ghi nhận ở thời điểm khác. Chương 3 trình bày cụ thể biểu diễn, hàm mục tiêu và suy luận; Chương 4 đánh giá ảnh hưởng của từng thành phần trên cùng bài toán phân cụm.

## 2.5 Tổng kết chương

Các nghiên cứu gần đây cho thấy cấu trúc thời gian có thể được khai thác trong đồ thị tương đồng, nhãn giả, vận tải tối ưu và học biểu diễn. QSR–LDA cung cấp nền tảng phù hợp để phân tích tương tác người–vật thể bằng các chủ đề có thể giải thích. Trên nền tảng đó, khóa luận tập trung bổ sung vị trí tương đối của graphword trong toàn clip và quan hệ giữa các clip khi học chủ đề. Đây là cơ sở xây dựng TriG-LDA trong chương tiếp theo.
