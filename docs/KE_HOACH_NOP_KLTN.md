# Trạng thái triển khai ngày 13/11/2026

Đề tài: **Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người**.

| Việc | Trạng thái | Bằng chứng / việc còn lại |
|---|---|---|
| Chọn bản nguồn | Đã chọn nguồn nền kỹ thuật | Bản 28/10 theo quy ước dự án; giữ bản 29/10 để đối chiếu phần mở đầu; chưa coi là xác nhận GVHD |
| Đối chiếu số liệu/mã | Đã thực hiện cho phần chính | `KET_QUA_TOAN_TAP.md`, `evidence/`; README sửa theo mã thực |
| GitHub | Đã fetch và so remote HEAD | Remote và HEAD trước triển khai đều là `c9a22bbea64c3ab20afa7e58b2188983e3437d0f`; lịch sử push hai tháng chưa được chứng minh |
| `/src` | Đã triển khai | CLI điều phối và xuất bảng toàn tập; mã lõi nằm ở study để giữ hash/đường dẫn |
| Kiểm thử lõi | Đã qua | 9/9; log trong `evidence/replay_20261113_202230_817479/` |
| Học mới đại diện | Đã qua | 3 đối chứng + 1 TriG-LDA, toàn tập seed 501 |
| Tái lập dữ liệu | Đã kiểm kê | 375 tệp dùng trong các lượt đã chạy, 104 tệp chưa track; chưa có nơi phân phối ngoài máy được xác nhận |
| Clone độc lập, môi trường mới | Đã qua với artifact cục bộ | Clone từ Git cục bộ + venv mới; kiểm tra hash, scores và fit TriG-LDA qua; xem `evidence/clean_clone/` |
| LaTeX | Đã chuyển 5 chương thành fragment | `report/content/`; đủ 19 khóa BibTeX được dùng; chưa compile/QA PDF |
| Template | Đã đọc trên trình duyệt, chưa tải được source | Đúng link người dùng; download treo, HTTP 403 ở URL ZIP; cần ZIP nguồn gốc |
| Đóng góp cá nhân | Có bảng để đối chiếu | Sinh viên xác nhận lịch sử làm thực tế; không suy ra quyền tác giả từ sự hiện diện của code |
| Khai báo AI | Có dự thảo và nhật ký | Bao gồm lượt lập kế hoạch và lượt triển khai; cần sinh viên kiểm chứng trước khi đưa vào bản nộp |
| DoiT, lịch, GVHD/HĐ | Chờ bên liên quan | Không tự điền kết quả hoặc xác nhận |

## Việc tiếp theo theo thứ tự

1. Cung cấp ZIP tải từ File → Download → Download as source của template chính thức. Giữ nguyên bản gốc, ghi hash, xác nhận compiler và ghép các chương vào cây template.
2. Kiểm tra các bảng, công thức, giả mã và chú thích sau chuyển đổi; đánh số tự động, build và đọc từng trang PDF. `report/content` hiện là bản chuyển đổi chưa duyệt.
3. Chốt nguồn phân phối 104 artifact ngoài Git theo `DATA_MANIFEST.csv`, rồi kiểm tra clone và cài mới. Không đưa model/dữ liệu chưa rõ quyền chia sẻ lên remote.
4. Sinh viên đối chiếu phần đóng góp, khai báo AI và luyện demo; xác nhận cấu trúc nghiên cứu với GVHD.
5. Chạy DoiT theo quy trình Khoa và hoàn tất hồ sơ theo lịch chính thức.

Không thay đổi ngày commit để đáp ứng yêu cầu thời gian. Thứ tự ngày của hai commit đầu vẫn cần giải thích bằng bằng chứng thật.

## Kết quả kiểm tra bổ sung

Clone trên Windows ban đầu có 61 lượt kiểm hash lỗi do 60 tệp khác kiểu xuống dòng (requirements xuất hiện hai lần trong manifest). Đã bổ sung `.gitattributes` giữ đúng byte gốc theo từng tệp; không sửa thuật toán hoặc registration. Sau tái checkout, 375 lượt kiểm hash đều qua. Môi trường mới cài từ requirements, không dùng lại venv cũ. Replay và fit mới TriG-LDA toàn tập qua; việc phân phối artifact cho người chấm vẫn cần chốt.
