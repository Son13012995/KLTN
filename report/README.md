# Báo cáo LaTeX theo template chính thức

Bản cập nhật 15/11/2026 đã ghép và biên dịch bằng **pdfLaTeX/BibTeX**: **60 trang**, 4 chương đánh số và Kết luận riêng. Đã duyệt bố cục toàn bộ và kiểm tra bản ZIP nguồn độc lập.

- [PDF để rà soát](../submission/KHOA_LUAN_TSSC_LATEX_2026_11_15.pdf).
- [ZIP nguồn tự chứa](../submission/KHOA_LUAN_TSSC_LATEX_SOURCE_2026_11_15.zip).
- [Biên bản QA](../docs/evidence/latex/QA_REPORT.json) và [kiểm tra tái biên dịch ZIP](../docs/evidence/latex/PACKAGE_REBUILD.json).

## Cấu trúc

| Đường dẫn | Vai trò |
|---|---|
| `latex/thesis.tex` | Tệp chính, theo cây include của mẫu gốc |
| `latex/chapters/` | 4 chương, Kết luận, các phần đầu và khai báo AI |
| `latex/cover.tex` | Bìa theo mẫu; giữ trống thông tin cá nhân |
| `latex/content-support.tex` | Hỗ trợ bảng, giả mã, ký hiệu và dẫn chéo; không thay font của mẫu |
| `latex/references.bib` | 19 mục BibTeX, 17 mục được trích trong bản hiện hành |
| `template-original/official-template.zip` | ZIP chính thức do người dùng cung cấp, giữ nguyên |
| `template-original/SOURCE_MANIFEST.json` | Hash ZIP và từng tệp nguồn mẫu |
| `content/` | Nội dung trung gian từ bản 29/10, chưa áp style riêng; không phải bộ nguồn build cuối |
| `qa/` | Render và contact sheet cục bộ, không đưa cache ảnh lên Git |

## Cách build

Đưa ZIP nguồn lên Overleaf và chọn pdfLaTeX, hoặc dùng TeX Live có vntex/vietnam và các package trong preamble. Trong thư mục nguồn, chạy:

```text
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
bibtex thesis
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
pdflatex -interaction=nonstopmode -halt-on-error thesis.tex
```

Trên máy hiện tại, TinyTeX portable ở `C:/KLTN/.tex-tools/tinytex/TinyTeX/bin/windows`. Có thể chạy từ gốc repository:

```powershell
.\.venv-thesis\Scripts\python.exe -X utf8 -B tools/build_thesis.py --tex-bin C:/KLTN/.tex-tools/tinytex/TinyTeX/bin/windows
```

`tools/assemble_thesis_latex.py` tái tạo bản làm việc từ Markdown trung gian và template đã giải nén. `tools/package_thesis.py` đóng gói PDF/nguồn và xác thực hash/font/layout. Script assemble sẽ ghi đè các tệp nội dung do nó sinh; nếu sửa trực tiếp bản LaTeX, phải lưu chỉnh sửa đó trước khi chạy lại assemble.

## Thay đổi so với template

Giữ nguyên font tiếng Việt, cỡ 13, lề, giãn dòng và định nghĩa tiêu đề của mẫu; không sửa `.sty`/`.cls`. Mẫu không chứa style custom. Trong bản làm việc đã bỏ khai báo bibliography style `plain` trùng ở cuối, giữ `unsrt` ban đầu. Thêm package hỗ trợ nội dung, đánh số tự động và anchor mục lục; điều chỉnh vị trí khối chữ ký, ngắt dòng tiêu đề dài và giữ hai bảng ngắn liền khối. Tất cả nguồn mẫu gốc được bảo toàn theo manifest.

## Việc sinh viên cần hoàn tất

Thông tin cá nhân/GVHD vẫn để trống. Lời cảm ơn đã có theo Pre_final. Sinh viên cần kiểm chứng nội dung, xác nhận đóng góp/AI và hoàn tất DoiT cùng thủ tục Khoa. Cấu trúc, phạm vi và nguồn Pre_final 29/10 được giữ theo lựa chọn hiện hành. QA kỹ thuật không thay thế các xác nhận này.

> Rà soát lại ngày 14/11: đã sửa nguồn từ bản 28/10 sang **Pre_final.docx 29/10**, bỏ bìa/abstract tiếng Anh. Hồ sơ chưa được xác nhận đủ điều kiện nộp.

Build hiện hành phân biệt lỗi chặn với cảnh báo cần rà soát. Cảnh báo font của template và Underfull được lưu trong QA_REPORT.json; không tuyên bố bản build không có cảnh báo.
