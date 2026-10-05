# Mô hình, đối chứng và cách gọi tên

Đợt này kiểm tra hai đề xuất: khởi tạo mô hình chủ đề bằng phân hoạch Spectral của ba đoạn và điều chuẩn phân phối chủ đề theo đồ thị; giữ thông tin khoảng thời gian bằng overlap hoặc trọng số độ dài. Không giả định trước rằng chúng sẽ vượt V=0,71271.

## Hai bộ học chủ đề

**Gibbs T-LDA** dùng chính bộ lấy mẫu `lda.LDA` của nhánh tái lập Duckworth: K=11, α=0,5, 1.000 sweep. Ma trận đầu vào chỉ có số đếm nguyên. Có hai biểu diễn: `hard3` và ghép trực tiếp `[counts, hard3]`. Với mỗi biểu diễn, so khởi tạo token ngẫu nhiên với khởi tạo 90% theo cụm Spectral, 10% ngẫu nhiên. Dựng `C_DT`, `C_WT` từ các token thực để mọi tổng biên đều đúng trước khi chạy cùng bộ lấy mẫu.

Lưu ý: phiên bản thư viện nguồn thực tế khởi tạo tuần hoàn `topic=token_index % K`, rồi lấy mẫu ngẫu nhiên. Vì thế đối chứng “random” mới không bị gọi nhầm là tái hiện từng số của nguồn. Đối chứng Gibbs nguồn cũ được báo cáo riêng.

**Graph-regularized MAP T-LDA** dùng phân phối hỗn hợp đa thức và prior Dirichlet, học điểm MAP bằng generalized EM. Nó không được gọi là Gibbs hoặc VB. Với đồ thị G cố định:

`p(Θ | G) ∝ [∏_d Dir(θ_d; α)] exp(−λ tr(ΘᵀLΘ))`.

`φ_k ~ Dir(β)`, `z_dn ~ Categorical(θ_d)`, `w_dn ~ Categorical(φ_z)`.

Đồ thị được suy ra từ dữ liệu train; do đó đây là điều chuẩn với đồ thị phụ thuộc dữ liệu, không phải mô hình sinh độc lập cho chính đồ thị. L=D−W, W đối xứng có đường chéo 0 và bậc có trọng số trung bình bằng 1.

Hàm mục tiêu, bỏ các hằng số không phụ thuộc Θ/Φ khi tối ưu chúng:

`J = Σ_dw X_dw log(Σ_k θ_dk φ_kw) + a Σ_dk log θ_dk + b Σ_kw log φ_kw − λ tr(ΘᵀLΘ)`.

Ở đây α=1+a=1,5; β=1+b với `b=0,03/số_kênh`. Đây là **prior MAP khác** prior Gibbs α=0,5/η=0,03; không dùng phép cộng pseudo-count rồi tuyên bố hai bộ suy luận có cùng prior. Việc so hiệu ứng khởi tạo/đồ thị được thực hiện giữa các đối chứng cùng bộ học.

Với số đếm nguyên, likelihood là likelihood đa thức của token (bỏ hệ số tổ hợp hằng theo Θ/Φ). Với overlap hoặc trọng số duration có giá trị thực, nó là **weighted/power likelihood**, không giả làm các token nguyên độc lập. Cả hai vẫn có Θ và Φ dương, tổng mỗi hàng bằng 1.

E-step: `r_dwk ∝ θ_dk φ_kw`; cộng `A_dk = Σ_w X_dw r_dwk + a`, `B_kw = Σ_d X_dw r_dwk + b`.

M-step của Φ: `φ_kw = B_kw / Σ_v B_kv`.

M-step của Θ giải các bài toán lồi theo từng hàng trên simplex. Với các hàng khác đang cố định, đặt `S_d=Σ_j W_dj θ_j`, `D_d=Σ_j W_dj`; nghiệm của mỗi tọa độ thỏa:

`2λD_d θ_dk² + (ν_d − 2λS_dk)θ_dk − A_dk = 0`.

Giải nghiệm dương, tìm ν bằng chia đôi để tổng hàng bằng 1, rồi cập nhật các hàng theo Gauss–Seidel ba lượt trong một M-step. Mỗi cập nhật hàng tăng Q; kiểm tra trực tiếp J không giảm. Khi λ=0, công thức trở về `θ_dk=A_dk/Σ_l A_dl`. EM vẫn có thể hội tụ vào một điểm tối ưu cục bộ; J tăng không suy ra V tăng.

λ được đặt bằng `ρ × số token trung bình của train`, ρ∈{0; 0,1; 1; 10}. Đây là tham số điều chuẩn phải kiểm chứng, không phải hằng số lý thuyết tối ưu. Ngân sách MAP cố định tối đa 600 vòng; dừng sớm chỉ theo J và thay đổi Θ, không theo nhãn hành vi. Cờ hội tụ được công bố cho mọi fit.

Khởi tạo “Spectral” dùng **nhãn cụm suy ra từ cấu trúc phổ** để tạo Θ ban đầu: `0,9 one_hot(cluster) + 0,1/K`. Không đưa eigenvector có giá trị âm thẳng vào bảng đếm. Φ ban đầu được ước lượng bằng số đếm và Θ này. Cả Θ và Φ tiếp tục được cập nhật; kết quả cuối luôn là `argmax Θ`.

MAP khởi tạo Spectral là xác định khi phân hoạch train giống nhau. Đánh số cụm theo thứ tự xuất hiện đầu tiên để loại hoán vị tên topic; các seed có cùng phân hoạch dùng lại đúng phép tối ưu. Báo cáo phân biệt số mô hình theo seed với số lần tối ưu thực tế. Gibbs và MAP ngẫu nhiên vẫn chạy riêng từng seed.

## Biểu diễn ba đoạn và duration

Cache lưu các đầu mút **inclusive**: `0 ≤ start ≤ end < frames`. Vì vậy khoảng tính giao là `[start, end+1)`; clip đủ dài có `end=frames−1`, không phải `end=frames`.

Với đoạn b có hai biên `bT/3` và `(b+1)T/3`:

`overlap_b = max(0, min(end+1,(b+1)T/3) − max(start,bT/3))`.

- Overlap đơn vị: `u_b = overlap_b / (end−start+1)`. Mỗi occurrence có tổng trọng số 1; đây **không phải** tăng trọng số theo duration. Nó tái hiện đúng `overlap3` đã thử trong báo cáo 13.
- Duration: `u_b × (end−start+1)`, tương đương số frame giao với từng đoạn.
- Duration căn bậc hai: `u_b × sqrt(end−start+1)`, đối chứng giảm ảnh hưởng các khoảng rất dài.

Đối với duration, sau khi lọc từ vựng bằng train, chuẩn hóa tổng phần thời gian của mỗi clip về đúng tổng count toàn clip đã giữ. Nhờ đó các phương án joint đều có ngân sách 2N: N của counts và N của ba đoạn. Duration chỉ thay **tỷ trọng giữa các occurrence/từ trong clip**, không tăng tổng trọng số của clip dài hơn. Chia duration cho chiều dài clip trước chuẩn hóa hàng cho cùng kết quả.

Đây là ghép `[counts, temporal]` thực sự; một occurrence được biểu diễn ở hai kênh, không phải hai quan sát độc lập mới. So sánh random/warm cùng ma trận kiểm soát ngân sách này. Không quy toàn bộ chênh lệch global → joint cho thời gian vì cả số kênh, cấu trúc từ vựng và tổng token cũng thay đổi.

Mask LDA lấy từ df toàn clip ≥6 chỉ trên train, lặp lại theo số kênh. Không dùng TF-IDF làm số đếm LDA. IDF riêng từng đoạn và float32 chỉ dùng để dựng đồ thị Spectral đã có. Tổng pseudo-count từ vựng trên mỗi topic được giữ bằng 0,03 × số từ gốc đã lọc khi tăng số kênh.

Ở MAP, tổng được giữ là phần dư `Σ(β−1)`, không phải tổng nồng độ Dirichlet `Σβ`: phần cộng 1 vẫn tăng theo kích thước từ vựng. Vì thế không coi phép so global/hard/joint là chỉ thay duy nhất thông tin thời gian hoặc là cùng một prior Bayesian. Các đối chứng khởi tạo, điều chuẩn và duration dùng cùng số kênh để tách ảnh hưởng rõ hơn.

`start/end` trong cache là **hull**: start nhỏ nhất và end lớn nhất của các episode QSR được chọn vào graphlet. Một graphlet có thể gồm nhiều quan hệ theo thứ tự, không nhất thiết cùng tồn tại liên tục trong toàn hull. Vì vậy gọi chính xác là “phân bổ theo giao khoảng bao” và “trọng số độ dài khoảng bao”; chưa chứng minh đây là thời lượng hiện diện vật lý liên tục của graphlet.

Đối chứng shuffle hoán vị cặp start/end giữa các occurrence trong cùng clip, giữ từ graphlet của chúng. Nó phá liên hệ giữa từ và vị trí/độ dài nhưng không phải phép thử chỉ phá thứ tự thời gian thuần túy. Duration shuffle không giữ tổng duration riêng từng từ; sau chuẩn hóa vẫn giữ tổng trọng số clip.

Trong hai đối chứng shuffle này, khởi tạo Spectral và đồ thị vẫn dùng hard3 thật như các đối chứng cùng nhóm. Phép thử chỉ cô lập thông tin khoảng đưa vào likelihood của overlap/duration; nó không phá toàn bộ thông tin thời gian trong mọi thành phần của mô hình.

## Gán ngày mới

Φ đã học được cố định. Gibbs dùng phép fold-in của thư viện. MAP suy ra Θ riêng từng clip mới; với graph penalty chỉ có cạnh từ query sang train và Θ train đã cố định. Không nối các clip test với nhau, không fit lại từ vựng/IDF/cụm/Φ bằng ngày test.

Các cạnh query–train dùng k láng giềng gần nhất, kernel self-tuning từ khoảng cách của biểu diễn hard3 đã học trên train. Trọng số cạnh mỗi query có tổng 1 để tương ứng với bậc trung bình đồ thị train. Biểu diễn dùng toàn chiều dài clip, nên chưa phải suy luận online nhân quả.

V toàn tập chấm `argmax Θ_train` cuối cùng. V tách ngày chấm `argmax Θ_query`. Không dùng nhãn khởi tạo, không thay đầu ra bằng Spectral sau khi LDA học, không chọn vòng lặp theo V.

## Căn cứ và giới hạn

- [Blei, Ng và Jordan, LDA, JMLR 2003](https://jmlr.org/papers/volume3/blei03a/blei03a.pdf): mô hình chủ đề với phân phối chủ đề theo tài liệu và phân phối từ theo chủ đề. Tham số MAP nêu trên là lựa chọn của nghiên cứu này.
- [Cai, Mei, Han và Zhai, Modeling Hidden Topics on Document Manifold, CIKM 2008](https://public.websites.umich.edu/~qmei/pub/cikm2008-cai.pdf): tiền lệ kết hợp likelihood chủ đề với phạt Laplacian. Bài đó là **LapPLSI**, không được đổi tên thành LDA. Đợt này thêm prior Dirichlet rõ ràng và dùng bộ giải hàng bảo đảm tăng Q; không tuyên bố tái lập nguyên xi thuật toán của bài.
- [Mei và cộng sự, Topic Modeling with Network Regularization, WWW 2008](https://timan.cs.illinois.edu/czhai/pub/www08-net.pdf): tiền lệ điều chuẩn mô hình chủ đề bằng cấu trúc mạng.
- Luận án Duckworth 2017, §4.3.1 và §5.4, bản đã có trong workspace: interval representation giữ đầu mút; histogram descriptor làm mất một phần thông tin độ dài/vị trí toàn cục.
- [Anandkumar và cộng sự, A Spectral Algorithm for LDA, 2012](https://arxiv.org/abs/1204.6703): đây là một thuật toán ước lượng moment với các giả thiết riêng, **không phải** phép warm-start từ Spectral Clustering trong nghiên cứu này. Không chuyển bảo đảm của bài đó sang kế hoạch hiện tại.

Không có nguồn nào ở đây bảo đảm warm-start không mắc tối ưu cục bộ hoặc bắt buộc V vượt 0,71271. Chỉ kết quả đối chứng mới trả lời được điều đó.

Mốc khoảng 0,61 là **V-measure đối chiếu với nhãn hành vi**, không phải giá trị likelihood/posterior mà LDA tối ưu. Chỉ nhìn V thấp không đủ để kết luận bộ suy luận mắc một cực trị cục bộ xấu. Một khởi tạo tốt theo V vẫn có thể đi tới nghiệm có likelihood cao hơn nhưng V thấp hơn; đây là khác biệt giữa tiêu chí học và tiêu chí đánh giá.

## Cách chấm và cách đọc độ bất định

Huấn luyện xong và lưu mô hình trước khi đọc nhãn hành vi. V toàn tập và V tách ngày là hai phép đánh giá khác nhau; V tách ngày là trung bình đều của năm V ngày, không gộp mọi clip test rồi chấm một lần. Với MAP, lựa chọn cấu hình lồng dùng bốn ngày còn lại: mỗi lượt inner học trên ba ngày và chấm ngày thứ tư, luôn loại ngày outer khỏi cả học và lựa chọn. Đây là lựa chọn siêu tham số bằng nhãn validation; không mô tả toàn bộ quy trình chọn cấu hình là không sử dụng nhãn.

Đợt đầu dùng seed501–505. Đợt bổ sung dùng seed601–605 cho ba giả thuyết chính, MAP tốt nhất toàn tập/ngày trong đợt đầu và đối chứng tương ứng. Việc chọn hai MAP tốt nhất là thăm dò sau khi xem điểm; seed mới chỉ kiểm tra độ nhạy khởi tạo trên chính dữ liệu cũ. Đối chứng Gibbs nguồn chỉ có năm seed đầu; đối chứng Spectral và PAM + Hellinger + L2 có các khối seed khớp để so năm hoặc mười seed.

Bootstrap lấy mẫu lại theo bản ghi, phân tầng theo ngày, 5.000 lần; các mô hình được giữ cố định. Khoảng này không bao gồm bất định do học lại mô hình, chọn cấu hình hay có ngày ghi hình mới. Khoảng 98,33% có thể dùng cho một họ ba giả thuyết chính trên một tiêu chí/đối chứng xác định trước; nó không điều chỉnh cho tất cả các hàng so sánh, cả hai tiêu chí, hay toàn bộ những nghiên cứu đã thử. Những so sánh khác là thăm dò.

Kiểm tra hội tụ bổ sung cố định trước khi chấm nhãn chỉ xét bốn MAP toàn tập ở seed501, tối đa 2.000 vòng. Kết quả này báo cáo riêng; không dùng để âm thầm thay kết quả ngân sách 600 vòng hoặc để kết luận mọi fit tách ngày đã hội tụ. Gibbs 1.000 sweep là ngân sách lấy mẫu, không phải bằng chứng chuỗi đã trộn hoàn toàn.
