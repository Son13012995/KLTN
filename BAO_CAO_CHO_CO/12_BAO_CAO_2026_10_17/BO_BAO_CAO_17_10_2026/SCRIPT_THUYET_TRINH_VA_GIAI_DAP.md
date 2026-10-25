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

**HAM** là mô hình hoạt động phân cấp: sau khi tìm mẫu, hệ sắp chúng thành cấu trúc có các mức như ngày, khoảng giờ, hoạt động và sự kiện. Hình dung cuốn lịch: trong ngày làm việc có khoảng buổi sáng; trong khoảng đó có chuỗi đèn-ấm thường lặp. Khi lưu thống kê, **phân bố Gaussian** là dạng đường cong hình chuông mô tả các giá trị tập trung quanh một mức. Nhiều đường chuông có thể mô tả hai giờ thường gặp, chẳng hạn 07:00 và 09:00. Dùng đường chuông không tự chứng minh đó là hai loại hoạt động khác nhau.

**AAM** là khâu thích nghi hoạt động: theo dõi mẫu đã biết khi lịch sinh hoạt hoặc chuỗi thay đổi. Ví dụ cùng chuỗi đèn-ấm trước đây lúc 07:00, sau này hay lúc 08:00. Nếu thứ tự sự kiện giữ nguyên, hệ có thể khớp lại chuỗi và cập nhật giờ. Nếu cấu trúc chuỗi đổi, cần tìm ứng viên thay thế và kiểm tra thêm. **Máy trạng thái hữu hạn** có thể hình dung như các ô “chưa thấy A”, “đã thấy A, chờ B”, “đã thấy A rồi B, chờ C”; nó giúp theo dõi đã khớp đến đâu.

Ba khâu có công việc khác nhau: FPAM tìm mẫu; HAM tổ chức mẫu; AAM theo dõi thay đổi. Hệ nhà thông minh còn có phản hồi người dùng trước các quyết định tự động hóa. Vì vậy không thể lấy việc tìm mẫu không dùng nhãn để nói cả hệ hoàn toàn không có con người tham gia.

## A7. Từ vị trí tay và cốc đến một mẫu tương tác

Với dữ liệu robot, một đoạn hoạt động chứa nhiều bước quan sát. Mỗi bước có thể cho vị trí khớp tay, đầu, thân người và vị trí vật thể. **Skeleton**, dịch là bộ khớp cơ thể, ở đây là các tọa độ khớp đã được cung cấp. Dự án nhận chúng làm đầu vào; không đồng nghĩa dự án đã tự xây bộ nhận dạng khớp từ video màu.

Nếu dùng đúng mọi tọa độ, hai lần với tay lấy cốc có thể lệch vì vị trí đứng khác nhau. Một cách làm là đổi số đo thành quan hệ dễ so sánh: tay còn xa cốc; tay tiến gần cốc; tay ở gần cốc. **Quan hệ định tính**, tiếng Anh viết tắt QSR, là cách mô tả như vậy. Đổi sang mức gần-xa giúp bớt phụ thuộc tọa độ chính xác nhưng cũng bỏ bớt chi tiết số.

**QDC** mô tả mức khoảng cách: thuộc dải gần hay xa theo ngưỡng. **QTC-B** mô tả xu hướng khoảng cách thay đổi giữa hai thời điểm: đang gần lại hay xa ra. Cùng một khoảng cách hiện tại không cho biết xu hướng; phải nhìn sự thay đổi. Giá trị không đổi về khoảng cách không đồng nghĩa cơ thể hoàn toàn đứng yên: người có thể chuyển động theo một cung quanh vật thể.

**TPCC** mô tả vị trí tương đối trong hệ tham chiếu dựa trên các điểm cơ thể, trong nhánh này có đầu và thân. Hình dung thay câu “tay ở tọa độ ảnh (x,y)” bằng một mô tả vị trí tay so với đầu và thân. Các quy ước cụ thể phải đọc theo mã nguồn; không tự diễn giải mọi mã thành tên động tác.

Hai quan hệ có thể diễn ra trong **khoảng thời gian**. Các quan hệ Allen là bộ cách gọi quan hệ giữa những khoảng đó: khoảng thứ nhất kết thúc rồi khoảng thứ hai bắt đầu ngay là tiếp giáp; nếu chúng có một phần thời gian cùng tồn tại là chồng lấn. Tên tiếng Anh thường gặp tương ứng là meets và overlaps.

## A8. Graphlet là mẩu cấu trúc; histogram là bảng đếm các mẩu

Xét tình huống minh họa: trong khoảng đầu, tay tiến gần cốc; ở khoảng sau, tay ở gần cốc. Ta có các thực thể tay và cốc, có quan hệ của chúng trong từng khoảng, và có liên hệ thời gian giữa các khoảng. Biểu diễn những thành phần và liên hệ đó thành **đồ thị**: nút biểu diễn thành phần, cạnh biểu diễn kết nối theo quy ước đã chọn.

**Graphlet** là mẫu đồ thị nhỏ được trích ra để mô tả một cấu trúc cục bộ. “Cục bộ” nghĩa là chỉ một phần ngắn của quan sát, chưa phải cả hoạt động. Cách tổ chức nút trong luận án và trong thư viện QSRLib có khác biệt cần kiểm chứng; hình dưới chỉ giúp hiểu ý nghĩa, không phải ảnh sao chép cấu trúc dữ liệu thực.

![Từ quan hệ đến bảng đếm](script_hinh/06_graphlet.png)

Để đếm, máy cho mỗi loại cấu trúc một mã. **Graphword** có thể hiểu là một mục trong bộ từ vựng các mẫu đồ thị. **Mã băm** là mã tính từ cấu trúc để nhận diện và tra cứu; bản thân mã đó không phải nhãn “pha trà”. Hai graphlet cùng loại sẽ đóng góp vào cùng ô đếm theo cơ chế cài đặt.

Giả sử có ba loại, gọi g1, g2, g3. Một clip, tức đoạn quan sát đã có điểm đầu và cuối, chứa chúng lần lượt 3, 1 và 2 lần. **Histogram** là bảng đếm [3,1,2]. **Vector** chỉ là dãy số theo một thứ tự ô cố định. Mọi clip phải dùng cùng thứ tự ô thì mới so sánh được.

Điểm dễ nhầm: một graphlet có thể giữ thứ tự bên trong nó, nhưng bảng đếm toàn clip không giữ vị trí của từng lần graphlet xuất hiện. Chuỗi các mã g1 → g2 → g1 và g1 → g1 → g2 có cùng bảng [2,1]. Từ bảng ấy không khôi phục được hai thứ tự ban đầu. Đây là lý do có cơ sở để thử thêm vị trí đầu-giữa-cuối hoặc giữ cả chuỗi.

## A9. Vì sao phải đổi trọng số và rút gọn bảng đếm?

Giả sử một loại quan hệ xuất hiện trong hầu hết các clip. Thấy nó trong clip mới có thể không giúp phân biệt nhiều. Một loại khác ít phổ biến hơn có thể giúp phân biệt tốt hơn, nhưng hiếm không tự có nghĩa hữu ích; nó vẫn có thể là nhiễu. Vì vậy đây là lựa chọn biểu diễn cần đánh giá bằng thực nghiệm.

**TF-IDF** là cách điều chỉnh số đếm theo tần suất trong clip và mức phổ biến giữa các clip. Trong nhánh đang báo cáo, trọng số một ô là log(1+số đếm) × log(N/df). N là số clip học; df là số clip học có loại mẫu đó; log là phép logarithm giúp nén độ lớn. Ví dụ một mẫu có mặt trong cả N clip thì log(N/N)=0 nên nhận trọng số 0 theo đúng công thức này. “Có mặt trong mọi clip” không nhất thiết nghĩa là tần suất tương đối của nó không có thông tin; đây là tác động của lựa chọn trọng số.

**Chuẩn hóa L2** nghĩa là chia cả vector cho căn bậc hai tổng bình phương các ô. Ví dụ [3,4] có độ dài 5; sau chuẩn hóa thành [0,6;0,8]. Mục đích là so hướng tương đối của các ô, hạn chế việc clip dài có nhiều số đếm hơn chi phối chỉ vì độ lớn.

**Cosine** đo mức cùng hướng giữa hai vector: tích vô hướng chia tích độ dài. Tích vô hướng là cộng các tích từng cặp ô tương ứng. Hai vector không âm cùng hướng có cosine bằng 1, không có ô cùng đóng góp có thể bằng 0. “1 trừ cosine” được dùng làm chi phí khác nhau ở một số nhánh. Vector rỗng cần quy ước xử lý trong code.

**PCA** là cách tạo các trục mới giữ nhiều biến thiên của dữ liệu, rồi chỉ giữ một số trục. PCA32 nghĩa là giữ 32 chiều trong cấu hình đang nói. Rút gọn có thể giảm nhiễu hoặc chi phí, nhưng hướng biến thiên lớn không tự trùng với ranh giới hoạt động đúng.

## A10. LSA: tìm các hướng cấu trúc chung trong bảng trọng số

Giả sử nhiều clip dùng cốc hay xuất hiện các mẫu tay-cốc; nhiều clip dùng vòi nước hay xuất hiện các mẫu tay-vòi. Thay vì xem hàng nghìn ô độc lập, ta muốn tìm vài hướng chung của sự thay đổi các ô. Đây là câu hỏi mà **LSA**, Latent Semantic Analysis, giúp giải quyết. Có thể gọi dễ hiểu là phân tích cấu trúc tiềm ẩn của bảng.

Đầu vào của nhánh LSA là bảng đã đổi trọng số: một hàng cho một clip, một cột cho một graphword. **Ma trận** đơn giản là bảng số có hàng và cột. LSA dùng **SVD**, phép phân rã ma trận thành các thành phần có thể xếp theo mức đóng góp, để tạo biểu diễn ít chiều hơn. Hình dung có rất nhiều nút điều chỉnh đi cùng nhau; ta tìm một số nút tổng hợp mô tả phần chính của chúng. Phép này là đại số, không phải đo xác suất của các hoạt động.

Một hàng sau biến đổi cho biết clip nằm theo các hướng mới như thế nào. Các tọa độ có thể âm hoặc dương. Vì thế không được gọi tọa độ 0,7 là “70% xác suất pha trà”. Nhánh mã công khai được báo cáo còn có quy tắc gán nhóm: chọn thành phần có giá trị lớn nhất theo dấu rồi áp ngưỡng. **Argmax** chính là thao tác chọn vị trí có giá trị lớn nhất; nếu có ngưỡng, một số clip có thể không được gán.

**Cần hiểu khi bảo vệ:** SVD tạo biểu diễn; quy tắc gán quyết định nhóm; ngưỡng quyết định clip nào đi vào phép chấm. Nếu ít clip được giữ lại hơn, điểm cao hơn chưa đủ để nói phương pháp tốt hơn. [Bài gốc LSA](https://www.cs.csustan.edu/~mmartin/LDS/Deerwester-et-al.pdf).

### Nhìn một bảng nhỏ để hiểu LSA đang tìm gì

Giả sử g1 và g2 là hai loại mẫu cục bộ liên quan tay-cốc, g3 liên quan tay-vòi. Bảng minh họa dưới đây là số đếm trước khi đổi trọng số, không phải ma trận thực nghiệm hay kết quả SVD.

| Clip | g1 | g2 | g3 |
|---|---|---|---|
| 1 | 4 | 3 | 0 |
| 2 | 3 | 4 | 0 |
| 3 | 0 | 0 | 5 |
| 4 | 0 | 1 | 4 |

Bạn có thể nhìn thấy hai hàng đầu cùng nhiều g1,g2, còn hai hàng cuối cùng nhiều g3. Trực giác của LSA là biểu diễn các hướng biến thiên chung như vậy bằng ít tọa độ hơn sau khi đổi trọng số, thay vì giữ riêng mọi ô ban đầu. Máy không được đưa sẵn câu “clip 1 là pha trà”. Các hướng tính được cũng chưa chắc trùng hoạt động con người muốn phân biệt. Trong ghi chú mã nguồn, U là một ma trận của phân rã SVD: hàng ứng với clip, cột ứng với hướng; quy tắc nguồn chọn giá trị lớn nhất theo dấu trên hàng tương ứng.

## A11. LDA: một clip có thể pha trộn nhiều nhóm mẫu

Vẫn dùng các bảng đếm graphword, nhưng đổi câu hỏi: liệu các mẫu hay xuất hiện cùng nhau có thể được giải thích bằng một số “chủ đề” ẩn không? **LDA** trong báo cáo là Latent Dirichlet Allocation, một mô hình xác suất về sự pha trộn chủ đề. Chữ LDA cũng có nghĩa khác ở tài liệu khác; ở đây phải hiểu đúng nghĩa này.

Để hình dung, giả sử một chủ đề thường tạo ra mẫu tay-cốc, chủ đề khác thường tạo ra mẫu tay-vòi. Một clip có thể pha 80% chủ đề thứ nhất và 20% chủ đề thứ hai. Những tỷ lệ này chỉ là ví dụ giả định để hiểu đầu ra; chưa phải kết quả học thật. Chủ đề 1 không tự mang tên “uống nước”; tên chỉ được con người diễn giải sau khi xem bằng chứng.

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

Nếu gọi hai thành phần là h và c, V = 2hc/(h+c). Ví dụ h=0,8, c=0,6 thì V khoảng 0,686. Đây là ví dụ tính công thức sau khi đã có h và c. Để tính h,c từ dữ liệu phải lập bảng nhãn-cụm và đo **entropy**, mức bất định về nhãn hoặc cụm. Phụ lục có phép tính đầy đủ. V=0,71 không phải 71% clip được nhận dạng đúng tên.

**V toàn tập**: học nhóm từ toàn bộ 493 clip rồi chấm trên tập đó. **V tách ngày**: giữ riêng một ngày, học trên bốn ngày còn lại rồi gán nhóm cho clip ngày giữ riêng; lặp đủ năm ngày. Mỗi lượt chia được gọi là **fold**. **Train** là phần học; **test** là phần giữ riêng để chấm. Từ vựng và trọng số phải được học từ train để tránh lấy thông tin test vào quá trình chuẩn bị.

**Độ phủ** là số hoặc tỷ lệ clip thực sự được chấm. Ví dụ một hệ chấm 486/493 và hệ khác chấm 433/493 không có cùng độ phủ. **Seed** là số điều khiển ngẫu nhiên của một lần chạy. Đổi seed kiểm tra độ ổn định trên dữ liệu cũ, không tạo ra ngày mới. **Đối chứng** là cách làm đem ra so sánh trong điều kiện thích hợp. **Ablation** là bỏ hoặc thay một thành phần để xem phần đó có đóng góp hay không.

## A14. Giữ thời gian bằng ba phần, chuỗi và ranh giới thích nghi

Nếu gom mọi lần xuất hiện graphlet vào một bảng đếm, ta bỏ vị trí của từng lần trong clip. Cách thêm vị trí đơn giản là chia clip thành ba phần bằng nhau, đếm riêng rồi nối ba bảng. Nhờ vậy “g1 xuất hiện ở đầu” khác “g1 xuất hiện ở cuối”. Ba phần này là đầu-giữa-cuối theo độ dài; chưa có bằng chứng gọi chúng là chuẩn bị-thực hiện-kết thúc.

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

**Recording/lượt ghi hình** là bản ghi gốc, có thể được cắt thành nhiều clip; **frame** là bước khung hình. Khi chia học-chấm phải giữ các clip cùng lượt ghi hình về cùng phía để tránh chia sẻ quan sát liên quan quá sát. **N/A** là phần chưa có/không thuộc nhãn hoạt động trong cách tổ chức dữ liệu nguồn, không được tự bỏ rồi coi chuỗi còn lại là quan sát liên tục.

**CPU time** là thời gian xử lý của bộ xử lý cho công việc được đo. Giảm 98% CPU của một bước cập nhật thống kê không suy ra hệ robot từ cảm biến đến điều khiển nhanh hơn 98%. Luôn hỏi phạm vi phép đo ở đâu.

## A17. Tự kiểm tra trước khi chuyển sang các slide

1. Từ A → X → B, giải thích vì sao mẫu A → B có thể đúng theo chuỗi con nhưng không đúng theo liền kề.
2. Tự lập bảng bốn ngày để tính support; sau đó đổi mẫu số sang số ngày có B và nói vì sao thành câu hỏi có điều kiện.
3. Dùng ví dụ {A}, {A,B}, {A,B,C} để giải thích mẫu đóng khác mẫu tối đại.
4. Vẽ hai lần hoạt động để phân biệt giờ bắt đầu, thời lượng và khoảng lặp.
5. Vẽ tay và cốc, rồi kể lại quá trình từ tọa độ đến quan hệ, mẫu đồ thị và bảng đếm.
6. Giải thích LSA và LDA bằng đầu vào-cách làm-đầu ra, không chỉ đọc tên đầy đủ.
7. Dùng hai chuỗi có cùng bảng đếm để chỉ ra thông tin thời gian bị mất ở bước nào.
8. Giải thích vì sao V=0,71 không phải chính xác 71%, và vì sao ngày mới phải giữ riêng.
9. Tính Brier 0,14 bằng tay; giải thích vì sao không so trực tiếp với V=0,71.
10. Chọn một nhánh chưa đạt, nêu ý tưởng có lý do ban đầu nhưng bằng chứng thực nghiệm chưa đủ ở điểm nào.

Nếu còn vướng một câu, quay lại mục tương ứng và tự dựng ví dụ khác. Mục tiêu là bạn có thể thay tên nhà/cơ quan bằng địa điểm khác, thay cốc bằng vật thể khác, và vẫn giải thích được cơ chế.



## Bảng ký hiệu dùng trong phụ lục công thức

Trong các công thức, Σ nghĩa là cộng các hạng theo chỉ số; j là vị trí ô; |D| là số phần tử của tập D; H là entropy, mức bất định. Với xác suất 0, hạng 0 log 0 được quy ước bằng 0. Dấu Δ chỉ chênh lệch. min/max chọn nhỏ/lớn nhất; floor làm tròn xuống; ceil làm tròn lên; sqrt là căn bậc hai; exp là hàm mũ cơ số e. I là ma trận đơn vị, chỉ có các ô chéo bằng 1. Số mũ -1/2 trên ma trận chéo trong công thức đồ thị nghĩa là lấy nghịch đảo căn bậc hai từng giá trị chéo hợp lệ.

Sigma (σ) trong đồ thị là thang khoảng cách ở quanh một điểm; lambda (λ) trong chia đoạn là hệ số phạt. Các ký hiệu giống chữ cái Hy Lạp không tự mang cùng ý nghĩa giữa mọi công thức; hãy đọc định nghĩa tại nơi dùng. Trong phép chia ba phần, s,e là vị trí bắt đầu và kết thúc lần xuất hiện; T là độ dài clip. Trong công thức phân đoạn, K là số đoạn, khác K số chủ đề ở LDA.

Prototype là mẫu đại diện mà một trạng thái giữ. Markov là cách mô hình hóa bước tiếp dựa trên trạng thái hiện tại theo giả định đã chọn. Minibatch là một nhóm nhỏ dữ liệu dùng trong một lần cập nhật. Refit là học lại. Prequential là dự báo trước, nhận kết quả rồi mới học thêm. Audit là bước đối chiếu kiểm chứng. Mask/mặt nạ là dấu chỉ ra những quan sát nào được phép đưa vào phép chấm. Làm trơn số đếm là bổ sung ảnh hưởng từ nguồn thống kê hoặc tiên nghiệm để tránh ước lượng cực đoan khi dữ liệu ít.

Các tên B1, C1, D1 là mã thí nghiệm của luận án; V1-V8 là mã phiên bản thử nghiệm của dự án. Chúng không phải tên thuật toán mới cần học thuộc. Mã LP, R, D, CL, AD, IN, CHECK dưới các slide dùng để tra nguồn ở cuối sách. Mã nguồn viết LDA/LSA trong danh mục tương ứng với tệp tái lập hai nhánh, không phải một khái niệm mới ngoài LDA/LSA đã học.

# Phần B. Hiểu và trình bày theo từng slide

Mỗi slide bắt đầu bằng ý cần nắm rồi mới đến lời gợi ý. Hãy kể ví dụ trước khi nhìn phần chi tiết. Đoạn “Chi tiết và số liệu để đối chiếu” giữ thông tin cấu hình và giới hạn bằng chứng của báo cáo gốc, dùng để tra khi cô hỏi sâu. Không cần đọc nguyên đoạn đó lúc trình bày.

**Bốn mức bằng chứng:** “Nguồn” là kết quả tác giả báo cáo trong đúng tài liệu; “dự án” là kết quả có code và tệp lưu; “minh họa” là ví dụ giải thích; “đề xuất” là việc chưa thực hiện. Trang PDF tính từ trang đầu tệp, có thể khác số in trên trang. Mọi so sánh phải kèm đối tượng, độ phủ, cách chia và thước đo.


## Slide 01. Hai hướng khai phá quy luật hành vi

**Ôn trước:** mục A1-A6.

### Ý cần hiểu

Ba tài liệu không giải cùng một bài toán. Lịch sử vị trí cho biết người ghé đâu; log thiết bị cho biết thiết bị đổi trạng thái thế nào; quan sát robot cho biết người tương tác với vật thể ra sao. Điều nối chúng là nhu cầu tìm cấu trúc lặp. Hãy kể một ví dụ của mỗi loại trước khi chuyển sang tên phương pháp.

### Lời trình bày gợi ý

> Thưa cô, em bắt đầu từ câu hỏi: từ nhiều lần quan sát con người, máy có tìm được những quy luật hữu ích không? Em đọc hai hướng tìm chuỗi lặp, rồi đối chiếu với cách học nhóm hoạt động từ quan sát robot. Sau đó em báo cáo các thử nghiệm của mình và phần bằng chứng còn thiếu.

### Nếu cô hỏi tiếp

**Vì sao đưa ba nguồn khác nhau vào một báo cáo?**

Vì em dùng chúng để hiểu các lựa chọn tạo sự kiện, giữ thứ tự và đánh giá. Em không xem một quy luật ghé địa điểm là tương đương một hoạt động trong bếp. Khi chuyển ý tưởng sang dữ liệu khác, em phải xác định lại đầu vào và kiểm chứng lại.

### Chi tiết và số liệu để đối chiếu

Thưa cô, em báo cáo quá trình đọc tài liệu, tái lập và thử các hướng cải tiến. Em bắt đầu bằng hai tài liệu cô gửi về khai phá chuỗi. LP-Mine tìm quy luật ghé địa điểm từ GPS. Luận văn Rashidi tìm chuỗi sự kiện thiết bị và tổ chức tự động hóa trong nhà. Đơn vị đầu vào của hai tài liệu khác nhau. Em dùng chúng để học cách tạo sự kiện, giữ thứ tự và kiểm tra sự lặp lại. Phần sau trình bày Duckworth, các phiên bản V1 đến V8 và thí nghiệm chia đoạn. Các con số mang nhãn nguồn là kết quả tác giả. Các con số thực nghiệm đi kèm tệp kết quả của dự án.

**Căn cứ:** LP PDF 1, 5-8, R PDF 4, 30-41.


## Slide 02. LP-Mine tạo chuỗi địa điểm từ GPS

**Ôn trước:** mục A2.

### Ý cần hiểu

Hãy hình dung nhiều chấm quanh công ty trong nhiều ngày. Trước khi tìm thói quen, cần quyết định chấm nào tạo thành một lần dừng, rồi những lần dừng nào thuộc cùng một nơi. Đó là hai quyết định khác nhau. Chỉ sau đó mới có thể viết lịch sử thành các mã địa điểm để tìm chuỗi.

### Lời trình bày gợi ý

> Ở nguồn đầu, dữ liệu ban đầu chỉ có tọa độ và thời gian. Tác giả phát hiện các lần người ở lại một vùng đủ lâu, rồi gom các lần dừng gần nhau thành mã địa điểm. Khi đã có mã nơi và giờ ghé, ta mới tìm được lịch ghé thường lặp.

### Nếu cô hỏi tiếp

**200 mét và 30 phút có phải tham số của mọi ứng dụng OPTICS không?**

Không. Trong báo cáo này đó là thiết lập phát hiện lần dừng của bài GPS. OPTICS làm việc tiếp theo với các điểm dừng để khám phá cấu trúc địa điểm. Dữ liệu tay-vật thể cần ngưỡng và sự kiện phù hợp riêng.

### Chi tiết và số liệu để đối chiếu

Đầu vào là kinh độ, vĩ độ và thời điểm. Thuật toán phát hiện một lần dừng khi người ở trong phạm vi 200 mét quá 30 phút theo thiết lập thực nghiệm của bài. OPTICS gom những lần dừng gần nhau thành một địa điểm. Sau đó mỗi lần ghé giữ mã địa điểm, giờ đến và giờ rời. Temporal sampling chọn loại ngày. Temporal partition chia lịch sử thành ngày, tuần hoặc tháng. Support được đếm theo các đơn vị này. Các ngưỡng khoảng cách thuộc dữ liệu GPS của bài. Muốn áp dụng vào bếp cần định nghĩa sự kiện tương tác theo loại cảm biến đang có.

**Căn cứ:** LP PDF 5-6, 8.


## Slide 03. LP-Mine khai phá mẫu có và không thứ tự

**Ôn trước:** mục A3-A4.

### Ý cần hiểu

Tự đọc lại bảng bốn ngày ở A3: có cả cơ quan và siêu thị khác với cơ quan trước siêu thị. Sau đó dùng A4 để hiểu vì sao chỉ giữ một số mẫu đại diện về tần suất. Đến đây mới đặt tên: CLOSET+ cho tập mục đóng, CloSpan cho chuỗi đóng. Phần thời gian là bước bổ sung lên các mẫu đã tìm được.

### Lời trình bày gợi ý

> Tác giả xét hai câu hỏi. Nếu chỉ cần biết những nơi nào cùng được ghé, dùng cách tìm tập mục. Nếu cần biết nơi nào trước nơi nào, dùng cách tìm chuỗi. Hai thuật toán tương ứng là CLOSET+ và CloSpan. Cả hai tìm mẫu đóng để bớt trả về các mẫu lặp thông tin tần suất.

### Nếu cô hỏi tiếp

**A → X → B có chứa mẫu A → B không?**

Có theo nghĩa chuỗi con có thứ tự đang giải thích cho CloSpan. Nhưng nếu điều kiện là A sát ngay B thì không. Em phải nói rõ cách khớp mẫu trước khi đếm. Bổ sung khoảng giờ lên một mẫu cũng không tự biến nó thành tên hành vi đã được xác nhận.

### Chi tiết và số liệu để đối chiếu

Bài dùng CLOSET+ để khai phá tập mục thường xuyên đóng. CloSpan khai phá chuỗi con thường xuyên đóng. Trong nhánh chuỗi, một nơi khác có thể xen giữa A và B khi thứ tự A trước B vẫn đúng. Sau khi có mẫu địa điểm, tác giả bổ sung khoảng giờ đến và thời lượng. Bài tìm một hộp các khoảng thời gian bao phủ đủ số lần xuất hiện. Đại lượng được bài gọi là volume là tổng độ dài các cạnh của hộp. Bản triển khai LP-Mine trong dự án dùng một lời giải tham chiếu cho phần này. Em chưa xác nhận được cohort và toàn bộ cấu hình coreset của tác giả, nên chưa nhận tái lập thành công Hình 8.

**Căn cứ:** LP PDF 4, 6-7.


## Slide 04. FPAM mở rộng chuỗi sự kiện lặp

**Ôn trước:** mục A5-A6.

### Ý cần hiểu

Đổi từ GPS sang bốn bản ghi đèn-ấm. Viết A, B, C cho các sự kiện đã định nghĩa rồi dùng cửa sổ hai sự kiện để nhìn cách hình thành ứng viên. “Ứng viên” chỉ là mẫu đang được xét, chưa chắc được giữ. Số lần và vị trí đã lưu giúp mở rộng mẫu mà bớt đọc lại dữ liệu.

### Lời trình bày gợi ý

> Với nhà thông minh, một sự kiện gồm thiết bị, trạng thái và thời điểm. FPAM bắt đầu bằng các cặp sự kiện liền nhau, lưu các lần gặp rồi thử mở rộng chuỗi còn đủ điều kiện. Nó quan tâm cả mức lặp lẫn quy luật thời gian, ví dụ một chuỗi đèn-ấm thường xuất hiện vào các buổi sáng.

### Nếu cô hỏi tiếp

**Một mẫu nhiều lần xuất hiện có chắc định kỳ không?**

Không. Nhiều lần chỉ nói về tần suất theo tiêu chí đang dùng. Định kỳ cần kiểm tra khoảng lặp hoặc quy luật lịch. Một hoạt động mỗi tuần một lần cũng có thể có quy luật dù tổng số lần ít. Dự án mới có demo khái niệm, chưa tái lập đầy đủ FPAM.

### Chi tiết và số liệu để đối chiếu

Rashidi biểu diễn một sự kiện bằng thiết bị, trạng thái và thời điểm. FPAM bắt đầu với cửa sổ hai sự kiện liền kề. Bảng băm lưu số lần xuất hiện và vị trí của mỗi chuỗi. Thuật toán kiểm tra tính thường xuyên và tính định kỳ rồi mở rộng các ứng viên sang trái hoặc phải. Vị trí đã lưu giúp tìm phần mở rộng mà không quét lại toàn bộ log ở mỗi vòng. Quá trình dừng khi không còn mẫu phù hợp. FPAM cũng lưu giờ bắt đầu và thời lượng. Sự kiện cảm biến chen vào có thể ảnh hưởng việc phát hiện chuỗi. Em mới có ví dụ giải thích khái niệm trong code, chưa có bản FPAM đầy đủ.

**Căn cứ:** R PDF 30-41.


## Slide 05. HAM tổ chức mẫu và AAM theo dõi thay đổi

**Ôn trước:** mục A6.

### Ý cần hiểu

Sau khi có mẫu, còn hai việc: tổ chức để dùng được và theo dõi khi thói quen đổi. Ví dụ chuỗi đèn-ấm vẫn như cũ nhưng chuyển từ 07:00 sang 08:00. Đổi giờ khác với đổi thứ tự hoặc thêm một thiết bị. Cấu trúc phân cấp giúp lưu mẫu theo lịch; cơ chế thích nghi kiểm tra các thay đổi.

### Lời trình bày gợi ý

> Tìm ra một chuỗi chưa kết thúc cả hệ thống. HAM sắp các mẫu vào cấu trúc ngày, giờ và hoạt động. AAM theo dõi mẫu đó khi giờ hoặc chuỗi thay đổi. Hệ còn hỏi phản hồi người ở trong quá trình dùng và tự động hóa, nên em tách rõ vai trò từng khâu.

### Nếu cô hỏi tiếp

**Vì sao không nói toàn bộ hệ là không giám sát?**

Khâu khai phá không được đưa sẵn tên hoạt động để học theo. Nhưng toàn hệ vẫn có phản hồi và quyết định của người dùng. “Không dùng nhãn lúc tìm mẫu” là phạm vi hẹp hơn “không có con người tham gia”.

### Chi tiết và số liệu để đối chiếu

HAM nhận các mẫu FPAM và đặt chúng trong cây theo ngày, khoảng giờ và hoạt động. Nó biểu diễn thống kê giờ bắt đầu, thời lượng và các trạng thái của chuỗi. Luận văn có dùng nhiều phân bố Gaussian cho những chế độ thời gian khác nhau. AAM nhận một mẫu cần theo dõi. Khi cấu trúc giữ nguyên, nó tìm lại các lần xuất hiện bằng máy trạng thái hữu hạn và tính lại thuộc tính thời gian. Khi cấu trúc đổi, nó tìm ứng viên quanh khoảng giờ bắt đầu cũ. Hệ còn dùng phản hồi người ở. Vì vậy phạm vi không giám sát nằm ở khâu tìm mẫu; toàn hệ CASAS có thêm phản hồi và quyết định tự động hóa.

**Căn cứ:** R PDF 45-53, 89-96.


## Slide 06. Tư duy có thể chuyển sang đề tài

**Ôn trước:** mục A1-A6, A16.

### Ý cần hiểu

Đây là slide rút nguyên tắc, không phải bảng thành tích của các thuật toán. Ví dụ chuyển từ ghé địa điểm sang thao tác bếp, không thể sao chép 200 mét và 30 phút. Điều có thể chuyển là thói quen đặt câu hỏi: sự kiện là gì, giữ loại thời gian nào, đo hữu ích bằng cách nào?

### Lời trình bày gợi ý

> Điều em học từ hai nguồn là phải làm rõ đơn vị quan sát, giữ thông tin thời gian phù hợp và kiểm tra trên dữ liệu tương ứng với mục tiêu. Em đã có bản tham chiếu cho LP-Mine, còn Rashidi mới ở mức phân tích và minh họa. Việc áp dụng ý tưởng lên Leeds là phần em phải tự kiểm chứng.

### Nếu cô hỏi tiếp

**Em đã tái lập thành công hai nguồn chưa?**

Chưa thể nói như vậy. LP-Mine còn thiếu xác minh tập đối tượng và cấu hình nguồn. FPAM, HAM, AAM chưa có đầy đủ thực nghiệm lại. Em phải mô tả đúng mức đã làm, rồi chỉ hiện vật tương ứng thay vì gộp mọi mức thành “đã chạy lại”.

### Chi tiết và số liệu để đối chiếu

Hai tài liệu giúp em chốt ba nguyên tắc. Trước hết phải xác định một đơn vị sự kiện có ý nghĩa đối với dữ liệu. Tiếp theo cần giữ các yếu tố thời gian mà bài toán thực sự sử dụng. Cuối cùng phải đo lợi ích trên tập đánh giá đúng với mục tiêu. Với LP-Mine, dự án đã có pipeline chạy GeoLife và lời giải thời gian tham chiếu. Snapshot và cohort năm 2009 chưa được xác minh đầy đủ. Với Rashidi, dự án đã phân tích nguồn và viết ví dụ tính toán. FPAM, HAM và AAM đầy đủ chưa được thực nghiệm lại. Các ý tưởng chuyển sang Leeds là định hướng nghiên cứu của em, không phải kết quả hai tác giả đã chứng minh trên Leeds.

**Căn cứ:** LP PDF 5-8, R PDF 129-139.


## Slide 07. Support đếm theo đơn vị quan sát

**Ôn trước:** mục A3.

### Ý cần hiểu

Trước khi viết phép chia, hãy chọn đơn vị đếm. Nếu đơn vị là ngày, một ngày có mẫu nhiều lần vẫn chỉ đánh dấu “có”. Dùng bốn ngày ở A3 để đếm A trước B: ngày 1 và 3 có, ngày 2 và 4 không. Khi đó 2/4 không có ý nghĩa là máy nhận dạng đúng một nửa hoạt động.

### Lời trình bày gợi ý

> Support cho biết mẫu có mặt trong bao nhiêu đơn vị quan sát. Ở ví dụ bốn ngày, có hai ngày ghé A trước B nên support bằng 2/4. Điều quan trọng là phải công bố mẫu số: đang đếm theo ngày, tuần hay số lần xuất hiện.

### Nếu cô hỏi tiếp

**Một ngày mẫu xuất hiện mười lần thì support có tăng mười lần không?**

Không trong định nghĩa tính theo ngày ở đây. Ngày đó chỉ đóng góp một đơn vị có mẫu. Nếu muốn phản ánh số lần, em phải chọn một đại lượng khác hoặc định nghĩa lại đơn vị, rồi không so trực tiếp với support theo ngày.

### Chi tiết và số liệu để đối chiếu

Support cho biết tỷ lệ đơn vị quan sát chứa một mẫu. Gọi D là tập ngày và M là mẫu. Ta đếm số ngày chứa M rồi chia tổng số ngày. Ví dụ tự dựng có bốn ngày và mẫu A rồi B xuất hiện trong hai ngày. Support bằng 2 chia 4, tức 0,5. Nếu một ngày có mười lần xuất hiện, ngày ấy vẫn chỉ đóng góp một vào tử số của định nghĩa này. Việc thay ngày bằng tuần làm thay đổi mẫu số và ý nghĩa của phép đo. Đây là thước đo mức lặp của mẫu, không trực tiếp chấm nhãn hoạt động đúng hay sai.

**Căn cứ:** LP PDF 4, 6.


## Slide 08. Luật có điều kiện và mẫu đóng

**Ôn trước:** mục A3-A4.

### Ý cần hiểu

Cùng dữ liệu có thể hỏi hai câu khác mẫu số. “Có A và B trong bao nhiêu ngày của cả tập?” khác “trong các ngày có B, bao nhiêu ngày cũng có A?”. Sau đó mới chuyển sang mẫu đóng. Không nối hai khái niệm bằng cách đọc tên mà thiếu ví dụ.

### Lời trình bày gợi ý

> Giả sử sáu ngày, ba ngày có B và hai ngày có cả A lẫn B. Tỷ lệ trên toàn bộ lịch là 2/6; nếu chỉ xét những ngày đã có B thì là 2/3. Còn mẫu đóng là câu hỏi khác: có mở rộng nào giữ nguyên số ngày chứa mẫu không?

### Nếu cô hỏi tiếp

**Tỷ lệ 2/3 có nghĩa B gây ra A không?**

Không. Nó mô tả tỷ lệ cùng xuất hiện có điều kiện trong dữ liệu. Muốn nói trước-sau cần định nghĩa chuỗi; muốn nói gây ra cần bằng chứng khác. Với mẫu đóng, ví dụ {A,B} vẫn đóng khi thêm C làm số ngày giảm, dù {A,B,C} còn thường xuyên.

### Chi tiết và số liệu để đối chiếu

Một luật có điều kiện thay đổi tập được xét. Trong ví dụ minh họa sáu ngày, B xuất hiện trong ba ngày và A cùng B xuất hiện trong hai ngày. Support của A cùng B trên toàn tập là 2/6. Độ tin cậy của luật B suy ra A là 2/3. Paper gọi tỷ lệ thứ hai là support của luật. Khi giải thích, em nói rõ mẫu số để tránh lẫn. Mẫu đóng là mẫu không có mẫu lớn hơn chứa nó với cùng support. Mẫu tối đại là mẫu không có phần mở rộng nào còn thường xuyên. Hai khái niệm khác nhau. Closed giúp giảm số mẫu trả về mà vẫn giữ thông tin tần suất tương ứng.

**Căn cứ:** LP PDF 4, 6.


## Slide 09. Giờ đến thời lượng và chu kỳ

**Ôn trước:** mục A6, A15.

### Ý cần hiểu

Vẽ hai dòng thời gian như A6 và chỉ vào ba vị trí khác nhau: mốc bắt đầu, đoạn kéo dài, khoảng cách giữa hai lần. Trong Leeds, bước quan sát là đơn vị thứ tự còn giây là đơn vị thời gian vật lý. Khi dấu thời gian chưa đáng tin, hai đơn vị không được đánh đồng.

### Lời trình bày gợi ý

> Một lần bắt đầu lúc 07:00, kéo dài 10 phút và lặp vào sáng hôm sau có ba thông tin khác nhau: giờ bắt đầu, thời lượng và khoảng lặp 24 giờ. Trong thực nghiệm Leeds, em dùng số bước quan sát vì dấu thời gian có bất thường; 16 bước chưa được diễn giải thành 16 giây.

### Nếu cô hỏi tiếp

**Nếu cùng giờ mỗi ngày thì có thể gọi hai lần là đã có thói quen chắc chắn chưa?**

Hai lần chỉ gợi ý một khoảng lặp. Cần nhiều quan sát và tiêu chí ổn định để xác nhận. Ngoài ra, chu kỳ theo lịch có thể cho phép giờ trong ngày dao động, khác đòi hỏi đúng từng khoảng 24 giờ.

### Chi tiết và số liệu để đối chiếu

Ba đại lượng này không thay thế nhau. Giờ đến mô tả khi một lần xảy ra bắt đầu. Thời lượng mô tả nó kéo dài bao lâu. Chu kỳ mô tả khoảng cách giữa hai lần xuất hiện của cùng mẫu. Trong hình minh họa, một sự kiện bắt đầu lúc 7 giờ và kết thúc lúc 7 giờ 10. Thời lượng là 10 phút. Nếu ngày sau nó lại bắt đầu lúc 7 giờ, chu kỳ giữa hai lần bắt đầu là 24 giờ. LP-Mine giữ giờ đến và thời lượng cho địa điểm. FPAM còn theo dõi chu kỳ lặp. Với Leeds, các nhánh mới đang dùng thứ tự bước quan sát. Dữ liệu timestamp có bất thường nên em không đổi một cửa sổ 16 bước thành 16 giây.

**Căn cứ:** LP PDF 4, 6, R PDF 34-39.


## Slide 10. Hai cách chấm mức lặp của mẫu

**Ôn trước:** mục A3, A5-A6.

### Ý cần hiểu

Đừng học hai công thức như hai dạng “độ chính xác”. LP-Mine so mức phổ biến giữa hai phần lịch sử: mẫu có giữ tần suất không? FPAM dùng điểm gắn độ dài, số lần và thời gian log cùng điều kiện chọn: mẫu nào đáng giữ? Chúng không cùng câu hỏi nên không so số lớn nhỏ trực tiếp.

### Lời trình bày gợi ý

> LP-Mine kiểm tra mức ổn định của tần suất: mẫu xuất hiện nhiều ở ngày lẻ thì có tương tự ở ngày chẵn không. FPAM dùng tiêu chí khác để chọn chuỗi thường xuyên hoặc định kỳ. Các chỉ số này đánh giá đặc điểm của mẫu, chưa chấm việc đặt đúng tên hoạt động.

### Nếu cô hỏi tiếp

**Điểm pred=0,8 có phải đúng 80% hành vi không?**

Không. Trong ví dụ s=0,5, m=0,4, phép tính là 1-|0,5-0,4|/0,5=0,8. Nó biểu diễn độ gần giữa hai tỷ lệ theo công thức nguồn. Em chỉ được giải thích trong phạm vi đó.

### Chi tiết và số liệu để đối chiếu

LP-Mine so support s ở tập ngày lẻ và tỷ lệ khớp m ở tập ngày chẵn. Chỉ số pred bằng một trừ chênh lệch tuyệt đối chia giá trị lớn hơn. Với s bằng 0,5 và m bằng 0,4, ví dụ cho pred bằng 0,8. Mốc khoảng 0,73 ở support 0,1 là tác giả báo cáo cho mẫu tuần tự. Nó không phải accuracy nhận dạng hành vi. Trong FPAM, điểm dùng độ dài mẫu nhân số lần xuất hiện rồi chia số giờ log. Mẫu còn cần điều kiện cutoff hoặc tần suất trên trung bình. Luận văn có chỗ nhập nhằng giữa phần lời và công thức về chu kỳ. Em giữ giới hạn đó trong sổ tay, không tự sửa công thức rồi nhận là kết quả nguồn.

**Căn cứ:** LP PDF 8, R PDF 33-38.


## Slide 11. Phạm vi bằng chứng của hai tài liệu

**Ôn trước:** mục A1-A6, A13.

### Ý cần hiểu

Một mẫu lặp trong log có thể do thói quen, lịch cố định, cấu hình cảm biến hoặc sự trùng hợp. Muốn diễn giải thành hoạt động thật cần thêm xem xét và kiểm chứng. Vì vậy bước chuyển sang dữ liệu robot là để tiếp cận quan sát gần tương tác người-vật thể hơn, không phải vì hai nguồn đầu vô ích.

### Lời trình bày gợi ý

> Hai tài liệu đầu cho em cách tìm và kiểm tra mẫu lặp, nhưng mẫu chưa tự có tên hành vi đúng. Em chuyển sang Duckworth vì nguồn này có dữ liệu khớp người, vật thể và quan sát robot, gần đầu vào của đề tài hơn. Phép đo tiếp theo cũng chuyển sang chất lượng phân nhóm hoạt động.

### Nếu cô hỏi tiếp

**Mẫu “đèn bật rồi ấm bật” có chắc là pha trà không?**

Chưa chắc. Cùng chuỗi thiết bị có thể phục vụ nhiều việc. Tên pha trà là diễn giải cần đối chiếu quan sát hoặc nhãn tham chiếu. Thuật toán khai phá chỉ xác nhận cấu trúc theo tiêu chí đã chọn.

### Chi tiết và số liệu để đối chiếu

LP-Mine đánh giá độ ổn định tần suất giữa ngày lẻ và chẵn. Nghiên cứu cảm nhận dùng năm người có log dài nhất. Rashidi thử FPAM trên dữ liệu tổng hợp và một kịch bản ngắn trong phòng lab. AAM cũng có các kịch bản thay đổi được kiểm soát. Những phép thử này hỗ trợ tính khả thi trong điều kiện tác giả đã làm. Một mẫu lặp chưa tự có tên hành vi đúng. Một kịch bản phòng lab chưa xác nhận mọi thói quen ngoài đời. Phần dự án cần kế thừa là thiết kế đối chứng tương ứng với câu hỏi. Từ đây em chuyển sang Duckworth vì nguồn này có dữ liệu tư thế, vật thể và quan sát robot phù hợp trực tiếp hơn với đề tài.

**Căn cứ:** LP PDF 8-9, R PDF 125-139.


## Slide 12. Duckworth học lớp hoạt động từ quan sát robot

**Ôn trước:** mục A7-A8, A12-A13.

### Ý cần hiểu

Ở đây dữ liệu đã là các đoạn hoạt động có đầu và cuối. Không cần máy tự tìm toàn bộ ranh giới từ video dài trong thí nghiệm này. Bộ khớp và vị trí vật thể cũng đã được cung cấp. Việc của nhánh tái lập là dựng biểu diễn từ đầu vào đó rồi học nhóm và chấm.

### Lời trình bày gợi ý

> Nhánh em tái lập nhận các đoạn quan sát đã được cắt sẵn, cùng dữ liệu khớp người và vật thể. Mô hình tạo biểu diễn rồi gom nhóm mà không nhận tên hoạt động lúc học. Tuy nhiên số nhóm 11 được cho trước, nên em công bố đây là một giả định của thí nghiệm.

### Nếu cô hỏi tiếp

**Không dùng nhãn có nghĩa tự phát hiện được số hoạt động không?**

Không. Thí nghiệm này cho K=11. Máy không nhận tên của từng clip lúc học, nhưng đã nhận giả định về số nhóm. Hơn nữa người nghiên cứu đã xem kết quả nhiều lần, nên chưa thể nói mọi lựa chọn thiết kế đều độc lập với nhãn.

### Chi tiết và số liệu để đối chiếu

Nhánh em tái lập là B1 trong luận án năm 2017. Đầu vào đã có skeleton, tư thế robot và tâm vật thể. Dự án nhận các dữ liệu này, không huấn luyện bộ trích tư thế từ video RGB. Bộ dữ liệu có 493 clip hoạt động, 67.486 bước skeleton và 210 lượt ghi hình gốc. Các clip đã có ranh giới. Thuật toán tạo biểu diễn và phân cụm trước khi dùng nhãn để chấm. K bằng 11 là giả định được cung cấp trong thực nghiệm. Việc mô hình không nhận nhãn lúc fit không xóa ảnh hưởng của quá trình người nghiên cứu đã xem kết quả nhiều lần trên cùng Leeds.

**Căn cứ:** D PDF 143-155, LDA, CL.


## Slide 13. Quan hệ định tính gắn người với vật thể

**Ôn trước:** mục A7.

### Ý cần hiểu

Dùng tay và cốc để phân biệt ba câu hỏi: hiện gần đến đâu; khoảng cách đang tăng hay giảm; tay ở vị trí nào so với đầu và thân. Tên QDC, QTC-B, TPCC chỉ xuất hiện sau ba câu hỏi này. Tọa độ số được đổi thành quan hệ; đó là lựa chọn giúp so sánh nhưng có mất thông tin.

### Lời trình bày gợi ý

> Thay vì dùng trực tiếp mọi tọa độ, em mô tả quan hệ. Một nhóm quan hệ cho biết gần hay xa; một nhóm cho biết đang tiến lại hay rời ra; nhóm khác mô tả tư thế tương đối. Các quan hệ này tạo ngữ cảnh cho việc học nhóm hoạt động.

### Nếu cô hỏi tiếp

**QTC bằng 0 có chứng minh người đứng yên không?**

Không. Nó chỉ có nghĩa theo quy ước quan hệ đang đo, chẳng hạn khoảng cách không biến đổi vượt mức xét. Một người có thể chuyển động vòng quanh vật thể mà khoảng cách gần như giữ nguyên. Phải phân biệt đại lượng được đo với mọi chuyển động cơ thể.

### Chi tiết và số liệu để đối chiếu

QDC đổi khoảng cách giữa tay và vật thể thành các mức. Trong nhánh code nguồn hiện tại có các ngưỡng 0,25, 0,5, 1 và 10 mét với các nhãn tương ứng. QTC-B mô tả xu hướng biến đổi khoảng cách qua hai thời điểm. Giá trị 0 không đủ để kết luận cơ thể hoàn toàn đứng yên. TPCC dùng đầu và thân làm hệ tham chiếu để biểu diễn khớp khác trong mặt phẳng ảnh. Mã công khai dùng thêm đầu gối so với mô tả một số đoạn trong luận án. Em giữ cấu hình ở nơi gọi mã nguồn và công khai khác biệt. Các quan hệ tạo ngữ cảnh tương tác cho quá trình học nhóm.

**Căn cứ:** D PDF 82-89, 147-148, LDA.


## Slide 14. Quan hệ nối thành mô tả cục bộ

**Ôn trước:** mục A7-A8.

### Ý cần hiểu

Một quan hệ giữ nguyên qua nhiều bước được biểu diễn thành một khoảng thay vì lặp lại cùng mô tả từng bước. Sau đó nối các khoảng bằng quan hệ trước-sau, tiếp giáp hoặc chồng lấn. Trích các mẩu đồ thị giúp máy so cấu trúc ngắn lặp lại giữa các clip.

### Lời trình bày gợi ý

> Các quan hệ liên tiếp được tổ chức thành khoảng thời gian, rồi nối bằng quan hệ giữa các khoảng. Từ cấu trúc đó, ta trích những mẫu nhỏ gọi là graphlet. Mỗi mẫu chỉ mô tả một phần tương tác; nhiều mẫu trong cùng clip có thể chồng lên nhau.

### Nếu cô hỏi tiếp

**Có thể xem mỗi graphlet là một hành động hoàn chỉnh không?**

Không. Graphlet là đơn vị mô tả cục bộ theo giới hạn trích xuất. Một hoạt động có nhiều graphlet và một graphlet có thể có mặt ở nhiều hoạt động. Mã nguồn thư viện và định nghĩa luận án còn có khác biệt cần kiểm chứng.

### Chi tiết và số liệu để đối chiếu

Các giá trị QSR giống nhau liên tiếp được nén thành một khoảng. Quan hệ Allen biểu diễn việc các khoảng tiếp giáp hoặc chồng lấn. Từ đồ thị đó, luận án trích những đường đi nhỏ có giới hạn độ dài và số bộ thực thể. Mỗi mẫu chứa thông tin quan hệ và thời gian cục bộ. Các mẫu có thể chồng lấn lên nhau. Bản cài QSRLib tạo graphlet và mã nhận dạng để đếm. Cần phân biệt phần định nghĩa đường đi trong luận án với cách tổ chức đồ thị trong thư viện. Tính tương đương toàn bộ từ vựng chưa được xác minh tuyệt đối. Dự án đã kiểm tra gần điều kiện mã công khai và giữ lại sai khác từ vựng.

**Căn cứ:** D PDF 91-101, LDA.


## Slide 15. LSA và LDA học từ bảng đếm graphlet

**Ôn trước:** mục A9-A11.

### Ý cần hiểu

Đây là slide cần dừng để giải thích trước khi đọc tham số. Cùng một bảng clip-graphword, LSA đổi trọng số rồi tìm các hướng đại số; LDA dùng số đếm để học sự pha trộn chủ đề. So hình A11 và tự nói được đầu ra nào là tọa độ, đầu ra nào là phân phối xác suất.

### Lời trình bày gợi ý

> Sau khi có bảng đếm các mẫu trong từng clip, tác giả thử hai cách học cấu trúc. LSA rút bảng thành vài hướng chính bằng phép phân rã ma trận. LDA giải thích clip bằng hỗn hợp các chủ đề, mỗi chủ đề thường chứa những mẫu nhất định. Các chủ đề chưa tự có tên hoạt động.

### Nếu cô hỏi tiếp

**Có đưa bảng TF-IDF của LSA thẳng vào LDA Gibbs này không?**

Không. Nhánh LDA đang tái lập dùng số đếm nguyên: mỗi lần xuất hiện là một token. Theta mô tả tỷ lệ chủ đề của clip, phi mô tả tỷ lệ graphword trong chủ đề. LSA nhận bảng trọng số và đầu ra không mang nghĩa xác suất như vậy.

### Chi tiết và số liệu để đối chiếu

Trong LSA, bảng đếm được đổi trọng số bằng log-TF và log-IDF. SVD rút ra các hướng ít chiều và mã công khai gán bằng argmax có dấu trên U kèm ngưỡng. Trong LDA, mỗi clip có một phân phối chủ đề theta; mỗi chủ đề có một phân phối từ phi. Gibbs sampling cập nhật chủ đề của từng token theo số đếm chủ đề trong clip và số đếm từ trong chủ đề. Cấu hình nguồn đã kiểm tra là 11 chủ đề, 1.000 vòng, alpha 0,5 và eta 0,03. LDA dùng số đếm nguyên, không dùng TF-IDF làm token. Các hướng khả thi là thay cách phân cụm, thêm vị trí thời gian, hoặc học cập nhật. Chúng đã trở thành các nhánh thực nghiệm phía sau.

**Căn cứ:** D PDF 108-125, LDA.


## Slide 16. B1 tái lập gần nguồn và còn lệch độ phủ

**Ôn trước:** mục A10-A11, A13.

### Ý cần hiểu

Tái lập cần giữ cùng cấu hình và đối tượng chấm, không chỉ tìm một điểm gần điểm tác giả. LDA của dự án gần số nguồn nhưng số clip qua ngưỡng lệch một. LSA có điểm trung bình cao nhưng chấm ít clip hơn đáng kể. Độ phủ là phần của kết luận, không phải ghi chú có thể bỏ.

### Lời trình bày gợi ý

> LDA của dự án cho điểm gần nguồn trong điều kiện mã công khai đã kiểm tra, dù độ phủ còn lệch một clip. Với LSA, điểm trên các clip qua ngưỡng nhìn có vẻ cao nhưng số clip được chấm thấp hơn. Vì vậy em chưa nhận LSA đã vượt nguồn.

### Nếu cô hỏi tiếp

**Nếu điểm cao hơn thì vì sao chưa được nhận tốt hơn?**

Vì có thể đã bỏ khỏi phép chấm một nhóm clip khó. Em phải so điểm cùng độ phủ hoặc báo cả hai rõ ràng. Với LSA, còn có kết quả chấm toàn bộ phân nhóm để thấy việc lọc tác động đến kết luận.

### Chi tiết và số liệu để đối chiếu

Bảng này so đúng nhánh vật thể tự động của Hình 6.13a. LDA nguồn đạt V 0,63 trên 487 clip qua ngưỡng. Seed 1 của dự án đạt 0,62185 trên 486 clip. Đây là tái lập gần đúng điều kiện mã công khai. LSA nguồn đạt 0,68 trên 493 clip. Chạy lại LSA qua mười seed cho trung bình 0,68951 trên trung bình 433,3 clip, dao động 432 đến 434. Chấm toàn bộ phân nhóm của LSA cho trung bình khoảng 0,64295. Vì độ phủ khác nhau, em không nhận LSA đã vượt nguồn. Từ vựng trước và sau lọc còn lệch lần lượt cộng 10 và trừ 1 từ. Bảng so cải tiến phía sau chấm cùng toàn bộ 493 clip.

**Căn cứ:** D PDF 155, LDA, LSA.


## Slide 17. Graphlet là mẫu đồ thị có nhãn

**Ôn trước:** mục A8.

### Ý cần hiểu

Quay lại hình tay-cốc và kể từng thành phần: thực thể nào, quan hệ gì, trong khoảng nào, nối nhau thế nào. “Có nhãn” ở đồ thị nghĩa là nút/cạnh có loại quan hệ hoặc mã thực thể, không phải đã biết nhãn hoạt động để huấn luyện.

### Lời trình bày gợi ý

> Graphlet là một mẫu đồ thị nhỏ có thông tin thực thể và quan hệ. Ví dụ minh họa cho thấy quan hệ tay-cốc trong hai khoảng nối tiếp. Mã của mẫu giúp gom các cấu trúc cùng loại vào một ô đếm, chứ chưa cho biết đây là pha trà hay rửa bát.

### Nếu cô hỏi tiếp

**Nếu graphlet đã giữ thời gian, vì sao còn cần thêm thời gian?**

Nó giữ cấu trúc thời gian bên trong một mẫu ngắn. Khi cộng các lần mẫu xuất hiện vào bảng đếm toàn clip, vị trí và cách sắp các lần xuất hiện vẫn bị bỏ. Hai mức thông tin thời gian này khác nhau.

### Chi tiết và số liệu để đối chiếu

Trong định nghĩa interval graph của luận án, một nút giữ thực thể và giá trị quan hệ của một khoảng. Cạnh có hướng giữ quan hệ Allen, chẳng hạn meets hoặc overlaps. Một đường đi con tạo mô tả cục bộ. Trong QSRLib, đồ thị hoạt động còn biểu diễn tường minh các loại nút thực thể, quan hệ không gian và quan hệ thời gian. Graphlet được mã hóa để các cấu trúc cùng dạng đóng góp vào cùng ô từ vựng. Mã băm không phải nhãn hành vi. Sơ đồ ở đây chỉ minh họa ý nghĩa một mẫu near tiếp giáp touch của cùng cặp tay và vật thể. Nó không phải graphlet thật được gán nghĩa bằng nhãn của clip.

**Căn cứ:** D PDF 96-101, LDA.


## Slide 18. Histogram đếm mẫu trong từng clip

**Ôn trước:** mục A8-A9.

### Ý cần hiểu

Hãy tự đếm g1, g2, g3 thành [3,1,2], rồi đổi thứ tự các lần xuất hiện mà giữ nguyên tổng. Khi bảng không đổi, ta nhìn thấy chính xác bước nào bỏ vị trí thời gian. Sau đó mới giải thích trọng số và lọc từ hiếm như cách chuẩn bị bảng cho bộ học.

### Lời trình bày gợi ý

> Một clip được đổi thành bảng có một ô cho mỗi loại graphlet. Các ô ghi số lần xuất hiện. Bảng này dễ so giữa các clip nhưng không nói từng mẫu xuất hiện ở đầu hay cuối. Vì vậy các nhánh sau thử bổ sung vị trí hoặc giữ chuỗi bảng nhỏ.

### Nếu cô hỏi tiếp

**Vì sao trọng số phải học từ bốn ngày train khi chấm ngày thứ năm?**

Vì độ phổ biến của từng graphword là thông tin rút từ dữ liệu. Nếu dùng ngày test để tính trước, quá trình chuẩn bị đã nhìn thấy ngày cần đánh giá. Ngày mới phải được xử lý bằng từ vựng và trọng số đã cố định từ phần học.

### Chi tiết và số liệu để đối chiếu

Histogram là vector số đếm. Nếu ba loại graphlet xuất hiện lần lượt ba, một và hai lần thì clip có vector minh họa [3,1,2]. Các số này chỉ phục vụ tính tay. Trong pipeline nguồn, từ xuất hiện ở ít hơn sáu clip bị lọc. Với LSA hoặc V7, trọng số là log(1+c) nhân log(N/df), rồi chuẩn hóa L2 ở V7. N và df lấy từ train trong phép tách ngày. Graphlet vẫn mang thời gian cục bộ. Khi cộng tất cả lần xuất hiện vào histogram toàn clip, vị trí đầu, giữa, cuối và tổ chức giữa các lần xuất hiện không còn tường minh. Đây là lý do thử thêm biểu diễn theo pha hoặc chuỗi cửa sổ.

**Căn cứ:** D PDF 99-107, CL.


## Slide 19. V-measure đo chất lượng phân nhóm

**Ôn trước:** mục A12-A13.

### Ý cần hiểu

Dùng hai tình huống cực đoan: mỗi clip là một cụm thì các cụm rất thuần nhưng cùng hoạt động bị xé nhỏ; mọi clip vào một cụm thì không xé nhỏ nhưng trộn tất cả nhãn. V cân bằng hai yêu cầu nên không bị đánh lừa dễ dàng bởi chỉ một phía.

### Lời trình bày gợi ý

> V-measure chấm xem các nhóm có vừa thuần vừa gom đủ các clip cùng nhãn hay không. Nó không yêu cầu cụm số 0 phải được đặt tên trước. Ví dụ độ thuần 0,8 và độ đầy đủ 0,6 cho V khoảng 0,686. V càng cao càng phù hợp phân hoạch tham chiếu theo chỉ số này.

### Nếu cô hỏi tiếp

**V=0,71 có nghĩa nhận dạng đúng 71% clip không?**

Không. V là trung bình điều hòa của hai đại lượng dựa trên entropy. Để tính tỷ lệ đúng tên lớp phải định nghĩa cách ánh xạ cụm sang lớp và một phép chấm khác. Đổi số thứ tự cụm không đổi V.

### Chi tiết và số liệu để đối chiếu

Gọi Y là nhãn tham chiếu và Z là cụm mô hình. Homogeneity h bằng 1 trừ entropy còn lại của Y khi biết Z, chia entropy ban đầu của Y. Completeness c đổi vai trò Y và Z. V là trung bình điều hòa của h và c. Với h bằng 0,8 và c bằng 0,6, ví dụ có V xấp xỉ 0,686. Mỗi clip thành một cụm thường làm h cao và c thấp. Gộp mọi clip vào một cụm thường làm c cao và h thấp. V bằng 0,71 là điểm phân hoạch, không phải 71 phần trăm clip nhận dạng đúng. Tên hay số thứ tự cụm không ảnh hưởng phép chấm. Các trường hợp entropy bằng 0 được thư viện xử lý theo quy ước định nghĩa.

**Căn cứ:** D PDF 149-155, CL.


## Slide 20. V toàn tập và V tách ngày khác giao thức

**Ôn trước:** mục A13, A16.

### Ý cần hiểu

Hình năm ô ngày ở A13 là điều cần nhớ. Toàn tập đo cấu trúc trong dữ liệu đã học; giữ riêng ngày đo xử lý một ngày không dùng để fit ở lượt đó. Ngoài bộ học, phải xem cách gán clip mới vào cụm. Trong giao thức này LDA và V7 dùng năm hàng xóm, nên kết quả bao gồm cả cơ chế gán ấy.

### Lời trình bày gợi ý

> Em báo riêng hai cột. Một cột học và chấm cấu trúc trên toàn tập. Cột còn lại học bốn ngày rồi xử lý ngày thứ năm, lặp đủ năm lượt. Các mã cụm giữa các lượt không có cùng danh tính nên em chấm từng ngày rồi lấy trung bình, không nối mã cụm tùy ý.

### Nếu cô hỏi tiếp

**Có thể gọi đây là kiểm tra người mới hoặc bếp mới không?**

Chưa. Đây là ngày giữ riêng trong cùng Leeds Kitchen. Dữ liệu, bối cảnh và quá trình phát triển vẫn có nhiều điểm chung. Em chỉ khẳng định đúng điều kiện giữ riêng ngày và công bố cơ chế chuyển cụm.

### Chi tiết và số liệu để đối chiếu

V toàn tập chấm phân hoạch được học từ toàn bộ 493 clip. V tách ngày học bốn ngày, giữ riêng ngày thứ năm và lặp đủ năm fold. Mỗi seed có năm giá trị V của năm ngày. Lấy trung bình đều các ngày rồi trung bình năm seed. Không gộp mã cụm của năm mô hình thành một phân hoạch vì các mã không có danh tính chung. Trong giao thức hiện tại, LDA và V7 chuyển cụm sang clip mới bằng bộ gán 5 láng giềng trên histogram đã cố định trọng số train. Đây không phải suy luận posterior LDA hoặc Nyström thuần gốc. K-medoids gán theo medoid train gần nhất. Toàn bộ lượt ghi hình nằm về một phía của phép chia. Hai cột trả lời hai mục tiêu khác nhau nên không lấy hiệu trực tiếp để kết luận nguyên nhân.

**Căn cứ:** CL, AD.


## Slide 21. Brier chấm xác suất vùng tương lai

**Ôn trước:** mục A15.

### Ý cần hiểu

Vẽ dự đoán ba ô và vector vùng thật như A15, rồi bình phương ba sai số. Đây là phép đo xác suất, không phải đo phân cụm. Khi tương lai có nhiều bước, phải trung bình lỗi từng đích thực; bảng tần suất tương lai chỉ là cách viết gọn công thức, không thay được phần hằng số.

### Lời trình bày gợi ý

> V8 dự báo xác suất ở các vùng tương tác. Em dùng Brier để chấm: dự đoán càng lệch vùng thật càng bị phạt theo bình phương. Ví dụ [0,7;0,2;0,1] khi vùng thứ nhất xảy ra có điểm 0,14. Ở bài toán này thấp hơn tốt hơn.

### Nếu cô hỏi tiếp

**Nếu dự đoán đúng bảng tỷ lệ vùng tương lai thì Brier có bằng 0 không?**

Không nhất thiết. Nếu tương lai chia đều hai vùng, dự đoán [0,5;0,5] cho Brier trung bình 0,5. Nó bằng bảng tỷ lệ nhưng mỗi bước thật vẫn chỉ ở một vùng. Đây là lý do phải giữ công thức tổng p bình phương trừ hai lần p nhân y cộng 1.

### Chi tiết và số liệu để đối chiếu

V8 dự báo một phân phối xác suất p trên 15 vùng hình học. Với mỗi bước tương lai, nhãn đích là one-hot, nghĩa là vùng thật nhận 1 và vùng khác nhận 0. Brier là tổng bình phương sai số theo vùng. Trung bình qua các bước tương lai cho công thức tổng p bình phương trừ hai lần tích p với tần suất đích y, cộng 1. y ở đây là phân phối tần suất tương lai. Không thay công thức bằng khoảng cách bình phương giữa p và histogram y vì phần hằng số sẽ khác. Code chấm trung bình các cửa sổ trong từng lượt ghi hình, sau đó trung bình các lượt. none là một vùng hợp lệ. unknown được loại riêng. Brier thấp không tự bảo đảm quyết định chọn vật thể có accuracy cao.

**Căn cứ:** V8.


## Slide 22. V1 và V2 chưa xác nhận lợi ích trọng số

**Ôn trước:** mục A9, A13, A16.

### Ý cần hiểu

Giả thuyết ban đầu: dữ liệu khớp kém tin cậy hoặc một nhóm mẫu quá áp đảo có thể làm lệch phân nhóm. Trọng số và cân bằng là cách thử giả thuyết đó. Đồng thuận kết hợp nhiều lần chạy. Nhưng tín hiệu ở lượt thăm dò phải chịu kiểm tra bằng các khởi tạo khác, không được chọn mãi nhóm seed tốt.

### Lời trình bày gợi ý

> V1 thử giảm ảnh hưởng của quan sát ít tin cậy và cân bằng các nhóm mẫu. Có nhánh thăm dò nhìn tốt nên V2 kiểm tra lại trên các nhóm khởi tạo mới. Kết quả xác nhận không giữ được lợi ích, vì vậy em không chọn nhánh đó làm cải tiến đã chứng minh.

### Nếu cô hỏi tiếp

**V2 dùng seed mới có phải dữ liệu kiểm tra mới không?**

Không. Seed mới thay ngẫu nhiên của thuật toán trên Leeds cũ. Nó giúp kiểm tra độ ổn định theo khởi tạo, nhưng chưa thay thế ngày mới hoặc bộ dữ liệu mới. Điểm trung bình chênh âm và ba trên bốn nhóm giảm không ủng hộ kết luận tăng.

### Chi tiết và số liệu để đối chiếu

V1 thử trọng số tin cậy từ khớp và xương, cân bằng các nhóm graphlet, rồi đồng thuận nhiều lần LDA. Cấu hình chính kết hợp trọng số và cân bằng cho trung bình V 0,58716, thấp hơn nguồn 0,61334 trên cùng 493 clip và các seed 0 đến 9. Nhánh chỉ trọng số có tín hiệu tốt ở kết quả đồng thuận thăm dò. V2 giữ nhánh đó và kiểm tra bốn nhóm seed mới từ 10 đến 49. Chênh lệch trung bình so với đồng thuận nguồn là âm 0,01419. Ba trong bốn nhóm giảm điểm. Tín hiệu ban đầu không được xác nhận. Các seed mới vẫn sử dụng dữ liệu Leeds cũ. Kết luận này nói về cấu hình đã thử, không phủ định mọi phương pháp trọng số tin cậy.

**Căn cứ:** V1, V2.


## Slide 23. V3 thêm chủ đề nền làm giảm điểm

**Ôn trước:** mục A11, A16.

### Ý cần hiểu

Ý tưởng nền là tách các mẫu rất phổ biến, chẳng hạn quan hệ xa và khoảng cách không đổi, khỏi các chủ đề hoạt động. Điều phải kiểm tra là tách như vậy có giúp gom hoạt động hơn không. Một mẫu “tĩnh” vẫn có thể nói điều gì đó về vật thể liên quan nên không tự là phần thừa.

### Lời trình bày gợi ý

> V3 thêm một chủ đề nền để hấp thụ các quan hệ thường gặp. Mô hình đúng là học ra nhiều mẫu có tính tĩnh, nhưng chất lượng phân nhóm lại giảm so với đối chứng. Em chưa có thí nghiệm cô lập đủ để khẳng định một nguyên nhân duy nhất của mức giảm.

### Nếu cô hỏi tiếp

**Học được nền có chứng minh nền vô ích cho hoạt động không?**

Không. “Mô hình đưa vào nền” chỉ mô tả cách phân bổ của mô hình. Danh tính vật thể hoặc cấu trúc tĩnh vẫn có thể phân biệt hoạt động. Muốn nói bỏ nền có lợi cần điểm và đối chứng phù hợp, mà cấu hình này chưa cho thấy.

### Chi tiết và số liệu để đối chiếu

V3 đặt giả thuyết rằng những quan hệ tĩnh phổ biến có thể che tín hiệu hoạt động. Mô hình thêm một chủ đề nền và 11 chủ đề hoạt động. Prior nền được tạo từ tần suất và độ phổ biến từ trong corpus. Cấu hình chính đạt 0,55675. Đối chứng cùng engine với 11 chủ đề đạt 0,62236. Đối chứng nền đều cũng cao hơn cấu hình chính. Các graphword nổi bật của nền phần lớn chứa Away và QTC 0,0. Điều này xác nhận mô hình có học phần quan hệ tĩnh thường gặp. Nó chưa chứng minh quan hệ đó vô ích. Danh tính vật thể vẫn có thể chứa thông tin hoạt động. Nguyên nhân chính của việc giảm điểm chưa được cô lập bằng thực nghiệm.

**Căn cứ:** V3.


## Slide 24. V4 bổ sung bốn pha thời gian

**Ôn trước:** mục A8, A11, A14.

### Ý cần hiểu

V4 là lần thử giữ vị trí của graphlet trong bốn phần clip. Một graphword trước đây có một ô giờ được phân theo vị trí thời gian. Thêm ô làm đổi số chiều và cách đặt tham số; vì vậy phải kiểm soát tổng số đếm và tổng ảnh hưởng tiên nghiệm, không chỉ nói đã thêm thứ tự.

### Lời trình bày gợi ý

> V4 thử nói cho mô hình biết mẫu xuất hiện ở phần nào trong bốn phần clip. Điểm trung bình có tăng nhẹ nhưng khoảng bất định của chênh lệch còn chứa 0. Vì thế em xem đây là tín hiệu thăm dò, chưa phải cải tiến được xác nhận.

### Nếu cô hỏi tiếp

**Kết quả tăng hơn 0 có đủ để nói thành công không?**

Chưa theo tiêu chí đã đặt. Cần xem độ ổn định của chênh lệch và đối chứng. V4 cũng cho thấy thông tin thời gian đã được xét trước nhánh ba phần; không nên kể ba phần là lần đầu dự án có thời gian.

### Chi tiết và số liệu để đối chiếu

V4 giữ graphlet nguồn và bổ sung vị trí xuất hiện trong bốn phần của clip. Một phần thông tin tĩnh vẫn được giữ. Phép phân bổ số đếm nguyên bảo toàn tổng token và lề từng graphword. V4 cũng điều chỉnh eta để giữ tổng khối lượng prior khi từ vựng mở rộng. Cấu hình chính đạt 0,61785, đối chứng nguồn đạt 0,61246 và bản xáo đạt 0,60346. Mức tăng trung bình so với nguồn là khoảng 0,00540. Khoảng bất định của chênh lệch chứa 0, tiêu chí cải tiến không đạt. Nhánh thời gian đã xuất hiện từ V4. Kết quả ba phần ở giai đoạn sau là một thiết kế và bộ học khác, không phải lần đầu dự án xét thời gian.

**Căn cứ:** V4.


## Slide 25. V5 kiểm tra lại đồng thuận theo pha

**Ôn trước:** mục A13-A14, A16.

### Ý cần hiểu

V5 hỏi tín hiệu đồng thuận theo pha có giữ khi đổi nhóm khởi tạo không. Cần đọc cả bản nguồn, bản thời gian thật và bản xáo. Xáo có thể làm đổi đồng thời nhiều thuộc tính, nên đây là kiểm tra hữu ích nhưng chưa phải phép cô lập hoàn hảo duy nhất yếu tố thứ tự.

### Lời trình bày gợi ý

> Sau tín hiệu ban đầu, V5 giữ thiết kế để kiểm tra trên bốn nhóm khởi tạo mới. Bản thời gian có trung bình nhỉnh hơn nhưng các khoảng chênh với nguồn và với bản xáo vẫn chứa 0. Các tiêu chí tăng đặt trước chưa đạt, nên kết luận vẫn là chưa xác nhận lợi ích.

### Nếu cô hỏi tiếp

**Nếu một nhóm seed rất tốt thì có lấy nhóm đó báo cáo không?**

Có thể trình bày dao động, nhưng không dùng riêng nhóm tốt để thay kết luận trên giao thức đã khóa. Việc chọn lại sau khi xem kết quả làm câu hỏi xác nhận ban đầu bị thay đổi.

### Chi tiết và số liệu để đối chiếu

Đồng thuận trên seed phát triển của V4 có điểm tăng. V5 khóa cách biểu diễn và kiểm tra bốn nhóm seed mới, mỗi nhóm gồm mười lần LDA cho từng phương pháp. Điểm trung bình đồng thuận nguồn là 0,64047, bản thời gian thật là 0,64749 và bản xáo là 0,64230. Chênh so với nguồn chỉ khoảng 0,00702. Các khoảng bất định so với nguồn và so với xáo đều chứa 0. Vì vậy sáu tiêu chí tăng điểm đặt trước đều không đạt. Không chọn riêng nhóm seed tốt để thay kết luận. Xáo pha ở nhánh này đồng thời làm đổi liên hệ vị trí, thời lượng và cách làm tròn token. Đây là đối chứng có giới hạn, không phải phép chứng minh nhân quả thuần túy về thứ tự.

**Căn cứ:** V5.


## Slide 26. V6 hợp nhất đồ thị chưa hơn nhánh đơn

**Ôn trước:** mục A11-A12, A16.

### Ý cần hiểu

V6 có hai cách đo giống nhau: qua bảng graphword và qua hỗn hợp chủ đề LDA. Trộn hai đồ thị là giả thuyết chúng bổ sung nhau. Phải so với từng nhánh riêng. Nếu một nhánh riêng mạnh hơn bản trộn, không được lấy việc bản trộn hơn một đối chứng yếu để nhận việc hợp nhất có ích.

### Lời trình bày gợi ý

> V6 thử hợp nhất hai nguồn giống nhau giữa các clip. Bản hợp nhất nhỉnh hơn đối chứng đồng thuận một ít, nhưng nhánh chỉ dùng graphword còn tốt hơn. Vì vậy phần hợp nhất chưa chứng minh đóng góp. Tín hiệu từ nhánh riêng đó dẫn tới V7.

### Nếu cô hỏi tiếp

**V7 có phải được chọn trước khi xem V6 không?**

Không. Đây là hướng chọn sau khi quan sát nhánh bỏ bớt thành phần của V6 và được công khai. Việc kiểm tra tiếp là cần thiết, nhưng không làm V6 trở thành thí nghiệm hợp nhất thành công.

### Chi tiết và số liệu để đối chiếu

V6 xây một đồ thị từ graphword và một đồ thị từ phân phối topic LDA đã đồng thuận. Cấu hình chính trộn hai đồ thị với trọng số bằng nhau rồi phân cụm phổ. Nó đạt 0,66325, cao hơn đồng thuận nguồn 0,65789 một mức nhỏ. Nhánh chỉ dùng đồ thị graphword đạt 0,69794. Phần hợp nhất thấp hơn nhánh đơn khoảng 0,03469 và không đạt tiêu chí. Từ tín hiệu của ablation này, V7 chọn đồ thị graphword với các tham số giữ nguyên để kiểm tra tiếp. Đây là lựa chọn sau khi quan sát kết quả V6 và được công khai. Nó không biến V6 thành một thí nghiệm thành công. Dữ liệu vẫn là bộ đã khảo sát.

**Căn cứ:** V6.


## Slide 27. V7 thay bước phân nhóm graphlet

**Ôn trước:** mục A9, A12.

### Ý cần hiểu

Vẽ mỗi clip là một chấm và nối với những chấm gần. Các nhóm có thể hiện rõ trên mạng kết nối hơn trong bảng số ban đầu. Đó là trực giác V7. Tuy nhiên graphlet vẫn của nguồn; thay đổi chính ở bước phân nhóm. Phân cụm phổ và điều chỉnh thang khoảng cách là phương pháp đã có.

### Lời trình bày gợi ý

> V7 giữ cách mô tả clip bằng graphlet, rồi dựng mạng các clip tương tự để phân nhóm. Cạnh mạnh nối các clip gần nhau. Nhánh lịch sử và nhánh V7-2017 khác quy tắc gán cuối cùng, nên em giữ tên cấu hình và kết quả riêng.

### Nếu cô hỏi tiếp

**Với 493 clip thì số hàng xóm 23 từ đâu?**

Quy tắc đang dùng là lấy căn bậc hai số clip train rồi làm tròn lên. Căn 493 khoảng 22,2 nên chọn 23. Khi giữ riêng ngày, số train thay đổi và quy tắc phải tính trên train, không cố dùng số toàn tập.

### Chi tiết và số liệu để đối chiếu

V7 giữ graphlet nguồn và đổi bộ phân nhóm. Mỗi clip trở thành một nút trong đồ thị láng giềng. Số láng giềng là ceil căn bậc hai số clip train, nên với 493 clip là 23. Trọng số cạnh dùng khoảng cách giữa hai vector, chia theo thang khoảng cách cục bộ của hai nút. Ma trận kề đối xứng lấy hợp hai danh sách láng giềng. Phân cụm phổ sử dụng các vector riêng của Laplacian chuẩn hóa rồi gán cụm. V7 lịch sử dùng cluster_qr và đạt 0,69794. V7-2017 dùng bước gán k-means phù hợp khung kỹ thuật cổ điển đã chọn. Phân cụm phổ và local scaling là các thành phần đã có. Dự án không nhận phát minh thuật toán phân cụm mới.

**Căn cứ:** V7, CL.


## Slide 28. V7 cải thiện so với LDA trong phép so tương ứng

**Ôn trước:** mục A12-A13.

### Ý cần hiểu

Có hai phép so trong slide: V7 lịch sử với các nhóm đồng thuận LDA, và bảng giao thức mới với V7-2017. Không lấy điểm tốt của cấu hình thứ nhất gắn cho cấu hình thứ hai. Kết quả thang khoảng cách toàn cục còn tốt cho thấy cơ chế thang cục bộ chưa được cô lập là lý do tạo lợi ích.

### Lời trình bày gợi ý

> V7 có bằng chứng tăng so với LDA trong phép so tương ứng. Tuy nhiên kết quả còn phụ thuộc cấu hình: một nhánh dùng thang toàn cục cũng đạt điểm tốt. Em công bố riêng V7 lịch sử và V7-2017, đồng thời không dùng mốc PCA tách ngày thiếu khả năng kiểm chứng làm căn cứ chính.

### Nếu cô hỏi tiếp

**Có thể kết luận local scaling là đóng góp chính không?**

Chưa. Đối chứng bandwidth toàn cục đạt 0,70489, cao hơn 0,69794 của nhánh lịch sử. Dữ liệu hiện có ủng hộ hiệu quả của toàn cấu hình ở phép so đó, chưa xác nhận tính cần thiết của một thành phần.

### Chi tiết và số liệu để đối chiếu

V7 lịch sử so với bốn nhóm đồng thuận LDA mới cho trung bình nguồn 0,62514 và V7 là 0,69794. Khoảng chênh theo nhóm nằm phía dương trong giao thức đó. Đối chứng dùng bandwidth toàn cục còn đạt 0,70489, nên local scaling chưa được chứng minh là cần thiết. Trong bảng mới dùng seed 501 đến 505, V7-2017 đạt 0,68112 trên toàn tập. PCA32 đạt 0,68519 ở cùng bảng toàn tập và chạy lại trong lần chuẩn bị báo cáo đã khớp. Em không ghép điểm của V7 cũ và V7-2017 như cùng một thuật toán. Mốc PCA tách ngày trong bảng lịch sử thiếu script kiểm tra đã bị dọn. Nó được ghi riêng trong hướng dẫn và không làm căn cứ chính của kết luận tách ngày.

**Căn cứ:** V7, AD, CHECK.


## Slide 29. V8 chuyển sang dự báo vùng tương lai

**Ôn trước:** mục A15-A16.

### Ý cần hiểu

Đây là điểm đổi câu hỏi trong câu chuyện. Không còn nhìn cả clip để xếp nhóm mà đứng ở một điểm cắt, dùng phần trước để đoán phần sau. Những cửa sổ không đủ tương lai phải được xử lý cùng quy tắc cho mọi phương pháp; nếu không, mỗi phương pháp có thể bị chấm trên tập dễ khó khác nhau.

### Lời trình bày gợi ý

> V8 chuyển sang dự báo: từ 16 bước đã thấy, mô hình dự đoán phân phối vùng tương tác trong 16 bước tiếp. Em chia các ngày theo phát triển, chọn đối chứng và đánh giá, rồi dự báo trước khi học thêm từ từng lượt đến sau. Đây là đánh giá hồi cứu trên dữ liệu Leeds.

### Nếu cô hỏi tiếp

**Ngày 07/04 ở đây là thời điểm nào, có phải sau báo cáo không?**

Đó là ngày trong dữ liệu Leeds năm 2016, còn báo cáo chuẩn bị tháng 10/2026. “Dự báo” ở đây nói về thứ tự dữ liệu được cho phép dùng trong phép đánh giá, chưa phải triển khai robot ngoài đời vào ngày tương lai.

### Chi tiết và số liệu để đối chiếu

V8 giải một mục tiêu khác với phân cụm clip. Tại mỗi điểm cắt, mô hình dùng lịch sử 16 bước, stride 8, để dự báo phân phối các vùng tương tác trong 16 bước sau. Mục tiêu chính có 2.397 cửa sổ từ 147 clip và 81 lượt ghi hình. Các phương pháp dùng cùng mặt nạ đủ chân trời. Ngày 05/04 dùng phát triển, ngày 06/04 dùng chọn đối chứng. Các ngày 07, 08 và 11/04 dùng đánh giá dự báo trước khi học từng lượt. Anchor và audit được tách khỏi train theo lượt ghi hình. Các ngày đó là năm 2016 trong bộ Leeds. Việc chuẩn bị báo cáo diễn ra tháng 10/2026. Timestamp bất thường khiến chân trời được diễn giải bằng bước quan sát.

**Căn cứ:** V8.


## Slide 30. V8 thử cập nhật và tách trạng thái

**Ôn trước:** mục A12, A15.

### Ý cần hiểu

Hình dung một trạng thái đang gom hai kiểu quá khứ khác nhau nên dự báo chưa tốt. V8 thử tách các quan sát của trạng thái thành hai nhóm. Nhưng thêm nhóm cũng có thể chỉ làm mô hình phức tạp hơn, nên ứng viên phải dự báo song song rồi được cổng duyệt kiểm tra.

### Lời trình bày gợi ý

> V8 cho phép cập nhật và thử tách trạng thái có lỗi cao, nhưng không nhận ngay mọi ứng viên. Mô hình mới phải cải thiện dự báo trên những lượt tiếp theo và không làm hỏng quá mức các quan sát mốc. Số lần được duyệt mô tả thao tác cập nhật, chưa phải số hành vi mới phát hiện.

### Nếu cô hỏi tiếp

**23 lần tách có nghĩa tìm được 23 hoạt động mới không?**

Không. Đây là tổng số thao tác tách qua năm seed. Để gọi là hoạt động mới cần kiểm tra cấu trúc và ý nghĩa ngoài đời. Kết quả bỏ guard giống bản đầy đủ trong đợt này cũng có nghĩa guard chưa tạo khác biệt quan sát được ở phép so đó.

### Chi tiết và số liệu để đối chiếu

Biểu diễn V8 dùng QSR và PCA32 cùng lõi Gamma-GWR có ngữ cảnh. Sau mỗi năm lượt đủ điều kiện, hệ có thể tạo một ứng viên cập nhật. Trạng thái có lỗi cao và đủ dữ liệu được thử tách bằng k-means hai nhóm trên ngữ cảnh đã quan sát. Mỗi nhánh cần đủ mẫu. Ứng viên và mô hình hiện hành dự báo song song trên năm lượt tiếp theo. Cổng duyệt yêu cầu Brier giảm ít nhất 0,005 và lỗi anchor tăng không quá 0,01. Có 33 cập nhật được duyệt, trong đó 23 lần có tách trạng thái, cộng trên năm seed. Đây là số lần cập nhật, không phải 23 loại hành vi mới. Bản bỏ guard cho kết quả giống bản đầy đủ trong đợt này vì guard không loại thêm ứng viên.

**Căn cứ:** V8.


## Slide 31. V8 chưa vượt các đối chứng chính

**Ôn trước:** mục A13, A15.

### Ý cần hiểu

Đọc bảng theo câu hỏi “tách trạng thái đem lại gì?”. So toàn hệ với cố định cho biết cập nhật chung có giúp; so với chỉ cập nhật đầu ra và không tách mới sát câu hỏi về tách. Brier phải đọc theo chiều thấp hơn tốt hơn. Không trộn nó với bảng V-measure.

### Lời trình bày gợi ý

> V8 đầy đủ giảm Brier so với giữ cố định khoảng 2,19%, thấp hơn mục tiêu 5% đã chốt. Nó còn kém nhánh chỉ cập nhật bộ đọc ra và nhánh không tách. Vì vậy em chưa có bằng chứng phần tách trạng thái đem lại giá trị bổ sung trong thiết kế này.

### Nếu cô hỏi tiếp

**Tính 2,19% như thế nào?**

Lấy (0,36702-0,35899)/0,36702 × 100, xấp xỉ 2,19%. Đây là giảm tương đối của điểm lỗi so với đối chứng cố định. Giảm tuyệt đối là khoảng 0,00803, và cả hai đều khác phần trăm nhận dạng đúng.

### Chi tiết và số liệu để đối chiếu

Brier thấp hơn tốt hơn. V8 đầy đủ đạt 0,35899. V8 cố định là 0,36702, nên cải thiện tương đối khoảng 2,19 phần trăm, dưới mục tiêu 5 phần trăm đã khóa. V7 học lại đạt 0,33989 và chỉ cập nhật decoder đạt 0,35079. V8 không tách đạt 0,35820. Như vậy việc tách trạng thái chưa thể hiện giá trị bổ sung so với các ablation phù hợp. V7 học lại có ngân sách lịch sử khác V8, nên em dùng thêm decoder-only và no-split để phân tích cơ chế. Online LDA là một đối chứng thích nghi có kết quả 0,34455 trong cùng bài toán Brier. Không chuyển các điểm Brier này sang V-measure hoặc tỷ lệ chính xác. Kết luận V8 chưa đạt giữ nguyên theo thiết kế đã khóa.

**Căn cứ:** V8.


## Slide 32. Ba đoạn giữ vị trí đầu giữa cuối

**Ôn trước:** mục A8-A9, A14.

### Ý cần hiểu

Một graphlet nằm ở giây tương đối đầu clip được đếm vào phần đầu, còn xuất hiện ở cuối vào phần cuối. Từng lần xuất hiện được gán theo trung điểm. Tổng ba phần phải khôi phục bảng nguồn, nhờ đó kiểm tra ta chỉ thêm thông tin vị trí chứ không tự tạo thêm tổng số mẫu.

### Lời trình bày gợi ý

> Cách ba phần chia đều độ dài clip rồi đếm graphlet riêng ở đầu, giữa và cuối. Ta nối ba bảng để mô hình phân biệt cùng một mẫu nhưng ở vị trí khác. Vì cần biết độ dài toàn clip, đây là phân tích đoạn đã hoàn thành; ba phần chưa có tên giai đoạn hành động.

### Nếu cô hỏi tiếp

**Có gọi ba phần là chuẩn bị, thực hiện, kết thúc được không?**

Chưa. Đó là cách chia theo tỷ lệ thời gian. Một thao tác có thể kéo qua ranh giới hoặc hoàn tất ngay phần đầu. Cần nhãn ranh giới hoặc quan sát bổ sung mới xác nhận được ý nghĩa giai đoạn.

### Chi tiết và số liệu để đối chiếu

Cách chia ba phần dùng toàn bộ độ dài clip T. Với graphlet xuất hiện từ s đến e, lấy trung điểm (s+e)/2 và chia cho T/3 để xác định phần 0, 1 hoặc 2. Mỗi lần xuất hiện chỉ vào một phần. Nối ba histogram theo đúng vị trí và áp dụng TF-IDF, phân cụm phổ. Tổng ba histogram phải khôi phục histogram nguồn. Đây là phép chia hình học theo thời gian tương đối. Chưa có nhãn giai đoạn để xác nhận ba phần là chuẩn bị, thao tác và thu hồi. Cách làm cần biết độ dài clip, nên thuộc phân tích offline. Trong đợt chuẩn bị này em tái tạo histogram từ interval cache còn có và chạy lại đủ sáu phép chia, năm seed. Hai điểm báo cáo khớp kết quả đã lưu.

**Căn cứ:** AD, CHECK.


## Slide 33. Ba đoạn nổi bật trên toàn tập

**Ôn trước:** mục A13-A14.

### Ý cần hiểu

Một điểm tốt trên toàn tập cho biết thêm vị trí có thể tạo cấu trúc nhóm phù hợp trong dữ liệu đã quan sát. Cột ngày giữ riêng mới kiểm tra mục tiêu khác. Khi đọc hai cột, nhớ các phương pháp còn có cơ chế gán clip mới khác nhau; chưa cô lập nguyên nhân mức chênh.

### Lời trình bày gợi ý

> Ba phần đạt V toàn tập 0,71271, cao hơn V7-2017 trong bảng này. Nhưng khi giữ riêng ngày, ba phần đạt 0,59030, còn histogram với medoids đạt 0,65796. Vì vậy tín hiệu toàn tập chưa chuyển thành ưu thế ở phép kiểm tra ngày giữ riêng.

### Nếu cô hỏi tiếp

**Có chắc điểm giảm là do chia sai ranh giới không?**

Chưa. Còn có độ thưa đặc trưng, từ vựng không phủ ngày mới, khác biệt giữa ngày và cơ chế chuyển cụm. Muốn kết luận nguyên nhân phải thiết kế đối chứng giữ các phần khác cố định, không quy hết cho một yếu tố từ hai cột này.

### Chi tiết và số liệu để đối chiếu

Trong cùng giao thức chấm, ba đoạn với spectral đạt V toàn tập 0,71271. V7-2017 đạt 0,68112. Khi giữ riêng ngày, ba đoạn đạt 0,59030 và V7-2017 đạt 0,58671. Histogram với k-medoids đạt 0,65796 ở cột tách ngày. Các cột được tính bằng cách khác nhau đã giải thích. Không thể lấy mức giảm giữa hai cột rồi quy hết cho ranh giới chia đoạn. Chẩn đoán cũ ghi nhận đặc trưng theo pha thưa hơn và độ phủ từ vựng test thấp hơn. Nó còn có ảnh hưởng khác biệt dữ liệu giữa ngày và cơ chế chuyển cụm. Chưa có thí nghiệm cô lập đầy đủ từng nguyên nhân. Điểm 0,71271 là kết quả của bản ba phần, ARI tương ứng là 0,51038.

**Căn cứ:** CL, AD, CHECK.


## Slide 34. DTW ghép chuỗi có tốc độ khác nhau

**Ôn trước:** mục A9, A12, A14.

### Ý cần hiểu

Dùng ví dụ một người giữ tay gần cốc lâu hơn để hiểu vì sao căn từng bước một có thể đánh giá quá khác. DTW cho phép căn một trạng thái dài bên này với vài trạng thái bên kia, nhưng vẫn theo thứ tự. Chi phí cặp đo độ khác của vector; đường đi ghép các quyết định cục bộ thành cách căn toàn chuỗi.

### Lời trình bày gợi ý

> DTW giúp so hai chuỗi khi tốc độ thực hiện khác nhau. Nó tìm cách ghép các vị trí theo thứ tự với tổng chi phí thấp. Trong cấu hình graphlet cửa sổ 8, kết quả chưa vượt đối chứng histogram với medoids, nên việc giữ chuỗi bằng DTW chưa đủ tạo ưu thế ở đây.

### Nếu cô hỏi tiếp

**DTW tự biết đâu là hành động “cầm cốc” không?**

Không. Nó chỉ tìm cách căn tối ưu theo biểu diễn, chi phí và ràng buộc đường đi. Nếu đặc trưng không tách được hành động hoặc chi phí chưa phù hợp, căn tốt theo toán không đảm bảo hiểu đúng ngữ nghĩa.

### Chi tiết và số liệu để đối chiếu

DTW so các phần tử hai chuỗi bằng một ma trận chi phí cục bộ. Với graphlet, chi phí là một trừ cosine của hai vector. Quy hoạch động chọn đường đi tổng chi phí thấp nhất với ba bước: chéo, dọc hoặc ngang. Code hiện tại chia tổng tối ưu cho n cộng m. Đây không phải chia theo độ dài đường đi tối ưu và cũng không có mô hình thời lượng riêng. Nhánh chuỗi cổ điển đã thử 270 lượt. Skeleton trực tiếp có V toàn tập 0,32284. Thêm khoảng cách đến vật thể đạt 0,54195. Chuỗi graphlet cửa sổ 8 với DTW đạt 0,58487 toàn tập và 0,60033 tách ngày. Chưa vượt histogram với k-medoids. Các giá trị này thuộc cấu hình đã thử.

**Căn cứ:** CL.


## Slide 35. Phân đoạn thích nghi chọn số đoạn riêng

**Ôn trước:** mục A9, A12, A14.

### Ý cần hiểu

Thay vì cắt đúng một phần ba và hai phần ba, xem vùng nào của dữ liệu thay đổi rõ để đặt ranh giới. Nhưng nếu cho cắt miễn phí, mọi cửa sổ riêng sẽ rất ổn định. Mức phạt buộc máy cân bằng độ đồng nhất bên trong với số lượng đoạn. Các đoạn là kết quả theo biểu diễn, chưa phải nhãn động tác.

### Lời trình bày gợi ý

> Phân đoạn thích nghi chọn ranh giới riêng cho mỗi clip. Nó giảm sự khác nhau bên trong từng đoạn nhưng phải trả một mức phạt nếu tạo thêm đoạn. Sau khi chia, em so chuỗi đoạn bằng DTW và phân nhóm bằng medoids. Cấu hình chính cho số đoạn rất khác nhau giữa các clip.

### Nếu cô hỏi tiếp

**Vì sao cần phạt thêm đoạn?**

Vì nếu chỉ tối thiểu hóa độ phân tán trong đoạn, cắt thành rất nhiều đoạn ngắn thường làm lỗi giảm một cách tầm thường. Mức phạt kiểm soát đánh đổi đó. Trung vị 6 đoạn không có nghĩa mọi hoạt động thật có sáu giai đoạn.

### Chi tiết và số liệu để đối chiếu

Nhánh thích nghi tạo histogram cho các cửa sổ bốn bước. Mỗi lần graphlet đóng góp khối lượng theo tỷ lệ chồng lấn với từng cửa sổ, nên tổng khối lượng được bảo toàn. Sau TF-IDF, quy hoạch động tìm các ranh giới để giảm tổng độ phân tán trong đoạn và phạt thêm đoạn. Mức phạt lấy thang biến động từ train nhân log độ dài chuỗi cửa sổ. Mỗi đoạn thường cần ít nhất hai cửa sổ cơ sở, trừ clip ngắn. Đây là DP chính xác, không dùng cắt tỉa PELT. Trong cấu hình chính toàn tập, số đoạn dao động từ 1 đến 56 và trung vị là 6. Những đoạn này ổn định theo biểu diễn. Chúng chưa có tên hành động ngữ nghĩa. Sau chia đoạn, DTW so chuỗi và k-medoids phân nhóm.

**Căn cứ:** AD.


## Slide 36. Chia thích nghi chưa đạt tiêu chí cải tiến

**Ôn trước:** mục A13-A14.

### Ý cần hiểu

Phép so sát nhất cho ranh giới là thích nghi với chia đều cùng số đoạn của mỗi clip. Kết quả trung bình chỉ là một phần; cần đọc cả khoảng chênh. Sau đó nhìn đối chứng mạnh histogram và medoids để kiểm tra liệu cả cách tiếp cận có đủ cạnh tranh với lựa chọn đơn giản hơn.

### Lời trình bày gợi ý

> Nhánh thích nghi cao hơn chia đều cùng số đoạn khoảng 0,00839 V ở phép giữ riêng ngày, nhưng khoảng bất định chứa 0. Nó còn thấp hơn các đối chứng histogram và cửa sổ đều đã thử. Em kết luận cấu hình chính chưa đạt, các mức phạt phụ chỉ dùng để xem độ nhạy.

### Nếu cô hỏi tiếp

**Khoảng 95% chứa 0 thì phải nói “không có tác dụng” không?**

Không. Cách nói đúng là chưa xác nhận được cải thiện theo phép kiểm tra này. Khoảng được tính bằng lấy mẫu lại lượt ghi hình khi giữ mô hình cố định, chưa bao hết bất định do thử nhiều thiết kế hoặc chuyển dữ liệu.

### Chi tiết và số liệu để đối chiếu

Cấu hình thích nghi chính đạt V tách ngày 0,55813. Đối chứng chia đều cùng số đoạn đạt 0,54974. Chênh lệch 0,00839 có khoảng 95 phần trăm từ âm 0,01656 đến dương 0,03135. Chưa xác nhận vị trí ranh giới thích nghi có lợi. Histogram và medoids đạt 0,65796, còn graphlet cửa sổ 8 với DTW đạt 0,60033. Cấu hình chính thấp hơn cả hai. Ba nhóm cửa sổ đều với DTW đạt 0,59212. Hai mức phạt phụ chỉ là phép thử độ nhạy và không thay cấu hình chính. Tổng 210 mô hình thích nghi đã lưu. Khoảng bất định dùng bootstrap theo lượt ghi hình và giữ mô hình cố định. Kết quả chưa bao gồm bất định do chọn cấu hình qua nhiều vòng khảo sát.

**Căn cứ:** AD.


## Slide 37. Mốc cuối luận án và Online LDA đã chạy

**Ôn trước:** mục A11, A13, A15-A16.

### Ý cần hiểu

Cùng tên LDA không đảm bảo cùng thí nghiệm. Mốc cuối luận án thay cách học và biểu diễn vật thể, còn nhánh Online LDA của dự án giữ từ vựng và số chủ đề cố định trong bài toán dự báo. Phải so đúng đầu vào, số chủ đề, quy tắc cập nhật và thước đo.

### Lời trình bày gợi ý

> Em đặt kết quả cạnh mốc cuối luận án để công bố phạm vi đã làm. Online LDA trong V8 là một đối chứng cập nhật có Brier đã đo, nhưng chưa tái lập nguyên vẹn thí nghiệm D1. Điểm Brier đó không chứng minh đã vượt mốc V=0,66 của nguồn.

### Nếu cô hỏi tiếp

**Vì sao 0,34455 không được so trực tiếp với 0,66?**

Một số là lỗi xác suất vùng tương lai, thấp tốt; số kia là mức phù hợp phân cụm với nhãn, cao tốt. Chúng còn khác điều kiện dữ liệu và mô hình. Trước khi so, phải đưa về cùng câu hỏi và giao thức.

### Chi tiết và số liệu để đối chiếu

Phải so với phần cuối luận án, ngoài B1. Bảng 7.1 của Duckworth chấm học tăng dần bằng V-measure: VB LDA đạt 0,66 trên 493 quan sát, LDA batch đạt 0,71 trên 486 quan sát và SVM có giám sát đạt 0,73. Luận án dùng các vật thể SOMa, khởi tạo rồi mở rộng từ vựng và số topic, cuối cùng có 13 topic. Trong dự án, Online LDA của V8 đã chạy với alpha 1,5, eta 0,65, K cố định 12 và từ vựng cố định trên 14 vật thể tự động. Điểm 0,34455 là Brier dự báo vùng, thấp hơn V8 0,35899 trong cùng giao thức. Đây là đối chứng thích nghi từ phương pháp nguồn. Nó chưa tái lập nguyên vẹn D1 và chưa chứng minh vượt mốc V 0,66. Các điểm V và Brier không so thứ tự trực tiếp.

**Căn cứ:** D PDF 172-175, V8.


## Slide 38. Hướng tiếp theo kiểm tra cách đặt ranh giới

**Ôn trước:** mục A13-A14.

### Ý cần hiểu

Mục tiêu đề xuất là làm thí nghiệm có thể chỉ ra ranh giới đóng góp hay không. Giữ biểu diễn, khoảng cách và bộ phân nhóm; thay cách chia. Chọn tham số trên phần phát triển, chốt quy tắc rồi mới mở phần xác nhận. Nếu thay tất cả cùng lúc, điểm tăng không giải thích được do đâu.

### Lời trình bày gợi ý

> Hướng tiếp theo em đề xuất là kiểm tra riêng cách đặt ranh giới. Em sẽ giữ các thành phần còn lại, so chia đều và thích nghi có cùng số đoạn, rồi đánh giá trên dữ liệu đã giữ riêng. Đây là kế hoạch nghiên cứu mới, chưa có kết quả để nhận đã cải thiện.

### Nếu cô hỏi tiếp

**Tiêu chí dừng của hướng này nên là gì?**

Phải chốt trước ngưỡng lợi ích, đối chứng và phần dữ liệu xác nhận phù hợp với phạm vi khóa luận. Nếu không vượt ổn định đối chứng cần thiết, giữ kết luận âm thay vì thử tiếp đến khi có một điểm đẹp.

### Chi tiết và số liệu để đối chiếu

Đây là đề xuất tiếp theo, chưa có kết quả mới. Em đề xuất khóa một giao thức có cùng đặc trưng, phép đo khoảng cách và bộ phân cụm để cô lập ảnh hưởng ranh giới. Nhánh chia đều có thể khảo sát n bằng 2, 3, 4, 6 trong một tập phát triển đã tách. Nhánh thích nghi phải so thêm chia đều cùng số đoạn. Có thể kiểm tra độ nhạy khi co giãn tốc độ hoặc nhiễu nhẹ, đồng thời báo mức thay đổi của số đoạn và điểm phân cụm. Một tập clip nhỏ được gán ranh giới bằng người có thể giúp kiểm tra ý nghĩa đoạn. Việc này cần được thực hiện và lưu như một phần nghiên cứu mới. Các ngưỡng và tiêu chí dừng cần khóa trước phép xác nhận tiếp theo.

**Căn cứ:** AD, D PDF 180-181.


## Slide 39. Ghép thời gian cần giữ ranh giới lượt ghi hình

**Ôn trước:** mục A8, A14-A16.

### Ý cần hiểu

Các clip bị cắt ra có thể bỏ khoảng trống hoặc phần không gán nhãn. Nối clip thành chuỗi mới sẽ dễ tạo chuyển tiếp giả nếu không theo recording và frame thật. Với dự báo, không dùng sẵn độ dài hoặc điểm kết thúc của phần tương lai để chuẩn bị đặc trưng quá khứ.

### Lời trình bày gợi ý

> Nếu nghiên cứu quan hệ giữa các hoạt động, em cần ghép theo lượt ghi hình và thứ tự khung thật, đồng thời kiểm tra khoảng bị cắt. Luận án có thí nghiệm nhiều hoạt động nhưng điểm cosine topic 0,90 không phải nhận dạng đúng 90%. Các thử nghiệm lịch sử hiện tại chưa xác nhận lợi ích riêng của thứ tự.

### Nếu cô hỏi tiếp

**Có thể nối hai clip bất kỳ cùng nhãn cho đủ dài không?**

Có thể tạo dữ liệu tổng hợp nếu nói rõ mục đích, nhưng không được coi đó là diễn tiến tự nhiên để khẳng định chuyển hoạt động ngoài đời. Phép ghép nghiên cứu tiếp theo phải bảo toàn nguồn quan sát và công bố phần thiếu.

### Chi tiết và số liệu để đối chiếu

Luận án đã có C1 ghép clip thành quan sát nhiều hoạt động. Cosine topic trung bình 0,90 của LDA ở C1 là độ tương đồng topic, không phải accuracy 90 phần trăm. Trong dự án, các nhánh sau V8 đã so lịch sử giữ thứ tự, bỏ thứ tự, xáo thứ tự và chỉ hiện tại. Chưa có bằng chứng đủ vững về phần lợi ích riêng của thứ tự. Bước tiếp theo em đề xuất ghép theo recording và thứ tự frame thực đã kiểm tra, giữ ranh giới quan sát và không nối tùy ý hai clip khác ngày. Muốn học chuyển giữa hoạt động phải kiểm tra khoảng mất quan sát và phần N/A bị loại khỏi bộ segmented. Có thể bắt đầu bằng một đích rõ: vật thể khác đầu tiên sau điểm cắt. Không dùng thông tin độ dài clip tương lai ở đầu vào dự báo.

**Căn cứ:** D PDF 162-170, 180-181, V8, IN.


## Slide 40. Ưu tiên một mục tiêu và một phép xác nhận

**Ôn trước:** mục A13-A16.

### Ý cần hiểu

Kết bài phải phân biệt phần đã có hiện vật, phần chưa đạt và câu hỏi xin cô chốt. Tái lập, cải thiện phân nhóm, dự báo và tiết kiệm chi phí là bốn dạng đóng góp khác nhau. Một số đo tốt ở bước cập nhật không bù cho việc chưa chứng minh chất lượng dự báo.

### Lời trình bày gợi ý

> Kết quả hiện có giúp em xác định rõ các hướng có tín hiệu và các hướng chưa đạt. Em đề xuất chốt một mục tiêu chính, một tập xác nhận và tiêu chí đóng góp trước khi làm tiếp. Nếu chuyển sang chi phí cập nhật, em đã có bằng chứng ở bước thống kê riêng, nhưng cần đặt đúng phạm vi của số đo.

### Nếu cô hỏi tiếp

**Nếu cô hỏi đóng góp chính hiện giờ là gì thì trả lời sao?**

Em nêu phần có thể kiểm chứng: tái lập gần B1 LDA, các phép so và kết quả âm đã lưu, tín hiệu V7 và ba phần trong điều kiện tương ứng. Còn tuyên bố một phương pháp thời gian tốt hơn trên ngày mới hoặc tách trạng thái có ích thì bằng chứng hiện tại chưa đủ. Sau đó xin cô chốt tiêu chuẩn đóng góp cần đạt cho bước tiếp.

### Chi tiết và số liệu để đối chiếu

Kết quả hiện có gồm tái lập gần đúng B1 LDA, các kết quả âm V1 đến V6, cải thiện toàn tập của V7, benchmark V8 và các phép chia đoạn. Ba phần có tín hiệu trên toàn tập. Histogram với medoids là đối chứng mạnh khi giữ riêng ngày. V8 và chia thích nghi chưa đạt tiêu chí đã khóa. Em đề xuất ưu tiên nghiên cứu biểu diễn thời gian gắn với mục tiêu dùng trên ngày mới và một phép xác nhận được chốt trước. Nếu phạm vi khóa luận chuyển sang chi phí cập nhật, nhánh cộng dồn thống kê đã có bằng chứng cụ thể: giảm khoảng 98 phần trăm CPU riêng bước cập nhật so với tính lại cùng thống kê, xác suất khớp. Nó chưa phải hệ robot nhanh hơn 98 phần trăm. Quyết định buổi báo cáo cần chốt mục tiêu chính, dữ liệu xác nhận và mức đóng góp cần đạt.

**Căn cứ:** CL, AD, V8, IN.


# Phần C. Tra phép tính, cấu hình và bằng chứng

Phần này để đối chiếu sau khi đã đọc ví dụ ở phần A. Các số liệu và giới hạn của bản trước được giữ lại. Khi trả lời cô, nêu điều đã biết trước, giải thích bằng ví dụ rồi mới mở công thức hoặc đường dẫn.

## V-measure: ý nghĩa và cách tính

V-measure chấm mức phù hợp giữa nhãn hoạt động C và cụm K. Nó bất biến khi đổi mã cụm. Giá trị gần 1 biểu thị hai phân hoạch phù hợp cao. Nó không yêu cầu ánh xạ tên cụm trước khi tính.

### Bảng đếm và entropy

Lập n[c,k], số clip nhãn c nằm trong cụm k. Đặt N là tổng clip, n[c] và n[k] là tổng hàng và cột. Entropy đo độ bất định: H(C) = -Σc (n[c]/N) log(n[c]/N). Dùng cùng cơ số log ở mọi hạng. Ô có số đếm 0 đóng góp 0.

H(C|K) = -Σc,k (n[c,k]/N) log(n[c,k]/n[k]). Nó còn lớn khi một cụm trộn nhiều nhãn. H(K|C) đổi vai trò c và k; nó còn lớn khi một nhãn bị chia ra nhiều cụm.

### Homogeneity, completeness và V

h = 1 - H(C|K)/H(C): độ thuần nhãn trong từng cụm. c = 1 - H(K|C)/H(K): mức gom đủ một nhãn vào cùng cụm. V = 2hc/(h+c). Khi entropy ở mẫu số bằng 0, thành phần tương ứng được quy ước là 1. Khi h+c=0, V=0.

### Ví dụ tính từ bảng đếm tự dựng

```
             Cum 1    Cum 2
Nhan A          2        0
Nhan B          1        1
```

Với log cơ số 2: H(C)=1; H(K)=0,811278; H(C|K)=0,688722; H(K|C)=0,5. Suy ra h=0,311278; c=0,383689; V≈0,343711. Cụm 1 trộn A và B, nhãn B bị chia đôi nên cả hai thành phần cùng bị phạt.

Một ví dụ riêng có h=0,8 và c=0,6 cho V≈0,685714. Cả hai ví dụ chỉ giải thích công thức. Số Leeds phải đọc từ assignments và nhãn thật.

### ARI bổ sung một góc nhìn

Adjusted Rand Index so các cặp clip có ở cùng nhóm hay không và hiệu chỉnh theo mức ngẫu nhiên với kích thước nhóm tương ứng. ARI và V không có cùng công thức. Ba phần với spectral có ARI toàn tập 0,51038 trong kết quả đã lưu.

Căn cứ công thức và code chấm: classical_sequence_study/evaluate.py, các hàm scores và contingency_v.


---

## Toàn tập, ngày giữ riêng và bất định

### V toàn tập

Fit biểu diễn và bộ phân cụm trên 493 clip, rồi dùng 11 nhãn tham chiếu để chấm phân hoạch trên chính tập đó. Đây là đánh giá cấu trúc cụm trên tập quan sát. Nó chưa đo việc xử lý một ngày mới ngoài tập fit.

### V tách ngày

Mỗi lượt giữ riêng một ngày, fit trên bốn ngày còn lại, dự đoán cụm cho ngày giữ riêng và tính V trên ngày đó. Lặp đủ năm ngày. Lấy trung bình đều năm V theo ngày, rồi trung bình qua seed 501-505. Ngày ít clip và nhiều clip có cùng trọng số ở phép macro này.

### Cơ chế chuyển cụm

LDA và V7 trong bảng chung chuyển bằng 5 láng giềng train đã có mã cụm. Nó không phải posterior LDA trực tiếp trên clip mới hoặc phép mở rộng phổ Nyström. Histogram/DTW với medoids gán theo đại diện gần nhất. Vì vậy điểm ngày riêng phản ánh cả bộ biểu diễn, cụm train và cách chuyển.

### Nhãn và mã cụm

Mã cụm ở hai fold độc lập không có nghĩa chung. Không nối tùy ý mã cụm rồi tính một V toàn cục. Code nhãn lấy dòng thứ hai label.txt. Dòng đầu là recording; coi cả tệp là tên lớp sẽ làm sai bài toán 11 lớp.

### Seed và độ phủ

Seed điều khiển ngẫu nhiên khởi tạo. Nhiều seed giúp mô tả độ ổn định thuật toán trên cùng dữ liệu. Đổi seed không tạo dữ liệu mới. Coverage là số mẫu thực sự được chấm sau ngưỡng. V cao hơn với số clip ít hơn không đủ để nhận vượt nguồn.

### Bootstrap và khoảng 95%

Nhánh thích nghi lấy mẫu lại theo recording, giữ các mô hình đã fit. Khoảng chứa 0 của chênh lệch chưa xác nhận cải thiện. Khoảng này không bao trùm mọi bất định do thử nhiều thiết kế, đổi dữ liệu hoặc huấn luyện lại. Chưa có tập xác nhận ngoài Leeds.

### Ablation

Thay hoặc bỏ một thành phần có kiểm soát để tìm phần đóng góp. Chia đều cùng số đoạn kiểm tra vị trí ranh giới. Xáo chuỗi kiểm tra thông tin thứ tự. So hai pipeline khác nhiều thành phần chỉ cho kết luận về toàn pipeline.

Căn cứ: CL, AD và v7_pre2018_validation/pipeline.py. Mốc PCA32 tách ngày lịch sử chưa được tái kiểm chứng đầy đủ từ mã còn lại.


---

## Brier: phép đo dự báo trong V8

Mỗi dự báo là vector p trên 15 vùng: 14 vật thể tự động và vùng none. Đích y trong tệp là tần suất vùng ở các bước tương lai hợp lệ, tổng bằng 1. Chỉ số chính là kỳ vọng của Brier so với nhãn one-hot ở từng bước tương lai.

### Công thức trong code

Nếu bước tương lai thật thuộc vùng r, Brier = Σj (p[j] - 1[j=r])². Lấy trung bình trên phân phối tương lai y cho B = Σj p[j]² - 2Σj p[j]y[j] + 1. Khoảng giá trị là 0 đến 2. Thấp hơn tốt hơn. Không có phép chia cho số lớp trong code này.

Khoảng cách bình phương từ p tới histogram y là Σ(p-y)². Nó khác Brier đang dùng một lượng 1-Σy². Khi nhiều vùng xuất hiện trong chân trời, sai khác này thường khác 0. Không thay công thức rồi so với bảng cũ.

### Một dòng dự báo thật

Dòng vid6:16, seed 101, h16 trong predictions.jsonl.gz của v8_101: Σp²=0,4101831462; p·y=0,5009068610; Brier=0,4083694243. Giá trị lưu khớp phép tính. Khoảng cách bình phương tới y là 0,1036819243. Hai giá trị chênh 0,3046875.

### Ví dụ one-hot tự dựng

Với p=[0,8; 0,2] và vùng thật là vùng thứ hai: B=0,8²+(0,2-1)²=1,28. Dự báo đặt xác suất lớn vào vùng sai nên bị phạt nhiều. Ví dụ này không phải kết quả thực nghiệm.

### Cách đọc bảng V8

So cùng h16/grid, cùng mặt nạ đủ chân trời, cùng 81 recording, 147 clip và 2.397 cửa sổ chính. V8=0,35899. V8 frozen=0,36702. Cải thiện tương đối (0,36702-0,35899)/0,36702≈2,19%, dưới ngưỡng 5% đã khóa. V7 refit=0,33989; Online LDA=0,34455; decoder-only=0,35079.

Căn cứ: V8; v8_predictive_structure/models.py:18; dòng dự báo được helper demo đọc trực tiếp. Brier dự báo vùng và V phân cụm hoạt động không dùng cùng thang đo.


---

## Thuật ngữ: đồ thị và phân đoạn

### Đồ thị V7

Mỗi clip là một nút. Nối khi ít nhất một đầu chọn đầu kia trong k láng giềng gần nhất. k=ceil(sqrt(N_train)); toàn tập là 23. Trọng số exp(-d²/(sigma_i sigma_j)) dùng sigma là khoảng cách tới láng giềng cuối. Đồ thị clip này khác đồ thị quan hệ bên trong một graphlet.

### Phân cụm phổ

Đặt A là ma trận kề, D là ma trận chéo tổng trọng số mỗi nút. Laplacian chuẩn hóa L=I-D^(-1/2) A D^(-1/2). Các vector riêng biểu diễn cấu trúc kết nối để phân nhóm. V7 lịch sử dùng cluster_qr. V7-2017 dùng k-means ở bước gán. Không gộp hai tên thành một cấu hình.

### Ba phần theo trung điểm

Lấy phần b=min(floor(((s+e)/2)/(T/3)),2). Mỗi graphlet occurrence vào một phần. Nối các histogram theo thứ tự đầu, giữa, cuối. T biết trước từ clip hoàn tất. Ba phần không có nhãn ngữ nghĩa.

### Cửa sổ có chồng lấn graphlet

Trong nhánh DTW, một graphlet trải qua nhiều cửa sổ được chia khối lượng theo tỷ lệ chồng lấn. Tổng khối lượng bằng 1 cho một lần xuất hiện. Ba phần theo trung điểm và ba nhóm cửa sổ dùng DTW là hai cách xử lý khác nhau.

### DTW

Chi phí cục bộ của hai vector graphlet là 1-cosine. D[i,j]=cost[i,j]+min(D[i-1,j],D[i,j-1],D[i-1,j-1]). Code chia tổng tối ưu cho n+m. DTW cho phép co giãn khi so hai chuỗi và giữ thứ tự. Nó không tự phát hiện ranh giới clip hay đặt tên giai đoạn.

### DP phân đoạn thích nghi

Tối ưu tổng bình phương lệch quanh trung bình mỗi đoạn cộng lambda(K-1). Lambda lấy thang nhiễu train nhân log số cửa sổ. Cửa sổ cơ sở 4 bước, tối thiểu 2 cửa sổ/đoạn trừ clip ngắn. Code thử mọi điểm cắt hợp lệ và truy ngược nghiệm, không cắt tỉa PELT.

### Uniform matched và fixed3

Uniform matched giữ số đoạn do DP chọn rồi đặt ranh giới đều. Fixed3 ghép cửa sổ thành ba nhóm đều. Chỉ đối chứng thứ nhất cô lập trực tiếp vị trí ranh giới khi số đoạn đã giữ cố định.

Căn cứ: pipeline.py; adaptive_common.py; adaptive_core.py; classical_sequence_study/core.py.


---

## Thuật ngữ: học và cập nhật theo thời gian

### Prequential và điểm cắt

Dự báo trước khi học từ kết quả của recording hiện tại. Khi recording kết thúc, mục tiêu của nó mới được dùng cho bước cập nhật hợp lệ. Hàm visible bỏ targets, counts, label, activity, full_histogram khỏi đầu vào dự báo.

### Decoder

Decoder chuyển trạng thái mô hình cùng vùng hiện tại và nhóm thời lượng sang phân phối vùng tương lai. Code tích lũy tần suất rồi làm trơn từ phân phối toàn cục, Markov và trạng thái. Decoder-only giữ bộ biểu diễn trạng thái rồi cập nhật thống kê dự báo.

### Gamma-GWR

Lõi biểu diễn bằng các prototype thích nghi và ngữ cảnh. V8 dùng QSR/PCA và bộ nhớ hữu hạn trong một bản thích nghi của ý tưởng. Nó không tái lập toàn hệ phân cấp thị giác của nguồn Gamma-GWR. Tách trạng thái không đồng nghĩa phát hiện một hoạt động mới có nhãn.

### Candidate, anchor và guard

Candidate là mô hình ứng viên. Anchor là dữ liệu dành để kiểm tra sự thay đổi sau cập nhật. Guard là điều kiện chấp nhận. Trong V8 này, 33 cập nhật được duyệt và 23 lần có tách trên 5 seed. Bản bỏ guard có kết quả giống bản đầy đủ, nên không có bằng chứng guard tạo lợi ích trong đợt chạy này.

### Online variational Bayes LDA

Biến phân xấp xỉ posterior topic; cập nhật thống kê theo minibatch bằng tốc độ học giảm dần. Bản V8 có K=12, alpha=1,5, eta=0,65, từ vựng cố định. D1 của Duckworth cho từ vựng và số topic phát triển, cuối cùng có 13 topic. Hai điều kiện chưa tương đương.

### Cập nhật cộng dồn

Khi thống kê là tổng các đóng góp độc lập đã quan sát, có thể thêm phần mới thay vì quét lại lịch sử. Nhánh incremental kiểm tra xác suất khớp trên 23.970 phân phối của hai đích và năm seed. Mức giảm khoảng 98% CPU áp dụng riêng bước cập nhật decoder trong phép đo đã lưu.

Căn cứ: V8, IN; models.py; runner.py; history_transition_study/incremental_v7.py.


---

## Gợi ý trả lời cô 1/4

### Phạm vi đóng góp đã có

Em đã có pipeline tái lập gần B1 LDA, các ablation giữ cả kết quả âm, V7 thay bộ phân nhóm, V8 chuyển sang dự báo và nghiên cứu biểu diễn thời gian. Em chưa nhận phát minh spectral clustering, DTW hoặc LDA. Đóng góp cần chốt theo mục tiêu khóa luận và mức xác nhận còn làm tiếp.

### Giới hạn tái lập Duckworth

B1 LDA gần nguồn: 0,62185/486 clip so với 0,63/487. LSA còn lệch độ phủ. Online LDA trong V8 là đối chứng thích nghi; chưa tái lập đầy đủ D1. Cần giữ riêng ba mức khẳng định này.

### So với kết quả cuối luận án

D1 VB LDA nguồn V=0,66 trên 493; batch LDA V=0,71 trên 486; SVM V=0,73 là có giám sát. Điều kiện SOMa và cách học khác B1 tự động. Em trình bày mốc cuối để đặt phạm vi, không lấy Brier V8 so lớn nhỏ trực tiếp với V=0,66.

### Lý do giữ LDA làm đối chứng

LDA có trong đúng luận án và được tái lập gần điều kiện mã công khai. Đối chứng mới còn có V7 và histogram-medoids. Khi giữ riêng ngày, histogram-medoids mạnh hơn các nhánh thời gian chính đã thử. Em không chỉ chọn đối chứng dễ vượt.

Cách trả lời: nêu kết luận trước, chỉ bảng hoặc tệp tương ứng, rồi nói giới hạn cụ thể. Không đổi “chưa xác nhận” thành “chắc chắn vô ích”.


---

## Gợi ý trả lời cô 2/4

### Tính không giám sát

Hàm fit không nhận nhãn hoạt động. K=11 đã cho trước và người nghiên cứu đã xem nhiều kết quả trên Leeds. Vì vậy chưa gọi toàn quá trình lựa chọn thiết kế là hoàn toàn độc lập với nhãn hay dữ liệu mới.

### Hai điểm của V7

0,69794 thuộc V7 lịch sử dùng cluster_qr. 0,68112 thuộc V7-2017 dùng k-means trong giao thức seed 501-505. Chúng có cấu hình và phép so khác nhau. Điểm toàn cục bandwidth 0,70489 cũng cho thấy local scaling chưa được chứng minh cần thiết.

### Ý nghĩa của ba phần

Ba phần chỉ giữ vị trí tương đối trong clip. Chưa có nhãn để gọi chúng là chuẩn bị, thực hiện, kết thúc. Kết quả 0,71271 là V toàn tập. V tách ngày 0,59030 vẫn thấp hơn histogram-medoids 0,65796.

### Phân đoạn thích nghi chưa cải thiện

Cấu hình chính đạt 0,55813 tách ngày. Chia đều cùng số đoạn đạt 0,54974; khoảng 95% của chênh lệch chứa 0. Các cấu hình phạt phụ là độ nhạy đã thử, chưa thay thế được kết luận của cấu hình chính.

Cách trả lời: nêu kết luận trước, chỉ bảng hoặc tệp tương ứng, rồi nói giới hạn cụ thể. Không đổi “chưa xác nhận” thành “chắc chắn vô ích”.


---

## Gợi ý trả lời cô 3/4

### Lợi ích riêng của thứ tự

Một pipeline có thời gian đạt điểm cao hơn chưa tự chứng minh thứ tự tạo lợi ích. Cần so cùng biểu diễn, cùng số đoạn và ngân sách, thêm đối chứng xáo hoặc bỏ thứ tự. Nhánh lịch sử đã có thử các đối chứng này; bằng chứng về lợi ích riêng của thứ tự chưa vững.

### Lý do V8 chưa đạt

V8 giảm Brier khoảng 2,19% so frozen, dưới ngưỡng 5% đã khóa. Nó còn kém decoder-only và no-split. Các lần tách thành công về thao tác code chưa xác nhận cải thiện dự báo.

### Diễn giải ngày mới

Năm fold giữ riêng ngày trong cùng Leeds Kitchen. Điều kiện này chưa đại diện người mới, bếp mới hoặc robot thật. Nhiều lần khảo sát cùng dữ liệu vẫn có thể làm kết luận lạc quan. Phép xác nhận tiếp theo cần được chốt trước.

### Mốc PCA32 còn thiếu kiểm chứng

Điểm toàn tập 0,68519 đã chạy lại khớp. Mốc tách ngày lịch sử 0,59581 thiếu script audit cũ. Tái chạy với adapter 5NN hiện còn cho 0,58012. Chưa xác định đầy đủ nguyên nhân, nên không dùng mốc lịch sử đó làm căn cứ chính.

Cách trả lời: nêu kết luận trước, chỉ bảng hoặc tệp tương ứng, rồi nói giới hạn cụ thể. Không đổi “chưa xác nhận” thành “chắc chắn vô ích”.


---

## Gợi ý trả lời cô 4/4

### Rashidi và LP-Mine đã làm đến đâu

LP-Mine có pipeline tham chiếu và còn giới hạn cohort/cấu hình. Rashidi có đọc nguồn và demo khái niệm; chưa tái lập đủ FPAM/HAM/AAM. Các ý tưởng chuyển sang Leeds được ghi là đề xuất của dự án.

### Ý nghĩa mức giảm CPU

Khoảng 98% là giảm CPU riêng bước cập nhật thống kê decoder so với tính lại thống kê tương ứng. Xác suất dự báo được kiểm tra khớp. Chưa đo toàn bộ cảm biến, trích đặc trưng, phân nhóm, truyền thông và điều khiển robot.

### Hướng làm tiếp và tiêu chí dừng

Em ưu tiên kiểm tra ranh giới với cùng biểu diễn và bộ phân nhóm, so chia đều n đoạn với thích nghi, giữ ngày xác nhận riêng. Cần giữ đối chứng histogram-medoids và khóa tiêu chí trước. Nếu lợi ích không bền qua đối chứng và ngày riêng, kết luận âm sẽ được giữ nguyên.

### Ghép thời gian thành chuỗi dài

Chỉ ghép theo recording và thứ tự frame thực đã xác minh. Phải kiểm tra khoảng mất quan sát và các đoạn N/A. C1 trong luận án có cosine topic LDA 0,90; đó không phải accuracy 90%. Đề xuất ghép mới chưa có số đo mới.

Cách trả lời: nêu kết luận trước, chỉ bảng hoặc tệp tương ứng, rồi nói giới hạn cụ thể. Không đổi “chưa xác nhận” thành “chắc chắn vô ích”.


---

## Danh mục nguồn 1/2

### LP - Ye và cộng sự, Mining Individual Life Pattern Based on Location History, 2009

D:/KLTN/part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf

### R - Parisa Rashidi, Smart Home Adaptation Based on Explicit and Implicit User Feedback, 2007

D:/KLTN/part2/p_rashidi_120707.pdf

### D - Paul Duckworth, Unsupervised Human Activity Analysis for Intelligent Mobile Robots, 2017

D:/KLTN/part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf

### LDA - Kiểm chứng tái lập B1 Gibbs LDA

D:/KLTN/duckworth_reproduction/outputs/lda_control/reproduction_review.json

### LSA - Kết quả tái lập LSA và độ phủ

D:/KLTN/duckworth_reproduction/outputs/author_2017/lsa_results.json

### V1 - V1 trọng số và cân bằng

D:/KLTN/duckworth_reproduction/outputs/reliability_scale_consensus_v1/results.json

### V2 - V2 xác nhận trọng số tin cậy

D:/KLTN/duckworth_reproduction/outputs/reliability_consensus_confirmation_v2/results.json

### V3 - V3 chủ đề nền

D:/KLTN/duckworth_reproduction/outputs/foreground_background_v3/results.json

Các mã ở dưới slide dẫn tới đúng tệp trên máy. Trang PDF dùng thứ tự trang trong tệp. Các kết quả dự án là hiện vật đã có tại thời điểm chuẩn bị báo cáo 16/10/2026.


---

## Danh mục nguồn 2/2

### V4 - V4 thông tin bốn pha

D:/KLTN/duckworth_reproduction/outputs/global_temporal_graphlets_v4/results.json

### V5 - V5 đồng thuận bốn pha

D:/KLTN/duckworth_reproduction/outputs/temporal_consensus_confirmation_v5/results.json

### V6 - V6 hợp nhất đồ thị

D:/KLTN/duckworth_reproduction/outputs/word_topic_manifold_v6/results.json

### V7 - V7 lịch sử

D:/KLTN/duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/results.json

### CL - Chuỗi cổ điển và đối chứng cùng giao thức

D:/KLTN/classical_sequence_study/outputs/v1/evaluation.json

### AD - Phân đoạn thích nghi và các đối chứng

D:/KLTN/adaptive_graphlet_study/outputs/v1/evaluation.json

### V8 - V8 dự báo và ablation

D:/KLTN/v8_predictive_structure/outputs/v2/evaluation.json

### IN - Cập nhật cộng dồn thống kê

D:/KLTN/history_transition_study/outputs/incremental_v1/evaluation.json

Các mã ở dưới slide dẫn tới đúng tệp trên máy. Trang PDF dùng thứ tự trang trong tệp. Các kết quả dự án là hiện vật đã có tại thời điểm chuẩn bị báo cáo 16/10/2026.


### CHECK - Đối chiếu phục vụ báo cáo

D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/_build/evidence_audit.json


## Nguồn bổ sung cho phần giải thích thuật toán

Các tài liệu này dùng để đối chiếu ý nghĩa thuật toán, không cung cấp số liệu thực nghiệm mới cho dự án.

- [OPTICS - Ankerst và cộng sự, 1999](https://www.dbs.ifi.lmu.de/Publikationen/Papers/OPTICS.pdf).

- [CLOSET+ - Wang, Han và Pei, 2003](https://www.cs.sfu.ca/~jpei/publications/closet_kdd03.pdf).

- [CloSpan - Yan, Han và Afshar, 2003](https://epubs.siam.org/doi/10.1137/1.9781611972733.15).

- [LSA - Deerwester và cộng sự, 1990](https://www.cs.csustan.edu/~mmartin/LDS/Deerwester-et-al.pdf).

- [LDA - Blei, Ng và Jordan, 2003](https://www.jmlr.org/papers/v3/blei03a.html).
