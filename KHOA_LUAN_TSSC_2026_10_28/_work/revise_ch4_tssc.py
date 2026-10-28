from pathlib import Path
import json,re
W=Path(__file__).parent
p=W/'chuong4.md';s=p.read_text(encoding='utf8')
s=s.replace('Thực nghiệm tập trung vào ba nội dung chính: (1) Phân tích bóc tách ảnh hưởng của các thành phần kỹ thuật (số phân đoạn thời gian, khởi tạo phổ và hệ số điều chuẩn đồ thị); (2) Đối sánh hiệu năng phân nhóm với mô hình Gibbs LDA cơ sở và các mốc công bố của Duckworth; (3) Thảo luận cơ chế đánh đổi giữa mô hình phân cụm phân biệt và mô hình sinh xác suất.','TSSC là phương pháp phân cụm chính; TriG-LDA được khảo sát như một mở rộng cung cấp phân phối chủ đề. Thực nghiệm xem xét ảnh hưởng của số phân đoạn, đối sánh chất lượng phân nhóm trên cùng tập clip và phân tích sự khác nhau giữa đầu ra phân hoạch với đầu ra xác suất.')
s=s.replace('Thiết lập này bảo đảm tính khả thi của phương pháp trên phần cứng thông dụng mà không đòi hỏi GPU chuyên dụng.','Bước phân cụm và học chủ đề không sử dụng GPU.')
s=s.replace('| Biểu diễn thời gian | Số đếm toàn clip ghép ba phân đoạn theo trung điểm ($4V$ chiều) |','| Biểu diễn TSSC | Ba phân đoạn theo trung điểm; TF-IDF và chuẩn hóa L2 |\n| Biểu diễn TriG-LDA | Số đếm toàn clip ghép ba phân đoạn ($4V$ chiều) |\n| Phân cụm phổ | Laplacian chuẩn hóa, bộ giải ARPACK; K-means với 10 khởi tạo |')
s=s.replace('Mỗi cấu hình thực nghiệm được đánh giá lặp lại trên năm hạt giống ngẫu nhiên (501–505) trên toàn bộ 493 clip của bộ dữ liệu để bảo đảm tính ổn định thống kê.','Mỗi cấu hình được chạy với năm hạt giống ngẫu nhiên 501–505 trên cùng 493 clip. Các điểm báo cáo là trung bình trên năm lần chạy; độ lệch chuẩn mô tả biến thiên theo hạt giống. Toàn bộ clip tham gia xây dựng biểu diễn và phân cụm, sau đó được chấm với nhãn tham chiếu. Đây là đánh giá phân cụm trên toàn tập quan sát, không phải độ chính xác của một bộ phân loại được huấn luyện bằng nhãn.')
needle='[FIG:dataset]'
pos=s.index(needle)
s=s[:pos]+'''Bộ vật thể sử dụng 14 tâm cụm được học tự động từ đám mây điểm và các định danh vật thể được chọn theo mã nguồn của Duckworth. Thực nghiệm không sử dụng bộ 12 vật thể SOMa chú giải thủ công. Nhãn hành vi không đi vào các bước lọc từ, tính TF-IDF, dựng đồ thị hoặc ước lượng phân hoạch. Ranh giới clip và số cụm vẫn được cung cấp trước, nên tính không giám sát được xác định ở bước học nhóm hành vi từ biểu diễn quan hệ đã có.

Bảng 4.3 Quy mô dữ liệu và kích thước biểu diễn trên toàn tập

| Đại lượng | Giá trị |
|---|---|
| Clip; bản ghi nguồn; đợt thu thập | 493; 210; 5 |
| Lớp hành vi tham chiếu; cụm được thiết lập | 11; 11 |
| Vật thể ngữ cảnh | 14 tâm cụm học từ đám mây điểm |
| Từ vựng graphword ban đầu | 20.647 |
| Từ giữ lại ở nhánh chủ đề ($\mathrm{df} \ge 6$) | 2.875 |
| Chiều biểu diễn ghép của TriG-LDA | 11.500 |

'''+s[pos:]
s=s.replace('nhằm giảm thiểu độ thưa và khử nhiễu từ các quan hệ phổ biến','để giảm ảnh hưởng của số đếm lớn và các quan hệ phổ biến')
s=s.replace('Ma trận Laplacian chuẩn hóa từ đồ thị này đóng vai trò quyết định phân hoạch cụm của TSSC và cung cấp số hạng điều chuẩn đa tạp cho TriG-LDA.','TSSC sử dụng Laplacian chuẩn hóa để tìm biểu diễn phổ. TriG-LDA dùng Laplacian chưa chuẩn hóa của cùng đồ thị trong số hạng phạt; hai ma trận có vai trò khác nhau như đã định nghĩa ở Chương 3.')
s=s.replace('Chỉ số Rand hiệu chỉnh (ARI) đo mức độ phù hợp giữa các cặp clip, có hiệu chỉnh mức phù hợp ngẫu nhiên [@ari1985]:','''Chỉ số Rand hiệu chỉnh (ARI) đo mức độ phù hợp giữa các cặp clip, có hiệu chỉnh mức phù hợp ngẫu nhiên [@ari1985]. Với bảng giao $n_{ij}$ giữa lớp $i$ và cụm $j$, gọi $a_i,b_j$ là tổng hàng, tổng cột và $n$ là số clip. Đặt:

$$P=\sum_{i,j}\binom{n_{ij}}{2},\quad A=\sum_i\binom{a_i}{2},\quad B=\sum_j\binom{b_j}{2},\quad M=\binom{n}{2}.$$

Khi đó:''')
s=s.replace('Cả ba chỉ số đều đạt giá trị tối đa là 1 và bất biến trước các phép hoán vị nhãn cụm.','V nằm trong khoảng từ 0 đến 1; ARI và AMI có thể âm khi mức phù hợp thấp hơn kỳ vọng ngẫu nhiên. Các chỉ số đều bất biến khi hoán vị tên cụm và có giá trị tối đa là 1. Với entropy ở mẫu số bằng không, thành phần $h$ hoặc $c$ tương ứng được quy ước bằng một; khi $h+c=0$, quy ước $V=0$.')
s=s.replace('Tiêu chí dừng định lượng đảm bảo thuật toán đạt nghiệm ổn định trước khi kết thúc ngân sách lặp.','Quá trình học kết thúc khi đồng thời đạt hai ngưỡng trong Bảng 4.2 hoặc khi hết số vòng cho phép. Điểm phân cụm được đánh giá bằng nhãn tham chiếu, độc lập với mục tiêu MAP.')
s=s.replace('xác nhận tính hội tụ trơn tru của thuật toán generalized EM.','đáp ứng hai ngưỡng đã công bố trong ngân sách 600 vòng. Mốc 150–200 trên đường cong chỉ cho thấy mức thay đổi nhỏ trên thang hiển thị; tiêu chí dừng được thỏa ở vòng 580.')
s=s.replace('Kết quả chỉ ra rằng cấu hình ba phân đoạn ($m = 3$) đạt điểm V-measure cao nhất ($0,71271$), tăng rõ rệt so với biểu diễn một đoạn ($0,68112$). Khi $m > 3$, không gian biểu diễn bị phân mảnh và thưa hóa nghiêm trọng khiến điểm số suy giảm, chứng minh tính tối ưu của việc chia ba giai đoạn tương đối (đầu, giữa, cuối).','Trong dải khảo sát, ba phân đoạn đạt V-measure cao nhất, tăng 0,03160 so với một phân đoạn. Điểm số không tăng đều theo số đoạn: từ 0,68239 ở bốn đoạn lên 0,69706 ở năm đoạn, rồi giảm còn 0,65847 ở tám đoạn. Việc thêm phân đoạn làm tăng số cột tiềm năng và chia số lần xuất hiện vào nhiều ô hơn. Kết quả cung cấp căn cứ thực nghiệm để chọn ba đoạn cho tập dữ liệu này; chưa xác lập một số đoạn tối ưu cho mọi tập quan sát.')
s=s.replace('Dữ liệu cho thấy:\n1. Chuyển từ biểu diễn toàn clip sang ba đoạn giúp V-measure tăng từ $0,61198$ lên $0,62899$.\n2. Khởi tạo phổ đóng vai trò quyết định đưa nghiệm ban đầu vào lưu vực tốt, nâng V-measure từ $0,62180$ lên $0,65920$ (khi $\\rho = 0$).\n3. Bổ sung phạt đồ thị với $\\rho = 1$ giúp V-measure tăng thêm $0,04886$, đạt $0,70806$. Khi phạt quá mạnh ($\\rho = 10$), ràng buộc lân cận lấn át dữ liệu quan sát khiến điểm số giảm xuống $0,62504$.','Khi khởi tạo ngẫu nhiên và bỏ phạt đồ thị, chuyển từ toàn clip sang ba đoạn làm V tăng từ 0,61198 lên 0,62899. Với biểu diễn ghép, khởi tạo phổ nâng V từ 0,62180 lên 0,65920. Thêm phạt đồ thị ở $\\rho=1$ đưa điểm lên 0,70806; tăng tiếp lên $\\rho=10$ làm điểm giảm còn 0,62504. Các cặp đối chiếu cho thấy lợi ích phụ thuộc cách kết hợp biểu diễn, khởi tạo và mức điều chuẩn, thay vì tăng theo từng thành phần một cách độc lập.')
start=s.index('Từ Bảng 4.6 và Hình 4.4')
end=s.index('## 4.5')
s=s[:start]+'''TSSC đạt V-measure 0,71271, tăng 0,09780 so với Gibbs LDA cơ sở 0,61491, tương đương 15,91% tính theo điểm cơ sở. Trong các phương pháp ở Bảng 4.6, TSSC cũng đạt $h$, ARI và AMI cao nhất. Độ lệch chuẩn V qua năm hạt giống là 0,00000; kiểm tra quan hệ cùng cụm cho thấy phân hoạch không đổi giữa năm lần chạy, dù số hiệu cụm có thể bị hoán vị. Kết quả này mô tả độ ổn định trong năm khởi tạo được khảo sát.

TriG-LDA với $\rho=1$ đạt V 0,70806 và có tính đầy đủ cao nhất trong bảng, $c=0,75567$. So với TSSC, tính đồng nhất giảm từ 0,72682 xuống 0,66609, còn tính đầy đủ tăng từ 0,69914 lên 0,75567. Do đó, TSSC được chọn làm đầu ra phân nhóm chính; TriG-LDA bổ sung phân phối clip–chủ đề $\Theta$ và chủ đề–từ $\Phi$ để xem xét cấu trúc quan hệ của từng chủ đề.

Bảng 4.7 Mốc LDA của Duckworth theo nguồn thông tin vật thể

| Thiết lập tài liệu gốc | Clip được phân loại | V-measure |
|---|---|---|
| 14 vật thể học tự động, Hình 6.13(a) | 487 | 0,63 |
| 12 vật thể SOMa chú giải thủ công, Hình 6.13(b) | 486 | 0,71 |

Mốc 0,63 là tham chiếu chính từ luận án Duckworth vì cùng hướng sử dụng vật thể học tự động [@duckworth2017]. Khóa luận giữ nguồn vật thể này và không bổ sung chú giải SOMa vào bước học. TSSC đạt 0,71271 trên 493 clip, còn nghiên cứu gốc báo cáo 0,63 trên 487 clip được chấp nhận sau ngưỡng xác suất chủ đề 0,3. Sự khác nhau về số clip và quy tắc chấp nhận khiến hai điểm này là đối chiếu tài liệu, không phải mức tăng được đo trong cùng giao thức. Mức cải thiện trực tiếp được tính với Gibbs LDA tái lập trên cùng 493 clip ở Bảng 4.6. Mốc SOMa được ghi để phân biệt thiết lập vật thể, không dùng làm đối chứng chính.

'''+s[end:]
start=s.index('## 4.5')
s=s[:start]+'''## 4.5 Thảo luận kết quả và ý nghĩa ứng dụng

Biểu diễn ba đoạn bổ sung vị trí tương đối ở mức toàn clip cho các graphword, trong khi mỗi graphlet đã mang quan hệ thời gian cục bộ. Khảo sát một đến tám đoạn cho thấy cách phân chia đầu, giữa và cuối phù hợp nhất trong phạm vi dữ liệu đã đánh giá. Tuy vậy, các lần xuất hiện trong cùng một đoạn vẫn được cộng gộp, nên biểu diễn chưa giữ đầy đủ thứ tự chi tiết. Tần suất và vị trí quan hệ là cơ sở phân nhóm; tên hành vi được đối chiếu sau khi học.

TSSC và TriG-LDA sử dụng hai mục tiêu khác nhau. TSSC phân nhóm từ không gian phổ của đồ thị TF-IDF, còn TriG-LDA tối ưu mức phù hợp của số đếm với mô hình chủ đề, tiên nghiệm và phạt Laplacian. Sau bước MAP, ARI giữa phân hoạch chủ đề cuối và phân hoạch TSSC ban đầu là 0,52276, cho thấy mô hình xác suất đã thay đổi phép gán nhóm. Sự tăng tính đầy đủ đi cùng giảm tính đồng nhất phù hợp với sự khác nhau này. Các thí nghiệm hiện tại chưa tách riêng ảnh hưởng của tiên nghiệm khỏi thay đổi biểu diễn và mục tiêu, nên không thể quy toàn bộ chênh lệch cho riêng tác động làm trơn Dirichlet.

Trong kịch bản dịch vụ ở Chương 1, TSSC cung cấp các nhóm clip để tổng hợp và xem lại những mẫu tương tác lặp lại; $\Phi$ của TriG-LDA cung cấp các graphword đặc trưng để người phân tích diễn giải chủ đề. Khả năng truy xuất từ vựng chưa đồng nghĩa với một đánh giá định lượng về chất lượng diễn giải ngữ nghĩa. Bước kiểm chứng tiếp theo cần đối chiếu graphword, clip đại diện và nhận xét của người sử dụng.

Phạm vi kết luận là phân cụm không dùng nhãn hành vi trên 493 clip trong cùng một không gian, với số cụm và ranh giới clip có trước. Việc sử dụng vật thể học tự động giúp giữ nhánh đầu vào tương ứng mốc 0,63 của Duckworth; nó không loại bỏ các điều kiện đầu vào này. Số đoạn được chọn từ khảo sát trên cùng tập quan sát. Để đánh giá khả năng áp dụng rộng hơn, cần cố định thiết lập rồi kiểm tra trên dữ liệu thu thập độc lập, có cách bố trí vật thể và phân bố hoạt động khác.

## 4.6 Tổng kết chương

TSSC đạt V-measure 0,71271 và cải thiện 0,09780 so với Gibbs LDA tái lập trong cùng giao thức. Khảo sát số đoạn hỗ trợ lựa chọn ba phần thời gian cho đầu ra phân cụm chính. TriG-LDA đạt V 0,70806, đồng thời cung cấp các phân phối chủ đề để phân tích từ vựng quan hệ. Đối chiếu với luận án Duckworth được đặt ở mốc vật thể học tự động 0,63, có nêu rõ khác biệt về số clip được chấp nhận.
'''
# Python strings containing TeX must not turn \t, \b or \f into controls.
s=s.replace('\t'+'heta',r'\theta').replace('\t'+'imes',r'\times')
s=s.replace('\x08'+'inom',r'\binom').replace('\x0c'+'rac',r'\frac')
s=s.replace('\r'+'ho',r'\rho')
p.write_text(s,encoding='utf8')
