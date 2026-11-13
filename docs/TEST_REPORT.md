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
| Chuyển đổi LaTeX | 5 chương, đủ khóa trích dẫn | `report/content/conversion_manifest.json` |
| PDF LaTeX theo template | Chưa thực hiện | ZIP gốc tải trực tiếp bị 403; chưa có main/style cục bộ |
| DoiT, xác nhận GVHD/HĐ | Chưa thực hiện | Cần quy trình/tài khoản và người xác nhận |

## Phạm vi kiểm thử CLI

Trợ giúp chạy từ thư mục khác; từ chối model/seed sai trước khi chạy protocol; không xuất báo cáo thành công từ manifest thất bại; không đưa điểm tách ngày vào báo cáo toàn tập; từ chối ghi đè tệp báo cáo. Kiểm thử CLI không thay cho kiểm tra thuật toán; 9 test lõi và các lượt fit mới kiểm tra đường nghiên cứu riêng.

Các kiểm tra học mới dùng đặc trưng đã chuẩn bị. Một seed đại diện không thay cho chạy lại toàn bộ 5 seed hoặc dựng lại dữ liệu thô. Điểm Gibbs seed501 là 0,61225, khác trung bình 5 seed 0,61491; không nhầm hai giá trị.

## Điều kiện tái lập từ Git

Manifest có 104 artifact ngoài Git. Đã chuẩn bị gói cục bộ theo `LOCAL_ARTIFACT_BUNDLE.json`; chưa có URL phân phối công khai được xác nhận. Kiểm tra clone và môi trường mới được ghi bổ sung bằng chứng riêng khi hoàn tất, không suy ra từ máy đã có môi trường.

## Clone độc lập và môi trường mới

Đã clone commit `207b3c6d` sang `C:/KLTN/KLTN_KIEM_THU_SACH_20261113`, áp dụng bản sửa `.gitattributes`, nạp 104 artifact từ gói cục bộ và cài mới 13 dependency vào `C:/KLTN/.venv-delivery-clean-20261113`. `pip check` qua. Lượt đầu ghi nhận lỗi hash do Git đổi xuống dòng; không sửa hash đăng ký. Sau cấu hình EOL và tái checkout, 375 lượt hash qua, `check` qua, replay 600 dòng qua và fit mới TriG-LDA đạt V=0,7080577147, hội tụ 580 vòng. Manifest và CSV lưu trong `evidence/clean_clone/`. Đây là clone từ Git cục bộ với dữ liệu bổ sung cục bộ, chưa phải kiểm tra người khác tải artifact từ Internet.
