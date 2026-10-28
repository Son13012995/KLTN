from pathlib import Path
import json,csv,statistics,re
W=Path(__file__).parent
D=json.loads((W/'plot_data.json').read_text(encoding='utf8'))
R=list(csv.DictReader((Path(D['run'])/'fresh_runs.csv').open(encoding='utf-8-sig')))
N={'source_gibbs':'Gibbs LDA cơ sở','gibbs_hard_random':'Gibbs ba đoạn, ngẫu nhiên','gibbs_hard_spectral':'Gibbs ba đoạn, khởi tạo phổ','gibbs_joint_random':'Gibbs ghép, ngẫu nhiên','gibbs_joint_spectral':'Gibbs ghép, khởi tạo phổ','spectral_native':'Khởi tạo Spectral ba đoạn','map_joint_spectral_r1':'TriG-LDA (ρ = 1)','map_joint_spectral':'TriG-LDA (ρ = 0)','pam_l2':'PAM Hellinger + tâm L2'}
def f(x):return f'{float(x):.5f}'.replace('.',',')
def table(header,rows):return '\n'.join(['| '+' | '.join(header)+' |','|'+'|'.join(['---']*len(header))+'|']+['| '+' | '.join(map(str,r))+' |' for r in rows])
metrics=[]
for key in list(N)[:-1]:
 full=[r for r in R if r['method']==key and r['split']=='full']
 held=[r for r in R if r['method']==key and r['split'] in D['class_by_day']]
 assert len(full)==5 and len(held)==25,(key,len(full),len(held))
 metrics.append([N[key]]+[f(statistics.mean(float(r[m]) for r in grp)) for grp in (full,held) for m in ('v','ari','ami')])
text=r'''# Chương 4 Thực nghiệm và đánh giá

Chương này đánh giá khả năng phân nhóm hành vi của TriG-LDA trên các quan sát thu nhận trong một không gian bếp dùng chung. Thực nghiệm gồm ba nội dung: đánh giá hoạt động và các thành phần của phương pháp; đối sánh với mô hình Gibbs LDA cơ sở; phân tích khả năng suy luận khi ngày quan sát thay đổi. Cách tổ chức này liên hệ các lựa chọn ở Chương 3 với chất lượng mô hình và nhu cầu của dịch vụ phân tích hoạt động trong nhà.

## 4.1 Nền tảng môi trường thực nghiệm

### 4.1.1 Phần cứng và phần mềm

Các mô hình được huấn luyện trên máy tính cá nhân có cấu hình ở Bảng 4.1. Phần tính toán thực nghiệm sử dụng CPU; Numba hỗ trợ tăng tốc các vòng cập nhật số học. Thiết lập này phù hợp với hướng nghiên cứu biểu diễn quan hệ và mô hình chủ đề trên dữ liệu kích thước vừa, không đòi hỏi GPU cho bước học và suy luận TriG-LDA.

Bảng 4.1 Cấu hình máy tính và môi trường thực nghiệm

| Thành phần | Cấu hình hoặc phiên bản |
|---|---|
| Bộ xử lý | AMD Ryzen 5 6600H with Radeon Graphics; 6 nhân, 12 luồng logic |
| Bộ nhớ | 16 GB RAM lắp đặt |
| Hệ điều hành | Windows 11 Home 64 bit, build 26300 |
| Python | 3.12.10, 64 bit |
| NumPy; SciPy | 2.3.5; 1.18.1 |
| scikit-learn | 1.9.1 |
| Numba | 0.68.0 |
| Thư viện Gibbs LDA | lda 3.0.2 |

Đầu vào thực nghiệm là các cấu trúc graphlet và khoảng xuất hiện đã được trích từ dữ liệu quan sát. Toàn bộ khối huấn luyện, đối chứng và khảo sát tham số được thực hiện trong khoảng 4 giờ 10 phút trên máy này. Thời gian trên mô tả quy mô thực hiện thí nghiệm; việc trích tư thế từ cảm biến và đo độ trễ của một dịch vụ robot hoàn chỉnh thuộc một quy trình đánh giá khác.

### 4.1.2 Tham số và giao thức thực nghiệm

TriG-LDA sử dụng số chủ đề K = 11 tương ứng số lớp tham chiếu và chia mỗi clip thành ba phần thời gian tương đối. Từ vựng chủ đề giữ những graphword xuất hiện trong ít nhất sáu clip huấn luyện. Mô hình chính có hệ số điều chuẩn ρ = 1; biến thể ρ = 0 giữ cùng biểu diễn ghép và khởi tạo phổ để khảo sát tác dụng của phạt đồ thị.

Bảng 4.2 Tham số học và suy luận của các mô hình chủ đề

| Thành phần | Thiết lập |
|---|---|
| Biểu diễn TriG-LDA | Số đếm toàn clip ghép ba đoạn theo trung điểm |
| Khởi tạo phân phối chủ đề | 90% khối lượng theo cụm Spectral, 10% phân bố đều |
| Prior MAP | α = 1,5; β = 1 + 0,03/4 đối với biểu diễn ghép |
| Hệ số đồ thị khảo sát | ρ ∈ {0; 0,1; 1; 10} |
| Số vòng MAP | Tối thiểu 40, tối đa 600 vòng |
| Tiêu chí dừng MAP | Biến thiên tương đối J < 10⁻⁷ và biến thiên lớn nhất của Θ < 10⁻⁴, trong ba vòng liên tiếp |
| Cập nhật Θ | Ba lượt quét hàng trong mỗi bước M |
| Suy luận clip mới | Tối đa 500 vòng; ngưỡng biến thiên Θ là 10⁻⁸ |
| Prior Gibbs LDA | α = 0,5; η = 0,03/số kênh biểu diễn |
| Lấy mẫu Gibbs | 1.000 lượt quét; suy luận ở các biến thể mới tối đa 500 vòng |

Mỗi cấu hình được đánh giá với năm hạt giống ngẫu nhiên 501–505 trên cùng các phép chia dữ liệu. Hai kịch bản chính là phân cụm toàn tập và kiểm định chéo tách ngày (leave-one-day-out). Với kịch bản thứ hai, mô hình học từ bốn ngày rồi gán nhóm cho các clip của ngày còn lại. Bộ lọc từ và trọng số IDF được ước lượng riêng từ tập huấn luyện trong từng phép chia.

Đối chứng Gibbs LDA cơ sở giữ nhánh suy luận kế thừa từ nghiên cứu của Duckworth. Trong đánh giá tách ngày, nhánh cơ sở sử dụng phép chuyển nhóm bằng năm láng giềng gần nhất; các biến thể Gibbs ba đoạn và ghép dùng suy luận fold-in. Vì vậy, so sánh với nhánh cơ sở phản ánh hiệu quả của hệ thống biểu diễn và suy luận, còn các cặp loại bỏ thành phần giúp xem xét từng lựa chọn bên trong TriG-LDA.

## 4.2 Bộ dữ liệu và tiền xử lý

### 4.2.1 Nguồn dữ liệu và đặc điểm quan sát

Bộ dữ liệu Mobile robot observing kitchen activities của Đại học Leeds được thu nhận bởi robot di động trong khu bếp và không gian sinh hoạt chung [@leeds2016]. Dữ liệu cung cấp chuỗi tư thế người ước lượng, vị trí robot, thông tin vật thể và các đoạn hoạt động đã chú giải. Nguồn truy cập trực tiếp là https://doi.org/10.5518/86. Những hoạt động như lấy đồ từ tủ lạnh, dùng ấm nước, rửa đồ và sử dụng máy in phù hợp với kịch bản tương tác người–vật thể đã nêu ở Chương 1.

Tập thực nghiệm thống nhất gồm 493 clip từ 210 bản ghi, thuộc năm ngày quan sát trong tháng 4 năm 2016 và 11 lớp hành vi tham chiếu. Nhãn được dùng để đo chất lượng phân nhóm; quá trình ước lượng tham số chủ đề không nhận nhãn hành vi. Bảng 4.3 trình bày quy mô từng phép chia và kích thước biểu diễn ghép sau lọc từ vựng.

Bảng 4.3 Số clip và kích thước biểu diễn theo tập chia

| Ngày giữ lại | Clip huấn luyện | Clip đánh giá | Graphword giữ lại | Chiều biểu diễn ghép |
|---|---|---|---|---|
| Toàn tập | 493 | 493 | 2.875 | 11.500 |
| 05/04 | 347 | 146 | 2.122 | 8.488 |
| 06/04 | 318 | 175 | 1.953 | 7.812 |
| 07/04 | 457 | 36 | 2.750 | 11.000 |
| 08/04 | 462 | 31 | 2.555 | 10.220 |
| 11/04 | 388 | 105 | 2.369 | 9.476 |

[FIG:dataset]

Hình 4.1 Phân bố clip theo năm ngày quan sát

Số clip giữa các ngày có sự chênh lệch rõ rệt: ngày 06/04 có 175 clip, trong khi ngày 08/04 chỉ có 31 clip. Phân bố lớp cũng không đồng đều, với 82 clip rửa đồ, 81 clip lấy đồ từ tủ lạnh và 11 clip mở cửa đôi. Đặc điểm này đặt ra yêu cầu đánh giá riêng từng ngày bên cạnh điểm tổng hợp. Phụ lục A cung cấp đầy đủ số clip theo lớp và ngày.

### 4.2.2 Áp dụng quy trình tiền xử lý

Các quan hệ không gian định tính được tạo từ tư thế và vị trí vật thể theo quy trình cơ sở, sau đó tổng hợp thành graphlet. Từ vựng ban đầu có 20.647 graphword. Khi học trên toàn tập, ngưỡng tần suất tài liệu giữ lại 2.875 từ; ghép một kênh toàn clip với ba kênh thời gian tạo ma trận 493 × 11.500. Các tập huấn luyện tách ngày có từ vựng nhỏ hơn, như Bảng 4.3.

Mỗi lần xuất hiện graphlet có hai đầu mút theo bước quan sát. Biểu diễn ba đoạn sử dụng trung điểm của khoảng này để xác định phần đầu, giữa hoặc cuối clip. Bộ lọc chủ đề áp dụng thống nhất cho các kênh; nhánh đồ thị có phép lọc TF-IDF riêng. Clip của ngày kiểm tra chỉ được biến đổi bằng các tham số đã học từ bốn ngày huấn luyện.

Các clip thuộc cùng một bản ghi được giữ cùng phía của phép chia theo ngày. Ranh giới clip, số chủ đề và bản đồ vật thể là các điều kiện đầu vào. Thiết lập tách ngày đánh giá thay đổi điều kiện quan sát trong cùng không gian; khả năng chuyển sang một căn bếp khác cần một tập đánh giá riêng.

## 4.3 Các khía cạnh và tiêu chí đánh giá

### 4.3.1 Chất lượng phân cụm

V-measure được chọn làm thước đo chính vì đánh giá đồng thời tính đồng nhất của từng cụm và mức tập trung của một lớp tham chiếu vào cùng cụm [@vmeasure2007]. Gọi Y là nhãn hành vi, Z là mã cụm và H là entropy. Tính đồng nhất h và tính đầy đủ c được xác định bởi:

$$h=1-\frac{H(Y\mid Z)}{H(Y)},\qquad c=1-\frac{H(Z\mid Y)}{H(Z)}.$$

Điểm V là trung bình điều hòa của hai thành phần:

$$V=\frac{2hc}{h+c}.$$

V nằm trong khoảng từ 0 đến 1 và bất biến khi hoán vị tên cụm. Khi h + c = 0, quy ước V = 0; khi entropy ở mẫu số bằng không, thành phần tương ứng được quy ước bằng một. Với mô hình chủ đề, mã cụm của clip là chủ đề có xác suất lớn nhất trong phân phối đã học. Điểm toàn tập được tính từ phân phối cuối của tập huấn luyện.

Chỉ số Rand hiệu chỉnh (ARI) đo sự phù hợp giữa các cặp phần tử, có trừ mức phù hợp kỳ vọng do ngẫu nhiên [@ari1985]. Với bảng giao n_ij giữa lớp i và cụm j, đặt a_i, b_j là tổng hàng, tổng cột và n là số clip. Các số cặp P, A, B, M và ARI được viết:

$$P=\sum_{i,j}\binom{n_{ij}}{2},\quad A=\sum_i\binom{a_i}{2},\quad B=\sum_j\binom{b_j}{2},\quad M=\binom{n}{2}.$$

$$\mathrm{ARI}=\frac{P-AB/M}{(A+B)/2-AB/M}.$$

Thông tin tương hỗ hiệu chỉnh (AMI) bổ sung góc nhìn dựa trên lượng thông tin chung giữa hai phân hoạch, hiệu chỉnh theo kỳ vọng ngẫu nhiên [@ami2010]. Khóa luận sử dụng chuẩn hóa theo trung bình số học của entropy:

$$\mathrm{AMI}=\frac{I(Y;Z)-\mathbb{E}[I(Y;Z)]}{[H(Y)+H(Z)]/2-\mathbb{E}[I(Y;Z)]}.$$

Sử dụng đồng thời V, ARI và AMI cho phép xem xét liệu mức cải thiện có nhất quán giữa cách đánh giá theo entropy và theo cặp clip hay không. Các chỉ số đo sự phù hợp của phân hoạch với chú giải, không đòi hỏi tên chủ đề trùng tên hành vi.

### 4.3.2 Khả năng suy luận qua ngày quan sát

Trong kiểm định chéo tách ngày, mô hình giữ nguyên từ vựng, Φ và phân phối chủ đề của tập huấn luyện khi suy luận clip mới. Điểm được tính riêng từng ngày rồi lấy trung bình đều để ngày nhiều clip không lấn át ngày ít clip. Với tập ngày D và S = 5 hạt giống, điểm V trung bình được xác định bởi:

$$\overline V_{\mathrm{ngay}}=\frac{1}{|D|}\sum_{d\in D}\left(\frac{1}{S}\sum_{s=1}^{S}V_{d,s}\right).$$

ARI và AMI được tổng hợp theo cùng cách. Các mã chủ đề ở những phép chia khác nhau có thể hoán vị, nên mỗi ngày được chấm bằng mô hình tương ứng trước khi lấy trung bình. Đây là kiểm định chéo hồi cứu theo ngày, phù hợp với câu hỏi mô hình đã học có xử lý được những quan sát khác ngày hay không.

### 4.3.3 Độ ổn định của quá trình học

Độ lệch chuẩn theo năm hạt giống thể hiện mức nhạy với khởi tạo. Với mục tiêu MAP, thực nghiệm theo dõi J qua từng vòng cùng biến thiên của Θ. Hai tiêu chí dừng trong Bảng 4.2 giúp phân biệt việc đường mục tiêu thay đổi chậm với việc cả mục tiêu và tham số ổn định theo ngưỡng đặt trước. Các hàng của Θ và Φ được kiểm tra không âm, hữu hạn và có tổng bằng một để bảo đảm đầu ra là những phân phối hợp lệ.

## 4.4 Kịch bản thực nghiệm và kết quả

### 4.4.1 Đánh giá quá trình huấn luyện và ảnh hưởng của các thành phần

**Quá trình tối ưu và phân phối chủ đề.** Trên toàn tập, TriG-LDA học Θ kích thước 493 × 11 và Φ kích thước 11 × 11.500. Cả 11 chủ đề đều xuất hiện trong phép gán chủ đề trội. ARI giữa phân hoạch cuối và phân hoạch phổ khởi tạo là 0,52276, cho thấy bước học xác suất đã điều chỉnh cấu trúc phân nhóm ban đầu.

[FIG:convergence]

Hình 4.2 Diễn biến mục tiêu MAP của TriG-LDA trên toàn tập

Tại hạt giống 501, J tăng từ −2.328.508,37 lên −2.225.412,39. Khoảng 96,09% tổng mức tăng của lần huấn luyện đạt được trong 50 vòng đầu và 98,07% đạt được ở vòng 200. Mô hình tiếp cận vùng có mức thay đổi mục tiêu nhỏ khá sớm, sau đó tiếp tục tinh chỉnh tham số. Cả năm lần huấn luyện toàn tập đạt hai tiêu chí dừng ở vòng 580. Đường mục tiêu gần phẳng quanh vòng 150–200 thể hiện sự ổn định trên thang đo của hình, còn 580 là số vòng đạt ngưỡng định lượng.

Ở các phép chia tách ngày, một số lần huấn luyện kết thúc ở giới hạn 600 vòng trước khi đồng thời đạt cả hai ngưỡng. Các giá trị báo cáo khi đó là nghiệm trong cùng ngân sách tính toán. Trạng thái dừng chi tiết được trình bày ở Phụ lục B. Việc tăng J không đồng nhất với tăng V, vì J phản ánh độ phù hợp của mô hình xác suất còn V sử dụng nhãn tham chiếu bên ngoài.

**Lựa chọn số phân đoạn thời gian.** Để khảo sát độ phân giải thời gian ở nhánh biểu diễn và khởi tạo, số đoạn được thay đổi từ 1 đến 8 trong cùng quy trình Spectral. Bảng 4.4 và Hình 4.3 cho thấy ba đoạn đạt V cao nhất ở cả toàn tập và trung bình ngày trong dải khảo sát. So với một đoạn, V toàn tập tăng từ 0,68112 lên 0,71271; V trung bình ngày tăng từ 0,58671 lên 0,59030.

Bảng 4.4 Ảnh hưởng của số đoạn ở nhánh biểu diễn và khởi tạo Spectral

{{SEGMENTS}}

[FIG:segments]

Hình 4.3 Chất lượng phân nhóm khi thay đổi số đoạn ở nhánh Spectral

Ba đoạn phân biệt vị trí đầu, giữa và cuối trong khi số kênh còn nhỏ. Khi tăng số đoạn, số chiều tăng và các lần xuất hiện được phân tán vào nhiều ô thời gian hơn; điểm số không tăng tương ứng. Kết quả cung cấp căn cứ chọn ba đoạn cho nhánh khởi tạo của TriG-LDA. Phép khảo sát được thực hiện trên Spectral, nên 0,71271 là điểm của bước này; mô hình MAP hoàn chỉnh được đánh giá riêng ở mục 4.4.2.

**Vai trò của biểu diễn, khởi tạo và điều chuẩn đồ thị.** Bảng 4.5 tập trung vào các thành phần cốt lõi. Khi khởi tạo ngẫu nhiên và bỏ phạt đồ thị, chuyển từ toàn clip sang ba đoạn tăng V toàn tập từ 0,61198 lên 0,62899. Biểu diễn ghép giữ thành phần graphword toàn clip cùng vị trí tương đối; hiệu quả tốt hơn xuất hiện khi biểu diễn này đi cùng khởi tạo phổ và mức điều chuẩn phù hợp.

Bảng 4.5 Phân tích các thành phần cốt lõi của mô hình MAP

{{ABLATION}}

Với biểu diễn ghép và ρ = 0, khởi tạo phổ nâng V toàn tập từ 0,62180 lên 0,65920 và V tách ngày từ 0,54278 lên 0,62425. Khởi tạo có cấu trúc tương đồng cung cấp điểm xuất phát phù hợp cho việc học phân phối chủ đề trên không gian thưa. Khi ρ = 1, khởi tạo phổ cũng đạt kết quả cao hơn khởi tạo ngẫu nhiên ở hai kịch bản.

Giữ biểu diễn ghép và khởi tạo phổ, thêm phạt đồ thị với ρ = 1 làm V toàn tập tăng 0,04886 so với ρ = 0. Ngược lại, ρ = 0 có V trung bình ngày nhỉnh hơn 0,00957. Khi ρ = 10, cả hai điểm giảm, cho thấy cần cân bằng độ phù hợp số đếm với mức ràng buộc lân cận. Mô hình chính chọn ρ = 1 để kết hợp cấu trúc đồ thị và khả năng phân cụm toàn tập; biến thể ρ = 0 thể hiện sự đánh đổi trong chuyển ngày.

Các khảo sát bổ sung thay phép gán trung điểm bằng phân bổ theo phần giao, trọng số độ dài khoảng hoặc hoán đổi khoảng giữa các lần xuất hiện. Phần giao bảo toàn tổng số đếm; biến thể độ dài được chuẩn hóa lại theo clip. Trong cấu hình có đồ thị, V tách ngày của hai biến thể tương ứng là 0,58727 và 0,60023, thấp hơn 0,61467 của ba đoạn theo trung điểm. Kết quả ủng hộ cách mã hóa gọn ở phương pháp chính. Mô tả và kết quả đầy đủ của các biến thể nằm ở Phụ lục B.

### 4.4.2 Đối sánh với nghiên cứu cơ sở trên toàn tập và ngày mới

Bảng 4.6 trình bày đối sánh trên cùng 493 clip, số chủ đề, các phép chia và năm hạt giống. Gibbs LDA cơ sở là mốc chính; các biến thể Gibbs ba đoạn và ghép giúp xem xét biểu diễn thời gian khi vẫn sử dụng lấy mẫu Gibbs. Spectral ba đoạn được trình bày như kết quả ở bước khởi tạo để đánh giá phần thay đổi sau khi học mô hình chủ đề.

Bảng 4.6 Chất lượng phân nhóm của mô hình cơ sở và phương pháp đề xuất

{{MAIN}}

TriG-LDA đạt V toàn tập 0,70806 so với 0,61491 của Gibbs LDA cơ sở, tăng 0,09315 điểm V, tương đương khoảng 15,15% so với giá trị cơ sở. V trung bình tách ngày tăng từ 0,56575 lên 0,61467, tức tăng 0,04893 điểm V, khoảng 8,65% tương đối. ARI và AMI cũng cùng tăng ở cả hai kịch bản, cho thấy mức cải thiện nhất quán theo nhiều tiêu chí.

[FIG:results]

Hình 4.4 Đối sánh V toàn tập và V trung bình tách ngày

So với bước khởi tạo Spectral, TriG-LDA duy trì V toàn tập ở mức gần nhau (0,70806 và 0,71271), đồng thời tăng V tách ngày từ 0,59030 lên 0,61467. Kết quả cuối còn cung cấp hai ma trận xác suất: Θ mô tả mức tham gia của clip vào các chủ đề, còn Φ mô tả từ vựng đặc trưng của từng chủ đề. Đây là đầu ra cần thiết cho suy luận clip mới và diễn giải các nhóm quan sát trong kịch bản dịch vụ. Mức tăng của hệ thống phù hợp với thiết kế kết hợp biểu diễn thời gian, khởi tạo có cấu trúc và suy luận chủ đề; mục 4.4.1 làm rõ vai trò riêng của từng lựa chọn.

Biến thể TriG-LDA với ρ = 0 đạt V tách ngày 0,62425, trong khi V toàn tập là 0,65920. Hai giá trị tương ứng một cấu hình riêng, thể hiện phương án ưu tiên chuyển ngày hơn phân cụm toàn tập trong dữ liệu đang xét. Với các biến thể Gibbs, biểu diễn ghép ngẫu nhiên đạt V tách ngày 0,59778; khởi tạo phổ cho biểu diễn ghép cải thiện điểm toàn tập nhưng giảm điểm tách ngày. Hiệu quả của khởi tạo vì thế còn gắn với cách suy luận và mục tiêu học.

Độ lệch chuẩn V toàn tập của TriG-LDA bằng không trên năm hạt giống, còn độ lệch chuẩn V trung bình ngày là 0,00213. Các giá trị của Gibbs LDA cơ sở lần lượt là 0,00570 và 0,00947. Trong thiết lập đã xét, TriG-LDA cho kết quả ổn định hơn theo hạt giống. Bảng đầy đủ các độ lệch chuẩn được cung cấp ở Phụ lục B.

Bảng 4.7 ghi lại các mốc của Duckworth [@duckworth2017]. Hình 6.13 trong luận án gốc sử dụng hai cách xác định vật thể và chỉ tính các clip có xác suất chủ đề vượt ngưỡng; số clip được chấp nhận khác với tập 493 clip được chấm đầy đủ ở Bảng 4.6. Các mốc này dùng để tham chiếu tài liệu; mức cải thiện của TriG-LDA được tính với Gibbs LDA tái lập trong cùng điều kiện.

Bảng 4.7 Mốc LDA trong nghiên cứu của Duckworth với thiết lập gốc

| Thiết lập tài liệu gốc | Clip được phân loại | V-measure |
|---|---|---|
| Vật thể được học tự động, Hình 6.13(a) | 487 | 0,63 |
| Vật thể được chú giải SOMa, Hình 6.13(b) | 486 | 0,71 |

### 4.4.3 Phân tích theo từng ngày và khảo sát bổ sung

Bảng 4.8 cho thấy TriG-LDA đạt V cao hơn Gibbs LDA cơ sở ở bốn trong năm ngày. Mức tăng xuất hiện ở các ngày có quy mô và thành phần hoạt động khác nhau. Ngày 08/04 cần phân tích riêng vì chỉ có ba lớp và phần lớn clip tập trung quanh máy in.

Bảng 4.8 V trung bình theo từng ngày giữ lại

{{DAYS}}

[FIG:days]

Hình 4.5 Sự thay đổi chất lượng phân nhóm giữa các ngày quan sát

Ngày 08/04 gồm 15 clip thao tác giao diện máy in, 10 clip lấy bản in và sáu clip mở cửa đôi. Khi giữ ngày này để kiểm tra, tập học còn 20 clip thao tác giao diện và 14 clip lấy bản in. Hai hoạt động máy in có chung vật thể tương tác và bối cảnh không gian, trong khi các khác biệt thao tác cần được giữ đủ rõ trong biểu diễn quan hệ.

[FIG:failure]

Hình 4.6 Phân bố lớp tham chiếu theo chủ đề của ngày 08 tháng 04

Ở hạt giống minh họa 501, TriG-LDA gộp cả 25 clip máy in vào cùng một chủ đề và có V toàn ngày 0,26001. Bỏ phạt đồ thị nâng V toàn ngày lên 0,53008, chủ yếu do nhóm mở cửa được phân biệt tốt hơn; V riêng giữa hai hoạt động máy in vẫn chỉ là 0,04991. Hiện tượng phù hợp với giả thuyết các mẫu tương tác quanh cùng vật thể có đặc trưng gần nhau, khiến đồ thị củng cố quan hệ lân cận giữa chúng. Việc xác định các graphword gây nhập nhằng cần phân tích sâu hơn ở cấp quan sát.

PAM với biểu diễn Hellinger và phép gán theo tâm L2 được sử dụng như một đối chiếu bổ sung về cấu trúc hình học của cụm. Nhánh này đạt V ngày 08/04 là 0,69899 và V trung bình năm ngày là 0,68942. Một cách tổ chức cụm khác vì vậy có thể phân tách tốt hơn hai thao tác máy in trong trường hợp này. TriG-LDA tập trung vào đầu ra phân phối chủ đề và mức cải thiện so với LDA cơ sở; kết quả PAM gợi ý nghiên cứu thêm cách xây dựng lân cận hoặc biểu diễn cho những nhóm hành vi cùng vị trí tương tác.

## 4.5 Thảo luận kết quả và ý nghĩa ứng dụng

Các kết quả cho thấy bổ sung vị trí thời gian cùng khởi tạo phổ và điều chuẩn đồ thị tạo ra mô hình chủ đề có chất lượng phân nhóm cao hơn Gibbs LDA cơ sở trong thiết lập đối sánh. Biểu diễn theo đoạn giúp graphword mang thêm vị trí tương đối; khởi tạo phổ tổ chức điểm xuất phát theo sự tương đồng; tối ưu MAP điều chỉnh các phân phối để cân bằng số đếm, prior và cấu trúc đồ thị. Những thành phần này hỗ trợ tổ chức quan sát hành vi thành nhóm có thể tổng hợp và xem xét trong dịch vụ phân tích không gian sinh hoạt chung.

Kết quả tách ngày được trình bày cho từng cấu hình cố định. Một khảo sát bổ sung sử dụng các ngày huấn luyện để lựa chọn cấu hình bằng vòng kiểm định bên trong được cung cấp ở Phụ lục B. Số ngày hạn chế và khác biệt thành phần lớp làm lựa chọn tham số nhạy với tập ngày tham chiếu. Bước mở rộng phù hợp là kiểm định cấu hình trên các phiên quan sát mới, đồng thời giữ riêng dữ liệu dùng cho lựa chọn và dữ liệu dùng cho kết luận.

Phạm vi thực nghiệm gồm một không gian, năm ngày, các clip đã phân đoạn và số chủ đề đã biết. Ngữ cảnh vật thể và mức độ đại diện của từng hành vi ảnh hưởng đáng kể, như trường hợp máy in. Kết quả định lượng là cơ sở cho thành phần phân tích hành vi của kịch bản dịch vụ; kết hợp với thu nhận trực tuyến, phân đoạn tự động và phản hồi của người sử dụng là các bước phát triển tiếp theo.

## 4.6 Tổng kết chương

TriG-LDA cải thiện đồng thời V-measure, ARI và AMI so với Gibbs LDA cơ sở trên toàn tập và trong đánh giá tách ngày. Khảo sát số đoạn hỗ trợ lựa chọn ba phần thời gian ở nhánh biểu diễn và khởi tạo; phân tích thành phần cho thấy vai trò của khởi tạo phổ và sự đánh đổi khi điều chỉnh phạt đồ thị. Phân tích từng ngày xác định nhóm hoạt động quanh máy in là trường hợp cần cải thiện, cung cấp định hướng cụ thể cho phát triển biểu diễn và suy luận.
'''
segments=table(['Số đoạn m','V toàn tập','V trung bình ngày'],[[r['m'],f(r['full_v']),f(r['macro_v'])] for r in D['segments']])
by={r['method']:r for r in D['all_summary']}
ab=[('map_global_random','Toàn clip','Ngẫu nhiên','0'),('map_hard_random','Ba đoạn','Ngẫu nhiên','0'),('map_hard_spectral','Ba đoạn','Phổ','0'),('map_joint_random','Ghép','Ngẫu nhiên','0'),('map_joint_random_r1','Ghép','Ngẫu nhiên','1'),('map_joint_spectral','Ghép','Phổ','0'),('map_joint_spectral_r0.1','Ghép','Phổ','0,1'),('map_joint_spectral_r1','Ghép','Phổ','1'),('map_joint_spectral_r10','Ghép','Phổ','10')]
ablation=table(['Biểu diễn','Khởi tạo','ρ','V toàn tập','V ngày'],[[name,init,rho,f(by[key]['full_v']),f(by[key]['heldout_day_macro_v'])] for key,name,init,rho in ab])
main=table(['Phương pháp','V toàn tập','ARI toàn tập','AMI toàn tập','V ngày','ARI ngày','AMI ngày'],metrics)
mm={r['method']:r for r in D['main']}
daily=table(['Ngày','Gibbs cơ sở','TriG-LDA','TriG-LDA (ρ = 0)','Spectral','PAM'],[[day[8:10]+'/04']+[f(mm[k]['days'][day]) for k in ['source_gibbs','map_joint_spectral_r1','map_joint_spectral','spectral_native','pam_l2']] for day in D['class_by_day']])
for key,value in [('SEGMENTS',segments),('ABLATION',ablation),('MAIN',main),('DAYS',daily)]:text=text.replace('{{'+key+'}}',value)
(W/'chuong4.md').write_text(text,encoding='utf8')
(W/'comparison_metrics.json').write_text(json.dumps({'names':N,'rows':metrics},ensure_ascii=False,indent=2),encoding='utf8')
print('Ch4 words',len(text.split()))
