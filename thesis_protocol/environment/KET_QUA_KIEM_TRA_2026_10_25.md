# Kết quả kiểm tra môi trường và protocol — 25/10/2026

Máy hiện tại chạy được protocol qua môi trường riêng `.venv-thesis`. [Thông tin công cụ và thư viện](MOI_TRUONG_2026_10_25.json) ghi Python 3.12.10 x64, Node.js 24.22.1, npm 11.19.1, VS Code 1.141.2 và các phần mở rộng Python/Python Debugger. Python, Node và VS Code được cài/hoàn thiện bằng winget; 13 gói khoa học được cài bằng pip theo requirements. Lệnh `pip check` không phát hiện xung đột. Python, Node và Code cũng đã chạy được sau khi nhận PATH mới như một Terminal thông thường.

Script `setup_windows.ps1` đã chạy lại thành công cả năm bước với `-SkipPackages`, dùng các công cụ và thư viện vừa cài. [Nhật ký thiết lập](setup_20261025_051932.log) ghi các bước đó. Không thay trình khởi chạy `.venv` cũ hoặc tệp thí nghiệm đã khóa.

| Kiểm tra thực tế | Bằng chứng | Kết quả |
|---|---|---|
| Tất cả phần đối chiếu trong Chương 4 | [Manifest toàn bộ](../results/replay_20261025_051654_409615/run_manifest.json) | Qua; gồm 600 dòng điểm đối sánh, chủ đề, ablation, ngày, lỗi in, 240 điểm số đoạn, nested, hội tụ, query và 9 kiểm thử lõi |
| Kiểm tra nguồn và artifact sâu | [Manifest tính toàn vẹn](../results/replay_20261025_052200_107409/run_manifest.json) | 820 mục đăng ký/ma trận/cache/hồ sơ nhóm khớp; artifact của từng nhóm cũng được kiểm tra theo hash |
| Học mới TriG-LDA toàn tập và giữ ngày 08/04, seed501 | [Đối chiếu độc lập](../results/fresh_20261025_051851_353624/independent_comparison.json) | Θ, Φ, nhãn train và test khớp bản lưu; sai khác lớn nhất của các phân phối bằng 0 |
| Học mới Gibbs nguồn, Spectral, PAM trên toàn tập và giữ ngày 08/04, seed501 | [Đối chiếu sáu mô hình](../results/fresh_20261025_052039_873844/independent_comparison.json) | Cả sáu tập dự đoán khớp bản lưu |
| Kiểm tra lối chạy từ Python thông thường và thư mục ngoài dự án | [Manifest kiểm tra nhanh cuối](../results/replay_20261025_052350_774732/run_manifest.json) | Tự chuyển sang `.venv-thesis` và chạy qua |
| Quét học mới Spectral m=1…8 trên toàn tập, seed501 | [Manifest số đoạn mới](../results/fresh_20261025_052417_417703/run_manifest.json) | Qua; tám mô hình mới, không gọi là quét số đoạn TriG-LDA |
| Kiểm tra bốn checkpoint MAP toàn tập seed501 | [Manifest hội tụ mới](../results/fresh_20261025_052340_482034/run_manifest.json) | Qua; hai mô hình chưa hội tụ được tối ưu tiếp 600→991 và 600→669 vòng; hai mô hình đã hội tụ giữ nguyên; kết quả lưu riêng |
| Lối tính bootstrap mới | [Manifest thử bootstrap](../results/replay_20261025_052206_442187/run_manifest.json) | Qua với 20 lần lấy mẫu lại để kiểm tra hoạt động; đây không phải bộ khoảng 5.000 lần dùng cho khóa luận |

Các lượt học mới trên dùng đặc trưng graphlet/occurrence đã chuẩn bị, không trích lại toàn bộ QSR từ dữ liệu raw. Chưa học lại toàn bộ benchmark nhiều seed/ngày/ứng viên. Các thời gian trong manifest là ghi nhận của máy hiện tại; không thay thời gian lịch sử và không chứng minh hiệu năng trên robot trực tiếp.

Tổng cộng đã học mới 16 mô hình đại diện (2 TriG-LDA + 6 đối chứng + 8 Spectral theo số đoạn). Lượt mặc định của người dùng lúc 12:35 ngày 25/10/2026 là replay, không học mô hình mới. Sau khi làm rõ điểm này, Terminal đã được bổ sung tên chế độ và số lượt huấn luyện thực hiện; VS Code có lựa chọn riêng để học khối Chương 4 với 5 seed (1.730 lượt fit). Khối này chưa được chạy trong lần kiểm tra môi trường.

Để sử dụng, mở thư mục `C:\KLTN\KLTN` trong VS Code, mở `CHAY_THUC_NGHIEM.py` và chọn **Run Python File**. Cách chọn từng phần hoặc học mới nằm trong [protocol duy nhất](../../PROTOCOL_THUC_NGHIEM.md).

Nguồn hướng dẫn cài đặt: [Microsoft WinGet](https://learn.microsoft.com/windows/package-manager/winget/install), [Python cho Windows](https://www.python.org/downloads/windows/), [Node.js](https://nodejs.org/en/download).
