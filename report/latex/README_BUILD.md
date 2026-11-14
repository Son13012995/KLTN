# Biên dịch nguồn khóa luận

Đây là bộ nguồn LaTeX theo template chính thức do người dùng cung cấp, đã biên dịch và kiểm tra bố cục. Tệp chính: `thesis.tex`.

## Biên dịch

Chọn pdfLaTeX trên Overleaf, hoặc dùng TeX Live có các package trong preamble (gồm vntex/vietnam, bigfoot/perpage, koma-script, longtable và etoolbox). Chạy:

```text
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
bibtex thesis
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
```

Không đổi font, lề, giãn dòng hoặc cấu trúc các style của mẫu. `content-support.tex` hỗ trợ bảng, dẫn chéo và định dạng nội dung, không thay font của template. Dòng bibliographystyle{plain} trùng ở cuối mẫu gốc đã được bỏ trong bản làm việc, giữ unsrt ban đầu để BibTeX chạy đúng.

## Trước khi nộp

Thông tin cá nhân/GVHD vẫn trống theo yêu cầu. Lời cảm ơn lấy từ Pre_final; thông tin người hướng dẫn vẫn để trống. Sinh viên cần xác nhận nội dung, phần đóng góp và khai báo AI; thực hiện DoiT và các xác nhận của GVHD/Khoa. Bản build chưa thay thế các thủ tục đó.

Giao thức báo cáo: toàn tập 493 clip; TSSC chính, TriG-LDA mở rộng; ranh giới clip và K có trước; 14 tâm vật thể học tự động. Mã/hồ sơ nghiên cứu khác vẫn được giữ trong repository.
