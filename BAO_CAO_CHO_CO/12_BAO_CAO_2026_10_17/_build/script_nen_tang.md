# Hiểu bài để tự trình bày và trả lời cô

Báo cáo ngày 17/10/2026 | Sổ tay học hiểu đi cùng 40 slide

Bạn cần hiểu mình đang quan sát gì, máy tính đã làm gì với quan sát đó, và số liệu chứng minh được điều gì. Vì vậy tài liệu bắt đầu bằng tình huống cụ thể. Tên thuật toán chỉ được đưa vào sau khi đã giải thích công việc của nó.

Các ví dụ nhà, cơ quan, siêu thị, tay, cốc và vòi nước trong phần học hiểu đều do người viết dựng để giải thích. Chúng không phải dữ liệu hay kết quả đo của đề tài. Những con số thực nghiệm được ghi riêng ở phần đi theo slide.

## Cách học với tài liệu này

Đọc phần A trước khi tập nói. Mỗi khi gặp một hình, hãy thử kể lại bằng lời của mình: đầu vào là gì, bước xử lý thay đổi điều gì, đầu ra dùng để làm gì. Sau đó đọc phần B theo đúng số slide. Mỗi slide có ý cần hiểu, lời trình bày gợi ý, câu hỏi kèm cách suy luận, và chi tiết kiểm chứng để tra số liệu.

Không cần đọc hết mọi đoạn trong buổi báo cáo. Phần học hiểu và phần tra cứu dành cho lúc chuẩn bị; lời gợi ý là điểm xuất phát để bạn diễn đạt lại. Có thể trình bày thành hai lớp: nói kết luận và ví dụ trước, mở phần công thức khi cô hỏi sâu.

## Bản đồ của câu chuyện nghiên cứu

Câu hỏi xuất phát: từ những quan sát lặp lại của con người, máy có tìm được cấu trúc hữu ích không? Hai tài liệu đầu tìm những chuỗi thường xuất hiện. Tài liệu tiếp theo gom các đoạn hoạt động tương tự thành nhóm. Dự án lần lượt kiểm tra cách biểu diễn, cách phân nhóm, cách giữ thời gian và khả năng dự báo. Mỗi bước phải có phép đo phù hợp với câu hỏi của bước đó.

![Bản đồ câu chuyện](script_hinh/01_ban_do.png)

# Phần A. Học từ ví dụ trước khi học tên

## A1. Một quan sát trở thành sự kiện và chuỗi như thế nào?

Giả sử điện thoại ghi vị trí mỗi vài giây. Một dòng dữ liệu có thể là: lúc 07:03, người dùng ở tọa độ này. Dòng đó chưa cho biết họ đang ở nhà hay cơ quan. Muốn tìm thói quen, ta cần đổi rất nhiều tọa độ thành những lần ghé địa điểm dễ so sánh.

**Sự kiện** là một việc được ghi lại theo quy ước của bài toán. Với điện thoại, có thể chọn “đến cơ quan lúc 08:00”. Với nhà thông minh, có thể chọn “đèn bếp chuyển sang bật lúc 07:00”. Với robot, dữ liệu ban đầu có thể là vị trí các khớp người và vật thể. Ba kiểu quan sát này không có cùng ý nghĩa nên cách tạo sự kiện cũng khác.

**Chuỗi** là các sự kiện được xếp theo thứ tự. Ví dụ một ngày: Nhà → Cơ quan → Siêu thị → Nhà. Ký hiệu A, B, C chỉ là cách viết ngắn cho các sự kiện hoặc địa điểm đã định nghĩa; bản thân chữ A không có ý nghĩa hành vi.

**Mẫu** là cấu trúc ta muốn tìm sự lặp lại của nó. Ví dụ “ghé cơ quan rồi ghé siêu thị”. **Khai phá mẫu** nghĩa là tìm những cấu trúc như vậy trong nhiều quan sát, thay vì tự liệt kê từng ngày bằng tay.

**Cần tự trả lời:** Nếu đổi cảm biến từ GPS sang cảm biến cửa, sự kiện của tôi còn là “ghé một địa điểm” không? Không nhất thiết. Tôi phải xác định lại một dòng dữ liệu đại diện cho việc gì trước khi áp dụng thuật toán.

## A2. Tìm một lần dừng khác với nhận ra cùng một địa điểm

Một điện thoại nằm trên bàn vẫn có thể ghi các tọa độ hơi lệch nhau. Ta không nên xem mỗi tọa độ là một địa điểm mới. Trong LP-Mine, bài nghiên cứu về lịch sử vị trí, quá trình có hai việc riêng.

Việc thứ nhất là tìm **lần dừng**: người ở trong một vùng đủ lâu. Thiết lập thực nghiệm được trích trong báo cáo dùng phạm vi 200 mét và thời gian trên 30 phút. Đây là ngưỡng của nghiên cứu đó, không phải quy tắc chung cho mọi ứng dụng.

Việc thứ hai là gom những lần dừng qua nhiều ngày vào **địa điểm**. Ví dụ thứ Hai dừng ở gần cổng công ty, thứ Ba ở sân công ty, thứ Tư gần bãi xe. Những điểm gần nhau có thể thuộc cùng một nơi thường ghé. Chỉ từ hình học, máy chưa biết tên nơi ấy là “công ty”; tên trong ví dụ là lời diễn giải của con người.

**OPTICS** là thuật toán giúp khám phá cấu trúc những vùng có nhiều điểm nằm gần nhau. Tên đầy đủ là Ordering Points To Identify the Clustering Structure. “Mật độ” ở đây có nghĩa đơn giản là quanh một điểm có nhiều hay ít điểm khác. Hãy hình dung bản đồ có các đám chấm: một đám gần nhà, một đám gần công ty, vài chấm lẻ ở giữa.

![Lần dừng và địa điểm](script_hinh/02_optics.png)

Về cơ chế, OPTICS xét hàng xóm của các điểm, tức các điểm nằm trong phạm vi lân cận theo cấu hình. Nó tạo thứ tự duyệt kèm khoảng cách tiếp cận để bộc lộ các vùng mật độ. Bản thân thuật toán gốc chủ yếu tạo biểu diễn cấu trúc cụm; muốn có nhãn địa điểm cuối cùng còn cần bước rút cụm. Vì thế câu “OPTICS gom điểm” là cách nói tắt về vai trò của nó trong chuỗi xử lý của LP-Mine.

Nếu cô hỏi vì sao cần bước này, hãy giải thích: “Cùng một nơi được ghi thành nhiều tọa độ khác nhau. Em cần quy những tọa độ tương ứng về cùng một mã nơi để so sánh lịch ghé giữa các ngày.” [Bài gốc OPTICS](https://www.dbs.ifi.lmu.de/Publikationen/Papers/OPTICS.pdf).

## A3. Có cùng hai nơi và ghé hai nơi theo thứ tự là hai câu hỏi

Xét bốn ngày minh họa sau. A là cơ quan, B là siêu thị, X là một nơi khác.

| Ngày | Thứ tự các nơi đã ghé | Có cả A và B? | Có A trước B? | Có A sát ngay B? |
|---|---|---|---|---|
| 1 | A → X → B | Có | Có | Không |
| 2 | B → A | Có | Không | Không |
| 3 | A → B | Có | Có | Có |
| 4 | A | Không | Không | Không |

Nếu chỉ hỏi “trong ngày có cả cơ quan và siêu thị không?”, ta bỏ qua thứ tự. Kết quả cần tìm là **tập mục**, tức một tập các ký hiệu cùng xuất hiện trong đơn vị quan sát. Ở ví dụ này, tập {A, B} xuất hiện trong ba ngày.

Nếu hỏi “có đến cơ quan trước rồi đến siêu thị không?”, ta giữ thứ tự. Mẫu A → B xuất hiện trong hai ngày. **Chuỗi con** cho phép bỏ qua phần tử giữa: A → X → B vẫn chứa chuỗi con A → B. Nếu yêu cầu A sát B, chỉ ngày 3 đạt. “Đúng thứ tự” không đồng nghĩa với “đứng liền nhau”.

**Support**, có thể hiểu là tỷ lệ đơn vị quan sát chứa mẫu, bằng số ngày có mẫu chia tổng số ngày trong ví dụ này. Support của {A, B} là 3/4; support của A → B là 2/4. Nếu đặt ngưỡng 1/2, cả hai đạt mức **thường xuyên**, nghĩa là đạt ngưỡng đã chọn. Ngưỡng không tự sinh ra từ tên thuật toán.

Một ngày đi siêu thị mười lần vẫn chỉ đóng góp một ngày vào cách tính trên. Nếu đổi đơn vị từ ngày sang tuần hoặc đếm số lần thay vì số ngày, ý nghĩa phép đo đổi theo. Luôn nói rõ mình đếm theo đơn vị nào.

## A4. “Đóng” và “tối đại”: vì sao không giữ mọi mẫu?

Giả sử bốn ngày có tập địa điểm như sau: ngày 1 {A,B,C}, ngày 2 {A,B,C}, ngày 3 {A,B}, ngày 4 {D}. Đặt ngưỡng thường xuyên bằng 2/4. Hãy đếm trước khi học thuật ngữ.

| Mẫu | Số ngày chứa mẫu | Có mẫu lớn hơn cùng số ngày không? |
|---|---|---|
| {A} | 3 | Có: {A,B} cũng 3 |
| {A,B} | 3 | Không |
| {A,B,C} | 2 | Không |

Mẫu **đóng** là mẫu không có mẫu lớn hơn chứa nó mà vẫn giữ đúng support của nó. {A} không đóng: mọi ngày có A trong ví dụ này đều có B, nên mở rộng thành {A,B} không mất ngày nào. {A,B} đóng: thêm C làm số ngày giảm từ 3 xuống 2. {A,B,C} cũng đóng.

Mẫu **tối đại** là mẫu không còn mở rộng nào đạt ngưỡng thường xuyên. {A,B} không tối đại vì {A,B,C} vẫn thường xuyên. {A,B,C} tối đại. Như vậy đóng và tối đại trả lời hai câu hỏi khác nhau: mở rộng có giữ nguyên tần suất không, và mở rộng có còn đạt ngưỡng không.

![Mẫu đóng và tối đại](script_hinh/03_closed.png)

Giữ các mẫu đóng giúp giảm những mẫu lặp thông tin tần suất. Giữ chỉ mẫu tối đại có thể bỏ mất tần suất của các mẫu nhỏ hơn. “Đóng” không có nghĩa là đóng cửa sổ thời gian hay cấm thêm sự kiện vào dữ liệu.

**CLOSET+** là thuật toán tìm các tập mục thường xuyên đóng. Nó phục vụ câu hỏi cùng xuất hiện, như {A,B}. **CloSpan** là thuật toán tìm các chuỗi thường xuyên đóng. Nó phục vụ câu hỏi có thứ tự, như A → B. Dấu “+” và cách viết tên không tạo ra ý nghĩa chuyên môn mới cần học thuộc; cần nhớ đúng đối tượng mà mỗi thuật toán tìm. Cơ chế tìm kiếm dùng việc mở rộng mẫu và loại các hướng tìm dư thừa để tránh liệt kê vô ích mọi khả năng. Đây là mô tả nguyên lý; bản tham chiếu trong dự án chưa được xác nhận tương đương hoàn toàn cài đặt tác giả. [CLOSET+](https://www.cs.sfu.ca/~jpei/publications/closet_kdd03.pdf), [CloSpan](https://epubs.siam.org/doi/10.1137/1.9781611972733.15).

## A5. FPAM: từ log thiết bị đến chuỗi lặp lại

Chuyển sang nhà thông minh. Giả sử log, tức danh sách bản ghi theo thời gian, có: 07:00 đèn bếp bật; 07:01 ấm bật; 07:05 ấm tắt; 07:06 đèn bếp tắt. Mỗi sự kiện gồm thiết bị, trạng thái và thời điểm. Nếu chuỗi giống vậy lặp nhiều buổi sáng, ta muốn tìm nó tự động.

**FPAM** viết tắt của Frequent and Periodic Activity Miner, nghĩa là bộ khai phá hoạt động thường xuyên và định kỳ. Hai ý cần tách: “thường xuyên” là xảy ra nhiều theo tiêu chí tần suất; “định kỳ” là có quy luật về khoảng lặp. Một việc xảy ra 20 lần tùy lúc có thể thường xuyên nhưng không có chu kỳ rõ. Một việc mỗi Chủ nhật chỉ xuất hiện ít lần trong tháng nhưng vẫn có quy luật tuần.

Để hiểu cách tìm, trước hết viết ngắn: A = đèn bật, B = ấm bật, C = ấm tắt. Quét cửa sổ hai sự kiện liền nhau trong A → B → C cho hai cặp A → B và B → C. **Cửa sổ** chỉ là đoạn đang xem tại một lượt. Máy lưu cặp, số lần gặp và vị trí xuất hiện vào bảng tra cứu, thường gọi **bảng băm**: đưa mã cặp vào thì tìm nhanh thông tin đã lưu, thay vì đọc toàn bộ log lại từ đầu.

Sau đó máy kiểm tra những cặp đủ điều kiện và thử nối thêm sự kiện ở trái hoặc phải theo các vị trí đã lưu. Cặp A → B có thể mở rộng thành A → B → C. Quá trình tiếp tục khi còn mẫu phù hợp. Đây là ví dụ để hiểu ý tưởng mở rộng; không phải mã giả đầy đủ thay thế mọi điều kiện trong luận văn.

![Cách mở rộng chuỗi của FPAM](script_hinh/04_fpam.png)

Nếu giữa A và B có một cảm biến khác báo X, chuỗi liền kề thành A → X → B. Không thể tự nói FPAM xử lý X giống việc bỏ qua X trong chuỗi con của CloSpan. Điều kiện khớp và mở rộng phải xét theo đúng thuật toán.

FPAM còn lưu thời điểm bắt đầu, thời lượng và khoảng lặp. Điểm tần suất trong phần nguồn được báo cáo có dạng độ dài chuỗi × số lần xuất hiện / số giờ log. Ví dụ chuỗi dài 3 xảy ra 8 lần trong 24 giờ cho 3×8/24 = 1. Đây là điểm theo công thức đó, không phải xác suất 100%. Các điều kiện chọn mẫu còn gồm ngưỡng và điều kiện về nhóm tần suất cao hoặc trên trung bình. Luận văn có chỗ chưa nhất quán giữa lời và công thức về chu kỳ; không tự sửa rồi nhận là kết quả tác giả. Dự án mới có phân tích và ví dụ, chưa tái lập FPAM đầy đủ.

## A6. Giờ bắt đầu, thời lượng và chu kỳ; rồi mới đến HAM và AAM

Một hoạt động bắt đầu lúc 07:00 và kết thúc lúc 07:10. **Giờ bắt đầu** là 07:00. **Thời lượng** là 10 phút. Nếu ngày hôm sau cũng bắt đầu lúc 07:00, **khoảng lặp** giữa hai lần bắt đầu là 24 giờ. Khi nhiều khoảng lặp hỗ trợ một quy luật, ta mới bàn về chu kỳ. Không nên kết luận có chu kỳ chắc chắn từ chỉ hai lần xuất hiện.

![Ba loại thông tin thời gian](script_hinh/05_thoi_gian.png)

**HAM** là mô hình hoạt động phân cấp: sau khi tìm mẫu, hệ sắp chúng thành cấu trúc có các mức như ngày, khoảng giờ, hoạt động và sự kiện. Hình dung cuốn lịch: trong ngày làm việc có khoảng buổi sáng; trong khoảng đó có chuỗi đèn–ấm thường lặp. Khi lưu thống kê, **phân bố Gaussian** là dạng đường cong hình chuông mô tả các giá trị tập trung quanh một mức. Nhiều đường chuông có thể mô tả hai giờ thường gặp, chẳng hạn 07:00 và 09:00. Dùng đường chuông không tự chứng minh đó là hai loại hoạt động khác nhau.

**AAM** là khâu thích nghi hoạt động: theo dõi mẫu đã biết khi lịch sinh hoạt hoặc chuỗi thay đổi. Ví dụ cùng chuỗi đèn–ấm trước đây lúc 07:00, sau này hay lúc 08:00. Nếu thứ tự sự kiện giữ nguyên, hệ có thể khớp lại chuỗi và cập nhật giờ. Nếu cấu trúc chuỗi đổi, cần tìm ứng viên thay thế và kiểm tra thêm. **Máy trạng thái hữu hạn** có thể hình dung như các ô “chưa thấy A”, “đã thấy A, chờ B”, “đã thấy A rồi B, chờ C”; nó giúp theo dõi đã khớp đến đâu.

Ba khâu có công việc khác nhau: FPAM tìm mẫu; HAM tổ chức mẫu; AAM theo dõi thay đổi. Hệ nhà thông minh còn có phản hồi người dùng trước các quyết định tự động hóa. Vì vậy không thể lấy việc tìm mẫu không dùng nhãn để nói cả hệ hoàn toàn không có con người tham gia.

## A7. Từ vị trí tay và cốc đến một mẫu tương tác

Với dữ liệu robot, một đoạn hoạt động chứa nhiều bước quan sát. Mỗi bước có thể cho vị trí khớp tay, đầu, thân người và vị trí vật thể. **Skeleton**, dịch là bộ khớp cơ thể, ở đây là các tọa độ khớp đã được cung cấp. Dự án nhận chúng làm đầu vào; không đồng nghĩa dự án đã tự xây bộ nhận dạng khớp từ video màu.

Nếu dùng đúng mọi tọa độ, hai lần với tay lấy cốc có thể lệch vì vị trí đứng khác nhau. Một cách làm là đổi số đo thành quan hệ dễ so sánh: tay còn xa cốc; tay tiến gần cốc; tay ở gần cốc. **Quan hệ định tính**, tiếng Anh viết tắt QSR, là cách mô tả như vậy. Đổi sang mức gần–xa giúp bớt phụ thuộc tọa độ chính xác nhưng cũng bỏ bớt chi tiết số.

**QDC** mô tả mức khoảng cách: thuộc dải gần hay xa theo ngưỡng. **QTC-B** mô tả xu hướng khoảng cách thay đổi giữa hai thời điểm: đang gần lại hay xa ra. Cùng một khoảng cách hiện tại không cho biết xu hướng; phải nhìn sự thay đổi. Giá trị không đổi về khoảng cách không đồng nghĩa cơ thể hoàn toàn đứng yên: người có thể chuyển động theo một cung quanh vật thể.

**TPCC** mô tả vị trí tương đối trong hệ tham chiếu dựa trên các điểm cơ thể, trong nhánh này có đầu và thân. Hình dung thay câu “tay ở tọa độ ảnh (x,y)” bằng một mô tả vị trí tay so với đầu và thân. Các quy ước cụ thể phải đọc theo mã nguồn; không tự diễn giải mọi mã thành tên động tác.

Hai quan hệ có thể diễn ra trong **khoảng thời gian**. Các quan hệ Allen là bộ cách gọi quan hệ giữa những khoảng đó: khoảng thứ nhất kết thúc rồi khoảng thứ hai bắt đầu ngay là tiếp giáp; nếu chúng có một phần thời gian cùng tồn tại là chồng lấn. Tên tiếng Anh thường gặp tương ứng là meets và overlaps.

## A8. Graphlet là mẩu cấu trúc; histogram là bảng đếm các mẩu

Xét tình huống minh họa: trong khoảng đầu, tay tiến gần cốc; ở khoảng sau, tay ở gần cốc. Ta có các thực thể tay và cốc, có quan hệ của chúng trong từng khoảng, và có liên hệ thời gian giữa các khoảng. Biểu diễn những thành phần và liên hệ đó thành **đồ thị**: nút biểu diễn thành phần, cạnh biểu diễn kết nối theo quy ước đã chọn.

**Graphlet** là mẫu đồ thị nhỏ được trích ra để mô tả một cấu trúc cục bộ. “Cục bộ” nghĩa là chỉ một phần ngắn của quan sát, chưa phải cả hoạt động. Cách tổ chức nút trong luận án và trong thư viện QSRLib có khác biệt cần kiểm chứng; hình dưới chỉ giúp hiểu ý nghĩa, không phải ảnh sao chép cấu trúc dữ liệu thực.

![Từ quan hệ đến bảng đếm](script_hinh/06_graphlet.png)

Để đếm, máy cho mỗi loại cấu trúc một mã. **Graphword** có thể hiểu là một mục trong bộ từ vựng các mẫu đồ thị. **Mã băm** là mã tính từ cấu trúc để nhận diện và tra cứu; bản thân mã đó không phải nhãn “pha trà”. Hai graphlet cùng loại sẽ đóng góp vào cùng ô đếm theo cơ chế cài đặt.

Giả sử có ba loại, gọi g1, g2, g3. Một clip, tức đoạn quan sát đã có điểm đầu và cuối, chứa chúng lần lượt 3, 1 và 2 lần. **Histogram** là bảng đếm [3,1,2]. **Vector** chỉ là dãy số theo một thứ tự ô cố định. Mọi clip phải dùng cùng thứ tự ô thì mới so sánh được.

Điểm dễ nhầm: một graphlet có thể giữ thứ tự bên trong nó, nhưng bảng đếm toàn clip không giữ vị trí của từng lần graphlet xuất hiện. Chuỗi các mã g1 → g2 → g1 và g1 → g1 → g2 có cùng bảng [2,1]. Từ bảng ấy không khôi phục được hai thứ tự ban đầu. Đây là lý do có cơ sở để thử thêm vị trí đầu–giữa–cuối hoặc giữ cả chuỗi.

## A9. Vì sao phải đổi trọng số và rút gọn bảng đếm?

Giả sử một loại quan hệ xuất hiện trong hầu hết các clip. Thấy nó trong clip mới có thể không giúp phân biệt nhiều. Một loại khác ít phổ biến hơn có thể giúp phân biệt tốt hơn, nhưng hiếm không tự có nghĩa hữu ích; nó vẫn có thể là nhiễu. Vì vậy đây là lựa chọn biểu diễn cần đánh giá bằng thực nghiệm.

**TF-IDF** là cách điều chỉnh số đếm theo tần suất trong clip và mức phổ biến giữa các clip. Trong nhánh đang báo cáo, trọng số một ô là log(1+số đếm) × log(N/df). N là số clip học; df là số clip học có loại mẫu đó; log là phép logarithm giúp nén độ lớn. Ví dụ một mẫu có mặt trong cả N clip thì log(N/N)=0 nên nhận trọng số 0 theo đúng công thức này. “Có mặt trong mọi clip” không nhất thiết nghĩa là tần suất tương đối của nó không có thông tin; đây là tác động của lựa chọn trọng số.

**Chuẩn hóa L2** nghĩa là chia cả vector cho căn bậc hai tổng bình phương các ô. Ví dụ [3,4] có độ dài 5; sau chuẩn hóa thành [0,6;0,8]. Mục đích là so hướng tương đối của các ô, hạn chế việc clip dài có nhiều số đếm hơn chi phối chỉ vì độ lớn.

**Cosine** đo mức cùng hướng giữa hai vector: tích vô hướng chia tích độ dài. Tích vô hướng là cộng các tích từng cặp ô tương ứng. Hai vector không âm cùng hướng có cosine bằng 1, không có ô cùng đóng góp có thể bằng 0. “1 trừ cosine” được dùng làm chi phí khác nhau ở một số nhánh. Vector rỗng cần quy ước xử lý trong code.

**PCA** là cách tạo các trục mới giữ nhiều biến thiên của dữ liệu, rồi chỉ giữ một số trục. PCA32 nghĩa là giữ 32 chiều trong cấu hình đang nói. Rút gọn có thể giảm nhiễu hoặc chi phí, nhưng hướng biến thiên lớn không tự trùng với ranh giới hoạt động đúng.

## A10. LSA: tìm các hướng cấu trúc chung trong bảng trọng số

Giả sử nhiều clip dùng cốc hay xuất hiện các mẫu tay–cốc; nhiều clip dùng vòi nước hay xuất hiện các mẫu tay–vòi. Thay vì xem hàng nghìn ô độc lập, ta muốn tìm vài hướng chung của sự thay đổi các ô. Đây là câu hỏi mà **LSA**, Latent Semantic Analysis, giúp giải quyết. Có thể gọi dễ hiểu là phân tích cấu trúc tiềm ẩn của bảng.

Đầu vào của nhánh LSA là bảng đã đổi trọng số: một hàng cho một clip, một cột cho một graphword. **Ma trận** đơn giản là bảng số có hàng và cột. LSA dùng **SVD**, phép phân rã ma trận thành các thành phần có thể xếp theo mức đóng góp, để tạo biểu diễn ít chiều hơn. Hình dung có rất nhiều nút điều chỉnh đi cùng nhau; ta tìm một số nút tổng hợp mô tả phần chính của chúng. Phép này là đại số, không phải đo xác suất của các hoạt động.

Một hàng sau biến đổi cho biết clip nằm theo các hướng mới như thế nào. Các tọa độ có thể âm hoặc dương. Vì thế không được gọi tọa độ 0,7 là “70% xác suất pha trà”. Nhánh mã công khai được báo cáo còn có quy tắc gán nhóm: chọn thành phần có giá trị lớn nhất theo dấu rồi áp ngưỡng. **Argmax** chính là thao tác chọn vị trí có giá trị lớn nhất; nếu có ngưỡng, một số clip có thể không được gán.

**Cần hiểu khi bảo vệ:** SVD tạo biểu diễn; quy tắc gán quyết định nhóm; ngưỡng quyết định clip nào đi vào phép chấm. Nếu ít clip được giữ lại hơn, điểm cao hơn chưa đủ để nói phương pháp tốt hơn. [Bài gốc LSA](https://www.cs.csustan.edu/~mmartin/LDS/Deerwester-et-al.pdf).

### Nhìn một bảng nhỏ để hiểu LSA đang tìm gì

Giả sử g1 và g2 là hai loại mẫu cục bộ liên quan tay–cốc, g3 liên quan tay–vòi. Bảng minh họa dưới đây là số đếm trước khi đổi trọng số, không phải ma trận thực nghiệm hay kết quả SVD.

| Clip | g1 | g2 | g3 |
|---|---|---|---|
| 1 | 4 | 3 | 0 |
| 2 | 3 | 4 | 0 |
| 3 | 0 | 0 | 5 |
| 4 | 0 | 1 | 4 |

Bạn có thể nhìn thấy hai hàng đầu cùng nhiều g1,g2, còn hai hàng cuối cùng nhiều g3. Trực giác của LSA là biểu diễn các hướng biến thiên chung như vậy bằng ít tọa độ hơn sau khi đổi trọng số, thay vì giữ riêng mọi ô ban đầu. Máy không được đưa sẵn câu “clip 1 là pha trà”. Các hướng tính được cũng chưa chắc trùng hoạt động con người muốn phân biệt. Trong ghi chú mã nguồn, U là một ma trận của phân rã SVD: hàng ứng với clip, cột ứng với hướng; quy tắc nguồn chọn giá trị lớn nhất theo dấu trên hàng tương ứng.

## A11. LDA: một clip có thể pha trộn nhiều nhóm mẫu

Vẫn dùng các bảng đếm graphword, nhưng đổi câu hỏi: liệu các mẫu hay xuất hiện cùng nhau có thể được giải thích bằng một số “chủ đề” ẩn không? **LDA** trong báo cáo là Latent Dirichlet Allocation, một mô hình xác suất về sự pha trộn chủ đề. Chữ LDA cũng có nghĩa khác ở tài liệu khác; ở đây phải hiểu đúng nghĩa này.

Để hình dung, giả sử một chủ đề thường tạo ra mẫu tay–cốc, chủ đề khác thường tạo ra mẫu tay–vòi. Một clip có thể pha 80% chủ đề thứ nhất và 20% chủ đề thứ hai. Những tỷ lệ này chỉ là ví dụ giả định để hiểu đầu ra; chưa phải kết quả học thật. Chủ đề 1 không tự mang tên “uống nước”; tên chỉ được con người diễn giải sau khi xem bằng chứng.

![So sánh LSA và LDA](script_hinh/07_lsa_lda.png)

Mô hình có hai loại bảng xác suất. **Theta** cho biết một clip pha các chủ đề theo tỷ lệ nào. **Phi** cho biết trong một chủ đề, các graphword có khả năng xuất hiện ra sao. Mỗi hàng phân phối có các giá trị không âm, tổng bằng 1. **K** là số chủ đề được chọn; thí nghiệm B1 cung cấp K=11 trước khi học.

Trong thuật toán học **Gibbs sampling**, máy lặp việc tạm bỏ một lần xuất hiện ra khỏi số đếm rồi thử gán lại chủ đề dựa trên hai yếu tố: chủ đề nào đang phổ biến trong clip này và chủ đề nào hay chứa loại graphword này. Một **token** là một lần xuất hiện cụ thể; ba lần g1 là ba token cùng loại. Qua nhiều vòng, các phép gán tạo ra ước lượng các bảng xác suất. 1.000 vòng trong cấu hình nguồn là số vòng lặp tính toán, không phải 1.000 mẫu dữ liệu mới.

**Alpha** và **eta** là các tham số của phân bố tiên nghiệm, tức xu hướng mô hình được đặt trước khi kết hợp dữ liệu. Có thể hình dung như lượng đệm cho các lựa chọn chưa có nhiều số đếm: alpha liên quan pha chủ đề của clip; eta liên quan pha graphword của chủ đề. Trong cách tham số hóa đối xứng đang xét, giá trị nhỏ hơn thường thiên về phân phối tập trung hơn; ảnh hưởng thực còn phụ thuộc số chiều và dữ liệu. Cấu hình nguồn đã kiểm tra dùng alpha=0,5 và eta=0,03.

Điều cần nhớ để so hai cách học: LSA dùng phép đại số trên bảng trọng số; LDA dùng mô hình xác suất trên số đếm nguyên. Hai cách đều tìm cấu trúc ẩn nhưng đầu ra có ý nghĩa khác nhau. LDA ở đây không dùng TF-IDF làm token. [Bài gốc LDA](https://www.jmlr.org/papers/v3/blei03a.html).

### Tự tính một hỗn hợp LDA từ hai bảng xác suất

Tạm giả sử mô hình đã học được hai chủ đề và ba loại mẫu. Đây là các bảng do người viết đặt để tính tay, không phải đầu ra thật hay khẳng định LDA luôn học đúng chúng.

| Chủ đề | Xác suất g1 | Xác suất g2 | Xác suất g3 |
|---|---|---|---|
| 1 | 0,6 | 0,3 | 0,1 |
| 2 | 0,1 | 0,2 | 0,7 |

Đây là bảng phi: mỗi hàng nói một chủ đề hay sinh loại mẫu nào, tổng một hàng bằng 1. Nếu theta của clip là [0,8;0,2], clip được giải thích là pha 80% chủ đề 1 với 20% chủ đề 2. Muốn biết khả năng một lần xuất hiện thuộc g1 theo hỗn hợp này, tính 0,8×0,6 + 0,2×0,1 = 0,5. Tương tự g2 là 0,28 và g3 là 0,22; ba số cộng bằng 1.

Vì sao phải có cả theta lẫn phi? Theta cho biết clip này pha chủ đề ra sao; phi cho biết mỗi chủ đề chứa loại mẫu nào. Chỉ có tỷ lệ [0,8;0,2] mà không biết các chủ đề chứa gì thì chưa giải thích được cấu trúc clip. Nếu đổi tên chủ đề 1 và 2 đồng thời trong cả hai bảng, ý nghĩa dự đoán vẫn giữ nguyên.

Hãy tự thử clip khác có theta=[0,2;0,8]. Xác suất g1 thành 0,2×0,6 + 0,8×0,1 = 0,2; g3 thành 0,2×0,1 + 0,8×0,7 = 0,58. Cùng hai chủ đề nhưng pha khác đi sẽ cho cấu trúc mẫu dự kiến khác. Vẫn chưa thể gọi “80% chủ đề 1” là “80% chắc chắn pha trà” nếu chưa kiểm tra ý nghĩa chủ đề bằng bằng chứng hoạt động.

## A12. Gom nhóm khác với nhận dạng đã có tên lớp

**Phân cụm** là gom những quan sát tương tự mà không đưa nhãn hoạt động vào bước học. **Nhãn tham chiếu** là tên hoạt động do dữ liệu cung cấp để kiểm tra kết quả sau đó. Ví dụ mô hình tạo cụm số 0 và 1; người chấm mới kiểm tra cụm đó chứa các clip rửa bát hay pha trà. Số 0 và 1 đổi chỗ không làm chất lượng phân nhóm thay đổi.

**K-means** chọn các tâm trung bình để các vector trong nhóm gần tâm của mình. Trung bình của hai quan sát không nhất thiết là một quan sát có thật. **K-medoids** chọn một số quan sát thật làm đại diện, rồi gán theo khoảng cách đến đại diện. “Medoid” là tên của đại diện thật đó. Cách này thuận tiện khi đã có một phép đo khoảng cách giữa hai chuỗi mà việc lấy trung bình chuỗi không đơn giản.

**Phân cụm phổ**, thường viết spectral clustering, bắt đầu bằng đồ thị giống nhau: mỗi clip là một nút, những clip giống nhau có cạnh mạnh. Sau đó dùng các hướng của đồ thị để tìm nhóm. **Ma trận kề** là bảng trọng số kết nối; **Laplacian chuẩn hóa** là ma trận biến đổi từ các kết nối để mô tả cấu trúc đồ thị; **vector riêng** là hướng đặc biệt của phép biến đổi đó. Không cần thuộc phép đại số để nêu ý tưởng, nhưng phải hiểu rằng đây là cách khai thác mạng giống nhau chứ không phải dự đoán trực tiếp tên hoạt động.

V7 thay bộ học trong khi giữ nền graphlet. **Láng giềng** của một clip là những clip gần nó theo khoảng cách đã chọn. **Local scaling**, điều chỉnh theo thang cục bộ, dùng mức khoảng cách ở quanh từng điểm khi tính cạnh. **Bandwidth toàn cục** dùng chung một thang cho mọi điểm. Kết quả hiện có chưa chứng minh thang cục bộ là thành phần cần thiết. **Cluster_qr** là một quy tắc gán nhãn cụm từ biểu diễn phổ; nhánh V7-2017 dùng k-means ở bước gán. Đó là hai cấu hình phải phân biệt khi đọc điểm.

## A13. Đo kết quả: V-measure, ngày mới và độ phủ

Một cụm toàn clip pha trà nhưng chỉ chứa một nửa số clip pha trà thì có điểm mạnh và điểm yếu khác với cụm chứa đủ pha trà nhưng trộn nhiều rửa bát. **V-measure** cân bằng hai yêu cầu: **độ thuần** - mỗi cụm có ít trộn nhãn; **độ đầy đủ** - các clip cùng nhãn có được gom cùng cụm không. Tên tiếng Anh tương ứng là homogeneity và completeness.

![Đọc phân cụm và chia ngày](script_hinh/08_danh_gia.png)

Nếu gọi hai thành phần là h và c, V = 2hc/(h+c). Ví dụ h=0,8, c=0,6 thì V khoảng 0,686. Đây là ví dụ tính công thức sau khi đã có h và c. Để tính h,c từ dữ liệu phải lập bảng nhãn–cụm và đo **entropy**, mức bất định về nhãn hoặc cụm. Phụ lục có phép tính đầy đủ. V=0,71 không phải 71% clip được nhận dạng đúng tên.

**V toàn tập**: học nhóm từ toàn bộ 493 clip rồi chấm trên tập đó. **V tách ngày**: giữ riêng một ngày, học trên bốn ngày còn lại rồi gán nhóm cho clip ngày giữ riêng; lặp đủ năm ngày. Mỗi lượt chia được gọi là **fold**. **Train** là phần học; **test** là phần giữ riêng để chấm. Từ vựng và trọng số phải được học từ train để tránh lấy thông tin test vào quá trình chuẩn bị.

**Độ phủ** là số hoặc tỷ lệ clip thực sự được chấm. Ví dụ một hệ chấm 486/493 và hệ khác chấm 433/493 không có cùng độ phủ. **Seed** là số điều khiển ngẫu nhiên của một lần chạy. Đổi seed kiểm tra độ ổn định trên dữ liệu cũ, không tạo ra ngày mới. **Đối chứng** là cách làm đem ra so sánh trong điều kiện thích hợp. **Ablation** là bỏ hoặc thay một thành phần để xem phần đó có đóng góp hay không.

## A14. Giữ thời gian bằng ba phần, chuỗi và ranh giới thích nghi

Nếu gom mọi lần xuất hiện graphlet vào một bảng đếm, ta bỏ vị trí của từng lần trong clip. Cách thêm vị trí đơn giản là chia clip thành ba phần bằng nhau, đếm riêng rồi nối ba bảng. Nhờ vậy “g1 xuất hiện ở đầu” khác “g1 xuất hiện ở cuối”. Ba phần này là đầu–giữa–cuối theo độ dài; chưa có bằng chứng gọi chúng là chuẩn bị–thực hiện–kết thúc.

Một lựa chọn khác là giữ chuỗi bảng đếm ngắn. Hai người làm cùng việc có thể nhanh chậm khác nhau, khiến hai chuỗi dài ngắn khác. **DTW**, Dynamic Time Warping, là cách căn chỉnh hai chuỗi theo thứ tự và cho phép một phần tử bên này ứng với nhiều phần tử bên kia. Ví dụ [gần, chạm, rời] có thể căn với [gần, gần, chạm, rời]. Trong hình, các chữ là mã giả định để minh họa, không phải đầu vào số thực tế.

![Ba phần, căn chỉnh và ranh giới](script_hinh/09_thoi_gian_chuoi.png)

DTW lập bảng chi phí từng cặp vị trí, rồi tìm đường đi có tổng chi phí nhỏ. **Quy hoạch động** là cách giải bài toán lớn bằng cách lưu lời giải tối ưu của các bài toán con. Với chuỗi graphlet trong dự án, mỗi vị trí là vector, chi phí cặp là 1 trừ cosine; tổng tối ưu được chia cho n+m, với n,m là độ dài hai chuỗi. Đây không phải chia cho số ô của đường đi.

**Phân đoạn thích nghi** tìm ranh giới theo biến đổi của dữ liệu thay vì cố định ba phần. Nếu chỉ giảm độ khác nhau trong từng đoạn, máy dễ cắt ra quá nhiều đoạn ngắn. Vì vậy thêm **mức phạt** cho việc tạo thêm đoạn: chỉ cắt khi lợi ích đủ bù phạt. Sau đó mỗi clip có chuỗi các đoạn để so bằng DTW và gom bằng k-medoids.

Muốn kiểm tra vị trí ranh giới có ích, cần so thích nghi với chia đều có cùng số đoạn của từng clip. Nếu số đoạn cũng đổi, ta chưa biết chênh lệch đến từ vị trí cắt hay số lượng đoạn. **Khoảng bất định 95%** trong kết quả nhánh này được tạo bằng lấy mẫu lại các lượt ghi hình, gọi là bootstrap, với mô hình đã học giữ cố định. Khoảng chênh lệch chứa 0 nghĩa là phép kiểm tra chưa xác nhận mức tăng; không đồng nghĩa đã chứng minh hai cách giống hệt.

## A15. Dự báo tương lai là một câu hỏi khác: V8 và Brier

Gom nhóm clip hỏi “những đoạn nào có cấu trúc giống nhau?”. Dự báo hỏi “từ phần đã quan sát, điều gì có thể xảy ra tiếp?”. Không thể đưa phần tương lai vào đầu vào rồi nhận là dự báo. Một **điểm cắt** tách quá khứ được dùng với tương lai cần đoán. **Chân trời dự báo** là số bước nhìn về phía trước.

V8 dùng 16 bước lịch sử để dự báo 16 bước sau; **stride 8** nghĩa là dịch điểm lấy cửa sổ thêm 8 bước ở mỗi lượt. “Bước” là một đơn vị quan sát theo thứ tự. Timestamp là dấu thời gian; dữ liệu có bất thường về dấu thời gian nên chưa đổi 16 bước thành 16 giây.

Đầu ra là xác suất trên 15 vùng hình học. Ví dụ ba vùng giả định: gần cốc, gần vòi, vùng khác. Nếu dự đoán [0,7;0,2;0,1] và vùng thật là gần cốc, vector đích là [1;0;0]. Cách viết vùng thật nhận 1 và vùng còn lại nhận 0 gọi là **one-hot**. **Brier** cộng bình phương chênh lệch từng ô: (0,7-1)^2 + 0,2^2 + 0,1^2 = 0,14. Điểm thấp hơn tốt hơn theo cách chấm này.

![Dự báo và phép tính Brier](script_hinh/10_brier.png)

Khi chấm nhiều bước tương lai với cùng dự đoán p, trung bình các one-hot tạo ra bảng tỷ lệ y. Brier trung bình bằng tổng p_j^2 - 2 tổng p_j y_j + 1. Ví dụ p=[0,5;0,5], một nửa tương lai ở mỗi vùng: Brier trung bình là 0,5. Khoảng cách giữa p và bảng y lại bằng 0. Vì thế không thay Brier trung bình bằng khoảng cách đến histogram tương lai. Hai phép tính trả lời khác nhau.

**Decoder** là bộ chuyển trạng thái biểu diễn thành xác suất dự báo. **Frozen** nghĩa là giữ cố định sau học ban đầu; **decoder-only** là chỉ cập nhật bộ đọc ra; **no-split** là không cho tách trạng thái. **Gamma-GWR** là mô hình mạng tăng trưởng có thông tin ngữ cảnh: giữ các nút đại diện và dùng thông tin quá khứ trong việc xác định trạng thái. Nó khác LDA và khác việc đặt tên lớp hoạt động. **Ngữ cảnh** ở đây là phần thông tin trước đó mô hình được phép dùng.

V8 thử chia một trạng thái thành hai nhóm khi lỗi cao và đủ dữ liệu. **Anchor** là các quan sát mốc dùng để kiểm tra việc cập nhật có làm suy giảm những điều cần giữ không. **Guard**, hay cổng duyệt, chỉ nhận ứng viên cập nhật khi thỏa điều kiện đã đặt. Tạo được hai trạng thái trong máy không chứng minh phát hiện được hai hành vi mới ngoài đời; phải xem dự báo và kiểm tra ý nghĩa.

## A16. Các từ dễ gặp khi đọc phần kiểm chứng sâu

**Pipeline** là chuỗi xử lý từ đầu vào đến đầu ra. **Fit** là học tham số hoặc cấu trúc từ phần dữ liệu được phép học. **Inference/suy luận** là dùng mô hình đã học để ước lượng đầu ra. **Posterior/hậu nghiệm** là phân bố sau khi kết hợp mô hình với quan sát; gán theo năm hàng xóm không đồng nghĩa suy luận hậu nghiệm LDA. **5NN** là gán theo năm quan sát học gần nhất có mã cụm.

**Corpus** là toàn bộ tập các tài liệu hoặc clip dùng trong bước đang xét. **Prior/tiên nghiệm** là xu hướng mô hình đặt trước khi quan sát số đếm. **Batch** là học theo lô dữ liệu; **online** là cập nhật khi dữ liệu đến dần, không có nghĩa bắt buộc kết nối Internet. **VB**, variational Bayes, là cách xấp xỉ các phân bố khó tính bằng một họ phân bố dễ tối ưu hơn. Gibbs và VB là hai cách học/suy luận khác, không nên đồng nhất chỉ vì cùng mang tên LDA.

**Consensus/đồng thuận** là kết hợp nhiều lần phân nhóm, chẳng hạn dựa vào việc hai clip thường được xếp cùng nhóm đến đâu. **Cohort** là tập đối tượng thực sự được chọn để thí nghiệm; **snapshot** là phiên bản dữ liệu tại một thời điểm. **Coreset** là tập đại diện nhỏ hoặc có trọng số nhằm xấp xỉ bài toán trên tập lớn, cần biết đúng cấu hình trước khi nhận đã tái lập kết quả dùng nó.

**SOMa** trong mốc cuối luận án là tên hệ tạo biểu diễn/bản đồ vật thể theo nguồn; cần giữ phân biệt với bộ vật thể tự động ở thí nghiệm B1. Không suy ra hai bộ đầu vào giống nhau từ việc cùng là vật thể. **SVM** là bộ phân loại học ranh giới từ ví dụ có nhãn; vì dùng nhãn khi học nên thuộc cách có giám sát. **ARI** là chỉ số kiểm tra các cặp clip có được xếp cùng nhóm phù hợp với nhãn không, có hiệu chỉnh theo mức ngẫu nhiên; nó khác V-measure.

**Nyström** là một cách xấp xỉ/mở rộng biểu diễn phổ sang điểm mới. **PELT** là thuật toán phát hiện điểm thay đổi có cắt tỉa các ứng viên để tiết kiệm tính toán. Nhánh đang báo cáo dùng quy hoạch động chính xác và không dùng cắt tỉa PELT. Biết các tên này để phân biệt giới hạn triển khai; không cần đưa chúng vào lời mở đầu.

**Recording/lượt ghi hình** là bản ghi gốc, có thể được cắt thành nhiều clip; **frame** là bước khung hình. Khi chia học–chấm phải giữ các clip cùng lượt ghi hình về cùng phía để tránh chia sẻ quan sát liên quan quá sát. **N/A** là phần chưa có/không thuộc nhãn hoạt động trong cách tổ chức dữ liệu nguồn, không được tự bỏ rồi coi chuỗi còn lại là quan sát liên tục.

**CPU time** là thời gian xử lý của bộ xử lý cho công việc được đo. Giảm 98% CPU của một bước cập nhật thống kê không suy ra hệ robot từ cảm biến đến điều khiển nhanh hơn 98%. Luôn hỏi phạm vi phép đo ở đâu.

## A17. Tự kiểm tra trước khi chuyển sang các slide

1. Từ A → X → B, giải thích vì sao mẫu A → B có thể đúng theo chuỗi con nhưng không đúng theo liền kề.
2. Tự lập bảng bốn ngày để tính support; sau đó đổi mẫu số sang số ngày có B và nói vì sao thành câu hỏi có điều kiện.
3. Dùng ví dụ {A}, {A,B}, {A,B,C} để giải thích mẫu đóng khác mẫu tối đại.
4. Vẽ hai lần hoạt động để phân biệt giờ bắt đầu, thời lượng và khoảng lặp.
5. Vẽ tay và cốc, rồi kể lại quá trình từ tọa độ đến quan hệ, mẫu đồ thị và bảng đếm.
6. Giải thích LSA và LDA bằng đầu vào–cách làm–đầu ra, không chỉ đọc tên đầy đủ.
7. Dùng hai chuỗi có cùng bảng đếm để chỉ ra thông tin thời gian bị mất ở bước nào.
8. Giải thích vì sao V=0,71 không phải chính xác 71%, và vì sao ngày mới phải giữ riêng.
9. Tính Brier 0,14 bằng tay; giải thích vì sao không so trực tiếp với V=0,71.
10. Chọn một nhánh chưa đạt, nêu ý tưởng có lý do ban đầu nhưng bằng chứng thực nghiệm chưa đủ ở điểm nào.

Nếu còn vướng một câu, quay lại mục tương ứng và tự dựng ví dụ khác. Mục tiêu là bạn có thể thay tên nhà/cơ quan bằng địa điểm khác, thay cốc bằng vật thể khác, và vẫn giải thích được cơ chế.

