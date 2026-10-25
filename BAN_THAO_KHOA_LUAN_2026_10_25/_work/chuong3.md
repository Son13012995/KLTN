# Chương 3 Phương pháp đề xuất TriG-LDA

Chương này trình bày TriG-LDA, viết tắt của Three-Segment Graph-Regularized Latent Dirichlet Allocation, tức LDA ba đoạn có điều chuẩn đồ thị. Phương pháp tiếp nhận các clip quan sát đã có ranh giới và biểu diễn quan hệ người–vật thể, sau đó học phân phối chủ đề để phân nhóm clip. Nội dung tập trung vào cấu trúc dữ liệu, biểu diễn thời gian, mục tiêu học và suy luận cho clip mới; các giá trị tham số, phần cứng và số liệu của bộ dữ liệu thực nghiệm được trình bày trong Chương 4.

## 3.1 Thiết kế tổng quan và ý tưởng kỹ thuật

### 3.1.1 Kiến trúc và ranh giới hệ thống

TriG-LDA phát triển từ biểu diễn quan hệ định tính và graphlet của Duckworth [@duckworth2017]. Phần kế thừa biến quan sát đã ghi nhận thành các mẫu quan hệ; phần phát triển của khóa luận bổ sung vị trí tương đối của mẫu trong toàn clip và cách học mô hình chủ đề. Hệ thống không thực hiện phát hiện người trực tiếp trên video, tự xác định ranh giới hành vi hoặc điều khiển robot. Việc tách ranh giới này giúp gắn thiết kế với đúng dữ liệu và chức năng đã hiện thực.

[FIG:pipeline]

Hình 3.1 Hai nhánh biểu diễn trong quá trình huấn luyện TriG-LDA

Sau khi trích graphlet, luồng xử lý tách thành hai nhánh. Nhánh thứ nhất ghép số đếm toàn clip với số đếm trong ba đoạn và đưa ma trận không âm vào mô hình chủ đề. Nhánh thứ hai biến đổi biểu diễn ba đoạn bằng TF-IDF, dựng đồ thị tương đồng giữa clip và tạo phân hoạch Spectral. Phân hoạch này chỉ dùng để khởi tạo; đồ thị đi vào hàm điều chuẩn khi tối ưu. Đầu ra cuối là các phân phối chủ đề đã học, không phải nhãn Spectral được đổi tên.

Quá trình huấn luyện lưu bộ lọc từ, IDF, biểu diễn đồ thị của tập học, ma trận cạnh, phân phối chủ đề của các clip và phân phối từ của mỗi chủ đề. Khi có clip mới, hệ thống dùng lại các trạng thái này và chỉ suy ra phân phối chủ đề của clip đó. Nhãn hành vi tham chiếu nằm ngoài giao diện huấn luyện. Nhãn chỉ được dùng để đánh giá, hoặc để chọn cấu hình trong một vòng validation được công bố riêng.

### 3.1.2 Vai trò của các thành phần

Số đếm toàn clip giữ thông tin về các mẫu quan hệ đã xuất hiện, nhưng không phân biệt vị trí sớm hay muộn. Ba đoạn bổ sung thông tin vị trí ở mức thô, trong khi graphlet vẫn giữ quan hệ thời gian cục bộ vốn có. Vì vậy, phương pháp không đặt giả thuyết rằng biểu diễn nguồn hoàn toàn thiếu thời gian; hạn chế được xử lý là sự mất vị trí tương đối trong quá trình tổng hợp histogram.

Mô hình chủ đề ánh xạ clip sang một phân phối trên các chủ đề ẩn và ánh xạ mỗi chủ đề sang một phân phối trên từ biểu diễn [@blei2003]. Spectral cung cấp điểm bắt đầu dựa trên cấu trúc tương đồng. Điều chuẩn đồ thị khuyến khích các clip được nối bằng cạnh mạnh có phân phối chủ đề gần nhau, theo hướng kết hợp chủ đề và cấu trúc mạng đã được nghiên cứu trước đây [@cai2008; @mei2008]. Giả thiết này hữu ích khi lân cận phản ánh hoạt động, nhưng cũng có thể duy trì sự nhập nhằng khi các hoạt động khác nhau có biểu diễn gần nhau.

### 3.1.3 Ký hiệu và điều kiện đầu vào

Bảng 3.1 Ký hiệu dùng trong thiết kế TriG-LDA

| Ký hiệu | Ý nghĩa |
|---|---|
| D, d | Số clip huấn luyện và chỉ số clip |
| T_d | Chiều dài clip d theo bước quan sát |
| V, v | Số graphword được giữ và chỉ số graphword |
| m, r | Số đoạn thời gian và chỉ số đoạn |
| K, k | Số chủ đề và chỉ số chủ đề |
| s_o, e_o | Đầu mút inclusive của occurrence o |
| C, H, X | Số đếm toàn clip, số đếm theo đoạn và ma trận ghép |
| Θ, Φ | Phân phối clip–chủ đề và chủ đề–từ |
| W, L | Ma trận trọng số cạnh và Laplacian của đồ thị clip |
| a, b | Phần dư prior với α = 1 + a và β = 1 + b |
| ρ, λ | Hệ số điều chuẩn tương đối và hệ số phạt thực tế |
| n_x, E | Số phần tử khác không của X và số cạnh đồ thị |

Clip và bản ghi nguồn là hai đơn vị khác nhau: một bản ghi có thể cung cấp nhiều clip. Định danh bản ghi cần được giữ để kiểm soát chia tập. Chiều dài được tính theo bước quan sát của dữ liệu; không chuyển thành giây nếu chưa biết quy tắc lấy mẫu. Thiết kế giả định các đầu mút hợp lệ, clip đã hoàn tất, số chủ đề K được cung cấp và có đủ clip cho bước phân cụm phổ. Từ điển gốc có thể dùng chung để định danh cột, nhưng quyết định giữ từ và trọng số IDF phải được học riêng trên tập huấn luyện của từng phép đánh giá.

## 3.2 Thiết kế dữ liệu đầu vào và tiền xử lý

### 3.2.1 Tiếp nhận chuỗi quan sát

Một clip được biểu diễn bằng chuỗi record có thứ tự. Mỗi record chứa thông tin tư thế hoặc khớp cơ thể cần thiết, vị trí robot và các thông tin hệ tọa độ để liên hệ người với vật thể. Metadata kèm theo gồm mã clip, bản ghi nguồn và phiên ghi hình. Các trường này phục vụ truy vết và chia tập; chúng không được biến thành nhãn đầu vào cho bộ học chủ đề.

Khóa luận sử dụng dữ liệu cảm nhận đã được nguồn cung cấp. Các phép chuyển tọa độ, lọc và lựa chọn quan hệ tuân theo nhánh trích đặc trưng đã tái lập. Thiết kế không thêm một cơ chế nội suy khớp thiếu, cửa sổ trượt hay bộ phát hiện mới rồi coi đó là phần đã thực nghiệm. Khi thay nguồn dữ liệu, các điều kiện về đơn vị tọa độ, tần số quan sát và trường bị thiếu phải được xác lập trước khi áp dụng cùng bộ mã hóa.

### 3.2.2 Mã hóa quan hệ và trích graphlet

Các tọa độ được chuyển sang quan hệ định tính, chẳng hạn mức gần giữa bộ phận cơ thể và vật thể hoặc quan hệ chuyển động. Những bước liên tiếp có cùng quan hệ được gộp thành episode. Từ các episode và quan hệ thời gian giữa chúng, quy trình kế thừa tạo cấu trúc khoảng rồi trích những cấu trúc con gọi là graphlet [@duckworth2017]. Định danh một cấu trúc tạo thành graphword; mỗi lần cấu trúc đó xuất hiện tạo thành một occurrence.

Sự phân biệt giữa graphword và occurrence cần được giữ xuyên suốt. Hai occurrence có cùng cấu trúc chia sẻ một từ, nhưng có thể nằm ở các vị trí khác nhau trong clip. Histogram nguồn chỉ cộng số lần của từ đó. TriG-LDA dùng thêm đầu mút của từng occurrence để xác định đóng góp theo đoạn. Thay đổi này diễn ra sau bước hình thành graphlet, do đó không phủ nhận thông tin về thứ tự hoặc chồng lấp đã có trong cấu trúc graphlet.

### 3.2.3 Đầu mút khoảng và ý nghĩa độ dài

Occurrence o có đầu mút nguyên s_o và e_o, thỏa mãn 0 ≤ s_o ≤ e_o < T_d. Hai đầu mút đều được tính vào khoảng. Khi tính phần giao với đoạn thời gian, khoảng này được đổi thành khoảng nửa mở [s_o, e_o + 1). Nhờ đó occurrence chỉ nằm tại một bước quan sát vẫn có độ dài bằng một, thay vì bị triệt tiêu.

Đầu mút đang lưu là khoảng bao của các episode được chọn vào graphlet. Một graphlet có thể gồm những quan hệ diễn ra nối tiếp, nên không có căn cứ xem toàn bộ cấu trúc tồn tại liên tục trong khoảng bao. Vì vậy, các biến thể duration trong chương này sử dụng độ dài khoảng bao. Cách gọi này quan trọng khi diễn giải: tăng trọng số một khoảng dài không đồng nghĩa đo chính xác thời lượng thực hiện một hành vi.

### 3.2.4 Từ vựng và hai bộ mã hóa

Với nhánh chủ đề, tần suất tài liệu của một graphword là số clip huấn luyện chứa ít nhất một occurrence của từ đó. Chỉ các từ đạt ngưỡng định trước được giữ. Cùng một mặt nạ từ được áp dụng cho số đếm toàn clip và mọi kênh thời gian, bảo đảm một từ có định danh thống nhất giữa các kênh. Mặt nạ được tính trước khi chuẩn hóa trọng số duration.

Nhánh đồ thị lọc trực tiếp các cột của biểu diễn ba đoạn và tính IDF trên tập học. Một cột ở đây đại diện cho cặp đoạn–graphword; do đó mặt nạ đồ thị có thể khác mặt nạ chủ đề. Hai bộ lọc cùng tuân thủ nguyên tắc chỉ học từ train, nhưng không bị ép giữ cùng số chiều. Clip mới chỉ được biến đổi bằng các mặt nạ đã lưu. Từ ngoài từ vựng bị bỏ qua; clip không còn số đếm không bị tự động loại khỏi đánh giá, vì prior và liên kết đồ thị vẫn xác định được phép suy luận.

## 3.3 Thiết kế biểu diễn và huấn luyện

### 3.3.1 Biểu diễn toàn clip và ba đoạn cứng

Gọi O_d là tập occurrence của clip d và v_o là từ của occurrence o. Số đếm toàn clip được xác định bởi:

$$C_{dv}=\sum_{o\in O_d}\mathbf{1}(v_o=v).$$

Với m đoạn bằng nhau, chuẩn hóa vị trí rồi lấy phần nguyên xuống để xác định đoạn:

$$t_o=\frac{s_o+e_o}{2T_d},\qquad r_o=\min\{m-1,\operatorname{floor}(mt_o)\}.$$

Mỗi occurrence đóng góp một đơn vị vào $H^{(r_o)}$ tại cột v_o. Công thức dùng trung điểm của hai đầu mút inclusive đúng như biểu diễn đã triển khai; không cộng thêm nửa bước quan sát. Với m = 3, ma trận đầu vào của TriG-LDA là:

$$X=[C,H^{(0)},H^{(1)},H^{(2)}]\in\mathbb{R}_{\geq0}^{D\times4V}.$$

Nếu N_d là tổng số occurrence được giữ sau lọc từ, tổng khối lượng hàng X_d bằng 2N_d: một phần đến từ C và một phần đến từ các đoạn. Đây là hai cách mã hóa của cùng dữ liệu, không phải hai tập quan sát độc lập. Số chủ đề K cũng không liên quan trực tiếp đến số đoạn m; ba đoạn không mang sẵn ý nghĩa ba pha hành vi có tên.

Ví dụ, hai chuỗi A→B→C và C→B→A có cùng histogram toàn clip khi mỗi từ xuất hiện một lần. Nếu các occurrence lần lượt nằm ở đầu, giữa và cuối, biểu diễn theo đoạn phân biệt được chúng. Tuy vậy, các hoán vị bên trong cùng một đoạn vẫn có thể tạo cùng histogram. Chia ô thời gian là một cơ chế tổng hợp đã có tiền lệ [@laptev2008]; việc chọn ba đoạn ở đây là lựa chọn thực nghiệm, không phải kết luận lý thuyết rằng ba luôn tối ưu.

### 3.3.2 Biểu diễn theo giao khoảng và trọng số độ dài

Midpoint chỉ gán occurrence vào một đoạn, kể cả khi khoảng bao cắt qua nhiều đoạn. Để kiểm tra ảnh hưởng của quy tắc này, biến thể overlap phân bổ khối lượng theo phần giao. Với đoạn r, độ dài giao được tính bằng:

$$\ell_{or}=\max\left\{0,\min\left(e_o+1,\frac{(r+1)T_d}{m}\right)-\max\left(s_o,\frac{rT_d}{m}\right)\right\}.$$

Đặt l_o = e_o − s_o + 1. Trọng số overlap đơn vị là u_or = ℓ_or/l_o, có tổng theo các đoạn bằng một. Biến thể duration dùng u_or l_o, tức chính độ dài giao; biến thể căn bậc hai dùng u_or √l_o để giảm ảnh hưởng tương đối của các khoảng rất dài. Các đóng góp được cộng theo cặp đoạn–từ.

Sau khi lọc từ, khối thời gian của các biến thể duration được nhân với N_d chia cho tổng khối lượng của nó. Khi tổng bằng không, khối thời gian giữ bằng không. Phép chuẩn hóa diễn ra theo clip, trước khi nối với C, nhờ đó tổng của biểu diễn ghép vẫn bằng 2N_d. Duration thay tỷ trọng giữa các occurrence, không tăng tổng trọng số một clip chỉ vì các khoảng của clip đó dài hơn.

[FIG:encoding]

Hình 3.2 Minh họa midpoint và phân bổ theo phần giao của khoảng bao

Bảng 3.2 Ví dụ tự dựng cho clip dài 12 bước và ba đoạn bằng nhau

| Từ | Khoảng inclusive | Hard3 | Overlap đơn vị | Duration thô |
|---|---|---|---|---|
| A | [0, 11] | (0; 1; 0) | (1/3; 1/3; 1/3) | (4; 4; 4) |
| B | [2, 5] | (1; 0; 0) | (1/2; 1/2; 0) | (2; 2; 0) |
| C | [8, 8] | (0; 0; 1) | (0; 0; 1) | (0; 0; 1) |

Trong ví dụ, C = (1, 1, 1). Hard3 và overlap đều có khối lượng thời gian bằng 3; duration thô có khối lượng 17 và cần nhân 3/17. Tổng trọng số thời gian của A, B, C sau chuẩn hóa lần lượt là 36/17, 12/17 và 3/17. Ví dụ chỉ cho thấy sự khác nhau về mã hóa; nó không chứng minh phương án nào tạo phân cụm tốt hơn.

Đối chứng shuffle hoán vị các cặp đầu mút giữa occurrence trong cùng clip, giữ từ của mỗi occurrence. Phép thử làm thay đổi liên hệ giữa graphword với vị trí và độ dài, không chỉ phá thứ tự thuần túy. Nhánh khởi tạo và đồ thị vẫn dùng hard3 thật. Vì vậy, đối chứng này kiểm tra thông tin khoảng trong likelihood, không loại mọi thông tin thời gian khỏi toàn hệ thống. Overlap và duration tạo số thực; mô hình MAP tiếp nhận chúng như trọng số likelihood, còn Gibbs chỉ áp dụng cho biểu diễn có số đếm nguyên.

### 3.3.3 Đồ thị tương đồng và khởi tạo Spectral

Gọi h_dj là cột hard3 được giữ cho nhánh đồ thị và df_j là số clip train có cột này khác không. Vector trước chuẩn hóa có thành phần:

$$\widetilde{g}_{dj}=\log(1+h_{dj})\log\frac{D}{df_j},\qquad g_d=\frac{\widetilde{g}_d}{\|\widetilde{g}_d\|_2}.$$

Vector không có độ lớn được giữ bằng không. Hiện thực kế thừa chuyển số đếm sang float32 trước phép log, sau đó nhân IDF và chuẩn hóa; chi tiết số học này được giữ khi tái lập. Các giá trị TF-IDF chỉ dùng cho tương đồng, không thay thế số đếm X trong likelihood đa thức.

Đặt q = min(⌈√D⌉, D − 1). Với khoảng cách Euclid δ_dj giữa g_d và g_j, mỗi clip chọn q láng giềng gần nhất, bỏ chính nó. Thang cục bộ σ_d là khoảng cách đến láng giềng thứ q. Khi σ_d gần không, hiện thực thay bằng trung vị các thang dương hoặc bằng một nếu không có thang dương. Một cạnh được giữ nếu ít nhất một trong hai đầu chọn đầu còn lại. Trọng số chưa chuẩn hóa là:

$$\widetilde{W}_{dj}=\exp\left(-\frac{\delta_{dj}^{2}}{\sigma_d\sigma_j}\right).$$

Các cặp không thuộc hỗ trợ có trọng số bằng không; đường chéo bằng không. Chia toàn bộ ma trận cho tổng trọng số chia D tạo W đối xứng có bậc có trọng số trung bình bằng một. Đặt L = diag(W1) − W. Đây là đồ thị giữa clip, khác đồ thị khoảng dùng trích graphlet bên trong clip.

Spectral Clustering trên W tạo K cụm khởi tạo. Nhãn cụm được đánh số lại theo lần xuất hiện đầu tiên để loại khác biệt chỉ do hoán vị tên. Với nhãn z_d và 0 < ε < 1, khởi tạo phân phối chủ đề là:

$$\theta_{dk}^{(0)}=(1-\varepsilon)\mathbf{1}(z_d=k)+\frac{\varepsilon}{K}.$$

Khởi tạo Φ bằng chuẩn hóa từng hàng của ΘᵀX cộng phần dư prior b. Các eigenvector không được đưa trực tiếp thành xác suất. Cả Θ và Φ tiếp tục thay đổi trong huấn luyện; nhãn ban đầu được lưu riêng để kiểm tra ảnh hưởng của khởi tạo. Phép khởi tạo này không phải thuật toán ước lượng moment cho LDA và không mang bảo đảm tối ưu toàn cục.

### 3.3.4 Mô hình chủ đề và mục tiêu MAP

Mỗi hàng θ_d là phân phối của clip trên K chủ đề; mỗi hàng φ_k là phân phối của chủ đề trên từ mở rộng, gồm cả chỉ số kênh. Với biểu diễn ghép, Θ có kích thước D × K và Φ có kích thước K × (m + 1)V. Xác suất từ w trong clip d bằng tổng θ_dk φ_kw qua các chủ đề. Với số đếm nguyên, log-likelihood sau khi bỏ hằng số tổ hợp có dạng tổng X_dw log(Σ_k θ_dk φ_kw). Với các trọng số thực, cùng biểu thức được hiểu là weighted likelihood hoặc power likelihood, không giả định rằng trọng số phân số là số token độc lập.

TriG-LDA dùng prior Dirichlet và phạt Laplacian. Với đồ thị train cố định, prior trên Θ tỷ lệ với tích các mật độ Dirichlet nhân exp(−λ tr(ΘᵀLΘ)). Đồ thị được suy ra từ dữ liệu, nên đây là một cấu trúc điều chuẩn có điều kiện; phương pháp không đề xuất mô hình sinh độc lập cho chính W. Đặt α = 1 + a, β = 1 + b với a, b dương. Mục tiêu tối ưu là:

$$J(\Theta,\Phi)=\sum_{d,w}X_{dw}\log\left(\sum_k\theta_{dk}\phi_{kw}\right)+a\sum_{d,k}\log\theta_{dk}+b\sum_{k,w}\log\phi_{kw}-\lambda\operatorname{tr}(\Theta^T L\Theta).$$

Các hàng Θ và Φ thuộc simplex và có thành phần dương. Hai tổng log của prior hạn chế nghiệm chạm biên xác suất bằng không. Phạt Laplacian có đẳng thức:

$$\operatorname{tr}(\Theta^T L\Theta)=\frac{1}{2}\sum_{d,j}W_{dj}\|\theta_d-\theta_j\|_2^2.$$

Do đó cạnh mạnh làm tăng chi phí khi hai phân phối khác nhau. Nếu đồ thị nối nhầm các hoạt động, phạt này có thể kéo chúng gần nhau. Mô hình không bảo đảm tăng chất lượng phân cụm theo nhãn tham chiếu chỉ vì J tăng. Likelihood đo độ phù hợp với biểu diễn và giả thiết của mô hình, còn V-measure ở Chương 4 đo sự phù hợp với một phân loại bên ngoài.

Hệ số λ được đặt bằng ρ nhân khối lượng trung bình mỗi clip train. Cách đặt này giúp diễn giải cường độ điều chuẩn theo quy mô dữ liệu đi vào likelihood; ρ vẫn là siêu tham số cần kiểm chứng. Khi số kênh tăng, b được chia theo số kênh để giữ tổng phần dư prior từ ở cùng quy mô. Điều này không giữ nguyên tổng nồng độ Dirichlet, vì β còn có phần cộng một. Prior MAP cũng khác prior của nhánh Gibbs; không thể quy toàn bộ khác biệt giữa hai bộ học cho riêng thông tin thời gian.

### 3.3.5 Cập nhật bằng generalized EM

Tại bước E, trách nhiệm chủ đề đối với một từ có số đếm khác không là:

$$r_{dwk}=\frac{\theta_{dk}\phi_{kw}}{\sum_{l=1}^{K}\theta_{dl}\phi_{lw}}.$$

Số đếm kỳ vọng được cộng thành A_dk = Σ_w X_dw r_dwk + a và B_kw = Σ_d X_dw r_dwk + b. Bước cập nhật Φ là chuẩn hóa B theo hàng. Khi λ = 0, cập nhật Θ cũng là chuẩn hóa A theo hàng. Trường hợp có đồ thị cần giải sự phụ thuộc giữa các clip.

Giữ các hàng khác cố định, đặt δ_d = Σ_j W_dj và S_dk = Σ_j W_dj θ_jk. Phần mục tiêu phụ thuộc hàng θ_d tương đương cực đại của Σ_k A_dk log θ_dk − λδ_d‖θ_d‖² + 2λS_d·θ_d trên simplex. Đây là bài toán cực đại lõm nghiêm ngặt khi A_dk > 0. Điều kiện dừng theo từng tọa độ cho phương trình:

$$2\lambda\delta_d\theta_{dk}^{2}+(\nu_d-2\lambda S_{dk})\theta_{dk}-A_{dk}=0.$$

Chọn nghiệm dương và tìm nhân tử ν_d sao cho tổng các thành phần bằng một. Tổng này giảm theo ν_d, nên có thể giải bằng chia đôi. Hiện thực dùng hai dạng tương đương của nghiệm dương để giảm triệt tiêu số học, rồi chuẩn hóa lại hàng. Nếu λδ_d quá nhỏ, nghiệm trở về A_d chia tổng A_d.

```text
Hàm SOLVE_ROW(A, S, δ, λ)
1. Nếu λδ gần 0, trả A / tổng(A).
2. Đặt q = 2λδ và c = 2λS.
3. lo = min(c) − q − tổng(A); hi = max(c) + tổng(A).
4. Lặp chia đôi theo ngân sách số học đã chọn:
   ν = (lo + hi)/2; B_k = ν − c_k.
   R_k = căn(B_k² + 4qA_k).
   θ_k = 2A_k/(R_k + B_k) nếu B_k ≥ 0;
         (R_k − B_k)/(2q) nếu B_k < 0.
   Nếu tổng(θ) > 1, đặt lo = ν; ngược lại đặt hi = ν.
5. Trả θ / tổng(θ).
```

Các hàng Θ được cập nhật theo Gauss–Seidel: một hàng mới lập tức tham gia tổng láng giềng của các hàng tiếp theo. Số lượt quét hàng trong một bước M được định trước. Vì không tối đa hóa đồng thời toàn bộ Θ đến hội tụ trong mỗi bước, thuật toán được gọi là generalized EM. Mỗi cập nhật hàng cải thiện hàm phụ trợ trong điều kiện số học phù hợp; hiện thực kiểm tra thêm J trực tiếp sau mỗi vòng.

Điều kiện dừng kết hợp thay đổi tương đối của J và thay đổi lớn nhất của Θ, duy trì đủ số vòng liên tiếp sau một ngân sách tối thiểu. Ngân sách tối đa là điều kiện dừng riêng. Hết ngân sách không đồng nghĩa đã hội tụ; cờ hội tụ và trace phải được lưu. Tính lõm của bài toán một hàng cũng không làm mục tiêu chung theo Θ và Φ trở thành lồi, nên vẫn có thể tồn tại nhiều nghiệm phụ thuộc khởi tạo.

### 3.3.6 Đối chứng Gibbs và loại bỏ thành phần

Để phân biệt hiệu ứng biểu diễn với bộ suy luận, thiết kế có nhánh Gibbs trên số đếm nguyên. Khởi tạo ngẫu nhiên gán chủ đề cho token bằng bộ sinh số ngẫu nhiên. Khởi tạo theo Spectral gán một tỷ lệ token vào chủ đề của cụm chứa clip, phần còn lại được gán ngẫu nhiên. Sau đó phải dựng lại bảng clip–chủ đề, bảng từ–chủ đề và tổng token chủ đề từ chính các token, kiểm tra mọi tổng biên trước khi lấy mẫu.

Nhánh nguồn của thư viện có quy tắc khởi tạo tuần hoàn trước lấy mẫu, vì vậy đối chứng khởi tạo ngẫu nhiên mới không được gọi là tái hiện từng số của nguồn. Các nhánh Gibbs và MAP được báo với prior và ngân sách riêng. Hiệu ứng khởi tạo được đánh giá trong cùng bộ học và cùng X; hiệu ứng điều chuẩn được đánh giá giữa các MAP có cùng biểu diễn và khởi tạo.

Bảng 3.3 Thiết kế các phép loại bỏ và thay thế thành phần

| Phép so sánh | Thành phần thay đổi | Giới hạn diễn giải |
|---|---|---|
| Ngẫu nhiên và Spectral | Điểm khởi tạo | Giữ bộ học và biểu diễn tương ứng |
| Có và không phạt đồ thị | Hệ số ρ | Bỏ phạt vẫn có thể giữ khởi tạo Spectral |
| Hard3 và overlap | Quy tắc phân bổ occurrence | Cùng khối lượng nhưng khác trọng số từ–đoạn |
| Overlap và duration | Trọng số độ dài khoảng bao | Chuẩn hóa hàng trước khi ghép counts |
| Khoảng thật và shuffle | Liên hệ từ với vị trí và độ dài | Nhánh đồ thị vẫn giữ hard3 thật |
| Toàn clip, hard3 và ghép | Cấu trúc kênh đầu vào | Đồng thời thay số chiều và khối lượng |

### 3.3.7 Mã giả huấn luyện và các bất biến

Thuật toán 3.1 mô tả một lần học từ đầu. Tập chỉ số train là một đầu vào tường minh, còn nhãn hành vi không phải đối số. Khi triển khai nhiều seed, phải phân biệt các lần tối ưu thực với bản sao có cùng trạng thái. Với MAP khởi tạo Spectral, cùng phân hoạch sau chuẩn hóa tên cụm và cùng dữ liệu dẫn đến cùng đường tối ưu xác định; nếu tái dùng nghiệm, hồ sơ phải ghi rõ sự tái dùng đó.

```text
Thuật toán 3.1 FIT_TRIG_LDA
Đầu vào: occurrence và metadata của tập train; cấu hình đã chọn
Đầu ra: Θ, Φ, nhãn train, encoder, đồ thị và hồ sơ hội tụ
1. Học mask chủ đề từ document frequency của counts train.
2. Tạo X = [C, H0, H1, H2] bằng cùng mask graphword.
3. Học riêng mask và IDF hard3 trên train; biến đổi thành G.
4. Dựng W đối xứng; chuẩn hóa bậc trung bình bằng 1.
5. Phân cụm Spectral trên W; chuẩn hóa tên cụm thành z.
6. Khởi tạo Θ từ z; Φ = chuẩn hóa hàng của ΘᵀX + b.
7. Đặt λ = ρ × khối lượng trung bình hàng X; tính J ban đầu.
8. Lặp đến ngân sách tối đa:
   a. Tính trách nhiệm r từ Θ và Φ hiện tại.
   b. Cộng lại A và B từ đầu, gồm phần dư prior a và b.
   c. Φ mới = chuẩn hóa hàng của B.
   d. Cập nhật Θ bằng giải từng hàng theo Gauss–Seidel.
   e. Tính J mới; kiểm tra không giảm quá dung sai số học.
   f. Ghi trace, thay đổi Θ và thay đổi tương đối của J.
   g. Dừng khi cả hai thay đổi ổn định theo tiêu chí đã chọn.
9. Lưu trạng thái, cờ hội tụ và số vòng thực hiện.
10. Trả nhãn train = argmax theo hàng của Θ cuối.
```

Các bất biến cần kiểm tra gồm số đếm không âm, tổng khối lượng đúng quy tắc biểu diễn, tổng hàng xác suất bằng một và không có giá trị không hữu hạn. W phải đối xứng với đường chéo bằng không. Encoder chỉ được fit trên train; trace mục tiêu phải phù hợp dung sai. Những kiểm tra này xác nhận tính hợp lệ của phép tính, nhưng không thay thế đánh giá hiệu quả hoặc kiểm tra các giả định của dữ liệu.

## 3.4 Suy luận cho clip mới

### 3.4.1 Biến đổi bằng tham số đã học

Clip mới đi qua cùng quy tắc tạo occurrence, counts và đoạn thời gian. X_query dùng mask chủ đề; G_query dùng mask và IDF của nhánh đồ thị đã lưu. Không cập nhật document frequency bằng tập kiểm tra. Vì xác định đoạn cần biết T_query, phương pháp hiện tại xử lý clip đã hoàn tất. Việc nhận một clip mới không biến hệ thống thành mô hình học liên tục hoặc mô hình nhân quả trên luồng chưa biết điểm kết thúc.

### 3.4.2 Suy ra phân phối chủ đề mới

Hình 3.3 trình bày ranh giới giữa trạng thái train được giữ cố định và phần phân phối cần suy ra cho clip mới. Các liên kết trong suy luận đi từ query đến train; không có cạnh giữa các query.

[FIG:query]

Hình 3.3 Suy luận clip mới với trạng thái train giữ cố định

Φ và Θ_train được cố định. Khi có điều chuẩn, mỗi query chọn q láng giềng trong train. Thang của query là khoảng cách đến láng giềng thứ q; thang train được tính theo cùng quy tắc trong tập học. Kernel tự điều chỉnh tạo trọng số, rồi mỗi hàng query được chuẩn hóa về tổng một. Không có cạnh giữa các query, nên thêm clip kiểm tra khác không cung cấp thêm thông tin để tối ưu một clip đang xét.

Với liên kết l_qj, mục tiêu riêng cho query q gồm likelihood với Φ cố định, prior aΣ_k log θ_qk và phạt λΣ_j l_qj‖θ_q − θ_j‖². Bỏ các hằng số theo θ_q, bài toán cập nhật hàng có cùng dạng đã trình bày ở mục 3.3.5. Hệ số λ được giữ từ train; không tính lại theo độ dài clip kiểm tra. Khởi tạo θ_q bằng phân phối đều và lặp tính trách nhiệm, giải hàng cho đến tiêu chí dừng hoặc ngân sách suy luận.

```text
Thuật toán 3.2 INFER_CLIP
Đầu vào: mô hình đã học; một hoặc nhiều clip mới hoàn tất
Đầu ra: Θ_query, mã chủ đề và thông tin hội tụ
1. Tạo X_query và G_query bằng encoder train cố định.
2. Nếu ρ > 0, dựng liên kết query–train và chuẩn hóa từng hàng.
3. Tính S_query = links × Θ_train và bậc từng query.
4. Khởi tạo mỗi hàng Θ_query bằng 1/K.
5. Lặp đến ngân sách suy luận:
   a. Tính số đếm kỳ vọng với Φ cố định.
   b. Cộng prior a; giải từng hàng với S_query và λ_train.
   c. Dừng khi thay đổi Θ_query ổn định dưới ngưỡng.
6. Trả Θ_query và argmax; giữ nguyên toàn bộ trạng thái train.
```

Hiện thực kiểm tra dừng theo thay đổi lớn nhất trong batch. Bởi vậy, chạy riêng và chạy cùng nhiều query có thể khác số vòng, dù không có cạnh query–query. Tính độc lập được kiểm tra bằng độ khớp nghiệm trong dung sai số học. Nếu X_query bằng không, likelihood không đóng góp: prior đối xứng cho nghiệm đều khi không có graph, còn các láng giềng train cùng prior xác định nghiệm khi có graph. Trường hợp hòa argmax là quy tắc gán kỹ thuật, không phải bằng chứng nhận diện được hoạt động.

### 3.4.3 Phân biệt nhãn train và nhãn clip mới

Nhãn train lấy từ argmax của Θ cuối trong phép fit, khi Θ và Φ cùng được tối ưu. Gọi suy luận trên chính tập train lại là một phép fold-in với Φ cố định; kết quả không mặc nhiên thay thế Θ_train. Vì vậy, đánh giá toàn tập phải dùng nhãn đã học, còn đánh giá clip giữ riêng dùng Θ_query. Mã chủ đề chỉ có ý nghĩa trong một mô hình và có thể hoán vị giữa các lần học. Không nối trực tiếp mã số từ nhiều fold rồi chấm như một phân hoạch duy nhất.

### 3.4.4 Ví dụ một bước suy luận

Xét ví dụ tự dựng có hai chủ đề và hai cột từ đang có số đếm x = (2, 1). Chỉ xét hai cột này để minh họa trách nhiệm; ví dụ không đại diện cho kích thước biểu diễn thật. Cho θ ban đầu = (0,5; 0,5), φ₁ = (0,8; 0,2), φ₂ = (0,3; 0,7). Trách nhiệm của chủ đề thứ nhất đối với từ thứ nhất bằng 0,8/1,1 = 0,7273; đối với từ thứ hai bằng 0,2/0,9 = 0,2222.

Số đếm kỳ vọng của hai chủ đề lần lượt xấp xỉ 1,6768 và 1,3232. Nếu phần dư prior a = 0,5 và không có graph, chuẩn hóa sau khi cộng prior cho θ mới xấp xỉ (0,5442; 0,4558). Một bước đã chuyển phân phối khỏi trạng thái đều; vẫn cần tiếp tục lặp theo tiêu chí dừng. Khi có graph, bước chuẩn hóa đơn giản được thay bằng bộ giải hàng để cân bằng số đếm kỳ vọng với phân phối láng giềng. Ví dụ không sử dụng tên lớp, không thay Φ và không suy ra độ tin cậy đã hiệu chuẩn cho một hành vi cụ thể.

## 3.5 Chi phí tính toán và khả năng tái lập

### 3.5.1 Chi phí theo kích thước bài toán

Với n_x phần tử khác không của X, bước tính trách nhiệm có chi phí tỷ lệ n_xK. Chuẩn hóa Φ cần xử lý K lần số chiều từ mở rộng. Với E cạnh, việc duy trì tổng láng giềng cần khối lượng tính toán tỷ lệ EK cho mỗi lượt quét. Mỗi hàng còn giải phương trình bằng một số vòng chia đôi cố định; nếu có B vòng chia đôi và S lượt quét, thành phần giải hàng có bậc O(SDKB). Chi phí huấn luyện topic tăng theo số vòng EM thực hiện.

Các ước lượng trên không bao gồm toàn bộ đường xử lý. Hiện thực dựng biểu diễn đồ thị dạng đặc và tính khoảng cách giữa các cặp clip; riêng ma trận khoảng cách cần bộ nhớ bậc D². Bước Spectral còn phụ thuộc phép phân rã phổ và thủ tục gán cụm. Vì vậy, không thể gọi toàn hệ thống tuyến tính theo số clip chỉ vì X thưa. Ở suy luận, tìm láng giềng yêu cầu so query với train; hiện thực còn tính thang train trong bước tạo liên kết.

Chi phí trích QSR, tạo graphlet, chuẩn bị ma trận, dựng đồ thị, học chủ đề và suy luận phải được tách khi báo thời gian. Đọc đặc trưng đã chuẩn bị rồi tối ưu mô hình mới là học lại từ đặc trưng, không đồng nghĩa chạy lại cảm nhận từ video. Tương tự, đọc checkpoint để chấm dự đoán là kiểm tra kết quả, không phải huấn luyện mới. Phân biệt này làm rõ phạm vi của thời gian và số lượt fit được báo ở Chương 4.

### 3.5.2 Trạng thái lưu và giao diện tái lập

Một mô hình có thể tái sử dụng cần lưu cấu hình, thứ tự từ, các mặt nạ, IDF, Θ_train, Φ, biểu diễn train cho đồ thị và thông tin kernel. Hồ sơ thí nghiệm cần thêm chỉ số train/test, seed, số vòng, cờ hội tụ, trace mục tiêu, dự đoán và định danh phiên bản mã/dữ liệu. Giá trị băm giúp xác nhận các tệp đang dùng có khớp hồ sơ đã khóa, nhưng không tự chứng minh thuật toán đúng; nó cần đi cùng kiểm tra xác suất, chia tập và tính lại chỉ số.

Giao diện fit nhận dữ liệu và chỉ số train, trả trạng thái mô hình cùng nhãn đã học. Giao diện transform trả phân phối chủ đề cho clip mới; predict lấy argmax của phân phối này. Đường dẫn máy cá nhân không thuộc thiết kế toán học và được chuyển sang phụ lục thực thi. Khi có cơ chế tái dùng nghiệm hoặc tiếp tục checkpoint, hồ sơ phải phân biệt rõ với khởi tạo và tối ưu mới. Các seed lặp trên cùng dữ liệu đo nhạy khởi tạo, không tạo thêm mẫu dữ liệu độc lập.

## 3.6 Tổng kết chương

TriG-LDA kết hợp số đếm toàn clip và vị trí tương đối ba đoạn trong một mô hình chủ đề có prior Dirichlet, khởi tạo bằng phân hoạch Spectral và điều chuẩn phân phối theo đồ thị. Phương pháp giữ đầu ra Θ và Φ thực, tối ưu bằng generalized EM và suy luận clip mới khi cố định trạng thái train. Những thành phần này tạo các giả thuyết kiểm chứng được, nhưng không bảo đảm ưu thế trước mọi đối chứng hoặc chuyển tốt sang ngày khác. Chương 4 hiện thực hóa thiết kế trên dữ liệu cụ thể, đối chiếu từng thành phần và công bố cả giới hạn hội tụ lẫn các trường hợp thất bại.
