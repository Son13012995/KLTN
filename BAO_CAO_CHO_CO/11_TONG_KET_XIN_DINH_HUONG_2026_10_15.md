# Tổng kết công việc và nội dung xin cô định hướng

Tổng hợp ngày 15/10/2026, dựa trên các kết quả thực nghiệm đã lưu đến ngày 14/10/2026. Tài liệu này tổng hợp báo cáo ba phần thời gian người học cung cấp, các phép kiểm tra độc lập và các nhánh đã thực hiện trong dự án. Mục đích là chuẩn bị trao đổi với giảng viên; chưa khẳng định khóa luận đã hoàn thành hoặc đã có thuật toán mới.

## 1. Điều muốn cô nắm ngay

Em đã đi từ đọc tài liệu, chọn hướng, tái lập gần đúng phương pháp nguồn đến xây dựng các đối chứng, thử cải tiến và kiểm tra ngày chưa học. Có kết quả cải thiện trên bộ dữ liệu đang khảo sát, có một kết quả giảm chi phí cập nhật, nhưng chưa có cải tiến chất lượng đủ bền vững khi chuyển ngày hoặc bằng chứng ứng dụng robot thật. Điều cần cô giúp chốt là câu hỏi nghiên cứu chính, mức đóng góp phù hợp và phép kiểm chứng tiếp theo.

## 2. Các thuật ngữ nói bằng ngôn ngữ đời thường

| Từ chuyên môn | Nghĩa dễ hiểu |
|---|---|
| Học không giám sát | Máy tự gom các ví dụ giống nhau mà không được cho tên hành vi để học; tên có sẵn được dùng sau để chấm. Việc chọn cấu hình sau khi xem điểm vẫn cần công khai. |
| Skeleton | Bộ tọa độ các khớp cơ thể, giống hình người bằng các chấm và đoạn thẳng. Dự án nhận đầu vào có sẵn, không tự huấn luyện mạng trích khớp từ video. |
| QSR — quan hệ không gian định tính | Mô tả kiểu gần/xa hoặc quan hệ chuyển động giữa người và vật thể, thay vì chỉ dùng tọa độ số. |
| Graphlet | Một mẫu đồ thị nhỏ mô tả một số quan hệ và diễn biến cục bộ của chúng; có thể hình dung như một mảnh mô tả hành vi. Nó đã chứa thông tin thời gian cục bộ. |
| Histogram | Bảng đếm mỗi loại mẫu xuất hiện bao nhiêu lần; giống đếm nguyên liệu trong món ăn nhưng không ghi đầy đủ thứ tự chế biến. |
| LDA | Cách tìm các nhóm mẫu thường cùng xuất hiện, từ đó biểu diễn clip bằng các chủ đề ẩn. Đây là một nhánh học của Duckworth được chọn tái lập. |
| Phân cụm phổ, hay spectral clustering | Nối các clip giống nhau thành một mạng rồi chia mạng thành các nhóm. Đây là thành phần chính của V7. |
| PCA | Cách nén bảng đặc trưng nhiều cột thành ít cột, giữ các hướng biến thiên lớn. PCA32 giữ 32 chiều. |
| K-means | Gom mẫu quanh các điểm trung tâm tính bằng trung bình. |
| K-medoids | Gom mẫu quanh những clip đại diện có thật trong dữ liệu; tiện dùng với phép so chuỗi. |
| DTW — Dynamic Time Warping | Ghép hai chuỗi đúng thứ tự dù một chuỗi diễn ra nhanh/chậm hoặc dài/ngắn hơn. Ví dụ “với–chạm–rút” và “với–với–chạm–chạm–rút”. DTW so khớp sau khi đã có đoạn, không tự phát hiện ranh giới đoạn. |
| V-measure | Điểm 0–1 đánh giá nhóm có bị trộn hành vi hoặc chia vụn cùng một hành vi không; cao hơn tốt hơn. Điểm 0,71 không phải 71% độ chính xác. |
| ARI | Điểm bổ sung xem các cặp clip có được đặt cùng/tách nhóm phù hợp với nhãn tham chiếu không, có hiệu chỉnh mức trùng hợp ngẫu nhiên. |
| Brier | Điểm phạt cho dự báo xác suất sai; thấp hơn tốt hơn. Dùng cho dự báo vùng/vật thể tương lai, khác câu hỏi của V-measure. |
| Đối chứng | Phương pháp làm mốc so sánh, giống đặt hai cách làm cạnh nhau trong cùng điều kiện để biết phần thêm vào có giúp ích không. |
| Seed | Con số cố định điều khiển phần ngẫu nhiên của lần chạy. Chạy nhiều seed kiểm tra độ ổn định, không tạo thêm dữ liệu độc lập. |
| Kiểm tra tách ngày | Học từ bốn ngày rồi kiểm tra ngày còn lại, luân phiên đủ năm ngày; kiểm tra ngày khác trong cùng môi trường đã biết. |
| Tái lập gần đúng | Làm lại từ tài liệu/mã/dữ liệu có thể tiếp cận, công khai các khác biệt còn lại; không đồng nghĩa khớp toàn bộ thực nghiệm tác giả. |

## 3. Toàn bộ các chặng chính đã làm

| Chặng | Đã làm gì | Kết quả và vướng mắc cần nói với cô |
|---|---|---|
| Đọc và chọn tài liệu | So sánh Duckworth 2017, Rashidi 2007 và LP-Mine 2009. Đã thử dựng nhánh LP-Mine; Rashidi có phân tích nguồn và minh họa. | Chọn Duckworth vì khớp bài toán quan sát hành vi và có dữ liệu/mã để kiểm tra. LP-Mine chưa xác minh được đúng tập mẫu và toàn bộ quy trình gốc; không tuyên bố tái lập thành công cả ba tài liệu. |
| Tái lập Duckworth | Dựng xử lý dữ liệu khớp cơ thể, vị trí robot/vật thể, quan hệ định tính, graphlet và bảng đếm; chạy nhánh LDA. | Mốc gần điều kiện nguồn: V khoảng 0,622 trên 486 clip so với nguồn 0,63 trên 487 clip. Còn khác từ vựng và môi trường mã gốc. Trên toàn bộ 493 clip, điểm phụ thuộc cấu hình/seed; không trộn các mốc này. |
| V1–V6 | Thử trọng số tin cậy/cân bằng, kết hợp nhiều lần phân nhóm, mô hình nền, thông tin theo pha thời gian và kết hợp đồ thị. | Phần lớn chưa đạt tiêu chí cải tiến đã đặt hoặc chênh lệch chưa rõ. V4/V5 đã thử thông tin thời gian nên không nói trước đây chưa ai trong dự án thử thời gian. Giữ kết quả âm để giải thích quá trình nghiên cứu. |
| V7 | Giữ graphlet, đổi cách phân cụm sang mạng lân cận và phân cụm phổ. | V7 cũ đạt 0,69794 toàn tập; bản V7–2017 dùng bước gán nhóm cổ điển hơn đạt khoảng 0,681. Lợi thế trước LDA có thật trong các phép so tương ứng, nhưng PCA là đối chứng cạnh tranh. Những thành phần này đã có trước; chưa có thuật toán mới. |
| Nén đặc trưng và mạng nơ-ron ở giai đoạn trước | Đã khảo sát PCA, autoencoder (mạng tự nén rồi tái tạo dữ liệu) và học tương phản (mạng kéo hai cách nhìn cùng mẫu lại gần). | PCA32 đạt khoảng 0,688 trong bảng cũ, gần V7 cũ. Các cấu hình mạng được thử chưa cho ưu thế chung rõ rệt. Sau khi chốt yêu cầu phương pháp cổ điển, các nhánh mới không dùng các mạng này. Không nói toàn bộ lịch sử dự án chưa từng dùng mạng nơ-ron. |
| V7–2017 và V8 cho dự báo | Thử dùng phần đã quan sát để dự báo vùng tương tác tương lai; V8 thử điều chỉnh/cấu trúc lại các trạng thái đã học. | Trong phép chấm vùng của V7–2017, V7 đúng khoảng 55,2%, thấp hơn giữ vùng hiện tại 75,6%. Trong bài toán Brier của V8, V7 học lại đạt 0,33989, tốt hơn V8 0,35899. Đây là các phép chấm khác nhau; chưa có robot thật. |
| Kiểm tra sau V8 | Thử dự báo vật thể khác đầu tiên, so thông tin hiện tại, quá khứ bỏ thứ tự, quá khứ giữ thứ tự và xáo thứ tự; có cả hồi quy và mô hình cây. | Quá khứ có thêm thông tin trong một số phép thử, nhưng chưa chứng minh lợi ích riêng của thứ tự đủ vững. Học lại có thể cải thiện dữ liệu mới nhưng làm kém đi trên dữ liệu cũ. Chưa đánh giá được bộ dữ liệu thứ hai đã xác minh nguồn. |
| Giảm chi phí cập nhật | Giữ cách biểu diễn/cụm, chỉ cộng thêm thống kê dự báo mới, thay vì tính lại các thống kê cũ từ đầu. | Xác suất dự báo khớp đối chứng giữ cùng biểu diễn trên 23.970 phân phối đã so. CPU của riêng bước cập nhật giảm khoảng 98%; không phải toàn hệ thống robot nhanh hơn 98%. Nguyên lý cộng dồn đã có, giá trị nằm ở triển khai và kiểm chứng. |
| Chuỗi cổ điển: 270 lượt | Thử skeleton trực tiếp, skeleton thêm vật thể, chuỗi histogram graphlet theo cửa sổ, DTW và k-medoids; so với LDA/V7/bảng đếm toàn clip và xáo thứ tự. | Không học một mạng mã hóa thời gian từ skeleton. Các thiết kế này chưa thắng đối chứng mạnh. Hai bản skeleton đạt V toàn tập khoảng 0,323 và 0,542; graphlet DTW 8 bước đạt 0,585. |
| Ba phần thời gian | Chia clip thành đầu–giữa–cuối bằng nhau; dùng bảng đếm riêng từng phần, hoặc kết hợp với bảng đếm toàn clip. Chạy lại báo cáo người học cung cấp và đối chiếu độc lập. | Điểm 0,71271 tái hiện được; hơn V7/PCA trên toàn tập trong phép so mới. Tuy nhiên ngày chưa học chỉ khoảng 0,590. Chưa xác nhận ba phần là ba giai đoạn hành vi có tên. |
| Chia đoạn thích nghi: 210 mô hình | Tự tìm nơi biểu diễn thay đổi để từng clip có số đoạn riêng; so với chia đều cùng số đoạn, xáo đoạn và mức phạt khác nhau. | Cấu hình chính có trung vị 6 đoạn, V toàn tập 0,563, tách ngày 0,558. Chưa cải thiện; cách đặt ranh giới chưa hơn rõ chia đều cùng số đoạn. |
| Kiểm tra tính đúng và lưu bằng chứng | Sửa cách đọc nhãn, kiểm tra dữ liệu, bảo toàn bảng đếm, tách lượt ghi hình/ngày, học trọng số từ train (phần được phép học), lưu mô hình và clip thuộc nhóm nào, tính lại điểm. | Lượt n-gram (đếm các cặp/bộ mẫu liên tiếp) cũ đọc cả mã lượt ghi hình làm nhãn, tạo 402 giá trị thay vì 11 hành vi; lượt sai được đánh dấu. Các thử sau đã sửa nhãn cần được phân biệt với lượt sai. Kiểm chứng đúng tính toán không đồng nghĩa phương pháp hiệu quả hay mới. |

Tổng 493 clip, 11 hành vi tham chiếu, 5 ngày và 210 lượt ghi hình. K=11 và clip đã được chia sẵn là giả định của thí nghiệm. Dữ liệu đã dùng nhiều lần để khảo sát nên các phép kiểm tra tiếp theo chưa phải xác nhận trên dữ liệu hoàn toàn mới.

## 4. Bảng nên đem theo khi gặp cô

Dùng bảng cùng giao thức sau, trung bình năm seed. Toàn tập là phân nhóm và chấm trên toàn bộ bộ sưu tập; tách ngày là chấm riêng từng ngày chưa học rồi trung bình đều. Không lấy một cột trừ cột kia để quy mọi chênh lệch cho một nguyên nhân.

| Phương pháp | V toàn tập | V tách ngày |
|---|---:|---:|
| LDA tái lập | 0,61491 | 0,56575 |
| V7–2017 | 0,68112 | 0,58671 |
| PCA32 + k-means | 0,68519 | 0,59581 |
| Histogram + k-medoids | 0,64492 | **0,65796** |
| Skeleton + DTW | 0,32284 | 0,39733 |
| Skeleton + vật thể + DTW | 0,54195 | 0,54477 |
| Graphlet cửa sổ 8 + DTW | 0,58487 | 0,60033 |
| Ba phần cố định + phân cụm phổ | **0,71271** | 0,59030 |
| Kết hợp bảng đếm toàn clip và ba phần | 0,69875 | 0,59606 |
| Chia đoạn thích nghi + DTW | 0,56280 | 0,55813 |

Mốc V7 0,69794 và PCA 0,68817 thuộc bảng lịch sử khác. Báo cáo ba phần dùng seed cũ có V7 0,68146 và bản kết hợp 0,69860; khác nhẹ với bảng mới do lần khởi tạo/cấu hình số học. Không ghép chúng như cùng một lượt so sánh.

## 5. Các vướng mắc thực sự cần xin cô giúp

1. **Câu hỏi nghiên cứu và tính mới.** Chưa có phần nào đủ căn cứ nhận là thuật toán mới. Cần cô xác định khóa luận nên đóng góp bằng cải tiến biểu diễn có đối chứng, khả năng dùng ngày mới, hay học cập nhật tiết kiệm tài nguyên.
2. **Hiệu quả trên dữ liệu chưa học.** Bản ba phần cao trên toàn tập nhưng không giữ được lợi thế khi đổi ngày. Chia thích nghi vừa thử cũng chưa giải quyết. Dấu hiệu khác biệt giữa ngày và đặc trưng theo pha ít lặp lại cần được kiểm chứng; chưa có nhãn giai đoạn để xác nhận ranh giới đúng/sai.
3. **Đối chứng đơn giản mạnh.** PCA và histogram + k-medoids cạnh tranh hoặc hơn các thiết kế phức tạp. Cần xem lợi ích thêm vào có xứng đáng và có phù hợp mục tiêu không.
4. **Ranh giới bài toán robot.** Phân nhóm clip, dự báo xác suất vùng và quyết định robot là ba mức khác nhau. Brier tốt không tự chứng minh robot hỗ trợ tốt; còn thiếu dữ liệu/đánh giá tương ứng.
5. **Dữ liệu và cách kiểm chứng tiếp.** Clip đã chia sẵn, biết số nhóm, dùng bản đồ vật thể chung; chưa xác nhận danh tính người giữa ngày. Cần cô giúp chọn bộ dữ liệu thứ hai hoặc một phép đánh giá đủ khả thi trong thời gian còn lại.
6. **Chọn hướng sau nhiều phép thử.** Đã xem nhiều điểm trên Leeds, nên chọn mô hình tốt nhất rồi gọi nó là kiểm chứng độc lập sẽ quá mạnh. Cần chốt một thiết kế và tiêu chí dừng trước lần xác nhận tiếp theo.

## 6. Sửa báo cáo ba phần trước khi gửi

| Câu đang viết | Cách trình bày phù hợp bằng chứng |
|---|---|
| “Tái lập chính xác 100% Duckworth” | “Tái lập gần đúng một nhánh, công khai khác biệt; chạy lại được các mốc nội bộ.” |
| “Mọi hành vi luôn có ba pha chuẩn bị–thao tác–thu hồi” | “Chia clip thành ba khoảng bằng nhau; chưa xác nhận ý nghĩa từng khoảng.” |
| “Graphlet chỉ có thông tin không gian, làm mất sạch thời gian” | “Graphlet chứa diễn biến cục bộ; bảng đếm toàn clip làm mất vị trí/tổ chức giữa các lần xuất hiện.” |
| “Xáo đoạn chứng minh toán học về nhân quả” | “Xáo đoạn làm giảm điểm, hỗ trợ vai trò của vị trí thời gian trong thiết kế này; các biến đổi khác cùng thay đổi nên chưa chứng minh nhân quả.” |
| “V=0,71271 và ARI=0,52270 của mô hình đề xuất” | “V=0,71271, ARI=0,51038 thuộc bản ba phần; ARI=0,52270 thuộc bản kết hợp, V=0,69860 trong lượt cũ.” |
| “Tăng 3,1% độ chính xác” | “Tăng khoảng 0,031 V-measure trên toàn tập trong phép so đó.” |
| “Bản kết hợp duy trì chuyển ngày tốt nhất” | “Bản kết hợp chưa hơn V7 trong phép chuyển ngày của chính báo cáo.” |
| “Tất cả nghiên cứu trước chưa làm chuỗi/thời gian” | “Chưa đủ căn cứ nhận khoảng trống toàn cầu; cần phân biệt đóng góp kế thừa và phần bổ sung cụ thể.” |
| “Có thể nhận biết pha để robot hỗ trợ đón đầu” | “Đây là khả năng ứng dụng cần nghiên cứu tiếp; hiện chưa kiểm tra nhận dạng pha hoặc robot thật.” |

Ý tưởng chia ô thời gian có tiền lệ, ví dụ [Laptev và cộng sự, 2008](https://www.di.ens.fr/~laptev/actions/). Quan hệ định tính kết hợp phân cụm phổ có tiền lệ ở [Sridhar, Cohn & Hogg, 2010](https://ojs.aaai.org/index.php/AAAI/article/download/7726/7587). Các tiền lệ này giúp đặt đúng mức đóng góp, không phủ nhận các kết quả thực nghiệm hiện có.

## 7. Lời trình bày có thể nói trực tiếp với cô

“Thưa cô, em xin báo cáo quá trình em đã làm và phần em đang cần cô định hướng.

Ban đầu em đọc, so sánh ba hướng tài liệu, sau đó chọn Duckworth để đi sâu vì phù hợp bài toán phân tích hành vi từ dữ liệu người và robot. Em đã dựng lại nhánh dùng tọa độ khớp cơ thể và quan hệ với vật thể để tạo các mẫu hành vi nhỏ, rồi gom các clip thành nhóm mà không dùng tên hành vi trong lúc học. Em tái lập gần mốc nguồn, nhưng vẫn còn khác biệt nên em chỉ nhận là tái lập gần đúng.

Sau đó em thử nhiều cách cải tiến: thay trọng số, kết hợp nhiều lần phân nhóm, thêm thông tin thời gian và đổi cách gom nhóm. V7 cải thiện điểm phân cụm so với LDA, tức cách học nhóm ban đầu em chọn từ Duckworth. Tuy nhiên, khi thêm các đối chứng đơn giản hơn, em thấy mức lợi thế của V7 không còn lớn như khi chỉ so với LDA. Các thành phần của V7 cũng đã có từ trước nên em chưa có căn cứ gọi đây là thuật toán mới.

Ở giai đoạn trước em có khảo sát một số mạng nơ-ron, nhưng sau khi chốt hướng phương pháp cổ điển, các nhánh mới không dùng mạng. Em đã thử cả hai cách: đi trực tiếp từ chuỗi tọa độ khớp cơ thể, và giữ các mẫu quan hệ của Duckworth rồi bổ sung thứ tự thời gian. Cách so chuỗi DTW, tức ghép các bước tương ứng dù thực hiện nhanh chậm khác nhau, chưa đem lại cải thiện đủ rõ.

Kết quả đáng chú ý hiện nay là chia clip thành ba phần đầu–giữa–cuối. Điểm V-measure, tức điểm đánh giá chất lượng gom nhóm chứ không phải tỷ lệ nhận dạng đúng, đạt khoảng 0,713 trên toàn tập và tái hiện được. Nhưng khi kiểm tra ngày chưa tham gia học, điểm còn khoảng 0,590; đối chứng bảng đếm toàn clip với cách chọn clip đại diện lại đạt khoảng 0,658. Em cũng đã thử để mỗi clip tự chia số đoạn khác nhau, nhưng cấu hình chính chỉ đạt khoảng 0,558 ở ngày mới. Vì vậy em chưa thể nói thêm thời gian hoặc chia đoạn tự động đã giải quyết được bài toán.

Em đã kiểm tra một số nguyên nhân: dữ liệu giữa các ngày khác nhau, các mẫu gắn với từng phần thời gian ít được gặp lại hơn, và các nhóm thay đổi khi học từ ít ngày hơn. Nhưng em chưa đủ bằng chứng quy kết nguyên nhân chính, cũng chưa chứng minh ba phần bằng nhau là ba giai đoạn hành vi thực.

Về hướng robot, em đã thử dự báo vùng và vật thể tương lai qua V8 cùng các mô hình tiếp nối. V8 chưa vượt đối chứng mạnh nhất và chưa có thử nghiệm robot thật. Một kết quả tích cực khác là giữ cách biểu diễn ổn định rồi chỉ cộng thêm thống kê mới: bước cập nhật rẻ hơn khoảng 98% so với tính lại cùng thống kê từ lịch sử, trong khi xác suất dự báo khớp đối chứng. Đây là cải thiện chi phí đã kiểm tra được, nhưng chưa phải nguyên lý thuật toán mới hoặc cải thiện độ chính xác.

Hiện em đã có dữ liệu, mã chạy, mô hình và kết quả lưu lại, gồm cả các thử nghiệm chưa thành công. Điều em còn thiếu là chốt một câu hỏi nghiên cứu chính và một phần đóng góp đủ rõ. Em mong cô giúp em xác định nên ưu tiên khả năng phân nhóm trên ngày mới, biểu diễn thời gian, hay cập nhật mô hình tiết kiệm tài nguyên; đồng thời chọn một phép kiểm chứng tiếp theo phù hợp thời gian và yêu cầu của khóa luận.”

## 8. Bốn câu nên hỏi cô để ra được quyết định

1. “Với yêu cầu khóa luận của em, cô kỳ vọng mức đóng góp nào: cải tiến thực nghiệm có đối chứng hay cần phát triển một cơ chế mới? Phần hiện có còn thiếu điều kiện quan trọng nào?”
2. “Giữa hướng ba phần thời gian có tín hiệu trên toàn tập và hướng cập nhật thống kê tiết kiệm chi phí có kiểm chứng tương đương, cô thấy em nên chọn câu hỏi nào làm trọng tâm?”
3. “Để xác nhận hướng được chọn, em nên ưu tiên bộ dữ liệu thứ hai, phân tích thêm các ngày thất bại, hay bổ sung nhãn giai đoạn cho một tập clip nhỏ? Cô có thể giúp em chọn phép kiểm tra và tiêu chí dừng cụ thể không?”
4. “Trong phạm vi khóa luận, phần phục vụ robot cần đạt đến mức nào: phân tích dữ liệu đã ghi, mô phỏng quyết định quan sát, hay thử robot thật? Em cần điều kiện nào để thực hiện mức đó?”

Mục tiêu của buổi trao đổi là chốt được **một trọng tâm, một phép kiểm chứng tiếp theo và mức hoàn thành cần đạt**, thay vì tiếp tục thêm mô hình chưa có câu hỏi rõ ràng.

## 9. Bằng chứng nên mang theo

- Báo cáo này và bảng kết quả ở mục 4.
- [Tái lập và các phiên bản đầu](06_BAO_CAO_SO_BO_2026_10_11.md).
- [V8 và giới hạn dự báo](../v8_predictive_structure/README.md).
- [Các phép thử sau V8 và cập nhật thống kê](../history_transition_study/README.md).
- [270 lượt nghiên cứu chuỗi cổ điển](../classical_sequence_study/BAO_CAO_NGHIEN_CUU.md).
- [Kiểm tra độc lập báo cáo ba phần](../_audit/temporal_phases_20261014/KET_LUAN_KIEM_TRA.md).
- [210 mô hình chia đoạn thích nghi và chẩn đoán ngày mới](../adaptive_graphlet_study/BAO_CAO.md).
- [DTW giải thích bằng ví dụ](../adaptive_graphlet_study/DTW_GIAI_THICH.md).

Nguồn trực tiếp của các điểm trong bảng chính: `classical_sequence_study/outputs/v1/evaluation.json`, `_audit/temporal_phases_20261014/results.json` và `adaptive_graphlet_study/outputs/v1/evaluation.json`. Kết quả cập nhật thống kê và giới hạn nằm trong `history_transition_study/followup_narrative.json` cùng các tệp bằng chứng được README của nhánh đó liên kết. Bản báo cáo người học gửi được đọc từ tệp đính kèm ngày 14/10/2026; các diễn giải sửa ở mục 6 không chỉnh sửa tệp đính kèm gốc.

