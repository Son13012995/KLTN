# Trạng thái ưu tiên ngày 15/11/2026

- Cấu trúc/phạm vi đã được người dùng xác nhận; GVHD chưa yêu cầu thêm. Không hỏi lại mục này.
- DoiT tạm bỏ qua theo yêu cầu; không có kết quả và không đánh dấu đạt.
- Đóng góp/AI đã chỉnh cách diễn đạt, nêu rõ phần kế thừa và hỗ trợ. Mã/số liệu gốc giữ nguyên.
- Bộ tham khảo: 17 PDF cục bộ; 3 PDF có điều kiện chia sẻ đã xác minh, chuẩn bị track. Comparing Partitions chưa có PDF hợp lệ; Leeds là hồ sơ dữ liệu.
- Gói mô hình mới 140 tệp (104 cũ + 36 export), kiểm tra cục bộ qua. Upload Release bị chặn bởi auto-review, chờ phê duyệt payload 413MB; chưa có link tải.
- Lịch sử GitHub hai tháng và thông tin bìa vẫn chưa được xác minh/điền; không tự xác nhận thay.

## Ghi chép đợt trước để đối chiếu

# Trạng thái triển khai — cập nhật 15/11/2026

Đề tài: **Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người**.

| Việc | Trạng thái | Bằng chứng / việc còn lại |
|---|---|---|
| Chọn bản nguồn | Đã chọn nguồn nền kỹ thuật | Người dùng chốt Pre_final.docx 29/10; tóm tắt đọc trực tiếp DOCX, thân bài đối chiếu _work 29/10; chưa coi là xác nhận GVHD |
| Đối chiếu số liệu/mã | Đã thực hiện cho phần chính | `KET_QUA_TOAN_TAP.md`, `evidence/`; README sửa theo mã thực |
| GitHub | Đã push hai commit triển khai đầu | Nhánh `thesis-delivery-2026-11-13`, remote đã xác minh tại `c42566b8`; lịch sử push hai tháng vẫn cần bằng chứng thật |
| `/src` | Đã triển khai | CLI điều phối và xuất bảng toàn tập; mã lõi nằm ở study để giữ hash/đường dẫn |
| Kiểm thử lõi | Đã qua | 9/9; log trong `evidence/replay_20261113_202230_817479/` |
| Học mới đại diện | Đã qua | 3 đối chứng + 1 TriG-LDA, toàn tập seed 501 |
| Tái lập dữ liệu | Đã kiểm kê | 375 tệp dùng trong các lượt đã chạy, 104 tệp chưa track; chưa có nơi phân phối ngoài máy được xác nhận |
| Clone độc lập, môi trường mới | Đã qua với artifact cục bộ | Clone từ Git cục bộ + venv mới; kiểm tra hash, scores và fit TriG-LDA qua; xem `evidence/clean_clone/` |
| LaTeX | Đã biên dịch, duyệt 59 trang và đóng gói nguồn | PDF và ZIP trong `submission/`; 7 hình, 13 bảng, 4 giả mã, 29 phương trình; 17 mục được trích từ 19 mục BibTeX |
| Template | Đã nhận ZIP chính thức từ người dùng | `report/template-original/official-template.zip`, manifest hash; giữ nguyên font/lề/giãn dòng, không sửa style file |
| Đóng góp cá nhân | Có bảng để đối chiếu | Sinh viên xác nhận lịch sử làm thực tế; không suy ra quyền tác giả từ sự hiện diện của code |
| Khai báo AI | Có dự thảo và nhật ký | Bao gồm lượt lập kế hoạch và lượt triển khai; cần sinh viên kiểm chứng trước khi đưa vào bản nộp |
| DoiT, lịch, GVHD/HĐ | Chờ bên liên quan | Không tự điền kết quả hoặc xác nhận |

## Việc tiếp theo theo thứ tự

1. Đọc bản PDF 59 trang; bổ sung thông tin cá nhân.
2. Sinh viên kiểm tra nội dung khoa học, đóng góp và khai báo AI; bản dựng kỹ thuật đã qua kiểm tra LaTeX/BibTeX, bố cục và ZIP nguồn độc lập.
3. Chốt nguồn phân phối 104 artifact ngoài Git theo `DATA_MANIFEST.csv`. Clone và cài mới đã qua với artifact cục bộ; chưa xác nhận cách cấp artifact cho người chấm ngoài máy.
4. Sinh viên đối chiếu phần đóng góp, khai báo AI và luyện demo; giữ cấu trúc/phạm vi theo xác nhận mới nhất của người dùng.
5. Chạy DoiT theo quy trình Khoa và hoàn tất hồ sơ theo lịch chính thức.

Không thay đổi ngày commit để đáp ứng yêu cầu thời gian. Thứ tự ngày của hai commit đầu vẫn cần giải thích bằng bằng chứng thật.

## Kết quả kiểm tra bổ sung

Clone trên Windows ban đầu có 61 lượt kiểm hash lỗi do 60 tệp khác kiểu xuống dòng (requirements xuất hiện hai lần trong manifest). Đã bổ sung `.gitattributes` giữ đúng byte gốc theo từng tệp; không sửa thuật toán hoặc registration. Sau tái checkout, 375 lượt kiểm hash đều qua. Môi trường mới cài từ requirements, không dùng lại venv cũ. Replay và fit mới TriG-LDA toàn tập qua; việc phân phối artifact cho người chấm vẫn cần chốt.

> Rà soát lại ngày 14/11: đã sửa nguồn từ bản 28/10 sang **Pre_final.docx 29/10**, bỏ bìa/abstract tiếng Anh. Xem `docs/RA_SOAT_QUY_DINH_KLTN_2026_11_14.md` (tính từ gốc repository). Hồ sơ chưa được xác nhận đủ điều kiện nộp.
