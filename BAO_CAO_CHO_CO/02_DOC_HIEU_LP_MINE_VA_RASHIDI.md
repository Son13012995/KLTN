# Phân tích hai tài liệu cô gửi: LP-Mine và CASAS Rashidi

**Mục đích:** bản viết nền cho báo cáo PowerPoint về *phân tích hành vi con người bằng học không giám sát*. Trọng tâm là bài toán, dữ liệu, từng bước xử lý và giới hạn của hai công trình. Phần gợi ý cho khóa luận ở cuối là suy luận của người viết, không phải kết quả của các tác giả.

**Hai tài liệu chính**

1. Yang Ye, Yu Zheng, Yukun Chen, Jianhua Feng và Xing Xie, *Mining Individual Life Pattern Based on Location History*, gọi là **LP-Mine**. [PDF gốc](../part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf). Số trang dẫn chiếu là **trang của file PDF, từ 1 đến 10**.
2. Parisa Rashidi, *Smart Home Adaptation Based on Explicit and Implicit User Feedback*, gọi là **CASAS Rashidi**. [PDF gốc](../part2/p_rashidi_120707.pdf). Số trang dẫn chiếu là **trang của file PDF, từ 1 đến 164**; số in trong luận văn thường nhỏ hơn số này 3 trang.

**Trạng thái dự án:** LP-Mine có pipeline và các phép kiểm tra trên GeoLife, nhưng chưa tái lập đúng cohort/protocol năm 2009. Rashidi có phân tích nguồn và ví dụ khái niệm, chưa có FPAM/HAM/AAM đầy đủ. Xem [lựa chọn và thực nghiệm](../duckworth_reproduction/TOM_TAT_CHO_CO.md). Các kết quả tác giả trong tài liệu này không phải kết quả do dự án chạy.

> **Ranh giới cần giữ khi báo cáo:** Trong LP-Mine, thuật toán tìm quy luật *ghé địa điểm*, không nhận dạng chắc chắn “đi làm” hay “ăn trưa”. Trong CASAS Rashidi, thuật toán tìm *chuỗi thay đổi trạng thái thiết bị*; tác giả gọi chuỗi đó là “activity”, nhưng việc hiểu ý nghĩa sinh hoạt của nó và tự động hóa có thêm ngữ cảnh, mô hình và phản hồi của người dùng. Không nên gọi toàn bộ hệ CASAS là “học không giám sát”.

## 1. Khung đọc chung: hai bài đang giải bài toán gì?

| Câu hỏi | LP-Mine (GPS) | CASAS Rashidi (nhà thông minh) |
|---|---|---|
| Quan sát trực tiếp được gì? | Kinh độ, vĩ độ và thời điểm của từng mẫu GPS. | Mã thiết bị, trạng thái mới và thời điểm sự kiện. |
| “Hành vi” mà bài biểu diễn là gì? | Một người ghé các địa điểm có ý nghĩa; có thể xét thứ tự, giờ đến, thời lượng và loại ngày. | Một chuỗi sự kiện thiết bị/cảm biến thường xuất hiện hoặc lặp theo chu kỳ. |
| Bài toán khai phá chính | Phát hiện điểm dừng, gom thành địa điểm, tìm mẫu địa điểm trong chuỗi ngày/tuần/tháng. | Tìm chuỗi sự kiện thường xuyên/định kỳ bằng FPAM; tổ chức chúng trong HAM và phát hiện thói quen thay đổi bằng AAM. |
| Vai trò của học không giám sát | Tìm cấu trúc lặp trong GPS chưa gắn nhãn hoạt động. | FPAM tìm mẫu từ log sự kiện chưa gắn nhãn; các bước chọn tự động hóa và thích nghi còn dùng phản hồi người dùng. |
| Ứng dụng bài nhắm tới | Hiểu quy luật cá nhân, gợi ý lộ trình và dịch vụ dựa trên vị trí. | Nhà thông minh dự đoán, tự động hóa và sửa cách tự động hóa theo người ở. |

Hai bài cùng đi từ **dữ liệu thô có thời điểm → đơn vị sự kiện/địa điểm → chuỗi theo thời gian → mẫu lặp → diễn giải/ứng dụng**. Nhưng chúng **không có cùng loại cảm biến, cùng định nghĩa support hoặc cùng thước đo thành công**. So sánh nên dựa trên chuỗi xử lý và giả định của từng bài, thay vì đặt hai con số kết quả cạnh nhau như cùng một bài kiểm tra.

### Ví dụ xuyên suốt do người viết tự dựng

- **Ngoài trời:** GPS cho thấy một người ở gần tọa độ A lúc 07:00–08:00, gần B lúc 09:00–17:00. Sau nhiều ngày, A và B trở thành hai địa điểm thường ghé; mẫu có thể là `A → B` trong ngày làm việc.
- **Trong nhà:** log ghi `đèn bếp ON 07:02 → máy pha cà phê ON 07:04 → đèn bếp OFF 07:19`. Nếu chuỗi lặp đủ nhiều, FPAM có thể coi nó là một mẫu; HAM có thể đặt nó vào nhánh “thứ Hai, khoảng 07 giờ”.

Hai ví dụ trên **chỉ để giảng giải**, không phải bản ghi hoặc phát hiện được công bố trong paper. Cả hai chuỗi chưa đủ căn cứ để khẳng định một nhãn ngữ nghĩa như “đi làm” hay “ăn sáng”.

## 2. Paper 1 — LP-Mine: khai phá quy luật sinh hoạt từ lịch sử vị trí

### 2.1. Câu hỏi nghiên cứu và loại bài toán

Ye và cộng sự cho rằng GPS thô gồm quá nhiều tọa độ, trong khi điều người dùng muốn biết là **người đó thường tới đâu, theo trình tự nào, vào khi nào và ở lại bao lâu**. Họ đặt tên cho những quy luật ấy là *individual life patterns* và xây dựng khung **LP-Mine** gồm giai đoạn mô hình hóa và giai đoạn khai phá. [LP-Mine, PDF tr. 1–3]

Đây là **khai phá mẫu không nhãn** trên dữ liệu không gian–thời gian của **từng người**. Một “địa điểm quan trọng” là nơi được rút ra từ những lần dừng lặp lại; tính “quan trọng” trong mô hình gắn với dấu vết ghé thăm, không phải một nhãn hoạt động do con người xác nhận. Nên nói “mẫu di chuyển/ghé nơi phản ánh một mặt của hành vi” thay vì “nhận dạng hoạt động người dùng”. [LP-Mine, PDF tr. 2–5]

### 2.2. Dữ liệu thu thập và đơn vị quan sát

Mẫu GPS thứ `i` có thể viết là `pᵢ = (kinh độ, vĩ độ, thời điểm)`. Trong thực nghiệm, thiết bị GPS hoặc điện thoại được đặt ghi khoảng **mỗi 2 giây** và người tham gia được khuyến nghị bật ngoài trời. GPS có thể ngắt khi đi vào tòa nhà; vì vậy một khoảng mất tín hiệu đôi khi lại trùng với một lần ở trong một nơi. Dữ liệu tình nguyện viên có thời lượng khác nhau, từ vài tuần đến **16 tháng**, tổng quãng đường hơn **50.000 km**. Bài không nêu rõ tổng số người tình nguyện ở đoạn mô tả dữ liệu; chỉ nói **5 người có log dài nhất** được chọn cho đánh giá cảm nhận. [LP-Mine, PDF tr. 5, 7–8]

Điểm quan trọng về mẫu dữ liệu: **một điểm GPS không phải một hành vi**. Hàng nghìn điểm liên tiếp quanh một tòa nhà có thể chỉ là một lần ghé. Nếu đếm trực tiếp số điểm, một lần bật thiết bị lâu sẽ bị đánh đồng với một quy luật lặp qua nhiều ngày.

### 2.3. Tiền xử lý bước 1: từ GPS đến “điểm dừng”

Thuật toán duyệt các điểm GPS theo thứ tự thời gian. Khi các điểm nằm trong một vùng đủ gần và khoảng từ điểm đầu đến điểm cuối đủ lâu, nó tạo một **stay point**: tọa độ đại diện là trung bình các tọa độ; kèm theo **giờ đến (`arvT`)** và **giờ rời (`levT`)**. Hình 2 và giả mã Hình 3 minh họa hai trường hợp: đứng gần như yên, hoặc di chuyển loanh quanh nhưng vẫn trong cùng một vùng. [LP-Mine, PDF tr. 5]

Trong thực nghiệm, một lần dừng được nhận theo ngưỡng khoảng **200 m** và **hơn 30 phút**. Ngưỡng này là lựa chọn của dữ liệu GPS trong bài, **không phải định nghĩa phổ quát** về một hoạt động của con người. Quá nhỏ có thể tách một khu vực thành nhiều dừng; quá lớn có thể gộp các nơi khác nhau. [LP-Mine, PDF tr. 5, 8]

**Giải nghĩa giả mã Hình 3:** `P={p₁,…,pₙ}` là dãy GPS; `i,j` là hai vị trí đang xét; `distThreh` và `timeThreh` là ngưỡng khoảng cách/thời gian; `ΔT` là chênh lệch thời gian; `S.coord`, `S.arvT`, `S.levT` là tọa độ, giờ đến/rời của điểm dừng. “Threh” là chính tả trong tên biến của paper. [LP-Mine, PDF tr. 5]

### 2.4. Tiền xử lý bước 2: gộp những lần dừng ở cùng địa điểm

GPS của cùng một nơi có thể lệch vài chục mét giữa các ngày. LP-Mine gom các điểm dừng gần nhau bằng **OPTICS**, một thuật toán gom cụm theo mật độ, rồi cho mỗi cụm một mã địa điểm. Ví dụ, hai lần đứng trước và trong cùng khuôn viên cơ quan có thể trở thành cùng địa điểm `B`. Tham số thực nghiệm là **NoP = 4** và **disThre = 0,15 km**; paper không trình bày đầy đủ mọi lựa chọn triển khai OPTICS. [LP-Mine, PDF tr. 5–6, 8]

Sau đó thay từng điểm dừng bằng mã cụm nhưng **giữ thời gian**. Kết quả là lịch sử địa điểm có thứ tự `C=(c₁,c₂,…,cₙ)`. Đây là bước giảm dữ liệu quyết định: từ hàng nghìn điểm GPS thành vài lần ghé có thể giải thích được. [LP-Mine, PDF tr. 6]

### 2.5. Chuẩn bị dữ liệu cho khai phá: chọn loại ngày rồi cắt chuỗi

**Temporal sampling** là chọn những thời điểm/loại ngày cần hỏi, chẳng hạn chỉ ngày làm việc hoặc ngày nghỉ. **Temporal partition** là cắt lịch sử đã chọn thành các đơn vị **ngày, tuần hoặc tháng**. Mỗi đơn vị là một chuỗi `dᵢ`; tập chuỗi ký hiệu `Dˢ={d₁,…,dₙ}`. [LP-Mine, PDF tr. 3, 6]

Việc chọn đơn vị quan sát làm thay đổi câu hỏi. “Có ghé cửa hàng trong ngày không?” dùng ngày; “có đi xem phim một lần mỗi tuần không?” dùng tuần. Tỷ lệ xuất hiện mẫu (*support*) tính theo **số đơn vị quan sát chứa mẫu**, không theo số điểm GPS.

### 2.6. Những loại quy luật tác giả muốn tìm

| Loại mẫu | Câu hỏi tiếng Việt | Cách biểu diễn và thuật toán |
|---|---|---|
| Nguyên tử | Có ghé nơi `X` không? | `visit(X)`; mẫu cơ sở. |
| Không xét thứ tự | Trong cùng đơn vị thời gian có ghé `X` **và** `Y` không? | `X ∧ Y`; khai phá tập mục thường xuyên bằng **CLOSET+**. |
| Có thứ tự | Có ghé `X` **rồi** `Y` không? | `X → Y`; khai phá chuỗi con thường xuyên bằng **CloSpan**. Có thể có nơi khác chen giữa nếu vẫn giữ thứ tự. |
| Có chú thích thời gian | Ghé `X` trong khoảng giờ nào và ở bao lâu? | Bổ sung các khoảng giờ đến/thời lượng vào mẫu cơ sở. |
| Có điều kiện | Trong những ngày đã có mẫu `B`, tỷ lệ cũng có `A` là bao nhiêu? | Mẫu/luật `A | B`, tính tỷ lệ có điều kiện. |

Hình 1 định nghĩa **LP-normal form**, tức cách viết thống nhất để lắp các loại mẫu, không phải một mô hình học máy riêng. Giai đoạn mining thực tế dùng các thủ tục khác nhau cho những loại mẫu ở bảng. [LP-Mine, PDF tr. 3–4, 6–7]

**Ví dụ tự dựng để giải thích support và thứ tự:** Có bốn ngày: (1) `Nhà → Công ty → Siêu thị`; (2) `Nhà → Công ty`; (3) `Nhà → Công viên → Công ty → Siêu thị`; (4) `Nhà → Công ty`. Chuỗi con `Nhà → Công ty` có trong **4/4 ngày**, dù ngày 3 có `Công viên` chen giữa. `Công ty → Siêu thị` có trong **2/4 ngày**. Nếu chỉ xét `Nhà ∧ Công ty`, kết quả không nói nơi nào trước. Đây là dữ liệu minh họa do người viết tạo, không phải kết quả thực nghiệm. [Định nghĩa support và kiểu mẫu: LP-Mine, PDF tr. 4, 6]

### 2.7. Ký hiệu và công thức cần giải thích được

- `A = visit(X).(?arv([t₁,t₂])).(?stay([τ₁,τ₂]))`: mẫu cơ sở “ghé X”, **có thể** gắn thêm giờ đến trong khoảng `[t₁,t₂]` và thời lượng ở trong khoảng `[τ₁,τ₂]`. Dấu `?` nghĩa là phần đó tùy chọn. `t` là mốc giờ; `τ` là khoảng thời lượng; giờ rời suy ra từ giờ đến cộng thời lượng. [LP-Mine, PDF tr. 4, công thức (4)]
- `P_nc` là mẫu không điều kiện, `P_c` là mẫu có điều kiện, `Pˢ` là mẫu có thứ tự và `Pⁿˢ` là mẫu không xét thứ tự. `∧` nghĩa là “cùng có”; `→` nghĩa là “theo thứ tự”; `|` nghĩa là “với điều kiện”. [LP-Mine, PDF tr. 4, Hình 1 và công thức (1)–(6)]
- `s(M)` là **support** của mẫu `M`: số ngày/tuần/tháng có `M` chia tổng số ngày/tuần/tháng được xét. Paper dùng chữ `P` cho cả tập GPS và mẫu; trong bài báo cáo này dùng `G` cho log GPS và `M` cho mẫu để tránh lẫn. [LP-Mine, PDF tr. 4–5, công thức (7)]
- Quy tắc `B ⇒ A`: trong số đơn vị có `B`, bao nhiêu đơn vị cũng có `A`? Tỷ lệ là `support(A ∧ B) / support(B)`. Trong thuật ngữ luật kết hợp thông dụng, đây là **độ tin cậy của luật**, dù paper viết `s(R)` và gọi support của quy tắc. [LP-Mine, PDF tr. 4, công thức (8)–(9)]
- Một mẫu gồm `d` địa điểm có tối đa **`2d` số đo thời gian**: mỗi địa điểm có giờ đến và thời lượng ở. `m` là số chuỗi chứa mẫu gốc. `s₁` là ngưỡng support của mẫu có thời gian trên toàn bộ dữ liệu; `s₂` là tỷ lệ yêu cầu trong số chuỗi chứa mẫu gốc. [LP-Mine, PDF tr. 6–7]

**Chỗ dễ nhầm về “closed”:** một mẫu *closed* là mẫu không có mẫu dài hơn chứa nó **và cùng support**. Một mẫu *maximal* là mẫu không có mẫu dài hơn nào còn thường xuyên. Đoạn related work ở PDF tr. 2 diễn đạt “closed” theo nghĩa thứ hai; khi giảng CLOSET+/CloSpan nên dùng định nghĩa chuẩn và ghi rõ sự khác biệt này. [LP-Mine, PDF tr. 2, 6]

**Tính tay quy tắc có điều kiện — ví dụ tự dựng:** trong 6 ngày quan sát, có 3 ngày ghé `Công ty`; trong 3 ngày ấy có 2 ngày ghé thêm `Siêu thị`. Quy tắc “nếu ghé Công ty thì ghé Siêu thị” có tỷ lệ điều kiện `2/3 ≈ 0,67`. Mẫu `Công ty ∧ Siêu thị` nếu tính trên cả 6 ngày có support `2/6 ≈ 0,33`. Hai mẫu số khác nhau trả lời hai câu hỏi khác nhau. [Công thức: LP-Mine, PDF tr. 4; số liệu ví dụ tự dựng]

### 2.8. Khoảng giờ đến và thời lượng: tác giả xử lý thế nào?

Sau khi tìm một chuỗi địa điểm thường gặp, LP-Mine lấy **mỗi lần chuỗi ấy xuất hiện** và biến nó thành một điểm trong không gian thời gian. Nếu mẫu có hai địa điểm, điểm đó có bốn tọa độ: giờ tới nơi 1, ở nơi 1 bao lâu, giờ tới nơi 2, ở nơi 2 bao lâu. Thuật toán tìm một **“hộp” gồm các khoảng trên từng trục**, bao đủ tỷ lệ lần xuất hiện theo ngưỡng, đồng thời khoảng càng gọn càng tốt. Paper gọi kích thước hộp là “volume”, nhưng định nghĩa bằng **tổng độ dài các cạnh**, không phải tích các cạnh như thể tích hình học. [LP-Mine, PDF tr. 6–7]

Với ít mẫu theo tháng, tác giả nói có thể liệt kê; với nhiều mẫu theo ngày/tuần, họ dùng một tập con nhỏ để xấp xỉ, gọi là *coreset* (paper viết “corset”). `U` là tập các điểm thời gian, `V_opt` là hộp tốt nhất, `Q` là tập con xấp xỉ và `ε` là tham số sai số. Người thuyết trình chỉ cần giải thích trực giác “chọn khoảng giờ đủ bao phủ các lần lặp nhưng không quá rộng”, rồi nói rõ giới hạn thực nghiệm ở mục sau. [LP-Mine, PDF tr. 7]

### 2.9. Tác giả đánh giá ra sao và kết quả nói được tới đâu?

**Đánh giá khách quan:** Với từng người, tác giả khai phá từ **ngày lẻ** rồi đo tỷ lệ xuất hiện của những mẫu đó trong **ngày chẵn**. Họ định nghĩa `pred(p)=1−|s−m|/max(s,m)`, với `s` là support ở tập đầu và `m` là tỷ lệ khớp ở tập sau. Chỉ số cao nghĩa là **hai tỷ lệ gần nhau**. Ở ngưỡng support `0,1`, hình thực nghiệm cho mẫu chuỗi khoảng **0,73**. Đây **không phải 73% accuracy nhận dạng hoạt động**, cũng không phải đánh giá dự báo trên một giai đoạn tương lai hoàn toàn tách biệt. [LP-Mine, PDF tr. 8, công thức (10)–(12) và Hình 8]

**Đánh giá cảm nhận:** Năm người có log dài nhất chấm danh sách mẫu theo mức “thú vị” và “đại diện đời sống” từ 0 đến 5, trong các điều kiện ngày làm việc/ngày nghỉ, ngày/tuần/tháng và một số kiểu điều kiện. Mẫu phổ biến có thể rất đại diện nhưng tầm thường; mẫu trong điều kiện đặc biệt có thể thú vị hơn. Các điểm này là đánh giá của người tham gia, **không phải nhãn đúng/sai cho từng hoạt động**. [LP-Mine, PDF tr. 8–9, Hình 9–11]

**Giới hạn tác giả tự nêu:** những mẫu support cao như ở nhà/đi làm có thể ít thông tin; khoảng thời gian khai phá đôi khi quá rộng và khó hiểu. Đoạn VI.D nói thử nghiệm chú thích thời gian không thành công như kỳ vọng; ngữ cảnh gợi ý vấn đề khả năng diễn giải, nhưng chưa có xác nhận của tác giả. Phần VI.B vẫn mô tả giờ đến và thời lượng trong đánh giá khách quan. Vì vậy không được dùng VI.D để bỏ phần thời gian khi tái lập Hình 8. Công bố quy luật cá nhân còn có rủi ro riêng tư. [LP-Mine, PDF tr. 8–10]

### 2.10. Điều rút ra cho nghiên cứu hành vi trong nhà — suy luận của người viết

Có thể chuyển **logic xử lý**: nén dữ liệu thô thành sự kiện có nghĩa, tạo chuỗi theo ngày/tuần, so sánh mẫu có và không có thứ tự, thêm giờ và thời lượng, rồi đo độ ổn định mẫu ở dữ liệu chưa dùng khi khai phá. Nhưng cần thiết kế lại **định nghĩa sự kiện**: cảm biến cửa/chuyển động/thiết bị không có tọa độ GPS; một tín hiệu `motion ON` không cho biết người ở phòng bao lâu; ngưỡng `200 m`, `0,15 km` không có ý nghĩa trong nhà. Và một phòng có thể chứa nhiều hoạt động khác nhau. Đây là nhận xét phương pháp luận từ pipeline của bài, **không phải kết quả thử nghiệm trong nhà của LP-Mine**. [Cơ sở: LP-Mine, PDF tr. 5–7]

## 3. Paper 2 — CASAS Rashidi: từ sự kiện nhà thông minh đến thích nghi với người ở

### 3.1. Câu hỏi nghiên cứu và phạm vi luận văn

Rashidi hỏi: nhà thông minh có thể **học những chuỗi tương tác thiết bị lặp lại**, tự động hóa phần thích hợp, rồi **điều chỉnh khi thói quen hoặc sở thích của người ở đổi** hay không? Luận văn xây dựng hệ **CASAS** gồm bộ khai phá mẫu **FPAM**, mô hình phân cấp **HAM**, bộ thích nghi có **AAM**, cùng giao diện **CASA-U** để người ở xem, sửa và phản hồi. Đây là một hệ từ khai phá đến ứng dụng, rộng hơn riêng bài toán sequence mining. [CASAS Rashidi, PDF tr. 4, 20–24, 45, 89, 97]

Điểm phải nói rõ với cô: **FPAM là phần khai phá không giám sát** vì tìm mẫu từ log chưa gắn nhãn. Nhưng hệ CASAS còn có chọn hoạt động để tự động hóa, đánh giá thích/không thích, phản hồi tường minh và ngầm, giám sát thay đổi theo yêu cầu. Do đó không nên gọi cả luận văn là “thuần học không giám sát”. [CASAS Rashidi, PDF tr. 4, 52, 89–94]

### 3.2. Định nghĩa dữ liệu: một sự kiện là gì, một hoạt động là gì?

FPAM nhận một dòng log theo thời gian. Mỗi bản ghi là bộ ba **`eᵢ=⟨dᵢ,vᵢ,tᵢ⟩`**, trong đó `dᵢ` là thiết bị/cảm biến phát sự kiện, `vᵢ` là trạng thái (ví dụ `ON`/`OFF`), `tᵢ` là dấu thời gian. Bảng 1 của luận văn cho ví dụ `Light_1 ON` lúc 12:00, `Light_2 ON` lúc 12:02 và `Motion_Sensor_1 ON` lúc 12:03. Tác giả gọi **một sự kiện** là thay đổi trạng thái đơn lẻ và gọi **một dãy sự kiện** là *activity*. Ví dụ họ nêu: `TV ON → Coffee maker OFF` là một activity dài 2 sự kiện. [CASAS Rashidi, PDF tr. 30–31, 45]

Ở đây *activity* là **đơn vị mô hình** do tác giả đặt tên, chưa hẳn là nhãn đời sống như “ăn sáng” được xác nhận. Một nút cảm biến có thể phát nhiều lần cho một thao tác vật lý; motion sensor có thể kích hoạt khi cử động tay. Điều này ảnh hưởng trực tiếp đến mẫu tìm được, không chỉ là lỗi mỹ thuật của dữ liệu. [CASAS Rashidi, PDF tr. 131–133]

Luận văn giả định dữ liệu đầu vào là **một chuỗi dài được đọc từ file và có thể xử lý trong bộ nhớ**, không phải luồng trực tuyến vô hạn. Đây là ràng buộc thiết kế cần nhớ nếu sau này triển khai thời gian thực. [CASAS Rashidi, PDF tr. 30–31]

### 3.3. FPAM: phát hiện chuỗi sự kiện thường xuyên và có chu kỳ

**FPAM** (*Frequent and Periodic Activity Miner*) khởi đầu bằng một cửa sổ `ω` dài **2 sự kiện liền kề** trượt qua toàn bộ log. Mỗi cặp khác nhau được lưu trong bảng băm cùng số lần xuất hiện, dấu thời gian và vị trí xuất hiện. Sau vòng đầu, thuật toán chỉ mở rộng những ứng viên còn hứa hẹn: thêm một sự kiện **bên trái hoặc bên phải** từng chuỗi, tăng chiều dài lên 3, 4,…; dùng các vị trí đã lưu để khỏi quét lại toàn bộ log ở mỗi độ dài; dừng khi không tìm thêm chuỗi thường xuyên/định kỳ. Các chuỗi con hoàn toàn nằm trong chuỗi dài có thể bị loại để giữ chuỗi tối đại theo mô tả của tác giả. [CASAS Rashidi, PDF tr. 31, 38–42]

**Ví dụ tự dựng:** log có nhiều lần `cửa mở → đèn hành lang ON → đèn bếp ON`. FPAM đếm cặp đầu và cặp sau, rồi thử nối ra chuỗi 3 sự kiện. Nếu cả chuỗi lặp đủ mạnh, nó giữ mẫu dài hơn. Thuật toán dùng **sự kiện liền kề trong dãy log ở bước đếm cặp**; không nên nói nó tự cho phép tùy ý bỏ qua nhiều sự kiện xen giữa như một số định nghĩa chuỗi con khác. [Cơ sở thuật toán: CASAS Rashidi, PDF tr. 31, 38–41]

#### “Thường xuyên” trong FPAM khác support của LP-Mine

Rashidi bàn về chỉ số kiểu nén của thuật toán ED cũ: `|a| × fₐ / |D| > C`, với `|a|` là số sự kiện trong mẫu `a`, `fₐ` là số lần mẫu xuất hiện, `|D|` là tổng số bản ghi, `C` là ngưỡng. Họ cho rằng mẫu có thể bị đánh giá thấp khi nhà có quá nhiều sự kiện trong cùng một thời gian, nên FPAM thay mẫu số bằng **độ dài thời gian log tính theo giờ `|Δtₕ|`**: `|a| × fₐ / |Δtₕ| > C`. Luận văn còn nêu điều kiện mẫu nằm trong nhóm điểm cao nhất `F_cutoff` **hoặc** có tần suất không thấp hơn mức trung bình `f_μ`. Văn bản kết luận cần điều kiện công thức (2) **và** một nhánh của công thức (3). [CASAS Rashidi, PDF tr. 32–34, công thức (1)–(3)]

**Ví dụ để giảng:** Nếu cùng một mẫu bật đèn lặp 4 lần trong 8 giờ, thêm các sự kiện cảm biến khác không làm số `4/8 giờ` giảm. Nhưng nếu chia cho tổng bản ghi, mẫu ấy có thể trông kém nổi bật hơn chỉ vì cảm biến khác phát nhiều. Đây là lý do tác giả đổi mẫu số. Ví dụ số là do người viết tạo; paper không tuyên bố chỉ số này là xác suất hay support theo ngày. [Cơ sở: CASAS Rashidi, PDF tr. 32–34]

**Tính tay điểm FPAM — ví dụ tự dựng:** xét chuỗi `đèn ON → đèn OFF` dài `|a|=2`, có `fₐ=4` lần trong `|Δtₕ|=8` giờ log. Điểm theo công thức (2) là `2 × 4 / 8 = 1` (đơn vị theo cách định nghĩa điểm của paper). Ta chỉ biết mẫu vượt điều kiện điểm nếu ngưỡng `C < 1`; để được giữ, nó còn phải qua điều kiện nhóm điểm cao `F_cutoff` **hoặc** tần suất ít nhất bằng `f_μ`. Vì ví dụ không cho các ngưỡng đó, **không được kết luận mẫu chắc chắn là frequent**. [Công thức: CASAS Rashidi, PDF tr. 33–34; số liệu ví dụ tự dựng]

**Một chỗ cần đọc thận trọng:** đoạn giải thích ở PDF tr. 33 nói điều kiện trên trung bình có thể cứu các mẫu khi *mọi* điểm nén đều dưới `C`, nhưng ngay sau đó tr. 34 lại yêu cầu đồng thời công thức (2) và (3). Nếu triển khai đúng chữ “đồng thời”, trường hợp dưới `C` vẫn bị loại. Luận văn chưa giải quyết rõ mâu thuẫn này; nên trình bày hai điều kiện như tác giả in, rồi ghi đây là phần phải đặc tả lại nếu tái hiện FPAM. [CASAS Rashidi, PDF tr. 33–34]

#### “Định kỳ” không đồng nghĩa “xuất hiện nhiều”

FPAM lấy **khoảng giữa hai lần xuất hiện liên tiếp của cùng một chuỗi**: `Δt=t(s)−t(sₚ)`. Đây là khoảng lặp của **toàn mẫu**, khác khoảng vài phút giữa các sự kiện *bên trong* mẫu. Thuật toán theo dõi chu kỳ theo giờ (sai lệch cho phép khoảng **1 giờ**) và theo ngày (sai lệch khoảng **1 ngày**) để bắt được cả thói quen hằng giờ và thói quen theo ngày/tuần. Một mẫu “mỗi Chủ nhật” có thể không nhiều lần bằng mẫu “bật đèn mỗi tối” nhưng vẫn đáng quan tâm vì đều đặn. [CASAS Rashidi, PDF tr. 29–30, 35]

Các khoảng lặp gần nhau được gom vào danh sách **chu kỳ ứng viên**. Khi có đủ bằng chứng, ứng viên chuyển sang **chu kỳ đã củng cố**; khi dữ liệu mới không còn phù hợp, nó có thể bị chuyển ngược lại. `E(fₐ)` là số lần kỳ vọng thấy mẫu theo chu kỳ cho đến hiện tại; `fₐ` là số lần thấy thật; `ζ` là ngưỡng chấp nhận, có thể khác cho giờ và ngày. **Lưu ý công thức:** phần lời nói về “tỷ lệ số lần thực tế trên kỳ vọng”, nhưng công thức (5) in `E(fₐ)/fₐ > ζ`, theo hướng ngược. Bản báo cáo giữ nguyên sự mâu thuẫn này, không tự đổi công thức hoặc suy ra kết quả định lượng từ nó. [CASAS Rashidi, PDF tr. 36–38, công thức (5)]

FPAM còn lưu **giờ bắt đầu và thời lượng** của những lần mẫu xuất hiện. Những thống kê này chuyển sang HAM. Tóm tắt luận văn nhắc **MDL** (*Minimum Description Length*, nguyên lý “mô tả dữ liệu càng gọn càng tốt”); phần thuật toán được trình bày cụ thể bằng điểm nén và các ngưỡng kể trên, chứ không cung cấp một hàm MDL đầy đủ để tối ưu. Vì vậy nên nói “dựa trên trực giác nén” thay vì khẳng định đã giải một bài toán MDL chuẩn. [CASAS Rashidi, PDF tr. 4, 32–34, 40–42]

### 3.4. “Trigger”: tại sao phải xử lý khác sự kiện có thể tự động hóa?

Luận văn gọi **trigger** là điều kiện khởi phát, ví dụ cảm biến chuyển động hoặc cửa mở; còn hành động có thể điều khiển là đèn/thiết bị. Một cảm biến chuyển động nằm giữa chuỗi không thể được hệ thống “tự bật” như một đèn. Vì vậy sau khi khai phá, tác giả tách hoặc cắt chuỗi: trigger đầu chuỗi thành điều kiện khởi phát, trigger cuối có thể bỏ, trigger giữa tách chuỗi, nhiều trigger liên tiếp xử lý theo quy tắc của luận văn. Sau tách, chỉ số thường xuyên được tính lại. [CASAS Rashidi, PDF tr. 42–44, Hình 5]

**Ví dụ tự dựng:** `cửa mở → đèn hành lang ON` có thể diễn giải thành “**khi** cửa mở thì bật đèn”, chứ không phải tự động lên lịch để hệ thống “mở cửa”. Điều này cho thấy bước diễn giải mẫu theo **vai trò cảm biến và thiết bị** là cần thiết nếu đem pattern mining vào ứng dụng. [Cơ sở: CASAS Rashidi, PDF tr. 42–44]

### 3.5. HAM: tổ chức mẫu đã tìm để xét đúng ngữ cảnh thời gian

**HAM** (*Hierarchal Activity Model*, cách viết trong luận văn) nhận những mẫu FPAM trả về. Cấu trúc cây có tầng **ngày trong tuần → khoảng giờ → mẫu hoạt động → các sự kiện cảm biến/thiết bị**. Ví dụ cùng một chuỗi bật thiết bị vào 08:00 Chủ nhật có thể được xem khác với 08:00 thứ Hai. Mỗi mẫu ở lá được biểu diễn như một dãy trạng thái và chuyển tiếp; tác giả mô tả kết hợp cây quyết định có cấu trúc cố định với mô hình Markov/MDP. [CASAS Rashidi, PDF tr. 45–49, Hình 6–7]

HAM còn dùng thống kê thời gian từ FPAM để mô tả **phân bố giờ bắt đầu và thời lượng**. Khi tách theo ngày và giờ, nhiều cụm thời gian có thể được biểu diễn bằng **nhiều phân bố Gaussian**, chứ không ép tất cả vào một khoảng hay một đỉnh. Vì vậy nếu đề tài khóa luận muốn cải tiến cách mô tả nhiều chế độ thời gian, phải so với HAM đã có khả năng này; không thể nói “thêm Gaussian” là hoàn toàn mới. [CASAS Rashidi, PDF tr. 49–50]

Điều cần tách: **HAM không phải bước tự tìm mẫu từ log thô**; nó tổ chức mẫu FPAM để hỗ trợ chọn hoạt động cần tự động hóa, xét ngữ cảnh và điều chỉnh khi có phản hồi. Phần ra quyết định dùng giá trị thưởng/phạt: người dùng đánh giá từ 1 đến 5; luận văn ánh xạ sang các mức từ −0,9 đến +0,9. Đây đã là tầng có **giám sát bởi phản hồi**, ngoài bài toán học không giám sát ban đầu. [CASAS Rashidi, PDF tr. 45, 51–53]

### 3.6. AAM: tìm phiên bản thay đổi của một thói quen

Khi người dùng yêu cầu theo dõi một mẫu, **AAM** (*Activity Adaptation Miner*) tìm “mẫu ấy đã đổi như thế nào?” thay vì khai phá mọi mẫu như FPAM. Tác giả xét hai trường hợp. **Cấu trúc còn nguyên:** vẫn cùng chuỗi sự kiện, nhưng giờ bắt đầu, thời lượng, chu kỳ hoặc trigger thay đổi; thuật toán tìm lại các lần chuỗi xuất hiện bằng **FSM** (*finite-state machine*, có thể hiểu là “máy dò từng sự kiện theo thứ tự”), rồi tính thuộc tính mới. **Cấu trúc thay đổi:** tìm các chuỗi thường xuyên mới bắt đầu quanh khoảng giờ của mẫu cũ, khoảng này dựa trên trung bình `μₒ` và độ lệch chuẩn `σₒ` của giờ bắt đầu cũ. Hệ lưu lịch sử các phiên bản và đưa người dùng chấp nhận hoặc từ chối thay đổi. [CASAS Rashidi, PDF tr. 89–94, Hình 21–23]

**Ví dụ tự dựng:** trước đây thường có `đèn bàn ON → đèn bàn OFF` trong 2 phút, sau này vẫn đúng hai sự kiện nhưng cách nhau 1 phút: **thay đổi thời lượng, giữ cấu trúc**. Nếu xuất hiện `đèn bàn ON → quạt ON → đèn bàn OFF`, đó là **ứng viên đổi cấu trúc**, nhưng cần đối chiếu ngữ cảnh và tần suất để xem có thực là cùng thói quen được sửa hay là một chuỗi khác. Tác giả nêu giả định các hoạt động không cùng bắt đầu một thời điểm trong một nhánh tìm kiếm; đây là điều kiện có thể không đúng trong nhà có nhiều người hoặc nhiều việc song song. [Cơ sở: CASAS Rashidi, PDF tr. 90–93]

Ngoài chế độ theo yêu cầu, CASAS có thể **khai phá lại định kỳ** để thêm mẫu mới và cập nhật mẫu cũ; ví dụ luận văn nêu mỗi ba tuần. Đây là phần thích nghi theo thời gian, không phải AAM chỉ chạy một lần. [CASAS Rashidi, PDF tr. 94–96]

### 3.7. CASA-U và vai trò phản hồi người ở

**CASA-U** là giao diện để cư dân thấy các mẫu hệ thống suy ra và tác động lên tự động hóa: chọn mẫu, theo dõi mẫu có thể thay đổi, chấp nhận/từ chối đề xuất, đánh giá mức ưa thích. Luận văn phân biệt phản hồi **tường minh** (người dùng chủ động chỉ dẫn, đánh giá, yêu cầu) và **ngầm** (hệ quan sát cách họ can thiệp hoặc tiếp tục thực hiện hoạt động). Chức năng này là lý do ứng dụng có khả năng thích nghi, nhưng cũng là bằng chứng rằng khối ứng dụng đi xa hơn học không giám sát thuần túy. [CASAS Rashidi, PDF tr. 4, 52, 76–96, 97–117]

### 3.8. Thực nghiệm: dữ liệu nào và kết luận nào hợp lệ?

**FPAM trên dữ liệu tổng hợp:** bộ tạo dữ liệu **SAG** tạo một tháng log gồm 6 kịch bản, các chuỗi 2–3 sự kiện lặp mỗi 2–5 giờ và có trigger; tác giả còn thử một chuỗi dài 10 sự kiện. Thuật toán tìm lại các chu kỳ/mẫu được cài trong bộ sinh. Dữ liệu này kiểm tra thuật toán dưới điều kiện có cấu trúc đã biết, không chứng minh hiệu quả trên mọi hộ gia đình. [CASAS Rashidi, PDF tr. 125–129]

**FPAM trên log phòng thí nghiệm:** một người làm theo kịch bản bật đèn bàn phải khoảng 2 phút, tắt đèn, rồi hành động ngẫu nhiên khoảng 1 phút; lặp **10 lần trong khoảng một giờ** trong phòng alpha của phòng lab. FPAM tìm được mẫu bật/tắt mong muốn, nhưng cũng sinh mẫu từ phần ngẫu nhiên và bị ảnh hưởng bởi **motion sensor phát chen** cùng **một thao tác bật/tắt gây nhiều xung rất nhanh**. Tác giả trực tiếp ghi đây là vấn đề cần lọc nhiễu trước khi dùng rộng. Không thể gọi đây là tập dữ liệu sinh hoạt tự nhiên dài hạn. [CASAS Rashidi, PDF tr. 129–133]

**AAM:** thử trên hai tháng dữ liệu tổng hợp có cố ý đổi thời lượng và giờ bắt đầu; phát hiện thời lượng khoảng **6,44 phút** so với kịch bản mới **7 phút**. Thử thực trong phòng alpha với hai kịch bản gần giống nhau, khác thời lượng bật đèn bàn **2 phút → 1 phút**, trong khoảng **2 giờ**; AAM phát hiện thay đổi và một trigger mới. Đây là kiểm tra phát hiện thay đổi có kiểm soát, chưa phải điểm accuracy tổng quát cho nhận dạng hành vi không giám sát. [CASAS Rashidi, PDF tr. 133–139]

**CASA-U:** khảo sát sơ bộ có **10 người**, khảo sát giao diện sau có **5 người**; đó là đánh giá khả năng dùng và thao tác trên giao diện. Nó không thay thế một phép đánh giá định lượng của FPAM về precision/recall nhãn hoạt động trên dữ liệu sinh hoạt dài hạn. [CASAS Rashidi, PDF tr. 140–151]

### 3.9. Điểm mạnh, giả định và giới hạn cần nói trung thực

- **Điểm mạnh:** FPAM xét đồng thời mức lặp và chu kỳ, giữ giờ bắt đầu/thời lượng, mở rộng độ dài chuỗi; HAM dùng ngữ cảnh ngày/giờ; AAM theo dõi thay đổi; hệ có đường từ dữ liệu cảm biến đến ứng dụng điều khiển. [CASAS Rashidi, PDF tr. 29–30, 38–42, 45–50, 89–94]
- **Giả định dữ liệu:** xử lý log từ file trong bộ nhớ; kết quả nhạy với lặp xung cảm biến và sự kiện chen giữa. Bản thân tác giả ghi các sự cố này trong thử nghiệm thật. [CASAS Rashidi, PDF tr. 30–31, 131–133]
- **Giả định ngữ nghĩa:** một chuỗi sự kiện được gọi là “activity”, nhưng sự giống nhau của chuỗi thiết bị không đủ để chứng minh cùng một hành vi của con người. Trường hợp nhiều người, nhiều việc cùng lúc hoặc cảm biến không quan sát đủ khiến diễn giải khó hơn; đây là **suy luận phê bình**, không phải kết quả kiểm chứng của luận văn.
- **Giới hạn bằng chứng:** thực nghiệm thật là kịch bản ngắn trong phòng lab; số đo thành công của FPAM/AAM không phải một benchmark nhận dạng hoạt động dài hạn ngoài đời. [CASAS Rashidi, PDF tr. 129–139]
- **Chỗ bản in nhập nhằng:** công thức chu kỳ (5) đã nêu ở trên; mã giả FPAM ở PDF tr. 40 ghi “mở rộng phải” hai lần trong khi phần lời giải thích là **trái và phải**. Khi tái hiện thuật toán phải nêu rõ lựa chọn triển khai, không sao chép mã giả như đặc tả hoàn chỉnh. [CASAS Rashidi, PDF tr. 38–41]

## 4. So sánh trực tiếp để trình bày với cô

| Khía cạnh | LP-Mine | CASAS Rashidi | Bài học cho đề tài |
|---|---|---|---|
| Dữ liệu thô | Tọa độ GPS và thời gian, lấy dày. | Sự kiện cảm biến/thiết bị thưa hoặc dồn xung. | Phải thiết kế tiền xử lý theo cảm biến, không dùng cùng ngưỡng. |
| Bước biến đổi quan trọng | GPS → điểm dừng → cụm địa điểm. | Log trạng thái → chuỗi sự kiện; sau mining còn phân biệt trigger và thiết bị. | Định nghĩa đơn vị “hành vi” ảnh hưởng mọi kết quả sau đó. |
| Mẫu chính | Địa điểm có/không thứ tự; thêm điều kiện giờ, thời lượng. | Chuỗi sự kiện thường xuyên **hoặc** có chu kỳ; HAM xét ngữ cảnh thời gian. | Cần so sánh tần suất, thứ tự và chu kỳ theo cùng một nhiệm vụ rõ ràng. |
| Đếm tần suất | Tỷ lệ ngày/tuần/tháng chứa mẫu. | Số lần chuỗi xuất hiện và chỉ số theo giờ log. | Hai giá trị cùng tên “frequent” không so trực tiếp được. |
| Thích nghi hành vi đổi | Không phải trọng tâm. | AAM tìm đổi cấu trúc/giờ/thời lượng/chu kỳ. | Nếu nghiên cứu thay đổi thói quen phải so với AAM. |
| Đánh giá | Ngày lẻ/chẵn và 5 người có log dài nhất chấm danh sách mẫu theo từng điều kiện. | Dữ liệu tổng hợp, kịch bản ngắn trong lab, thử giao diện. | Không lấy `0,73` của LP-Mine đối chiếu số phút AAM như cùng một accuracy. |

### 4.1. Vị trí chính xác của “học không giám sát”

Định nghĩa thao tác cho đề tài: mô hình nhận **log thời gian chưa gắn nhãn hoạt động**, tự tìm mẫu/cụm/chuỗi lặp. Theo đó, **stay-point clustering và khai phá mẫu của LP-Mine**, cùng **FPAM của CASAS**, là các mảnh gần chủ đề. HAM là tầng tổ chức và sử dụng mẫu; AAM là khai phá thay đổi **có điều kiện bởi mẫu người dùng chọn/đã biết**; phần chấm điểm, ra quyết định tự động hóa và CASA-U phụ thuộc phản hồi. [LP-Mine, PDF tr. 5–7; CASAS Rashidi, PDF tr. 4, 45, 52, 89–94]

### 4.2. Bài học phương pháp luận và hướng đang chọn

Một cải tiến cần chỉ rõ khâu thay đổi và đối chứng tương ứng. Làm sạch xung trước FPAM phải so với cùng FPAM; mô hình thời gian cần xét HAM đã có nhiều phân bố; thay đổi thói quen cần xét AAM. Các ý tưởng này giúp hiểu khoảng trống của hai nguồn, chưa phải đóng góp đã được chứng minh trong dự án. Sau khảo sát cả ba nguồn, dự án chọn Duckworth B1 vì có thể xác minh dữ liệu robot gốc và kiểm tra từng bước. Lý do, giới hạn các pilot và kết quả được ghi trong [báo cáo hiện tại](../duckworth_reproduction/TOM_TAT_CHO_CO.md). [Cơ sở: LP-Mine, PDF tr. 9–10; CASAS Rashidi, PDF tr. 49–50, 131–133]

## 5. Bảng thuật ngữ và ký hiệu để học trước buổi báo cáo

| Thuật ngữ/ký hiệu | Cách nói đơn giản | Xuất hiện ở đâu |
|---|---|---|
| **GPS** | Định vị vệ tinh cho tọa độ và thời gian. | LP-Mine tr. 1, 5 |
| **GSM, ROI** | Mạng di động; vùng địa lý cần quan tâm (*region of interest*). | LP-Mine tr. 1, 5 |
| **Stay point** | Một lần ở trong một vùng đủ lâu; có giờ đến/rời. | LP-Mine tr. 5 |
| **OPTICS** | Gom các lần dừng gần nhau thành những vùng/địa điểm lặp lại. | LP-Mine tr. 5–6 |
| **NoP, disThre** | Tham số số điểm tối thiểu và khoảng cách khi gom cụm. | LP-Mine tr. 5, 8 |
| **LP-Mine** | Khung khai phá quy luật từ lịch sử vị trí. | LP-Mine tr. 1, 6 |
| **LP-normal form** | Cú pháp mô tả các loại mẫu địa điểm. | LP-Mine tr. 4 |
| **CLOSET+ / CloSpan** | Lần lượt tìm tập địa điểm và chuỗi địa điểm thường xuyên ở dạng closed. | LP-Mine tr. 6 |
| **Support `s(M)`** | Tỷ lệ ngày/tuần/tháng chứa mẫu `M`. | LP-Mine tr. 4 |
| **`∧`, `→`, `|`** | Cùng có; theo thứ tự; với điều kiện. | LP-Mine tr. 4 |
| **Temporal annotation** | Gắn khoảng giờ đến và thời lượng ở vào mẫu. | LP-Mine tr. 4, 6–7 |
| **`s₁`, `s₂`** | Ngưỡng tần suất trên toàn dữ liệu và trong những chuỗi đã chứa mẫu gốc khi gắn thời gian. | LP-Mine tr. 6–7 |
| **CASAS** | Tên hệ nhà thông minh của luận văn; tài liệu không nêu rõ một cụm tiếng Anh để mở rộng tên này. | CASAS tr. 4, 21–24 |
| **Event `⟨dᵢ,vᵢ,tᵢ⟩`** | Một thiết bị/cảm biến, trạng thái và thời điểm. | CASAS tr. 30–31 |
| **FPAM** | Bộ tìm chuỗi sự kiện thường xuyên và định kỳ. | CASAS tr. 27–42 |
| **`ω`, `|a|`, `fₐ`** | Cửa sổ quét; độ dài chuỗi; số lần xuất hiện mẫu. | CASAS tr. 31–34 |
| **`C`, `|Δtₕ|`** | Ngưỡng điểm nén; số giờ log quan sát. | CASAS tr. 32–34 |
| **`E(fₐ)`, `ζ`** | Số lần kỳ vọng thấy mẫu theo chu kỳ; ngưỡng để củng cố chu kỳ. | CASAS tr. 36–38 |
| **`μ`, `σ`** | Giá trị trung bình và mức phân tán của giờ bắt đầu hoặc thời lượng. | CASAS tr. 49–50, 93 |
| **Trigger** | Sự kiện kích hoạt hành động, như cửa mở hoặc phát hiện chuyển động. | CASAS tr. 42–44 |
| **HAM** | Cây tổ chức mẫu theo ngày, giờ, chuỗi sự kiện. | CASAS tr. 45–50 |
| **Gaussian** | Mô hình dạng chuông cho phân bố giờ bắt đầu/thời lượng. | CASAS tr. 49–50 |
| **AAM** | Bộ tìm phiên bản thay đổi của một mẫu đã có. | CASAS tr. 89–94 |
| **CASA-U** | Giao diện để người ở xem và chỉnh các mẫu/tự động hóa. | CASAS tr. 97–117 |
| **SAG** | Bộ sinh log có kịch bản để thử thuật toán. | CASAS tr. 125–129 |
| **FSM** | Máy trạng thái hữu hạn: dò các sự kiện theo một thứ tự để xác định mẫu đã xuất hiện đủ. | CASAS tr. 93–94 |
| **MDP** | Mô hình trạng thái–chuyển tiếp–thưởng cho quyết định; trong từng chuỗi HAM, xác suất chuyển tiếp kề nhau được đặt bằng 1. | CASAS tr. 46, 51–52 |
| **MDL** | Nguyên lý ưu tiên cách mô tả dữ liệu ngắn/gọn; bài dùng điểm theo trực giác nén. | CASAS tr. 4, 32–34 |

### 5.1. Năm câu hỏi cô có thể hỏi và câu trả lời ngắn

1. **Hai paper có thật sự phân tích hành vi con người không?** Có, nhưng qua *dấu vết hành vi* khác nhau: LP-Mine là quy luật ghé nơi, CASAS là chuỗi tương tác thiết bị. Không bài nào tự gán chắc chắn nhãn hoạt động ngữ nghĩa chỉ từ các mẫu thô.
2. **Cả hai đều học không giám sát?** Phần phát hiện mẫu không nhãn là gần học không giám sát. CASAS còn dùng phản hồi người dùng và điều khiển, nên cả hệ không thuần không giám sát.
3. **Tại sao LP-Mine phải tìm điểm dừng?** Vì điểm GPS lấy dày; một lần ghé sinh hàng nghìn mẫu. Điểm dừng biến dữ liệu thành những lần ghé có thể đếm và sắp thứ tự.
4. **Tại sao FPAM cần chu kỳ, ngoài tần suất?** Một việc hằng tuần có ít lần xuất hiện nhưng rất đều; chỉ lấy mẫu nhiều nhất sẽ dễ bỏ sót nó.
5. **Nếu áp dụng trong nhà thì sao?** Giữ cách tư duy chuỗi và thời gian, nhưng tạo lại định nghĩa sự kiện, xử lý xung trùng/nhiễu và kiểm tra ngữ nghĩa của mẫu. Ngưỡng theo mét của GPS không mang sang cảm biến nhà.
