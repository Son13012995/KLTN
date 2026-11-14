# Biên bản kiểm tra triển khai 13/11/2026

| Kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| Môi trường và hash nguồn | Qua, 11 mục | `src/run_thesis.py check`; manifest replay |
| Replay điểm lịch sử | Qua, 600 dòng | `evidence/replay_20261113_193336_050429/` |
| Kiểm thử lõi | 9/9 qua | `evidence/replay_20261113_202230_817479/core_tests.log` |
| Fit mới đối chứng | 3 fit thành công | `evidence/fresh_20261113_202230_954667/` |
| Fit mới TriG-LDA | 1 fit, hội tụ 580 vòng, V=0,7080577147 | `evidence/fresh_20261113_202230_767931/` |
| CLI bổ sung | 4 test qua | `python -m unittest discover -s tests -v` |
| Hash dữ liệu bàn giao | 375 tệp khớp trên máy hiện tại | `tools/verify_delivery_data.py` |
| LaTeX | 4 chương + Kết luận, 59 trang, hình/bảng/giả mã/phương trình đánh số tự động | `evidence/latex/QA_REPORT.json` |
| PDF LaTeX theo template | Đã qua build và duyệt bố cục | ZIP gốc được người dùng cung cấp; bảo toàn định nghĩa font/lề/giãn dòng |
| DoiT, xác nhận GVHD/HĐ | Chưa thực hiện | Cần quy trình/tài khoản và người xác nhận |

## Phạm vi kiểm thử CLI

Trợ giúp chạy từ thư mục khác; từ chối model/seed sai trước khi chạy protocol; không xuất báo cáo thành công từ manifest thất bại; không đưa điểm tách ngày vào báo cáo toàn tập; từ chối ghi đè tệp báo cáo. Kiểm thử CLI không thay cho kiểm tra thuật toán; 9 test lõi và các lượt fit mới kiểm tra đường nghiên cứu riêng.

Các kiểm tra học mới dùng đặc trưng đã chuẩn bị. Một seed đại diện không thay cho chạy lại toàn bộ 5 seed hoặc dựng lại dữ liệu thô. Điểm Gibbs seed501 là 0,61225, khác trung bình 5 seed 0,61491; không nhầm hai giá trị.

## Điều kiện tái lập từ Git

Manifest có 104 artifact ngoài Git. Đã chuẩn bị gói cục bộ theo `LOCAL_ARTIFACT_BUNDLE.json`; chưa có URL phân phối công khai được xác nhận. Kiểm tra clone và môi trường mới được ghi bổ sung bằng chứng riêng khi hoàn tất, không suy ra từ máy đã có môi trường.

## Clone độc lập và môi trường mới

Đã clone commit `207b3c6d` sang `C:/KLTN/KLTN_KIEM_THU_SACH_20261113`, áp dụng bản sửa `.gitattributes`, nạp 104 artifact từ gói cục bộ và cài mới 13 dependency vào `C:/KLTN/.venv-delivery-clean-20261113`. `pip check` qua. Lượt đầu ghi nhận lỗi hash do Git đổi xuống dòng; không sửa hash đăng ký. Sau cấu hình EOL và tái checkout, 375 lượt hash qua, `check` qua, replay 600 dòng qua và fit mới TriG-LDA đạt V=0,7080577147, hội tụ 580 vòng. Manifest và CSV lưu trong `evidence/clean_clone/`. Đây là clone từ Git cục bộ với dữ liệu bổ sung cục bộ, chưa phải kiểm tra người khác tải artifact từ Internet.

## Bản LaTeX ngày 14/11/2026

Bản PDF 59 trang đã chạy pdfLaTeX → BibTeX → pdfLaTeX ×2 thành công, không overfull, reference/citation chưa xác định, ký tự thiếu hoặc float quá lớn. Đã duyệt toàn bộ trang bằng contact sheet và mở riêng các trang bảng/giả mã/công thức/trang thay đổi. Mẫu gốc cũng có hai khai báo bibliography style; bản làm việc bỏ dòng plain trùng và giữ unsrt. Không sửa .sty/.cls hoặc các định nghĩa font, lề, giãn dòng của mẫu. Có 7 hình, 13 bảng (gồm bảng kiểm thử bổ sung), 4 giả mã, 29 phương trình; 17 tài liệu được trích trong 19 mục BibTeX.

Hai bảng ngắn được giữ liền khối; khối chữ ký và tiêu đề chương 3 được chỉnh vị trí/ngắt dòng để hết tràn. Thông tin cá nhân, lời cảm ơn và các xác nhận sinh viên/GVHD vẫn chưa hoàn tất. Các kiểm tra này xác nhận bản dựng và khả năng tái biên dịch, không xác nhận DoiT hoặc quyền tác giả cá nhân.

Đã giải nén ZIP nguồn bàn giao sang thư mục kiểm tra riêng và build lại đủ 4 pha. Cả 59 trang khớp bản bàn giao về văn bản và pixel render; bằng chứng trong `evidence/latex/PACKAGE_REBUILD.json`.

> Rà soát lại ngày 14/11: đã sửa nguồn từ bản 28/10 sang **Pre_final.docx 29/10**, bỏ bìa/abstract tiếng Anh. Xem `docs/RA_SOAT_QUY_DINH_KLTN_2026_11_14.md` (tính từ gốc repository). Hồ sơ chưa được xác nhận đủ điều kiện nộp.

## Bổ sung ngày 15/11/2026

7 kiểm thử bộ cài artifact và 4 kiểm thử CLI qua. Cài gói 104 mô hình vào thư mục độc lập: 375 hash, check và scores qua nhưng query thiếu mô hình xuất. Đã giữ log lỗi, bổ sung 36 mô hình theo export manifest, tạo gói 140 mô hình và chạy lại query thành công. Không sửa hash hay bộ học để bỏ qua lỗi. Bằng chứng: evidence/artifact_delivery/RESULT.json và QUERY_AFTER_FIX.json. Môi trường dùng lại venv độc lập đã cài trước; đây không phải kiểm tra tải bằng tài khoản người chấm.
