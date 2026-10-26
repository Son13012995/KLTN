# Chương 3 Phương pháp phân tích hành vi ba phân đoạn thời gian và mô hình chủ đề điều chuẩn đồ thị

Chương này trình bày khung phương pháp phân tích hành vi con người không giám sát dựa trên biểu diễn ba phân đoạn thời gian tương đối. Khung phương pháp cung cấp hai nhánh đầu ra bổ trợ cho nhau: (1) Phương pháp phân cụm phổ ba phân đoạn thời gian (TSSC) tối ưu hóa trực tiếp hàm cắt đồ thị chuẩn hóa nhằm đạt độ chính xác phân nhóm cao nhất; (2) Mô hình chủ đề điều chuẩn đồ thị (TriG-LDA) tích hợp cấu trúc đồ thị vào bài toán tối ưu xác suất hậu nghiệm cực đại (MAP) bằng thuật toán generalized EM nhằm trích xuất phân phối từ vựng để diễn giải ngữ nghĩa các cụm hành vi.

## 3.1 Thiết kế tổng quan và ý tưởng kỹ thuật

### 3.1.1 Luồng xử lý của phương pháp

Đầu vào là các đoạn quan sát (clip) chứa chuỗi quan sát tư thế người và vị trí vật thể. Phương pháp kế thừa quy trình chuyển quan sát thành quan hệ không gian định tính (QSR), sau đó trích các cấu trúc đồ thị con (graphlet) [@duckworth2017]. Mỗi cấu trúc tương ứng với một graphword trong từ điển. Khác với cách cộng dồn toàn cục truyền thống, phương pháp chia mỗi clip thành ba phân đoạn thời gian tương đối theo trung điểm xuất hiện của graphlet.

[FIG:pipeline]

Hình 3.1 Luồng xử lý của phương pháp phân cụm phổ TSSC và mô hình chủ đề TriG-LDA

Từ tập graphlet ba phân đoạn, hệ thống hình thành hai nhánh xử lý:
1. **Nhánh phân cụm phổ (TSSC)**: Biến đổi số đếm ba đoạn bằng TF-IDF, tính khoảng cách tương đồng giữa các clip và xây dựng đồ thị lân cận thích nghi cục bộ. Thuật toán phân cụm phổ trên ma trận Laplacian chuẩn hóa đưa ra nhãn phân cụm cứng tối ưu $z_d \in \{1, \dots, K\}$ cho mỗi clip.
2. **Nhánh mô hình chủ đề (TriG-LDA)**: Sử dụng ma trận số đếm ghép (toàn clip và ba đoạn) kết hợp đồ thị tương đồng từ nhánh phổ làm số hạng điều chuẩn Laplacian trong mục tiêu MAP. Thuật toán generalized EM cập nhật đồng thời ma trận phân phối clip–chủ đề $\Theta$ và ma trận chủ đề–từ $\Phi$.

### 3.1.2 Cơ sở lựa chọn các thành phần

Graphlet mô tả quan hệ thời gian cục bộ giữa các episode. Tuy nhiên, khi cộng các lần xuất hiện vào một histogram toàn clip, vị trí sớm hay muộn của mỗi mẫu không còn được phân biệt. Ba đoạn tương đối bổ sung thông tin này với số chiều hữu hạn, đồng thời cho phép so sánh các clip có chiều dài khác nhau. Khối toàn cục giữ lại mức phổ biến của mẫu khi thời điểm thực hiện thay đổi.

Phương pháp phân cụm phổ (TSSC) khai thác cấu trúc đa tạp phi tuyến trên đồ thị tương đồng TF-IDF, cho phép phân tách sắc nét các cụm hành vi. Trong khi đó, mô hình chủ đề TriG-LDA biểu diễn mỗi clip bằng một phân phối xác suất mềm trên các chủ đề ẩn [@blei2003], đồng thời ước lượng ma trận $\Phi$ để làm rõ cấu trúc vi thao tác của từng hành vi [@cai2008; @mei2008].

### 3.1.3 Ký hiệu

Bảng 3.1 Ký hiệu chính của phương pháp đề xuất

| Ký hiệu | Ý nghĩa |
|---|---|
| $D,d$ | Số clip quan sát và chỉ số clip ($D = 493$) |
| $T_d$ | Chiều dài clip theo bước quan sát |
| $V,v$ | Số graphword được giữ và chỉ số graphword |
| $m,r$ | Số đoạn thời gian và chỉ số đoạn; $m=3$ |
| $F,w$ | Số chiều biểu diễn ghép và chỉ số từ biểu diễn; $F=4V$ |
| $K,k$ | Số chủ đề / số cụm hành vi ($K = 11$) |
| $s_o,e_o$ | Bước bắt đầu và kết thúc của lần xuất hiện $o$ |
| $C,H,X$ | Số đếm toàn cục, số đếm theo đoạn và ma trận ghép |
| $\Theta,\Phi$ | Phân phối clip–chủ đề và chủ đề–từ |
| $W,L$ | Ma trận trọng số cạnh và Laplacian của đồ thị clip |
| $a,b$ | Phần dư tham số tiên nghiệm: $a=\alpha-1$, $b=\beta-1$ |
| $\rho,\lambda$ | Hệ số điều chuẩn tương đối và hệ số phạt trong mục tiêu |

## 3.2 Dữ liệu đầu vào và mã hóa quan hệ

### 3.2.1 Chuỗi quan sát và quan hệ định tính

Mỗi clip gồm các quan sát có thứ tự, chứa thông tin khớp cơ thể, vị trí người, robot và vật thể. Từ tọa độ không gian, bộ mã hóa QSR xác định các quan hệ định tính (khoảng cách, hướng chuyển động). Các bước liên tiếp có cùng quan hệ tạo thành một episode. Quan hệ thời gian giữa các episode cùng quan hệ không gian tạo thành cấu trúc graphlet. Đầu vào của bài toán là tập hợp các graphlet đã được trích xuất từ dữ liệu cảm biến.

### 3.2.2 Graphword và lần xuất hiện

Một graphword định danh cấu trúc của graphlet, còn một lần xuất hiện xác định vị trí của cấu trúc đó trong clip. Với clip $d$, tập lần xuất hiện được ký hiệu:

$$\mathcal{O}_d=\{(v_o,s_o,e_o)\},\qquad 0\le s_o\le e_o<T_d.$$

Khoảng bao $[s_o, e_o]$ bao gồm các episode thuộc graphlet. Để gán vị trí tương đối một cách bền vững, phương pháp sử dụng trung điểm khoảng bao $(s_o+e_o)/2$.

### 3.2.3 Lọc từ vựng theo tần suất tài liệu

Tần suất tài liệu của graphword là số clip chứa ít nhất một lần xuất hiện của từ đó. Trên tập 493 clip, những từ đạt ngưỡng tần suất tài liệu $\mathrm{df} \ge 6$ được giữ lại tạo thành từ vựng chủ đề có kích thước $V = 2.875$ từ (trong tổng số 20.647 từ gốc). Bộ lọc này áp dụng thống nhất cho khối toàn cục và cả ba khối thời gian. Nhánh đồ thị có bộ lọc riêng học trên các cột từ–đoạn để loại bỏ các chiều quá thưa.

## 3.3 Phương pháp phân cụm phổ ba phân đoạn thời gian (TSSC)

### 3.3.1 Ghép số đếm toàn cục với ba đoạn tương đối

Với lần xuất hiện $o$ trong clip $d$, trung điểm tương đối và đoạn thời gian tương ứng được xác định:

$$t_o=\frac{s_o+e_o}{2T_d},\qquad r_o=\min\{m-1,\operatorname{floor}(m t_o)\},\qquad m=3.$$

Các chỉ số $r_o \in \{0, 1, 2\}$ tương ứng với phân đoạn đầu, giữa và cuối clip. Số đếm toàn cục $C_{dv}$ và số đếm theo đoạn $H_{drv}$ được xác định bởi:

$$C_{dv}=\sum_{o\in\mathcal{O}_d}\mathbf{1}(v_o=v),\qquad H_{drv}=\sum_{o\in\mathcal{O}_d}\mathbf{1}(v_o=v)\mathbf{1}(r_o=r).$$

Biểu diễn ghép của mỗi clip có dạng:

$$\boldsymbol{x}_d=[\boldsymbol{C}_d,\boldsymbol{H}_{d0},\boldsymbol{H}_{d1},\boldsymbol{H}_{d2}]\in\mathbb{N}_0^{4V}.$$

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

Khoảng cách giữa hai clip $i$ và $j$ là $\Delta_{ij}=\|\boldsymbol{g}_i-\boldsymbol{g}_j\|_2$. Mỗi clip chọn $q=\min\{\lceil\sqrt{D}\rceil, D-1\}$ láng giềng gần nhất. Gọi $\sigma_i$ là khoảng cách từ clip $i$ tới láng giềng thứ $q$. Ma trận tương đồng thích nghi cục bộ $\widetilde{W}$ được xác định qua kernel tỷ lệ cục bộ:

$$\widetilde{W}_{ij}=\begin{cases}\exp\left(-\frac{\Delta_{ij}^{2}}{\sigma_i\sigma_j}\right),&j\in\mathcal{N}_q(i)\ \text{hoặc}\ i\in\mathcal{N}_q(j),\\0,&\text{ngược lại}.\end{cases}$$

Đặt $\widetilde{W}_{ii}=0$. Chuẩn hóa ma trận tương đồng theo bậc trung bình và xác định ma trận Laplacian đối xứng:

$$W=\frac{\widetilde{W}}{D^{-1}\sum_{i,j}\widetilde{W}_{ij}},\qquad \delta_i=\sum_jW_{ij},\qquad L_{\mathrm{sym}}=I - D_{\delta}^{-1/2} W D_{\delta}^{-1/2}.$$

### 3.3.3 Thuật toán phân cụm phổ TSSC

Thuật toán TSSC tìm $K$ vector riêng ứng với $K$ giá trị riêng nhỏ nhất của $L_{\mathrm{sym}}$, tạo thành ma trận $U \in \mathbb{R}^{D \times K}$. Chuẩn hóa mỗi hàng của $U$ về mặt cầu đơn vị:

$$y_{di} = \frac{u_{di}}{\sqrt{\sum_j u_{dj}^2}}.$$

Áp dụng thuật toán K-means trên tập các vector $\boldsymbol{y}_d$ để thu được phân hoạch cứng tối ưu $z_d \in \{1, \dots, K\}$ cho toàn bộ $D$ clip.

## 3.4 Mô hình chủ đề điều chuẩn đồ thị TriG-LDA

### 3.4.1 Mô hình xác suất và mục tiêu MAP

Để cung cấp phân phối xác suất mềm $\Theta$ và từ vựng đặc trưng $\Phi$, TriG-LDA kết hợp ma trận số đếm ghép $X$ với đồ thị $W$ trong mục tiêu MAP:

$$\mathcal{J}(\Theta,\Phi)=\sum_{d,w}x_{dw}\log\left(\sum_k\theta_{dk}\phi_{kw}\right)+a\sum_{d,k}\log\theta_{dk}+b\sum_{k,w}\log\phi_{kw}-\lambda\operatorname{tr}(\Theta^\top L\Theta).$$

Trong đó $\operatorname{tr}(\Theta^\top L\Theta)=\frac{1}{2}\sum_{i,j}W_{ij}\|\boldsymbol{\theta}_i-\boldsymbol{\theta}_j\|_2^2$ là thành phần phạt Laplacian, $\lambda=\rho D^{-1}\sum_{d,w}x_{dw}$ điều chỉnh mức độ phạt đồ thị theo quy mô dữ liệu, và $b=b_0/(m+1)$ là phần dư tiên nghiệm từ vựng.

Khởi tạo cho TriG-LDA được lấy từ phân cụm phổ TSSC để đưa nghiệm ban đầu vào lưu vực hội tụ tốt:

$$\theta_{dk}^{(0)}=(1-\varepsilon)\mathbf{1}(z_d^{(0)}=k)+\frac{\varepsilon}{K},\qquad \phi_{kw}^{(0)}=\frac{\sum_d\theta_{dk}^{(0)}x_{dw}+b}{\sum_u\sum_d\theta_{dk}^{(0)}x_{du}+Fb}.$$

### 3.4.2 Tối ưu bằng generalized EM

Ở bước E, trách nhiệm của chủ đề $k$ đối với từ $w$ trong clip $d$ được tính toán:

$$r_{dwk}=\frac{\theta_{dk}\phi_{kw}}{\sum_{\ell}\theta_{d\ell}\phi_{\ell w}},\qquad n_{dk}=\sum_wx_{dw}r_{dwk},\qquad n_{kw}=\sum_dx_{dw}r_{dwk}.$$

Ở bước M, phân phối từ vựng $\Phi$ được cập nhật giải tích:

$$\phi_{kw}^{\mathrm{new}}=\frac{n_{kw}+b}{\sum_un_{ku}+Fb}.$$

Các hàng của $\Theta$ được tối ưu tuần tự theo phương pháp Gauss–Seidel thông qua giải thuật chia đôi.

### 3.4.3 Cập nhật hàng phân phối chủ đề bằng chia đôi

Với mỗi clip $d$, đặt $A_k=n_{dk}+a>0$, $S_k=\sum_jW_{dj}\theta_{jk}$, $\gamma=2\lambda\delta_d$, $c_k=2\lambda S_k$ và $u_k=\nu-c_k$. Nghiệm dương ổn định của phương trình bậc hai theo nhân tử Lagrange $\nu$ là:

$$\theta_k(\nu)=\begin{cases}\dfrac{2A_k}{\sqrt{u_k^2+4\gamma A_k}+u_k},&u_k\ge0,\\\dfrac{\sqrt{u_k^2+4\gamma A_k}-u_k}{2\gamma},&u_k<0.\end{cases}$$

Nhân tử $\nu$ thỏa mãn $\sum_k\theta_k(\nu)=1$ được tìm bằng thuật toán chia đôi trên khoảng $[\min_k c_k - \gamma - \sum_k A_k, \max_k c_k + \sum_k A_k]$.

```algorithm
Thuật toán 3.1 Cập nhật hàng bằng chia đôi
Đầu vào: Vector dương A; tổng láng giềng S; bậc delta; hệ số lambda; số bước chia đôi B.
Đầu ra: Hàng phân phối theta tối ưu khi các láng giềng cố định.
1: Nếu lambda * delta = 0, trả về A / sum_k A_k.
2: Đặt gamma = 2 * lambda * delta, c_k = 2 * lambda * S_k.
3: Đặt nu_lo = min_k c_k - gamma - sum_k A_k, nu_hi = max_k c_k + sum_k A_k.
4: Lặp B bước: lấy nu = (nu_lo + nu_hi) / 2.
5: Với mỗi chủ đề, đặt u_k = nu - c_k và tính nghiệm dương ổn định theta_k(nu).
6: Nếu sum_k theta_k > 1, đặt nu_lo = nu; ngược lại đặt nu_hi = nu.
7: Chuẩn hóa hàng vừa tính để tổng bằng 1 và trả về theta.
```

```algorithm
Thuật toán 3.2 Huấn luyện TriG-LDA
Đầu vào: Các clip quan sát; K, m = 3, rho, a, b_0; số lượt quét S và điều kiện dừng.
Đầu ra: Nhãn phân cụm TSSC; phân phối clip–chủ đề Theta; phân phối chủ đề–từ Phi.
1: Trích QSR và graphlet; lập số đếm toàn cục C và ba đoạn H theo trung điểm.
2: Lọc từ vựng chủ đề df >= 6; tạo ma trận ghép X = [C, H_0, H_1, H_2].
3: Chuẩn hóa TF-IDF trên biểu diễn ba đoạn; tạo vector g_d và ma trận lân cận W.
4: Thực hiện phân cụm phổ TSSC trên W, thu được nhãn cứng z_d.
5: Khởi tạo Theta^(0) từ nhãn TSSC và Phi^(0) từ số đếm có trọng số.
6: Lặp theo số vòng EM:
7:    Bước E: tính r_{dwk}, n_{dk} và n_{kw}.
8:    Bước M: cập nhật Phi bằng chuẩn hóa n_{kw} + b.
9:    Lượt quét Gauss-Seidel: cập nhật từng hàng theta_d bằng Thuật toán 3.1.
10:   Cập nhật biến thiên mục tiêu và độ lệch cực đại của Theta; dừng khi hội tụ.
11: Trả về nhãn TSSC, ma trận Theta và ma trận Phi.
```

## 3.5 Độ phức tạp tính toán và điều kiện hội tụ của mô hình

### 3.5.1 Chi phí tính toán và bộ nhớ

Gọi $n_x$ là số phần tử khác không của $X$, $E$ là số cạnh vô hướng và $P$ là số chiều nhánh đồ thị. Quá trình lập histogram có độ phức tạp tuyến tính theo số lần xuất hiện graphlet. Tính khoảng cách mọi cặp clip cần $O(D^2P)$ phép toán; chọn lân cận tốn $O(D^2\log D)$. Phân cụm phổ trên ma trận Laplacian thưa có độ phức tạp xấp xỉ $O(KD^2)$.

Trong một vòng EM của TriG-LDA, tính trách nhiệm tốn $O(n_xK)$; cập nhật $\Phi$ tốn $O(KF)$. Với $S$ lượt quét và $B$ bước chia đôi mỗi hàng, cập nhật $\Theta$ tốn $O(S(EK+DKB))$. Tổng chi phí tối ưu qua $I$ vòng EM là:

$$O\left(I\left[n_xK+KF+S(EK+DKB)\right]\right).$$

Bộ nhớ yêu cầu trong suốt quá trình huấn luyện là $O(n_x+DK+KF+E)$ khi lưu trữ ma trận dưới dạng thưa.

### 3.5.2 Điều kiện hội tụ

Với $A_k>0$, ma trận Hessian của mục tiêu theo từng hàng có các phần tử đường chéo $-A_k/\theta_k^2-2\lambda\delta_d<0$, do đó bài toán tối ưu từng hàng là lõm nghiêm ngặt và có nghiệm duy nhất trong miền xác suất dương.

Trong bước generalized EM, việc giải chính xác $\Phi$ và luân phiên tối ưu từng hàng của $\Theta$ khi ma trận $W$ cố định đảm bảo hàm mục tiêu MAP không giảm sau mỗi vòng lặp. Do hàm mục tiêu bị chặn trên bởi cấu trúc xác suất, dãy giá trị mục tiêu hội tụ đơn điệu về điểm cực trị địa phương.

## 3.6 Tổng kết chương

Chương 3 đã xây dựng hoàn chỉnh khung phương pháp dựa trên biểu diễn ba phân đoạn thời gian. Phương pháp phân cụm phổ TSSC giải quyết bài toán phân nhóm cứng với hiệu năng tối ưu trên đa tạp đồ thị. Mô hình chủ đề TriG-LDA mở rộng sang không gian xác suất sinh, cho phép trích xuất ma trận $\Phi$ để giải thích ngữ nghĩa thao tác của từng nhóm hành vi. Chương 4 sẽ kiểm chứng thực nghiệm hai phương pháp này.
