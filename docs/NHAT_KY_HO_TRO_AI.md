# Nhật ký hỗ trợ AI

| Ngày | Công cụ | Nhiệm vụ | Phạm vi | Kiểm chứng đã thực hiện |
|---|---|---|---|---|
| 13/11/2026 | Codex | Tổng hợp quy định, đọc mã, lập kế hoạch | Hướng dẫn trong `QUAN_LY_DU_AN/` | Kiểm tra môi trường, replay điểm; không fit mới ở lượt lập kế hoạch |
| 13/11/2026 | Codex | Tạo lớp CLI và xuất báo cáo, sửa README, lập manifest dữ liệu, chuyển Markdown thành LaTeX/BibTeX | `src/`, `docs/`, `report/content/`, `references/catalogue.json`, các script chuẩn bị | 9 test lõi; 4 fit mới đại diện; hash nguồn; kiểm tra CLI; xem `TEST_REPORT.md` |
| 14/11/2026 | Codex | Ghép template chính thức, định dạng caption/dẫn chéo/giả mã, sửa lỗi bố cục, bổ sung mô tả hiện thực/kiểm thử từ log, đóng gói PDF/nguồn | `report/latex/`, `tools/assemble_thesis_latex.py`, `submission/`, `chatgpt.md` | Build pdfLaTeX/BibTeX; kiểm tra nguồn gốc template; duyệt từng trang và kiểm chứng ZIP nguồn |

Sinh viên cần bổ sung các lượt dùng AI trước đây nếu có. Bảng này chưa khẳng định đã bao quát toàn bộ lịch sử dự án.

## Dự thảo tuyên bố để sinh viên rà soát

Tôi sử dụng Codex để hỗ trợ tổng hợp yêu cầu nộp khóa luận, kiểm tra sự nhất quán giữa tài liệu và mã nguồn, tạo lớp lệnh điều phối demo, chuẩn bị hồ sơ tái lập và chuyển đổi bản thảo hiện có sang các thành phần LaTeX/BibTeX. Phần hỗ trợ được ghi trong nhật ký của dự án. Các lượt kiểm tra tự động và học mới đại diện có log kèm theo. Tôi sẽ tự đọc, kiểm chứng và chịu trách nhiệm về nội dung, mã nguồn và kết luận được đưa vào bản nộp.

Đây là dự thảo mô tả phạm vi hỗ trợ đã ghi nhận, chưa phải xác nhận sinh viên đã hoàn tất kiểm chứng hoặc GVHD đã chấp thuận cách sử dụng. Không chép câu xác nhận trách nhiệm khi chưa thực hiện việc kiểm tra cần thiết.

## Rà soát lại theo Pre_final — 14/11/2026

Người dùng phát hiện chọn nhầm nguồn 28/10. Đã đối chiếu Google Docs quy định và DOCX Pre_final 29/10, sửa nguồn thân bài/tóm tắt, bỏ bìa/abstract tiếng Anh, khôi phục phần đầu từ DOCX với thông tin cá nhân để trống; lập ma trận tuân thủ. Không huấn luyện lại hoặc sửa thuật toán. Bản 59 trang và ZIP nguồn qua build/render; còn thiếu các xác nhận sinh viên, DoiT, bằng chứng push và điều kiện bàn giao ngoài máy.

## Hoàn thiện ngày 15/11/2026

Codex hỗ trợ chỉnh phần đóng góp/AI theo yêu cầu tác giả, lập danh mục PDF có nguồn và giấy phép, viết bộ cài artifact và 7 kiểm thử, kiểm tra thư mục độc lập rồi bổ sung 36 mô hình query còn thiếu. Giữ nguyên nội dung khoa học Pre_final và mã/số liệu gốc. Cấu trúc/phạm vi giữ theo xác nhận người dùng; DoiT tạm bỏ qua.
