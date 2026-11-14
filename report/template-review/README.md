# Kiểm tra PDF template do người dùng cung cấp

**Cập nhật 14/11/2026:** Đã nhận ZIP nguồn và dựng xong bản LaTeX. Các mục “còn thiếu” bên dưới là ghi nhận tại thời điểm chỉ có PDF; xem [trạng thái hiện hành](../README.md).

Nguồn cục bộ: `C:/KLTN/KLTN/Thesis___Template.pdf`. Ngày kiểm tra: 13/11/2026. Xem hash và metadata ở `inspection.json`.

Đã đọc văn bản đủ 18 trang và render bản đối chiếu. PDF khổ A4, producer `pdfTeX-1.40.27`, không mã hóa và không có tệp nguồn đính kèm. Các tên Nguyễn Văn A/B/C chỉ là dữ liệu mẫu; không dùng làm thông tin cá nhân của sinh viên/GVHD.

## Ánh xạ nội dung hiện có

| PDF mẫu | Nội dung nguồn của dự án |
|---|---|
| Bìa tiếng Việt/tiếng Anh, cảm ơn, cam đoan | Giữ cấu trúc khi nhận nguồn; điền tiêu đề chính thức, để trống thông tin chưa được cung cấp |
| Tóm tắt, Abstract, từ khóa | Dùng nội dung nguồn đã rà soát; kiểm tra thuật ngữ và phạm vi toàn tập |
| Mục lục, danh sách hình/bảng, từ viết tắt | Sinh tự động theo nguồn template; thay ví dụ từ viết tắt bằng thuật ngữ đề tài |
| Chương 1 — Đặt vấn đề | `content/chapters/chuong1.tex` |
| Chương 2 — Cơ sở lý thuyết | `content/chapters/chuong2.tex`, kiểm tra đủ nền tảng và nghiên cứu liên quan |
| Chương 3 — Phương pháp đề xuất | `content/chapters/chuong3.tex`, TSSC chính và TriG-LDA mở rộng |
| Chương 4 — Thực nghiệm và đánh giá | `content/chapters/chuong4.tex`, toàn tập, đối chứng cùng giao thức và đóng góp cài đặt |
| Kết luận riêng, không hiển thị số chương | Nội dung `content/chapters/chuong5.tex`; đổi cách bao phần khi ghép vào template |
| Tài liệu tham khảo | `content/references.bib` qua BibTeX theo mẫu |

## Điều kiện còn thiếu

PDF là bản đã biên dịch, không cung cấp cây `.tex`, `.sty`/`.cls` nếu có, ảnh nguồn và cấu hình build. Không thể kiểm tra bảo toàn nguyên trạng style/font chỉ bằng việc dựng một bản nhìn tương tự PDF.

Cần tải từ đúng dự án Overleaf: **File → Download → Download as source (.zip)**. Giữ cả ZIP gốc và PDF này để kiểm tra sau khi ghép. Các fragment hiện vẫn chưa compile thành bản báo cáo theo template.
