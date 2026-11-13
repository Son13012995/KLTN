# Chuẩn bị báo cáo LaTeX

`content/chapters/chuong1.tex`…`chuong5.tex` là fragment chuyển từ bản nguồn nền 28/10, giữ nguyên nội dung khoa học. `content/markdown/` là đầu vào trung gian, `figures/` là ảnh nguồn, `references.bib` có đủ các khóa được dùng. `conversion_manifest.json` ghi hash bản nguồn.

**Trạng thái: chưa ghép template, chưa biên dịch, chưa kiểm tra trang PDF. Đây chưa phải bản nộp.**

## Template chính thức

Nguồn: https://www.overleaf.com/read/bdhkzjskdjqt#af8b28

Đã đọc trên trình duyệt ngày 13/11/2026. Project ID `6955ef76cca7d5b121923e95`, tệp chính `thesis.tex`, có `cover.tex`, `chapters/`, `figures/`, `references.bib`. Phần đầu dùng `report`, `vietnam`, cỡ 13pt qua `scrextend`, `natbib` và `unsrt`, `listings`. Các chi tiết này chỉ ghi nhận từ trang; chưa lưu đủ nguồn để tái tạo mẫu.

URL source quan sát trực tiếp: `https://www.overleaf.com/project/6955ef76cca7d5b121923e95/download/zip`. Download qua trình duyệt bị treo; HTTP trực tiếp trả 403. Cần ZIP chính thức để tiếp tục. Không dựng một template gần giống rồi nhận là mẫu gốc.

## Khi có ZIP

1. Giữ bản ZIP nguyên trạng và SHA-256; giải nén vào bản gốc riêng và cây làm việc `latex/`.
2. Đọc README/cấu hình compiler, biên dịch mẫu nguyên bản và lưu log/PDF.
3. Giữ nguyên font, style và các phần tự động. Ghép fragment vào các điểm include của mẫu, điền tiêu đề chính thức; để trống thông tin cá nhân chưa cung cấp.
4. Kiểm tra dependency của fragment (`longtable`, `array`, `calc`, `booktabs`, `graphicx`, `listings`…), bảng rộng/dài, ký tự tiếng Việt và giả mã. Chỉ bổ sung package được phép, không tự sửa `.sty` hoặc font.
5. Chuyển các tiêu đề bảng/chú thích còn gõ số từ nguồn sang caption/label tự động. So sánh công thức và tham chiếu trên PDF.
6. Ghép tuyên bố hỗ trợ AI sau khi sinh viên kiểm chứng; chốt nội dung 28/10 và các sửa mở đầu 29/10 với GVHD.
7. Build toàn bộ, đọc từng trang và kiểm tra trùng lặp theo quy trình Khoa.

Không có `thesis.tex` thay thế trong thư mục này vì chưa tải được mẫu gốc. Chỉ có fragment chưa gắn font/style.

## Tái tạo fragment

```powershell
.\.venv-thesis\Scripts\python.exe tools/prepare_delivery.py --pandoc <duong-dan-pandoc.exe>
```

Script dùng các lượt thực nghiệm được ghi cố định trong mã để lập hồ sơ lần triển khai này. Khi chuyển sang lượt khác, cập nhật danh sách nguồn có chủ đích và không trộn các giao thức.
