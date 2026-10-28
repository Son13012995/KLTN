# Rà soát bản sửa TSSC

Ngày rà soát: 28/10/2026.

Bản sửa dùng TSSC ba phân đoạn Spectral làm phương pháp phân cụm chính; TriG-LDA là mở rộng cung cấp phân phối chủ đề. Nội dung được chỉnh từ bản và ghi chú của người dùng, giữ tên đề tài chính thức và để trống thông tin cá nhân.

## Các lỗi trong feedback đã xử lý

| Nhóm | Nội dung đã sửa |
|---|---|
| Ký hiệu và lỗi đánh máy | Khôi phục nhãn z với chỉ số clip, số cụm K và các ký hiệu Θ, Φ, ρ; sửa dấu phân cách toán và lỗi dính chữ; công thức là đối tượng toán học Word có thể chỉnh sửa. |
| Thuật toán | Có thuật toán riêng cho TSSC, cập nhật hàng bằng chia đôi và học TriG-LDA. Các dòng dùng ký hiệu toán học thay cho chuỗi ASCII. |
| Hình minh họa | Sơ đồ dịch vụ và kiến trúc thể hiện TSSC chính, TriG-LDA bổ sung; biểu đồ dữ liệu có 11 lớp; các biểu đồ khảo sát và đối sánh chỉ còn điểm toàn tập. |
| Laplacian | Định nghĩa Dδ, L và Lsym; TSSC dùng Lsym, phạt MAP dùng L. |
| Chương thiết kế | Chương 3 dùng ký hiệu tổng quát và ngưỡng τdf. Số clip, số lớp và kích thước từ vựng chỉ được mô tả cụ thể trong Chương 4. |
| Thước đo | Khôi phục các đại lượng P, A, B, M trong ARI; phân biệt tính đồng nhất h với tính đầy đủ c. |
| Bảng và dẫn chiếu | Khôi phục Bảng 4.3 về quy mô dữ liệu; bảng Chương 4 liên tục từ 4.1 đến 4.7; mục lục và danh sách hình, bảng được tính theo bản xuất. |
| Phạm vi | Bỏ trình bày điểm V ngày mới, phần suy luận clip mới và các hình, bảng phụ thuộc giao thức đó. Hồ sơ thực nghiệm gốc vẫn được giữ trong dự án. |
| Văn phong | Thay các nhận xét cường điệu bằng kết quả và cơ chế cụ thể; bỏ khẳng định “tối ưu cho mọi dữ liệu”, “ổn định tuyệt đối” và các suy diễn nhân quả chưa được kiểm chứng. |

## Kết quả kiểm chứng khoa học

TSSC đạt V = 0,71271, ARI = 0,51038 và AMI = 0,69795. So với Gibbs LDA tái lập trên cùng 493 clip, V tăng 0,09780 điểm, tương đương khoảng 15,91%. Các giá trị h, c, V, ARI và AMI trong bảng chính đã được tính đối chiếu từ 40 bộ dự đoán lưu của tám phương pháp và năm hạt giống; không phát hiện chênh lệch với bảng báo cáo.

Phân hoạch TSSC giống nhau qua năm hạt giống 501–505 khi so quan hệ cùng cụm, dù số hiệu cụm có thể hoán vị. Kết luận ổn định được giới hạn ở năm lần chạy này, không chỉ suy ra từ độ lệch chuẩn điểm số bằng không.

Dữ liệu ngữ cảnh dùng 14 tâm vật thể học tự động từ đám mây điểm, được chọn theo mã nguồn Duckworth; không dùng bộ 12 vật thể SOMa chú giải thủ công. Nhãn hành vi không tham gia bước học phân cụm. Tuy nhiên, ranh giới clip và số cụm được cung cấp trước. Vì vậy, bản sửa mô tả đúng việc học hành vi không giám sát trên biểu diễn quan hệ đã có, không khẳng định tự động toàn bộ từ cảm biến đến tên hành vi.

Mốc Duckworth 0,63 ở Hình 6.13(a), trang in 131, là tham chiếu chính cho nhánh vật thể học tự động. Nguồn chấm 487 clip có xác suất chủ đề vượt 0,3, còn thực nghiệm hiện tại chấm đủ 493 clip. Bản sửa nêu rõ khác biệt này. Mốc 0,71 của nhánh SOMa chỉ được giữ để phân biệt thiết lập vật thể; mức cải thiện trong cùng giao thức được tính với Gibbs tái lập.

## Những điểm kỹ thuật phát hiện thêm

- Hiện thực Spectral dùng tọa độ Y = Dδ⁻¹ᐟ²U trước K-means, giữ vector riêng đầu tiên; không chuẩn hóa từng hàng U về chuẩn một. Công thức và mã giả đã được sửa cho khớp.
- K-means dùng 20 khởi tạo, không phải 10. Bảng tham số đã được sửa theo mã thực nghiệm.
- TSSC có V, h, ARI và AMI cao nhất trong bảng đối sánh; TriG-LDA có c cao nhất. Bản sửa phân biệt rõ hai kết quả.
- Chênh lệch h và c giữa hai phương pháp chưa thể quy riêng cho α = 1,5 vì chưa có phép loại bỏ thành phần chỉ thay tiên nghiệm. Phần thảo luận đã giới hạn diễn giải này.
- Ba đoạn là cấu hình tốt nhất trong dải một đến tám đoạn trên tập quan sát hiện tại. Nhãn tham chiếu được dùng để đánh giá và chọn cách trình bày kết quả khảo sát; chưa có kiểm chứng độc lập về số đoạn tối ưu cho một môi trường khác.
- Con số 45,16% trung điểm trong ghi chú chưa có kiểm chứng tương ứng nên không được đưa vào khóa luận.

## Cách sử dụng nature-skills

Đã áp dụng nature-writing cho việc sắp lại lập luận và nature-polishing cho các đoạn hiện có: thống nhất thuật ngữ, đặt nhận định gần bằng chứng, phân biệt kết quả với diễn giải và giới hạn phát biểu. Quy tắc trình bày khóa luận của trường được giữ làm chuẩn định dạng. Không áp dụng giới hạn bài báo Nature vào độ dài khóa luận.

Phần chính giữ khảo sát số đoạn, đối chứng cùng tập clip và phân tích thành phần cần thiết. Các cấu hình MAP mở rộng và trạng thái dừng nằm ở Phụ lục B; phân bố lớp nằm ở Phụ lục A. Cách phân bổ này giữ TSSC ở trọng tâm và vẫn cung cấp số liệu hỗ trợ.

Các điều kiện cần giữ khi bảo vệ là số cụm có trước, clip đã phân đoạn, một không gian quan sát và việc chọn cấu hình từ cùng tập dữ liệu. Các điều kiện này không làm thay đổi kết quả đối sánh trên 493 clip, nhưng giới hạn kết luận về khả năng áp dụng sang môi trường khác.

## Kiểm tra bản Word cuối

Bản xuất cuối có 56 trang, gồm 7 hình, 15 bảng, 29 công thức đánh số và 17 tài liệu tham khảo. Đã kiểm tra trực quan toàn bộ trang qua bản render; các trang thay đổi ở lượt cuối được mở kiểm tra lại. Không phát hiện chữ tràn lề, công thức bị cắt hoặc bảng tách hàng. Các nhãn TriG-LDA trong Bảng 4.6 và ngắt đoạn ở Chương 5 đã được chỉnh lại.

Toàn bộ 102 đích dẫn trong mục lục và danh sách hình, bảng khớp số trang thực tế. Kiểm tra cấu trúc không còn phát hiện mã LaTeX thô, ký hiệu ASCII thay công thức, số bảng nhảy thứ tự hoặc nội dung đánh giá theo ngày đã yêu cầu bỏ. Công thức trong Word có thể chỉnh sửa trực tiếp.

Lượt rà soát này tính đối chiếu thước đo từ dự đoán lưu của đợt học mới `fresh_20261025_124951_791989`; không thực hiện thêm một đợt huấn luyện 1.730 lượt. Bản gốc do người dùng sửa và hồ sơ thực nghiệm được giữ nguyên.
