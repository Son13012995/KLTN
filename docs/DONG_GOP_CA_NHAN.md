# Phân định đóng góp cài đặt — chờ sinh viên xác nhận

Các đường dẫn dưới đây xác định chức năng kỹ thuật, không tự xác nhận ai là tác giả.

| Thành phần | Phần kế thừa | Hiện thực trong kho | Xác nhận cá nhân |
|---|---|---|---|
| QSR/graphword | Duckworth, QSRLib và dữ liệu Leeds | `duckworth_reproduction/` | Cần nêu phần tái lập, chỉnh sửa, nguồn/giấy phép |
| TSSC | TF-IDF, tự hiệu chỉnh cục bộ, SpectralClustering | `memberships`, `phase_row`, `weighted`, `spectral_geometry`, `cluster` trong `final_temporal_study/core.py`; `graph` trong `v7_pre2018_validation/pipeline.py` | Cần xác nhận thiết kế/thử nghiệm do sinh viên thực hiện |
| TriG-LDA | LDA/MAP, generalized EM và điều chuẩn đồ thị | `TopicEncoder`, `initialize`, `fit_map`, `quadratic_row`, `GraphTemporalLDA` trong `graph_topic_duration_study/gt_core.py` | Cần xác nhận phần triển khai và khả năng giải thích |
| Điều phối nghiên cứu | Bộ học/cấu hình đã khóa | `thesis_protocol/runner.py` | Đối chiếu lịch sử thật |
| CLI và xuất báo cáo bổ sung 13/11 | Gọi protocol hiện có | `src/thesis_app/` | Do Codex hỗ trợ tạo trong lượt triển khai; sinh viên cần đọc và kiểm chứng |
| Chuẩn bị LaTeX và bằng chứng | Nội dung bản thảo 28/10 và bibliography đã rà soát | `tools/prepare_delivery.py`, `report/content/`, `docs/evidence/` | Chuyển đổi có hỗ trợ AI; chưa phải bản duyệt học thuật |

Trước bảo vệ, bổ sung commit/đầu ra và giải thích trực tiếp cho từng dòng. Không nhận mã thư viện hoặc phần hỗ trợ của AI là toàn bộ mã tự viết.
