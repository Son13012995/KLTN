# Chương 3 Phương pháp TSSC và mở rộng TriG-LDA

Chương này trình bày phương pháp phân cụm phổ ba phân đoạn thời gian TSSC và phần mở rộng xác suất TriG-LDA. TSSC là phương pháp phân nhóm chính: vị trí tương đối của graphlet được mã hóa vào biểu diễn TF-IDF, từ đó xây dựng đồ thị tương đồng và phân cụm phổ. TriG-LDA sử dụng phân hoạch này để khởi tạo mô hình chủ đề, sau đó ước lượng phân phối clip–chủ đề và chủ đề–từ bằng generalized EM. Hai đầu ra được phân biệt trong thiết kế và đánh giá: nhãn cụm của TSSC mô tả phân hoạch quan sát; các phân phối của TriG-LDA hỗ trợ xem xét từ vựng và mức tham gia vào chủ đề.

## 3.1 Thiết kế tổng quan và ý tưởng kỹ thuật

### 3.1.1 Luồng xử lý của phương pháp

Đầu vào là các đoạn quan sát (clip) chứa chuỗi quan sát tư thế người và vị trí vật thể. Phương pháp kế thừa quy trình chuyển quan sát thành quan hệ không gian định tính (QSR), sau đó trích các cấu trúc đồ thị con (graphlet) [@duckworth2017]. Mỗi cấu trúc tương ứng với một graphword trong từ điển. Khác với cách cộng dồn toàn cục truyền thống, phương pháp chia mỗi clip thành ba phân đoạn thời gian tương đối theo trung điểm xuất hiện của graphlet.

[FIG:pipeline]

Hình 3.1 Luồng xử lý của phương pháp phân cụm phổ TSSC và mô hình chủ đề TriG-LDA

TSSC biến đổi số đếm ba đoạn bằng TF-IDF, tính khoảng cách giữa các clip và xây dựng đồ thị lân cận thích nghi cục bộ. Phân cụm phổ trên đồ thị cho nhãn $z_d\in\{1,\ldots,K\}$ của mỗi clip. Phân hoạch này là đầu ra chính của phương pháp.

Ở phần mở rộng, TriG-LDA nhận ma trận số đếm ghép gồm toàn clip và ba đoạn. Đồ thị từ TSSC vừa cung cấp khởi tạo, vừa tham gia mục tiêu MAP thông qua điều chuẩn Laplacian. Thuật toán generalized EM cập nhật ma trận phân phối clip–chủ đề $\Theta$ và chủ đề–từ $\Phi$. Từ vựng và tham số được học từ tập clip đang phân tích; nhãn hành vi tham chiếu không tham gia các bước cập nhật này. Số cụm $K$ và ranh giới clip là các điều kiện đầu vào.

### 3.1.2 Cơ sở lựa chọn các thành phần

Graphlet mô tả quan hệ thời gian cục bộ giữa các episode. Tuy nhiên, khi cộng các lần xuất hiện vào một histogram toàn clip, vị trí sớm hay muộn của mỗi mẫu không còn được phân biệt. Ba đoạn tương đối bổ sung thông tin này với số chiều hữu hạn, đồng thời cho phép so sánh các clip có chiều dài khác nhau. Khối toàn cục giữ lại mức phổ biến của mẫu khi thời điểm thực hiện thay đổi.

TSSC phân nhóm dựa trên quan hệ lân cận trong biểu diễn TF-IDF, thay vì chỉ xét số đếm graphword toàn clip. TriG-LDA biểu diễn mỗi clip bằng một phân phối trên các chủ đề ẩn [@blei2003]; ma trận $\Phi$ cho biết các graphword đặc trưng của mỗi chủ đề. Việc kết hợp mô hình chủ đề và điều chuẩn đồ thị có cơ sở từ các nghiên cứu về cấu trúc manifold và mạng tài liệu [@cai2008; @mei2008]. Chủ đề ẩn cần được diễn giải sau khi học, không tự mang tên hành vi do con người đặt.

### 3.1.3 Ký hiệu

Bảng 3.1 Ký hiệu chính của phương pháp đề xuất

| Ký hiệu | Ý nghĩa |
|---|---|
| $D,d$ | Số clip quan sát và chỉ số clip |
| $T_d$ | Chiều dài clip theo bước quan sát |
| $V_0,V,v$ | Số graphword ban đầu, số graphword giữ ở nhánh chủ đề và chỉ số từ |
| $m,r$ | Số đoạn thời gian và chỉ số đoạn; $m=3$ |
| $F,w$ | Số chiều biểu diễn ghép và chỉ số từ biểu diễn; $F=4V$ |
| $K,k$ | Số cụm hoặc số chủ đề được cung cấp và chỉ số cụm hoặc chủ đề |
| $s_o,e_o$ | Bước bắt đầu và kết thúc của lần xuất hiện $o$ |
| $C,H,X$ | Số đếm toàn cục, số đếm theo đoạn và ma trận ghép |
| $\Theta,\Phi$ | Phân phối clip–chủ đề và chủ đề–từ |
| $\tau_{\mathrm{df}}$ | Ngưỡng tần suất tài liệu dùng khi lọc từ hoặc cột từ–đoạn |
| $P$ | Số cột từ–đoạn được giữ ở nhánh TF-IDF |
| $W,\delta_i,D_\delta$ | Ma trận trọng số cạnh, bậc có trọng số và ma trận đường chéo bậc |
| $L,L_{\mathrm{sym}}$ | Laplacian chưa chuẩn hóa dùng trong MAP và Laplacian đối xứng chuẩn hóa dùng trong TSSC |
| $U,Y$ | Ma trận vector riêng và tọa độ phổ đưa vào K-means |
| $a,b$ | Phần dư tham số tiên nghiệm: $a=\alpha-1$, $b=\beta-1$ |
| $\rho,\lambda$ | Hệ số điều chuẩn tương đối và hệ số phạt trong mục tiêu |

## 3.2 Dữ liệu đầu vào và mã hóa quan hệ

### 3.2.1 Chuỗi quan sát và quan hệ định tính

Mỗi clip gồm các quan sát có thứ tự, chứa thông tin khớp cơ thể, vị trí người, robot và vật thể. Từ tọa độ không gian, bộ mã hóa QSR xác định các quan hệ định tính (khoảng cách, hướng chuyển động). Các bước liên tiếp có cùng quan hệ tạo thành một episode. Quan hệ thời gian giữa các episode cùng quan hệ không gian tạo thành cấu trúc graphlet. Đầu vào của bài toán là tập hợp các graphlet đã được trích xuất từ dữ liệu cảm biến.

Thiết kế giả định ranh giới clip đã xác định, các tọa độ cần thiết có cùng hệ tham chiếu, và số cụm được cung cấp với $1\le K<D$. Bộ lọc phải giữ được ít nhất một cột đặc trưng. Tập clip được phân tích như một tập quan sát hoàn chỉnh; việc tự tìm ranh giới hoạt động và tự xác định $K$ thuộc hướng mở rộng.

### 3.2.2 Graphword và lần xuất hiện

Một graphword định danh cấu trúc của graphlet, còn một lần xuất hiện xác định vị trí của cấu trúc đó trong clip. Với clip $d$, tập lần xuất hiện được ký hiệu:

$$\mathcal{O}_d=\{(v_o,s_o,e_o)\},\qquad 0\le s_o\le e_o<T_d.$$

Khoảng bao $[s_o,e_o]$ gồm các episode thuộc graphlet, với hai đầu mút đều được tính theo bước quan sát. Để xác định vị trí tương đối của một lần xuất hiện, phương pháp dùng trung điểm $(s_o+e_o)/2$. Độ dài khoảng bao không nhất thiết bằng thời gian liên tục của một hành vi vật lý vì các episode có thể chỉ chiếm một phần khoảng này.

### 3.2.3 Lọc từ vựng theo tần suất tài liệu

Tần suất tài liệu của graphword là số clip chứa ít nhất một lần xuất hiện của từ đó. Ở nhánh chủ đề, từ được giữ khi tần suất đạt ngưỡng $\tau_{\mathrm{df}}$. Bộ lọc tạo từ vựng có kích thước $V$ và được áp dụng thống nhất cho khối toàn clip cùng cả ba khối thời gian.

TSSC có bộ lọc riêng trên từng cột từ–đoạn trong không gian ban đầu gồm $mV_0$ cột. Một graphword có thể xuất hiện trong nhiều clip nhưng chỉ hiếm khi nằm ở một đoạn cụ thể; vì vậy số cột TF-IDF được giữ, ký hiệu $P$, không nhất thiết bằng $mV$. Hai phép lọc có cùng nguyên tắc tần suất tài liệu nhưng khác đơn vị đếm cột. Ngưỡng sử dụng trong thực nghiệm được nêu ở Chương 4.

## 3.3 Phương pháp phân cụm phổ ba phân đoạn thời gian (TSSC)

### 3.3.1 Mã hóa vị trí tương đối bằng ba phân đoạn

Với lần xuất hiện $o$ trong clip $d$, trung điểm tương đối và đoạn thời gian tương ứng được xác định:

$$t_o=\frac{s_o+e_o}{2T_d},\qquad r_o=\min\{m-1,\operatorname{floor}(m t_o)\},\qquad m=3.$$

Các chỉ số $r_o \in \{0, 1, 2\}$ tương ứng với phân đoạn đầu, giữa và cuối clip. Số đếm toàn cục $C_{dv}$ và số đếm theo đoạn $H_{drv}$ được xác định bởi:

$$C_{dv}=\sum_{o\in\mathcal{O}_d}\mathbf{1}(v_o=v),\qquad H_{drv}=\sum_{o\in\mathcal{O}_d}\mathbf{1}(v_o=v)\mathbf{1}(r_o=r).$$

TSSC sử dụng các số đếm theo đoạn $H$ sau bộ lọc cột từ–đoạn. Nhánh TriG-LDA dùng bộ lọc graphword để tạo biểu diễn ghép:

$$\boldsymbol{x}_d=[\boldsymbol{C}_d,\boldsymbol{H}_{d0},\boldsymbol{H}_{d1},\boldsymbol{H}_{d2}]\in\mathbb{N}_0^{4V}.$$

Mỗi lần xuất hiện được giữ đóng góp một đơn vị vào khối toàn clip và một đơn vị vào một khối thời gian. Tổng hàng của $X$ vì vậy bằng $2N_d$, với $N_d$ là số lần xuất hiện còn lại sau bộ lọc chủ đề. Hai khối là hai cách mã hóa cùng quan sát, không phải hai tập quan sát độc lập.

[FIG:encoding]

Hình 3.2 Ghép số đếm toàn cục và ba đoạn theo trung điểm

Bảng 3.2 Ví dụ mã hóa ba lần xuất hiện trong clip dài 12 bước

| Graphword | Khoảng xuất hiện | Trung điểm theo bước | Trung điểm tương đối | Đoạn được chọn |
|---|---|---|---|---|
| A | [0, 11] | 5,5 | 0,4583 | Giữa, $r=1$ |
| B | [2, 5] | 3,5 | 0,2917 | Đầu, $r=0$ |
| C | [8, 8] | 8 | 0,6667 | Cuối, $r=2$ |

Theo thứ tự từ A, B, C, khối toàn cục là $(1,1,1)$; ba khối thời gian lần lượt là $(0,1,0)$, $(1,0,0)$ và $(0,0,1)$. Vector ghép có 12 chiều và tổng bằng 6.

### 3.3.2 Biểu diễn TF-IDF phân đoạn và đồ thị thích nghi cục bộ

Gọi $h_{dj}$ là số đếm ở cột từ–đoạn $j$, và $\mathrm{df}_j$ là số clip chứa từ–đoạn đó. Trọng số sublinear TF-IDF và vector chuẩn hóa $L_2$ được tính bằng:

$$\widetilde{g}_{dj}=\log(1+h_{dj})\log\frac{D}{\mathrm{df}_j},\qquad \boldsymbol{g}_d=\frac{\widetilde{\boldsymbol{g}}_d}{\|\widetilde{\boldsymbol{g}}_d\|_2}.$$

Vector có chuẩn bằng không được giữ bằng không. Phép log giảm ảnh hưởng của số đếm lớn; IDF giảm trọng số của cột phổ biến trên nhiều clip. Trọng số này chỉ áp dụng ở nhánh đồ thị; $X$ trong mô hình chủ đề vẫn là số đếm nguyên không âm.

Khoảng cách giữa hai clip $i$ và $j$ là $\Delta_{ij}=\|\boldsymbol{g}_i-\boldsymbol{g}_j\|_2$. Mỗi clip chọn $q=\min\{\lceil\sqrt{D}\rceil,D-1\}$ láng giềng gần nhất, loại chính nó. Gọi $\sigma_i$ là khoảng cách từ clip $i$ tới láng giềng thứ $q$. Bán kính gần không được thay bằng trung vị các bán kính dương; nếu mọi bán kính bằng không thì dùng giá trị thay thế bằng một. Theo cơ chế tỷ lệ cục bộ của Zelnik-Manor và Perona [@zelnik2004], ma trận tương đồng được xác định bởi:

$$\widetilde{W}_{ij}=\begin{cases}\exp\left(-\frac{\Delta_{ij}^{2}}{\sigma_i\sigma_j}\right),&j\in\mathcal{N}_q(i)\ \text{hoặc}\ i\in\mathcal{N}_q(j),\\0,&\text{ngược lại}.\end{cases}$$

Đặt $\widetilde{W}_{ii}=0$ và chuẩn hóa ma trận tương đồng theo bậc có trọng số trung bình:

$$W=\frac{\widetilde{W}}{D^{-1}\sum_{i,j}\widetilde{W}_{ij}},\qquad \delta_i=\sum_jW_{ij},\qquad D_\delta=\operatorname{diag}(\boldsymbol{\delta}).$$

Từ cùng $W$, hai dạng Laplacian được dùng cho hai mục đích khác nhau:

$$L=D_\delta-W,\qquad L_{\mathrm{sym}}=I-D_\delta^{-1/2}WD_\delta^{-1/2}.$$

$L_{\mathrm{sym}}$ xác định không gian phổ của TSSC; $L$ tạo số hạng phạt trong TriG-LDA. Đồ thị phải có các bậc dương để phép nghịch đảo căn bậc hai được xác định. Việc chia $W$ cho một hằng số dương không thay đổi $L_{\mathrm{sym}}$, nhưng xác định thang đo của mức điều chuẩn ở nhánh MAP.

### 3.3.3 Thuật toán phân cụm phổ TSSC

Phân cụm phổ giải bài toán thư giãn của phép cắt chuẩn hóa [@luxburg2007]. Với các cụm $A_1,\ldots,A_K$, chi phí cắt chuẩn hóa là tổng tỷ lệ trọng số cạnh đi ra khỏi cụm trên tổng bậc trong cụm. TSSC tìm $K$ vector riêng ứng với $K$ giá trị riêng nhỏ nhất của $L_{\mathrm{sym}}$, kể cả vector riêng đầu tiên, tạo ma trận $U\in\mathbb{R}^{D\times K}$.

Tọa độ đưa vào K-means được khôi phục theo bậc của đồ thị:

$$Y=D_\delta^{-1/2}U,\qquad y_{dk}=\frac{u_{dk}}{\sqrt{\delta_d}}.$$

Áp dụng K-means trên các hàng của $Y$ cho nhãn $z_d\in\{1,\ldots,K\}$. Đây là phép đổi thang theo bậc, phù hợp với tọa độ phổ được sử dụng trong hiện thực thực nghiệm. Không có bước chuẩn hóa từng hàng $U$ về chuẩn một. K-means được chạy với nhiều khởi tạo và chọn nghiệm có tổng bình phương khoảng cách nội cụm nhỏ nhất. Phép thư giãn phổ và K-means không bảo đảm nghiệm tối ưu toàn cục cho bài toán phân hoạch rời rạc.

```algorithm
Thuật toán 3.1 Phân cụm phổ ba phân đoạn thời gian TSSC
Đầu vào: Các clip và lần xuất hiện graphlet; số cụm $K$; ngưỡng $\tau_{\mathrm{df}}$; số khởi tạo K-means $R$.
Đầu ra: Nhãn cụm $z_d$ của mỗi clip; ma trận trọng số cạnh $W$.
1: Gán mỗi lần xuất hiện vào một trong $m=3$ đoạn bằng trung điểm tương đối; lập $H$.
2: Lọc các cột từ–đoạn theo $\tau_{\mathrm{df}}$; tính TF-IDF và chuẩn hóa các vector $\boldsymbol{g}_d$.
3: Tính khoảng cách; chọn lân cận, bán kính cục bộ và các cạnh đối xứng; tạo $W$.
4: Tính $D_\delta$ và $L_{\mathrm{sym}}$; lấy $K$ vector riêng nhỏ nhất thành $U$.
5: Tạo $Y=D_\delta^{-1/2}U$; chạy K-means trên các hàng của $Y$ với $R$ khởi tạo.
6: Trả nhãn của nghiệm có tổng bình phương khoảng cách nội cụm nhỏ nhất và $W$.
```

## 3.4 Mô hình chủ đề điều chuẩn đồ thị TriG-LDA

### 3.4.1 Mô hình xác suất và mục tiêu MAP

Để cung cấp phân phối chủ đề $\Theta$ và từ vựng đặc trưng $\Phi$, TriG-LDA kết hợp số đếm ghép $X$ với đồ thị $W$. Mỗi hàng của $\Theta$ và $\Phi$ là một phân phối xác suất; xác suất từ $w$ trong clip $d$ là $p(w\mid d)=\sum_k\theta_{dk}\phi_{kw}$. Với tiên nghiệm Dirichlet đối xứng có $\alpha=1+a$, $\beta=1+b$ và $a,b>0$, mục tiêu MAP sau khi bỏ hằng số là:

$$\mathcal{J}(\Theta,\Phi)=\sum_{d,w}x_{dw}\log\left(\sum_k\theta_{dk}\phi_{kw}\right)+a\sum_{d,k}\log\theta_{dk}+b\sum_{k,w}\log\phi_{kw}-\lambda\operatorname{tr}(\Theta^\top L\Theta).$$

Thành phần phạt dùng Laplacian chưa chuẩn hóa:

$$\operatorname{tr}(\Theta^\top L\Theta)=\frac{1}{2}\sum_{i,j}W_{ij}\|\boldsymbol{\theta}_i-\boldsymbol{\theta}_j\|_2^2.$$

Cạnh mạnh tạo mức phạt lớn khi hai clip có phân phối chủ đề khác nhau. Hệ số $\lambda=\rho D^{-1}\sum_{d,w}x_{dw}$ đặt mức phạt theo khối lượng số đếm trung bình; $b=b_0/(m+1)$ là phần dư tiên nghiệm từ vựng sau khi chia cho số khối biểu diễn. Đồ thị được giữ cố định trong quá trình tối ưu.

Phân hoạch TSSC xác định khởi tạo $\Theta$. Với $0<\varepsilon<1$, xác suất ban đầu được làm trơn để mọi thành phần dương:

$$\theta_{dk}^{(0)}=(1-\varepsilon)\mathbf{1}(z_d=k)+\frac{\varepsilon}{K}.$$

Phân phối từ ban đầu được tính từ số đếm có trọng số:

$$\phi_{kw}^{(0)}=\frac{\sum_d\theta_{dk}^{(0)}x_{dw}+b}{\sum_u\sum_d\theta_{dk}^{(0)}x_{du}+Fb}.$$

### 3.4.2 Tối ưu bằng generalized EM

Ở bước E, trách nhiệm của chủ đề $k$ đối với từ $w$ trong clip $d$ được tính toán:

$$r_{dwk}=\frac{\theta_{dk}\phi_{kw}}{\sum_{\ell}\theta_{d\ell}\phi_{\ell w}},\qquad n_{dk}=\sum_wx_{dw}r_{dwk},\qquad n_{kw}=\sum_dx_{dw}r_{dwk}.$$

Ở bước M, phân phối từ vựng $\Phi$ được cập nhật giải tích:

$$\phi_{kw}^{\mathrm{new}}=\frac{n_{kw}+b}{\sum_un_{ku}+Fb}.$$

Các hàng của $\Theta$ được tối ưu tuần tự theo phương pháp Gauss–Seidel thông qua giải thuật chia đôi.

### 3.4.3 Cập nhật hàng phân phối chủ đề bằng chia đôi

Với mỗi clip $d$, đặt $A_k=n_{dk}+a>0$ và $S_k=\sum_jW_{dj}\theta_{jk}$. Khi các hàng còn lại cố định, mục tiêu theo hàng là:

$$\max_{\boldsymbol{\theta}>0,\,\sum_k\theta_k=1}\left\{\sum_k A_k\log\theta_k-\lambda\delta_d\sum_k\theta_k^2+2\lambda\sum_kS_k\theta_k\right\}.$$

Điều kiện Lagrange với nhân tử $\nu$ đưa mỗi thành phần về phương trình bậc hai. Đặt $\gamma=2\lambda\delta_d$, $c_k=2\lambda S_k$ và $u_k=\nu-c_k$. Khi $\gamma>0$, nghiệm dương được tính theo hai dạng tương đương để giảm triệt tiêu số học:

$$\theta_k(\nu)=\begin{cases}\dfrac{2A_k}{\sqrt{u_k^2+4\gamma A_k}+u_k},&u_k\ge0,\\\dfrac{\sqrt{u_k^2+4\gamma A_k}-u_k}{2\gamma},&u_k<0.\end{cases}$$

Tổng $\sum_k\theta_k(\nu)$ giảm theo $\nu$. Nhân tử làm tổng bằng một được tìm bằng chia đôi trên khoảng $[\min_kc_k-\gamma-\sum_kA_k,\max_kc_k+\sum_kA_k]$. Khi $\lambda\delta_d=0$, nghiệm là $\theta_k=A_k/\sum_\ell A_\ell$.

```algorithm
Thuật toán 3.2 Cập nhật hàng bằng chia đôi
Đầu vào: Vector dương $\boldsymbol{A}$; tổng láng giềng $\boldsymbol{S}$; bậc $\delta$; hệ số $\lambda$; số bước chia đôi $B$.
Đầu ra: Hàng phân phối $\boldsymbol{\theta}$ khi các láng giềng cố định.
1: Nếu $\lambda\delta=0$, trả về $\boldsymbol{A}/\sum_kA_k$.
2: Đặt $\gamma=2\lambda\delta$ và $c_k=2\lambda S_k$.
3: Đặt $\nu_{\mathrm{lo}}=\min_kc_k-\gamma-\sum_kA_k$ và $\nu_{\mathrm{hi}}=\max_kc_k+\sum_kA_k$.
4: Lặp $B$ bước: lấy $\nu=(\nu_{\mathrm{lo}}+\nu_{\mathrm{hi}})/2$.
5: Với mỗi chủ đề, đặt $u_k=\nu-c_k$ và tính nghiệm dương ổn định $\theta_k(\nu)$.
6: Nếu $\sum_k\theta_k>1$, đặt $\nu_{\mathrm{lo}}=\nu$; ngược lại đặt $\nu_{\mathrm{hi}}=\nu$.
7: Chuẩn hóa hàng vừa tính để tổng bằng một và trả về $\boldsymbol{\theta}$.
```

```algorithm
Thuật toán 3.3 Ước lượng mô hình chủ đề TriG-LDA
Đầu vào: Các clip quan sát; $K,m=3,\rho,a,b_0,\varepsilon,\tau_{\mathrm{df}}$; số lượt quét $S$ và điều kiện dừng.
Đầu ra: Phân phối clip–chủ đề $\Theta$ và phân phối chủ đề–từ $\Phi$.
1: Dùng Thuật toán 3.1 để thu được phân hoạch TSSC và ma trận $W$.
2: Lọc graphword toàn clip theo $\tau_{\mathrm{df}}$; tạo $X=[C,H_0,H_1,H_2]$ trên từ vựng chủ đề.
3: Đặt $b=b_0/4$, $\lambda=\rho D^{-1}\sum_{d,w}x_{dw}$; khởi tạo $\Theta$ từ nhãn TSSC và $\Phi$ từ số đếm có trọng số.
4: Lặp theo số vòng EM: tính trách nhiệm $r_{dwk}$, các số đếm kỳ vọng $n_{dk}$ và $n_{kw}$.
5: Cập nhật $\Phi$ bằng cách chuẩn hóa từng hàng $n_{kw}+b$.
6: Đặt $A_{dk}=n_{dk}+a$; tính $\boldsymbol{S}_d=\sum_jW_{dj}\boldsymbol{\theta}_j$ và $\delta_d=\sum_jW_{dj}$.
7: Trong mỗi lượt quét, cập nhật lần lượt hàng $\boldsymbol{\theta}_d$ bằng Thuật toán 3.2.
8: Với độ thay đổi hàng $\boldsymbol{u}$, cộng $W_{jd}\boldsymbol{u}$ vào $\boldsymbol{S}_j$ của mỗi láng giềng $j$.
9: Tính biến thiên tương đối của mục tiêu và biến thiên lớn nhất của $\Theta$; dừng khi đạt ngưỡng hoặc giới hạn vòng lặp.
10: Trả về $\Theta$ và $\Phi$; chủ đề trội của clip là $\operatorname{argmax}_k\theta_{dk}$.
```

## 3.5 Độ phức tạp tính toán và điều kiện hội tụ của mô hình

### 3.5.1 Chi phí tính toán và bộ nhớ

Gọi $n_x$ là số phần tử khác không của $X$, $E$ là số cạnh vô hướng và $P$ là số chiều nhánh đồ thị. Sau khi trích graphlet, việc lập histogram tuyến tính theo số lần xuất hiện. Tính trực tiếp khoảng cách mọi cặp clip cần $O(D^2P)$ phép toán và $O(D^2)$ bộ nhớ; sắp xếp từng hàng để chọn lân cận tốn $O(D^2\log D)$.

Chi phí tìm vector riêng phụ thuộc bộ giải, số vector cần tìm và cấu trúc của đồ thị. Phân rã ma trận đầy đủ có cận $O(D^3)$; bộ giải lặp có thể khai thác một phần phổ nhưng chi phí còn phụ thuộc dung sai và số vòng lặp. Với $R$ khởi tạo và $J$ vòng cập nhật, K-means trên $D$ vector $K$ chiều có chi phí $O(RJDK^2)$. Các chi phí này xác định giai đoạn phân nhóm chính TSSC.

Trong một vòng EM của TriG-LDA, tính trách nhiệm tốn $O(n_xK)$; cập nhật $\Phi$ tốn $O(KF)$. Với $S$ lượt quét và $B$ bước chia đôi mỗi hàng, cập nhật $\Theta$ tốn $O(S(EK+DKB))$. Tổng chi phí tối ưu qua $I$ vòng EM là:

$$O\left(I\left[n_xK+KF+S(EK+DKB)\right]\right).$$

Bộ nhớ của bước tối ưu MAP là $O(n_x+DK+KF+E)$ khi số đếm và cạnh được lưu thưa. Hiện thực dựng đồ thị sử dụng ma trận khoảng cách đầy đủ nên toàn quy trình vẫn có thành phần bộ nhớ $O(D^2)$. Nhánh TriG-LDA bổ sung chi phí tối ưu xác suất sau khi TSSC đã tạo phân hoạch; nó được dùng khi cần các phân phối chủ đề và từ vựng đặc trưng.

### 3.5.2 Điều kiện hội tụ

Với $A_k>0$, ma trận Hessian của mục tiêu theo từng hàng có các phần tử đường chéo $-A_k/\theta_k^2-2\lambda\delta_d<0$, do đó bài toán tối ưu từng hàng là lõm nghiêm ngặt và có nghiệm duy nhất trong miền xác suất dương.

Trong số học chính xác, bước E xây dựng hàm phụ của EM, cập nhật $\Phi$ tối đa hóa phần tương ứng và các lượt quét theo hàng làm tăng phần theo $\Theta$. Khi đồ thị cố định và mỗi cập nhật được giải đủ chính xác, mục tiêu MAP không giảm. Các xác suất không vượt quá một nên các hạng log không dương; năng lượng Laplacian không âm và $\lambda\ge0$. Mục tiêu được chặn trên, do đó dãy giá trị mục tiêu đơn điệu hội tụ.

Hội tụ của giá trị mục tiêu không bảo đảm nghiệm tối ưu toàn cục hoặc một phân hoạch có điểm đánh giá cao nhất. Bài toán đồng thời theo $\Theta$ và $\Phi$ không lồi. Trong tính toán hữu hạn, tiêu chí dừng theo dõi cả biến thiên mục tiêu và biến thiên tham số; giới hạn vòng lặp là điều kiện kết thúc bổ sung. Các tiêu chí này thuộc bước MAP, khác với việc giải vector riêng và dừng K-means ở TSSC.

## 3.6 Tổng kết chương

TSSC xác định phân hoạch trên đồ thị tương đồng từ biểu diễn graphlet ba đoạn. TriG-LDA mở rộng biểu diễn này sang mô hình chủ đề, ước lượng $\Theta$ và $\Phi$ bằng generalized EM với Laplacian chưa chuẩn hóa. Chương 4 đánh giá TSSC như phương pháp phân nhóm chính và xem xét vai trò bổ sung của mô hình chủ đề.
