# Lời trình bày và sổ tay giải đáp

Báo cáo tiến độ ngày 17/10/2026. Tài liệu đi cùng bản trình chiếu 40 slide. Lời nói theo từng slide nằm ở phần đầu. Phần sau giải thích thuật ngữ, phép tính và các nội dung cần bảo vệ trước cô.

## Cách dùng

Đọc câu chốt của mỗi slide trước khi tập lời nói. Khi thuyết trình, chọn phần giải thích phù hợp thời gian. Các đoạn script cung cấp đủ ý để triển khai. Thời lượng gợi ý là 30-40 phút trình bày và 8-12 phút demo, cần điều chỉnh theo lịch của cô.

## Mạch báo cáo

Slide 1-6: hai tài liệu LP-Mine và Rashidi.

Slide 7-11: thuật ngữ và phép đo khai phá mẫu.

Slide 12-16: Duckworth, dữ liệu và tái lập B1.

Slide 17-21: graphlet, histogram, V-measure và Brier.

Slide 22-26: các nhánh V1-V6 không đạt tiêu chí.

Slide 27-31: V7 và V8.

Slide 32-36: ba phần, DTW và phân đoạn thích nghi.

Slide 37-40: mốc cuối luận án và nghiên cứu tiếp theo.

## Quy ước bằng chứng

“Nguồn” là kết quả trong đúng PDF cô gửi. “Dự án” là kết quả có tệp và code. “Minh họa” là ví dụ giải thích, không phải phép đo Leeds. “Đề xuất” là công việc chưa thực hiện. Trang PDF được đếm từ trang đầu tệp, có thể khác số trang in trong luận án.

V toàn tập, V tách ngày và Brier chấm các điều kiện khác nhau. Mỗi lần nêu số cần nói kèm đối tượng, thước đo, độ phủ và cách chia dữ liệu. Mốc D1 của Duckworth chưa được tái lập nguyên vẹn trong nhánh Online LDA hiện tại.


---

# Lời nói cho slide 01-02

## 01. Hai hướng khai phá quy luật hành vi

Thưa cô, em báo cáo quá trình đọc tài liệu, tái lập và thử các hướng cải tiến. Em bắt đầu bằng hai tài liệu cô gửi về khai phá chuỗi. LP-Mine tìm quy luật ghé địa điểm từ GPS. Luận văn Rashidi tìm chuỗi sự kiện thiết bị và tổ chức tự động hóa trong nhà. Đơn vị đầu vào của hai tài liệu khác nhau. Em dùng chúng để học cách tạo sự kiện, giữ thứ tự và kiểm tra sự lặp lại. Phần sau trình bày Duckworth, các phiên bản V1 đến V8 và thí nghiệm chia đoạn. Các con số mang nhãn nguồn là kết quả tác giả. Các con số thực nghiệm đi kèm tệp kết quả của dự án.

Câu chốt: Báo cáo tiến độ ngày 17/10/2026

Căn cứ: LP PDF 1, 5–8, R PDF 4, 30–41

## 02. LP-Mine tạo chuỗi địa điểm từ GPS

Đầu vào là kinh độ, vĩ độ và thời điểm. Thuật toán phát hiện một lần dừng khi người ở trong phạm vi 200 mét quá 30 phút theo thiết lập thực nghiệm của bài. OPTICS gom những lần dừng gần nhau thành một địa điểm. Sau đó mỗi lần ghé giữ mã địa điểm, giờ đến và giờ rời. Temporal sampling chọn loại ngày. Temporal partition chia lịch sử thành ngày, tuần hoặc tháng. Support được đếm theo các đơn vị này. Các ngưỡng khoảng cách thuộc dữ liệu GPS của bài. Muốn áp dụng vào bếp cần định nghĩa sự kiện tương tác theo loại cảm biến đang có.

Câu chốt: Ngưỡng nguồn: 200 m, trên 30 phút

Căn cứ: LP PDF 5–6, 8


---

# Lời nói cho slide 03-04

## 03. LP-Mine khai phá mẫu có và không thứ tự

Bài dùng CLOSET+ để khai phá tập mục thường xuyên đóng. CloSpan khai phá chuỗi con thường xuyên đóng. Trong nhánh chuỗi, một nơi khác có thể xen giữa A và B khi thứ tự A trước B vẫn đúng. Sau khi có mẫu địa điểm, tác giả bổ sung khoảng giờ đến và thời lượng. Bài tìm một hộp các khoảng thời gian bao phủ đủ số lần xuất hiện. Đại lượng được bài gọi là volume là tổng độ dài các cạnh của hộp. Bản triển khai LP-Mine trong dự án dùng một lời giải tham chiếu cho phần này. Em chưa xác nhận được cohort và toàn bộ cấu hình coreset của tác giả, nên chưa nhận tái lập thành công Hình 8.

Câu chốt: Ví dụ A, B chỉ minh họa cú pháp

Căn cứ: LP PDF 4, 6–7

## 04. FPAM mở rộng chuỗi sự kiện lặp

Rashidi biểu diễn một sự kiện bằng thiết bị, trạng thái và thời điểm. FPAM bắt đầu với cửa sổ hai sự kiện liền kề. Bảng băm lưu số lần xuất hiện và vị trí của mỗi chuỗi. Thuật toán kiểm tra tính thường xuyên và tính định kỳ rồi mở rộng các ứng viên sang trái hoặc phải. Vị trí đã lưu giúp tìm phần mở rộng mà không quét lại toàn bộ log ở mỗi vòng. Quá trình dừng khi không còn mẫu phù hợp. FPAM cũng lưu giờ bắt đầu và thời lượng. Sự kiện cảm biến chen vào có thể ảnh hưởng việc phát hiện chuỗi. Em mới có ví dụ giải thích khái niệm trong code, chưa có bản FPAM đầy đủ.

Câu chốt: FPAM: Frequent and Periodic Activity Miner

Căn cứ: R PDF 30–41


---

# Lời nói cho slide 05-06

## 05. HAM tổ chức mẫu và AAM theo dõi thay đổi

HAM nhận các mẫu FPAM và đặt chúng trong cây theo ngày, khoảng giờ và hoạt động. Nó biểu diễn thống kê giờ bắt đầu, thời lượng và các trạng thái của chuỗi. Luận văn có dùng nhiều phân bố Gaussian cho những chế độ thời gian khác nhau. AAM nhận một mẫu cần theo dõi. Khi cấu trúc giữ nguyên, nó tìm lại các lần xuất hiện bằng máy trạng thái hữu hạn và tính lại thuộc tính thời gian. Khi cấu trúc đổi, nó tìm ứng viên quanh khoảng giờ bắt đầu cũ. Hệ còn dùng phản hồi người ở. Vì vậy phạm vi không giám sát nằm ở khâu tìm mẫu; toàn hệ CASAS có thêm phản hồi và quyết định tự động hóa.

Câu chốt: HAM và AAM là các khâu riêng sau khai phá

Căn cứ: R PDF 45–53, 89–96

## 06. Tư duy có thể chuyển sang đề tài

Hai tài liệu giúp em chốt ba nguyên tắc. Trước hết phải xác định một đơn vị sự kiện có ý nghĩa đối với dữ liệu. Tiếp theo cần giữ các yếu tố thời gian mà bài toán thực sự sử dụng. Cuối cùng phải đo lợi ích trên tập đánh giá đúng với mục tiêu. Với LP-Mine, dự án đã có pipeline chạy GeoLife và lời giải thời gian tham chiếu. Snapshot và cohort năm 2009 chưa được xác minh đầy đủ. Với Rashidi, dự án đã phân tích nguồn và viết ví dụ tính toán. FPAM, HAM và AAM đầy đủ chưa được thực nghiệm lại. Các ý tưởng chuyển sang Leeds là định hướng nghiên cứu của em, không phải kết quả hai tác giả đã chứng minh trên Leeds.

Câu chốt: Áp dụng tư duy tạo sự kiện và kiểm chứng thời gian

Căn cứ: LP PDF 5–8, R PDF 129–139


---

# Lời nói cho slide 07-08

## 07. Support đếm theo đơn vị quan sát

Support cho biết tỷ lệ đơn vị quan sát chứa một mẫu. Gọi D là tập ngày và M là mẫu. Ta đếm số ngày chứa M rồi chia tổng số ngày. Ví dụ tự dựng có bốn ngày và mẫu A rồi B xuất hiện trong hai ngày. Support bằng 2 chia 4, tức 0,5. Nếu một ngày có mười lần xuất hiện, ngày ấy vẫn chỉ đóng góp một vào tử số của định nghĩa này. Việc thay ngày bằng tuần làm thay đổi mẫu số và ý nghĩa của phép đo. Đây là thước đo mức lặp của mẫu, không trực tiếp chấm nhãn hoạt động đúng hay sai.

Câu chốt: Ví dụ minh họa: 2 trong 4 ngày, support = 0,5

Căn cứ: LP PDF 4, 6

## 08. Luật có điều kiện và mẫu đóng

Một luật có điều kiện thay đổi tập được xét. Trong ví dụ minh họa sáu ngày, B xuất hiện trong ba ngày và A cùng B xuất hiện trong hai ngày. Support của A cùng B trên toàn tập là 2/6. Độ tin cậy của luật B suy ra A là 2/3. Paper gọi tỷ lệ thứ hai là support của luật. Khi giải thích, em nói rõ mẫu số để tránh lẫn. Mẫu đóng là mẫu không có mẫu lớn hơn chứa nó với cùng support. Mẫu tối đại là mẫu không có phần mở rộng nào còn thường xuyên. Hai khái niệm khác nhau. Closed giúp giảm số mẫu trả về mà vẫn giữ thông tin tần suất tương ứng.

Câu chốt: Ví dụ minh họa: support 2/6, tỷ lệ điều kiện 2/3

Căn cứ: LP PDF 4, 6


---

# Lời nói cho slide 09-10

## 09. Giờ đến thời lượng và chu kỳ

Ba đại lượng này không thay thế nhau. Giờ đến mô tả khi một lần xảy ra bắt đầu. Thời lượng mô tả nó kéo dài bao lâu. Chu kỳ mô tả khoảng cách giữa hai lần xuất hiện của cùng mẫu. Trong hình minh họa, một sự kiện bắt đầu lúc 7 giờ và kết thúc lúc 7 giờ 10. Thời lượng là 10 phút. Nếu ngày sau nó lại bắt đầu lúc 7 giờ, chu kỳ giữa hai lần bắt đầu là 24 giờ. LP-Mine giữ giờ đến và thời lượng cho địa điểm. FPAM còn theo dõi chu kỳ lặp. Với Leeds, các nhánh mới đang dùng thứ tự bước quan sát. Dữ liệu timestamp có bất thường nên em không đổi một cửa sổ 16 bước thành 16 giây.

Câu chốt: Ví dụ thời gian tự dựng, không phải log thực nghiệm

Căn cứ: LP PDF 4, 6, R PDF 34–39

## 10. Hai cách chấm mức lặp của mẫu

LP-Mine so support s ở tập ngày lẻ và tỷ lệ khớp m ở tập ngày chẵn. Chỉ số pred bằng một trừ chênh lệch tuyệt đối chia giá trị lớn hơn. Với s bằng 0,5 và m bằng 0,4, ví dụ cho pred bằng 0,8. Mốc khoảng 0,73 ở support 0,1 là tác giả báo cáo cho mẫu tuần tự. Nó không phải accuracy nhận dạng hành vi. Trong FPAM, điểm dùng độ dài mẫu nhân số lần xuất hiện rồi chia số giờ log. Mẫu còn cần điều kiện cutoff hoặc tần suất trên trung bình. Luận văn có chỗ nhập nhằng giữa phần lời và công thức về chu kỳ. Em giữ giới hạn đó trong sổ tay, không tự sửa công thức rồi nhận là kết quả nguồn.

Câu chốt: Các chỉ số trả lời những mục tiêu khác nhau

Căn cứ: LP PDF 8, R PDF 33–38


---

# Lời nói cho slide 11-12

## 11. Phạm vi bằng chứng của hai tài liệu

LP-Mine đánh giá độ ổn định tần suất giữa ngày lẻ và chẵn. Nghiên cứu cảm nhận dùng năm người có log dài nhất. Rashidi thử FPAM trên dữ liệu tổng hợp và một kịch bản ngắn trong phòng lab. AAM cũng có các kịch bản thay đổi được kiểm soát. Những phép thử này hỗ trợ tính khả thi trong điều kiện tác giả đã làm. Một mẫu lặp chưa tự có tên hành vi đúng. Một kịch bản phòng lab chưa xác nhận mọi thói quen ngoài đời. Phần dự án cần kế thừa là thiết kế đối chứng tương ứng với câu hỏi. Từ đây em chuyển sang Duckworth vì nguồn này có dữ liệu tư thế, vật thể và quan sát robot phù hợp trực tiếp hơn với đề tài.

Câu chốt: Mẫu lặp cần thêm bằng chứng để diễn giải thành hành vi

Căn cứ: LP PDF 8–9, R PDF 125–139

## 12. Duckworth học lớp hoạt động từ quan sát robot

Nhánh em tái lập là B1 trong luận án năm 2017. Đầu vào đã có skeleton, tư thế robot và tâm vật thể. Dự án nhận các dữ liệu này, không huấn luyện bộ trích tư thế từ video RGB. Bộ dữ liệu có 493 clip hoạt động, 67.486 bước skeleton và 210 lượt ghi hình gốc. Các clip đã có ranh giới. Thuật toán tạo biểu diễn và phân cụm trước khi dùng nhãn để chấm. K bằng 11 là giả định được cung cấp trong thực nghiệm. Việc mô hình không nhận nhãn lúc fit không xóa ảnh hưởng của quá trình người nghiên cứu đã xem kết quả nhiều lần trên cùng Leeds.

Câu chốt: Clip đã phân đoạn, K = 11 được cho trước

Căn cứ: D PDF 143–155, LDA, CL


---

# Lời nói cho slide 13-14

## 13. Quan hệ định tính gắn người với vật thể

QDC đổi khoảng cách giữa tay và vật thể thành các mức. Trong nhánh code nguồn hiện tại có các ngưỡng 0,25, 0,5, 1 và 10 mét với các nhãn tương ứng. QTC-B mô tả xu hướng biến đổi khoảng cách qua hai thời điểm. Giá trị 0 không đủ để kết luận cơ thể hoàn toàn đứng yên. TPCC dùng đầu và thân làm hệ tham chiếu để biểu diễn khớp khác trong mặt phẳng ảnh. Mã công khai dùng thêm đầu gối so với mô tả một số đoạn trong luận án. Em giữ cấu hình ở nơi gọi mã nguồn và công khai khác biệt. Các quan hệ tạo ngữ cảnh tương tác cho quá trình học nhóm.

Câu chốt: Tọa độ số được đổi thành quan hệ có ý nghĩa hình học

Căn cứ: D PDF 82–89, 147–148, LDA

## 14. Quan hệ nối thành mô tả cục bộ

Các giá trị QSR giống nhau liên tiếp được nén thành một khoảng. Quan hệ Allen biểu diễn việc các khoảng tiếp giáp hoặc chồng lấn. Từ đồ thị đó, luận án trích những đường đi nhỏ có giới hạn độ dài và số bộ thực thể. Mỗi mẫu chứa thông tin quan hệ và thời gian cục bộ. Các mẫu có thể chồng lấn lên nhau. Bản cài QSRLib tạo graphlet và mã nhận dạng để đếm. Cần phân biệt phần định nghĩa đường đi trong luận án với cách tổ chức đồ thị trong thư viện. Tính tương đương toàn bộ từ vựng chưa được xác minh tuyệt đối. Dự án đã kiểm tra gần điều kiện mã công khai và giữ lại sai khác từ vựng.

Câu chốt: Graphlet đã giữ thứ tự thời gian cục bộ

Căn cứ: D PDF 91–101, LDA


---

# Lời nói cho slide 15-16

## 15. LSA và LDA học từ bảng đếm graphlet

Trong LSA, bảng đếm được đổi trọng số bằng log-TF và log-IDF. SVD rút ra các hướng ít chiều và mã công khai gán bằng argmax có dấu trên U kèm ngưỡng. Trong LDA, mỗi clip có một phân phối chủ đề theta; mỗi chủ đề có một phân phối từ phi. Gibbs sampling cập nhật chủ đề của từng token theo số đếm chủ đề trong clip và số đếm từ trong chủ đề. Cấu hình nguồn đã kiểm tra là 11 chủ đề, 1.000 vòng, alpha 0,5 và eta 0,03. LDA dùng số đếm nguyên, không dùng TF–IDF làm token. Các hướng khả thi là thay cách phân cụm, thêm vị trí thời gian, hoặc học cập nhật. Chúng đã trở thành các nhánh thực nghiệm phía sau.

Câu chốt: Thay bộ học, thêm thời gian và cập nhật là các hướng khảo sát

Căn cứ: D PDF 108–125, LDA

## 16. B1 tái lập gần nguồn và còn lệch độ phủ

Bảng này so đúng nhánh vật thể tự động của Hình 6.13a. LDA nguồn đạt V 0,63 trên 487 clip qua ngưỡng. Seed 1 của dự án đạt 0,62185 trên 486 clip. Đây là tái lập gần đúng điều kiện mã công khai. LSA nguồn đạt 0,68 trên 493 clip. Chạy lại LSA qua mười seed cho trung bình 0,68951 trên trung bình 433,3 clip, dao động 432 đến 434. Chấm toàn bộ phân nhóm của LSA cho trung bình khoảng 0,64295. Vì độ phủ khác nhau, em không nhận LSA đã vượt nguồn. Từ vựng trước và sau lọc còn lệch lần lượt cộng 10 và trừ 1 từ. Bảng so cải tiến phía sau chấm cùng toàn bộ 493 clip.

Câu chốt: LSA còn vướng số clip được chấm

Căn cứ: D PDF 155, LDA, LSA


---

# Lời nói cho slide 17-18

## 17. Graphlet là mẫu đồ thị có nhãn

Trong định nghĩa interval graph của luận án, một nút giữ thực thể và giá trị quan hệ của một khoảng. Cạnh có hướng giữ quan hệ Allen, chẳng hạn meets hoặc overlaps. Một đường đi con tạo mô tả cục bộ. Trong QSRLib, đồ thị hoạt động còn biểu diễn tường minh các loại nút thực thể, quan hệ không gian và quan hệ thời gian. Graphlet được mã hóa để các cấu trúc cùng dạng đóng góp vào cùng ô từ vựng. Mã băm không phải nhãn hành vi. Sơ đồ ở đây chỉ minh họa ý nghĩa một mẫu near tiếp giáp touch của cùng cặp tay và vật thể. Nó không phải graphlet thật được gán nghĩa bằng nhãn của clip.

Câu chốt: Sơ đồ khái niệm theo interval graph của luận án

Căn cứ: D PDF 96–101, LDA

## 18. Histogram đếm mẫu trong từng clip

Histogram là vector số đếm. Nếu ba loại graphlet xuất hiện lần lượt ba, một và hai lần thì clip có vector minh họa [3,1,2]. Các số này chỉ phục vụ tính tay. Trong pipeline nguồn, từ xuất hiện ở ít hơn sáu clip bị lọc. Với LSA hoặc V7, trọng số là log(1+c) nhân log(N/df), rồi chuẩn hóa L2 ở V7. N và df lấy từ train trong phép tách ngày. Graphlet vẫn mang thời gian cục bộ. Khi cộng tất cả lần xuất hiện vào histogram toàn clip, vị trí đầu, giữa, cuối và tổ chức giữa các lần xuất hiện không còn tường minh. Đây là lý do thử thêm biểu diễn theo pha hoặc chuỗi cửa sổ.

Câu chốt: Biểu đồ dùng số minh họa 3, 1, 2

Căn cứ: D PDF 99–107, CL


---

# Lời nói cho slide 19-20

## 19. V-measure đo chất lượng phân nhóm

Gọi Y là nhãn tham chiếu và Z là cụm mô hình. Homogeneity h bằng 1 trừ entropy còn lại của Y khi biết Z, chia entropy ban đầu của Y. Completeness c đổi vai trò Y và Z. V là trung bình điều hòa của h và c. Với h bằng 0,8 và c bằng 0,6, ví dụ có V xấp xỉ 0,686. Mỗi clip thành một cụm thường làm h cao và c thấp. Gộp mọi clip vào một cụm thường làm c cao và h thấp. V bằng 0,71 là điểm phân hoạch, không phải 71 phần trăm clip nhận dạng đúng. Tên hay số thứ tự cụm không ảnh hưởng phép chấm. Các trường hợp entropy bằng 0 được thư viện xử lý theo quy ước định nghĩa.

Câu chốt: Y là nhãn tham chiếu, Z là cụm

Căn cứ: D PDF 149–155, CL

## 20. V toàn tập và V tách ngày khác giao thức

V toàn tập chấm phân hoạch được học từ toàn bộ 493 clip. V tách ngày học bốn ngày, giữ riêng ngày thứ năm và lặp đủ năm fold. Mỗi seed có năm giá trị V của năm ngày. Lấy trung bình đều các ngày rồi trung bình năm seed. Không gộp mã cụm của năm mô hình thành một phân hoạch vì các mã không có danh tính chung. Trong giao thức hiện tại, LDA và V7 chuyển cụm sang clip mới bằng bộ gán 5 láng giềng trên histogram đã cố định trọng số train. Đây không phải suy luận posterior LDA hoặc Nyström thuần gốc. K-medoids gán theo medoid train gần nhất. Toàn bộ lượt ghi hình nằm về một phía của phép chia. Hai cột trả lời hai mục tiêu khác nhau nên không lấy hiệu trực tiếp để kết luận nguyên nhân.

Câu chốt: Mỗi fold học từ vựng và trọng số từ train

Căn cứ: CL, AD


---

# Lời nói cho slide 21-22

## 21. Brier chấm xác suất vùng tương lai

V8 dự báo một phân phối xác suất p trên 15 vùng hình học. Với mỗi bước tương lai, nhãn đích là one-hot, nghĩa là vùng thật nhận 1 và vùng khác nhận 0. Brier là tổng bình phương sai số theo vùng. Trung bình qua các bước tương lai cho công thức tổng p bình phương trừ hai lần tích p với tần suất đích y, cộng 1. y ở đây là phân phối tần suất tương lai. Không thay công thức bằng khoảng cách bình phương giữa p và histogram y vì phần hằng số sẽ khác. Code chấm trung bình các cửa sổ trong từng lượt ghi hình, sau đó trung bình các lượt. none là một vùng hợp lệ. unknown được loại riêng. Brier thấp không tự bảo đảm quyết định chọn vật thể có accuracy cao.

Câu chốt: Chỉ số chính: h16/grid, trung bình theo lượt ghi hình

Căn cứ: V8

## 22. V1 và V2 chưa xác nhận lợi ích trọng số

V1 thử trọng số tin cậy từ khớp và xương, cân bằng các nhóm graphlet, rồi đồng thuận nhiều lần LDA. Cấu hình chính kết hợp trọng số và cân bằng cho trung bình V 0,58716, thấp hơn nguồn 0,61334 trên cùng 493 clip và các seed 0 đến 9. Nhánh chỉ trọng số có tín hiệu tốt ở kết quả đồng thuận thăm dò. V2 giữ nhánh đó và kiểm tra bốn nhóm seed mới từ 10 đến 49. Chênh lệch trung bình so với đồng thuận nguồn là âm 0,01419. Ba trong bốn nhóm giảm điểm. Tín hiệu ban đầu không được xác nhận. Các seed mới vẫn sử dụng dữ liệu Leeds cũ. Kết luận này nói về cấu hình đã thử, không phủ định mọi phương pháp trọng số tin cậy.

Câu chốt: Cùng 493 clip, từng phiên bản có nhóm seed riêng

Căn cứ: V1, V2


---

# Lời nói cho slide 23-24

## 23. V3 thêm chủ đề nền làm giảm điểm

V3 đặt giả thuyết rằng những quan hệ tĩnh phổ biến có thể che tín hiệu hoạt động. Mô hình thêm một chủ đề nền và 11 chủ đề hoạt động. Prior nền được tạo từ tần suất và độ phổ biến từ trong corpus. Cấu hình chính đạt 0,55675. Đối chứng cùng engine với 11 chủ đề đạt 0,62236. Đối chứng nền đều cũng cao hơn cấu hình chính. Các graphword nổi bật của nền phần lớn chứa Away và QTC 0,0. Điều này xác nhận mô hình có học phần quan hệ tĩnh thường gặp. Nó chưa chứng minh quan hệ đó vô ích. Danh tính vật thể vẫn có thể chứa thông tin hoạt động. Nguyên nhân chính của việc giảm điểm chưa được cô lập bằng thực nghiệm.

Câu chốt: Seed 50–59, chấm đủ 493 clip

Căn cứ: V3

## 24. V4 bổ sung bốn pha thời gian

V4 giữ graphlet nguồn và bổ sung vị trí xuất hiện trong bốn phần của clip. Một phần thông tin tĩnh vẫn được giữ. Phép phân bổ số đếm nguyên bảo toàn tổng token và lề từng graphword. V4 cũng điều chỉnh eta để giữ tổng khối lượng prior khi từ vựng mở rộng. Cấu hình chính đạt 0,61785, đối chứng nguồn đạt 0,61246 và bản xáo đạt 0,60346. Mức tăng trung bình so với nguồn là khoảng 0,00540. Khoảng bất định của chênh lệch chứa 0, tiêu chí cải tiến không đạt. Nhánh thời gian đã xuất hiện từ V4. Kết quả ba phần ở giai đoạn sau là một thiết kế và bộ học khác, không phải lần đầu dự án xét thời gian.

Câu chốt: Thời gian đã được thử từ V4

Căn cứ: V4


---

# Lời nói cho slide 25-26

## 25. V5 kiểm tra lại đồng thuận theo pha

Đồng thuận trên seed phát triển của V4 có điểm tăng. V5 khóa cách biểu diễn và kiểm tra bốn nhóm seed mới, mỗi nhóm gồm mười lần LDA cho từng phương pháp. Điểm trung bình đồng thuận nguồn là 0,64047, bản thời gian thật là 0,64749 và bản xáo là 0,64230. Chênh so với nguồn chỉ khoảng 0,00702. Các khoảng bất định so với nguồn và so với xáo đều chứa 0. Vì vậy sáu tiêu chí tăng điểm đặt trước đều không đạt. Không chọn riêng nhóm seed tốt để thay kết luận. Xáo pha ở nhánh này đồng thời làm đổi liên hệ vị trí, thời lượng và cách làm tròn token. Đây là đối chứng có giới hạn, không phải phép chứng minh nhân quả thuần túy về thứ tự.

Câu chốt: Seed 70–109, 4 nhóm đồng thuận

Căn cứ: V5

## 26. V6 hợp nhất đồ thị chưa hơn nhánh đơn

V6 xây một đồ thị từ graphword và một đồ thị từ phân phối topic LDA đã đồng thuận. Cấu hình chính trộn hai đồ thị với trọng số bằng nhau rồi phân cụm phổ. Nó đạt 0,66325, cao hơn đồng thuận nguồn 0,65789 một mức nhỏ. Nhánh chỉ dùng đồ thị graphword đạt 0,69794. Phần hợp nhất thấp hơn nhánh đơn khoảng 0,03469 và không đạt tiêu chí. Từ tín hiệu của ablation này, V7 chọn đồ thị graphword với các tham số giữ nguyên để kiểm tra tiếp. Đây là lựa chọn sau khi quan sát kết quả V6 và được công khai. Nó không biến V6 thành một thí nghiệm thành công. Dữ liệu vẫn là bộ đã khảo sát.

Câu chốt: V7 tiếp nối tín hiệu của ablation graphword

Căn cứ: V6


---

# Lời nói cho slide 27-28

## 27. V7 thay bước phân nhóm graphlet

V7 giữ graphlet nguồn và đổi bộ phân nhóm. Mỗi clip trở thành một nút trong đồ thị láng giềng. Số láng giềng là ceil căn bậc hai số clip train, nên với 493 clip là 23. Trọng số cạnh dùng khoảng cách giữa hai vector, chia theo thang khoảng cách cục bộ của hai nút. Ma trận kề đối xứng lấy hợp hai danh sách láng giềng. Phân cụm phổ sử dụng các vector riêng của Laplacian chuẩn hóa rồi gán cụm. V7 lịch sử dùng cluster_qr và đạt 0,69794. V7–2017 dùng bước gán k-means phù hợp khung kỹ thuật cổ điển đã chọn. Phân cụm phổ và local scaling là các thành phần đã có. Dự án không nhận phát minh thuật toán phân cụm mới.

Câu chốt: V7 lịch sử dùng cluster_qr, V7–2017 dùng k-means

Căn cứ: V7, CL

## 28. V7 cải thiện so với LDA trong phép so tương ứng

V7 lịch sử so với bốn nhóm đồng thuận LDA mới cho trung bình nguồn 0,62514 và V7 là 0,69794. Khoảng chênh theo nhóm nằm phía dương trong giao thức đó. Đối chứng dùng bandwidth toàn cục còn đạt 0,70489, nên local scaling chưa được chứng minh là cần thiết. Trong bảng mới dùng seed 501 đến 505, V7–2017 đạt 0,68112 trên toàn tập. PCA32 đạt 0,68519 ở cùng bảng toàn tập và chạy lại trong lần chuẩn bị báo cáo đã khớp. Em không ghép điểm của V7 cũ và V7–2017 như cùng một thuật toán. Mốc PCA tách ngày trong bảng lịch sử thiếu script kiểm tra đã bị dọn. Nó được ghi riêng trong hướng dẫn và không làm căn cứ chính của kết luận tách ngày.

Câu chốt: Các hàng thuộc hai phép so, không gộp thành một bảng xếp hạng

Căn cứ: V7, AD, CHECK


---

# Lời nói cho slide 29-30

## 29. V8 chuyển sang dự báo vùng tương lai

V8 giải một mục tiêu khác với phân cụm clip. Tại mỗi điểm cắt, mô hình dùng lịch sử 16 bước, stride 8, để dự báo phân phối các vùng tương tác trong 16 bước sau. Mục tiêu chính có 2.397 cửa sổ từ 147 clip và 81 lượt ghi hình. Các phương pháp dùng cùng mặt nạ đủ chân trời. Ngày 05/04 dùng phát triển, ngày 06/04 dùng chọn đối chứng. Các ngày 07, 08 và 11/04 dùng đánh giá dự báo trước khi học từng lượt. Anchor và audit được tách khỏi train theo lượt ghi hình. Các ngày đó là năm 2016 trong bộ Leeds. Việc chuẩn bị báo cáo diễn ra tháng 10/2026. Timestamp bất thường khiến chân trời được diễn giải bằng bước quan sát.

Câu chốt: Đánh giá hồi cứu trên Leeds, chưa thử robot thật

Căn cứ: V8

## 30. V8 thử cập nhật và tách trạng thái

Biểu diễn V8 dùng QSR và PCA32 cùng lõi Gamma-GWR có ngữ cảnh. Sau mỗi năm lượt đủ điều kiện, hệ có thể tạo một ứng viên cập nhật. Trạng thái có lỗi cao và đủ dữ liệu được thử tách bằng k-means hai nhóm trên ngữ cảnh đã quan sát. Mỗi nhánh cần đủ mẫu. Ứng viên và mô hình hiện hành dự báo song song trên năm lượt tiếp theo. Cổng duyệt yêu cầu Brier giảm ít nhất 0,005 và lỗi anchor tăng không quá 0,01. Có 33 cập nhật được duyệt, trong đó 23 lần có tách trạng thái, cộng trên năm seed. Đây là số lần cập nhật, không phải 23 loại hành vi mới. Bản bỏ guard cho kết quả giống bản đầy đủ trong đợt này vì guard không loại thêm ứng viên.

Câu chốt: 33 cập nhật được duyệt, gồm 23 lần tách trên 5 seed

Căn cứ: V8


---

# Lời nói cho slide 31-32

## 31. V8 chưa vượt các đối chứng chính

Brier thấp hơn tốt hơn. V8 đầy đủ đạt 0,35899. V8 cố định là 0,36702, nên cải thiện tương đối khoảng 2,19 phần trăm, dưới mục tiêu 5 phần trăm đã khóa. V7 học lại đạt 0,33989 và chỉ cập nhật decoder đạt 0,35079. V8 không tách đạt 0,35820. Như vậy việc tách trạng thái chưa thể hiện giá trị bổ sung so với các ablation phù hợp. V7 học lại có ngân sách lịch sử khác V8, nên em dùng thêm decoder-only và no-split để phân tích cơ chế. Online LDA là một đối chứng thích nghi có kết quả 0,34455 trong cùng bài toán Brier. Không chuyển các điểm Brier này sang V-measure hoặc tỷ lệ chính xác. Kết luận V8 chưa đạt giữ nguyên theo thiết kế đã khóa.

Câu chốt: h16/grid, 5 seed, cùng 81 lượt đủ điều kiện

Căn cứ: V8

## 32. Ba đoạn giữ vị trí đầu giữa cuối

Cách chia ba phần dùng toàn bộ độ dài clip T. Với graphlet xuất hiện từ s đến e, lấy trung điểm (s+e)/2 và chia cho T/3 để xác định phần 0, 1 hoặc 2. Mỗi lần xuất hiện chỉ vào một phần. Nối ba histogram theo đúng vị trí và áp dụng TF–IDF, phân cụm phổ. Tổng ba histogram phải khôi phục histogram nguồn. Đây là phép chia hình học theo thời gian tương đối. Chưa có nhãn giai đoạn để xác nhận ba phần là chuẩn bị, thao tác và thu hồi. Cách làm cần biết độ dài clip, nên thuộc phân tích offline. Trong đợt chuẩn bị này em tái tạo histogram từ interval cache còn có và chạy lại đủ sáu phép chia, năm seed. Hai điểm báo cáo khớp kết quả đã lưu.

Câu chốt: Ba phần bằng nhau chưa có nhãn giai đoạn ngữ nghĩa

Căn cứ: AD, CHECK


---

# Lời nói cho slide 33-34

## 33. Ba đoạn nổi bật trên toàn tập

Trong cùng giao thức chấm, ba đoạn với spectral đạt V toàn tập 0,71271. V7–2017 đạt 0,68112. Khi giữ riêng ngày, ba đoạn đạt 0,59030 và V7–2017 đạt 0,58671. Histogram với k-medoids đạt 0,65796 ở cột tách ngày. Các cột được tính bằng cách khác nhau đã giải thích. Không thể lấy mức giảm giữa hai cột rồi quy hết cho ranh giới chia đoạn. Chẩn đoán cũ ghi nhận đặc trưng theo pha thưa hơn và độ phủ từ vựng test thấp hơn. Nó còn có ảnh hưởng khác biệt dữ liệu giữa ngày và cơ chế chuyển cụm. Chưa có thí nghiệm cô lập đầy đủ từng nguyên nhân. Điểm 0,71271 là kết quả của bản ba phần, ARI tương ứng là 0,51038.

Câu chốt: Trung bình 5 seed, mỗi ngày giữ riêng ở cột phải

Căn cứ: CL, AD, CHECK

## 34. DTW ghép chuỗi có tốc độ khác nhau

DTW so các phần tử hai chuỗi bằng một ma trận chi phí cục bộ. Với graphlet, chi phí là một trừ cosine của hai vector. Quy hoạch động chọn đường đi tổng chi phí thấp nhất với ba bước: chéo, dọc hoặc ngang. Code hiện tại chia tổng tối ưu cho n cộng m. Đây không phải chia theo độ dài đường đi tối ưu và cũng không có mô hình thời lượng riêng. Nhánh chuỗi cổ điển đã thử 270 lượt. Skeleton trực tiếp có V toàn tập 0,32284. Thêm khoảng cách đến vật thể đạt 0,54195. Chuỗi graphlet cửa sổ 8 với DTW đạt 0,58487 toàn tập và 0,60033 tách ngày. Chưa vượt histogram với k-medoids. Các giá trị này thuộc cấu hình đã thử.

Câu chốt: Graphlet cửa sổ 8: V toàn tập 0,58487, tách ngày 0,60033

Căn cứ: CL


---

# Lời nói cho slide 35-36

## 35. Phân đoạn thích nghi chọn số đoạn riêng

Nhánh thích nghi tạo histogram cho các cửa sổ bốn bước. Mỗi lần graphlet đóng góp khối lượng theo tỷ lệ chồng lấn với từng cửa sổ, nên tổng khối lượng được bảo toàn. Sau TF–IDF, quy hoạch động tìm các ranh giới để giảm tổng độ phân tán trong đoạn và phạt thêm đoạn. Mức phạt lấy thang biến động từ train nhân log độ dài chuỗi cửa sổ. Mỗi đoạn thường cần ít nhất hai cửa sổ cơ sở, trừ clip ngắn. Đây là DP chính xác, không dùng cắt tỉa PELT. Trong cấu hình chính toàn tập, số đoạn dao động từ 1 đến 56 và trung vị là 6. Những đoạn này ổn định theo biểu diễn. Chúng chưa có tên hành động ngữ nghĩa. Sau chia đoạn, DTW so chuỗi và k-medoids phân nhóm.

Câu chốt: Số đoạn toàn tập: 1–56, trung vị 6

Căn cứ: AD

## 36. Chia thích nghi chưa đạt tiêu chí cải tiến

Cấu hình thích nghi chính đạt V tách ngày 0,55813. Đối chứng chia đều cùng số đoạn đạt 0,54974. Chênh lệch 0,00839 có khoảng 95 phần trăm từ âm 0,01656 đến dương 0,03135. Chưa xác nhận vị trí ranh giới thích nghi có lợi. Histogram và medoids đạt 0,65796, còn graphlet cửa sổ 8 với DTW đạt 0,60033. Cấu hình chính thấp hơn cả hai. Ba nhóm cửa sổ đều với DTW đạt 0,59212. Hai mức phạt phụ chỉ là phép thử độ nhạy và không thay cấu hình chính. Tổng 210 mô hình thích nghi đã lưu. Khoảng bất định dùng bootstrap theo lượt ghi hình và giữ mô hình cố định. Kết quả chưa bao gồm bất định do chọn cấu hình qua nhiều vòng khảo sát.

Câu chốt: ΔV thích nghi so với chia đều: +0,00839, khoảng 95% chứa 0

Căn cứ: AD


---

# Lời nói cho slide 37-38

## 37. Mốc cuối luận án và Online LDA đã chạy

Phải so với phần cuối luận án, ngoài B1. Bảng 7.1 của Duckworth chấm học tăng dần bằng V-measure: VB LDA đạt 0,66 trên 493 quan sát, LDA batch đạt 0,71 trên 486 quan sát và SVM có giám sát đạt 0,73. Luận án dùng các vật thể SOMa, khởi tạo rồi mở rộng từ vựng và số topic, cuối cùng có 13 topic. Trong dự án, Online LDA của V8 đã chạy với alpha 1,5, eta 0,65, K cố định 12 và từ vựng cố định trên 14 vật thể tự động. Điểm 0,34455 là Brier dự báo vùng, thấp hơn V8 0,35899 trong cùng giao thức. Đây là đối chứng thích nghi từ phương pháp nguồn. Nó chưa tái lập nguyên vẹn D1 và chưa chứng minh vượt mốc V 0,66. Các điểm V và Brier không so thứ tự trực tiếp.

Câu chốt: Online LDA trong V8 chưa tái lập nguyên vẹn điều kiện D1

Căn cứ: D PDF 172–175, V8

## 38. Hướng tiếp theo kiểm tra cách đặt ranh giới

Đây là đề xuất tiếp theo, chưa có kết quả mới. Em đề xuất khóa một giao thức có cùng đặc trưng, phép đo khoảng cách và bộ phân cụm để cô lập ảnh hưởng ranh giới. Nhánh chia đều có thể khảo sát n bằng 2, 3, 4, 6 trong một tập phát triển đã tách. Nhánh thích nghi phải so thêm chia đều cùng số đoạn. Có thể kiểm tra độ nhạy khi co giãn tốc độ hoặc nhiễu nhẹ, đồng thời báo mức thay đổi của số đoạn và điểm phân cụm. Một tập clip nhỏ được gán ranh giới bằng người có thể giúp kiểm tra ý nghĩa đoạn. Việc này cần được thực hiện và lưu như một phần nghiên cứu mới. Các ngưỡng và tiêu chí dừng cần khóa trước phép xác nhận tiếp theo.

Câu chốt: Đề xuất chưa thực hiện, không có số đo mới

Căn cứ: AD, D PDF 180–181


---

# Lời nói cho slide 39-40

## 39. Ghép thời gian cần giữ ranh giới lượt ghi hình

Luận án đã có C1 ghép clip thành quan sát nhiều hoạt động. Cosine topic trung bình 0,90 của LDA ở C1 là độ tương đồng topic, không phải accuracy 90 phần trăm. Trong dự án, các nhánh sau V8 đã so lịch sử giữ thứ tự, bỏ thứ tự, xáo thứ tự và chỉ hiện tại. Chưa có bằng chứng đủ vững về phần lợi ích riêng của thứ tự. Bước tiếp theo em đề xuất ghép theo recording và thứ tự frame thực đã kiểm tra, giữ ranh giới quan sát và không nối tùy ý hai clip khác ngày. Muốn học chuyển giữa hoạt động phải kiểm tra khoảng mất quan sát và phần N/A bị loại khỏi bộ segmented. Có thể bắt đầu bằng một đích rõ: vật thể khác đầu tiên sau điểm cắt. Không dùng thông tin độ dài clip tương lai ở đầu vào dự báo.

Câu chốt: Phép ghép mới cần xác minh phần dữ liệu bị cắt và khoảng trống

Căn cứ: D PDF 162–170, 180–181, V8, IN

## 40. Ưu tiên một mục tiêu và một phép xác nhận

Kết quả hiện có gồm tái lập gần đúng B1 LDA, các kết quả âm V1 đến V6, cải thiện toàn tập của V7, benchmark V8 và các phép chia đoạn. Ba phần có tín hiệu trên toàn tập. Histogram với medoids là đối chứng mạnh khi giữ riêng ngày. V8 và chia thích nghi chưa đạt tiêu chí đã khóa. Em đề xuất ưu tiên nghiên cứu biểu diễn thời gian gắn với mục tiêu dùng trên ngày mới và một phép xác nhận được chốt trước. Nếu phạm vi khóa luận chuyển sang chi phí cập nhật, nhánh cộng dồn thống kê đã có bằng chứng cụ thể: giảm khoảng 98 phần trăm CPU riêng bước cập nhật so với tính lại cùng thống kê, xác suất khớp. Nó chưa phải hệ robot nhanh hơn 98 phần trăm. Quyết định buổi báo cáo cần chốt mục tiêu chính, dữ liệu xác nhận và mức đóng góp cần đạt.

Câu chốt: Cập nhật cộng dồn là hướng phụ đã có bằng chứng về chi phí

Căn cứ: CL, AD, V8, IN


---

# Thuật ngữ: khai phá mẫu

### Sự kiện, chuỗi và chuỗi con

Một sự kiện giữ ký hiệu và thời điểm. Chuỗi giữ thứ tự các sự kiện. Chuỗi con có thể bỏ qua phần tử ở giữa. Đoạn liên tiếp yêu cầu các phần tử đứng sát nhau. CloSpan trong LP-Mine và bước mở rộng cặp liền kề của FPAM cần được diễn giải theo đúng từng cơ chế.

### Support và độ tin cậy của luật

Support là số đơn vị chứa mẫu chia tổng đơn vị. Luật B suy ra A dùng tỷ lệ s(A cùng B)/s(B). Ví dụ tự dựng: 6 ngày, 3 ngày có B, 2 ngày có cả A và B. Support chung là 2/6. Tỷ lệ có điều kiện là 2/3. Cần nói rõ mẫu số trước khi so số.

### Frequent, closed và maximal

Frequent nghĩa là support đạt ngưỡng. Closed nghĩa là không có mẫu lớn hơn chứa nó và giữ nguyên support. Maximal nghĩa là không có phần mở rộng còn frequent. Closed thường giữ nhiều thông tin tần suất hơn maximal.

### CLOSET+ và CloSpan

CLOSET+ khai phá tập mục đóng thường xuyên. CloSpan khai phá chuỗi đóng thường xuyên. Tên thuật toán đến từ paper. Mã tham chiếu LP-Mine trong dự án chưa được xác nhận tương đương hoàn toàn các cài đặt nguồn và cấu hình coreset.

### OPTICS

OPTICS tổ chức các điểm theo cấu trúc mật độ và khoảng cách tiếp cận. LP-Mine dùng nó để gom stay point thành địa điểm. Phát hiện stay point và gom stay point là hai bước khác nhau. Ngưỡng GPS không chuyển trực tiếp thành ngưỡng tương tác tay-vật thể.

### FPAM, HAM và AAM

FPAM tìm mẫu thường xuyên hoặc định kỳ. HAM đặt mẫu vào cây ngày, giờ, hoạt động, sự kiện. AAM theo dõi đổi giờ, thời lượng hoặc chuỗi. Phản hồi người dùng là một phần của hệ Rashidi. Dự án hiện có phân tích và demo khái niệm, chưa có toàn hệ chạy lại.

Căn cứ: LP PDF 4-8; R PDF 30-53, 89-96.


---

# Thuật ngữ: biểu diễn hoạt động

### QSR và Allen

QSR mô tả quan hệ định tính như mức gần-xa hoặc tiến gần-ra xa. Allen mô tả quan hệ thời gian giữa hai khoảng: hai khoảng liền nhau và không có bước trống là meets trong biểu diễn thời gian rời rạc của luận án; chồng lấn một phần là overlaps. Quan hệ định tính giảm độ nhạy với giá trị tọa độ cụ thể, đồng thời làm mất một phần chi tiết số.

### Graphlet và graphword

Graphlet là mẫu đồ thị cục bộ có nhãn. Từ vựng graphword gán mã cho các cấu trúc để đếm. Trong luận án, nút interval graph chứa bộ thực thể và QSR của một khoảng. QSRLib có cấu trúc activity graph riêng với nút thực thể, quan hệ không gian, quan hệ thời gian. Mã băm của mẫu không phải nhãn “pha trà” hoặc “rửa bát”.

### Histogram

Vector h có một ô cho mỗi graphword, h[j] là số lần graphword j xuất hiện. Ví dụ [3,1,2] chỉ minh họa. Graphlet giữ thời gian bên trong mẫu; histogram toàn clip cộng các lần xuất hiện nên mất vị trí của từng lần trong clip.

### TF-IDF và L2

Trong nhánh V7: x[i,j] = log(1+h[i,j]) × log(N/df[j]), rồi chia vector cho chuẩn L2. df[j] đếm số clip train có từ j. Chỉ giữ df ≥ 6. Khi chấm ngày riêng, mọi df và IDF phải fit trên bốn ngày train. Không lấy ngày test để cập nhật IDF.

### LSA và LDA

LSA dùng SVD trên bảng trọng số để có biểu diễn ít chiều. LDA mô hình hóa mỗi clip như hỗn hợp topic và mỗi topic như phân phối graphword. LDA Gibbs nguồn dùng số đếm nguyên. Topic là nhóm thống kê cần chấm và diễn giải, chưa tự là tên hoạt động.

### PCA, k-means và k-medoids

PCA giữ các hướng biến thiên lớn. K-means dùng tâm trung bình trong không gian vector. K-medoids chọn các mẫu thật làm đại diện và dùng ma trận khoảng cách, phù hợp khoảng cách DTW. Điểm của cả pipeline còn phụ thuộc biểu diễn và cách chuyển cụm sang dữ liệu giữ riêng.

Căn cứ: D PDF 83-85, 143-155; mã features.py, learning.py, pipeline.py và classical_sequence_study/core.py.


---

# V-measure: ý nghĩa và cách tính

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

# Toàn tập, ngày giữ riêng và bất định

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

# Brier: phép đo dự báo trong V8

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

# Thuật ngữ: đồ thị và phân đoạn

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

# Thuật ngữ: học và cập nhật theo thời gian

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

# Gợi ý trả lời cô 1/4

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

# Gợi ý trả lời cô 2/4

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

# Gợi ý trả lời cô 3/4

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

# Gợi ý trả lời cô 4/4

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

# Danh mục nguồn 1/2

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

# Danh mục nguồn 2/2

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
