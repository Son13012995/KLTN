# Phạm vi thực hiện và nguồn kế thừa

Khóa luận nghiên cứu cách bổ sung vị trí thời gian vào biểu diễn graphlet để phân nhóm tương tác người–vật thể. TSSC là phương pháp phân cụm chính; TriG-LDA cung cấp phân phối chủ đề để phân tích các nhóm quan sát. Bảng dưới mô tả phần việc trong đề tài và chỉ rõ những thành phần kế thừa.

| Thành phần | Phần kế thừa | Hiện thực trong kho | Phạm vi thực hiện |
|---|---|---|---|
| QSR/graphword | Duckworth, QSRLib và dữ liệu Leeds | `duckworth_reproduction/` | Kế thừa/tái lập đường biểu diễn cơ sở; không nhận bộ cảm nhận và dữ liệu nguồn là phần tự xây dựng |
| TSSC | TF-IDF, tự hiệu chỉnh cục bộ, SpectralClustering | `memberships`, `phase_row`, `weighted`, `spectral_geometry`, `cluster` trong `final_temporal_study/core.py`; `graph` trong `v7_pre2018_validation/pipeline.py` | Bổ sung vị trí thời gian theo ba đoạn, kết hợp biểu diễn với đồ thị và khảo sát số đoạn |
| TriG-LDA | LDA/MAP, generalized EM và điều chuẩn đồ thị | `TopicEncoder`, `initialize`, `fit_map`, `quadratic_row`, `GraphTemporalLDA` trong `graph_topic_duration_study/gt_core.py` | Ghép số đếm, tổ chức tối ưu có điều chuẩn và phân tích thành phần của nhánh chủ đề |
| Điều phối nghiên cứu | Bộ học/cấu hình đã khóa | `thesis_protocol/runner.py` | Tổ chức đối sánh cùng giao thức, lưu dự đoán/mô hình, kiểm hash và phân biệt replay với học mới |
| CLI và xuất báo cáo bổ sung 13/11 | Gọi protocol hiện có | `src/thesis_app/` | Codex hỗ trợ tạo lớp lệnh, kiểm tra đầu vào và xuất bảng; không thay bộ học lõi |
| Chuẩn bị LaTeX và bằng chứng | Bản thảo Pre_final 29/10 và bibliography đã rà soát | `tools/prepare_delivery.py`, `report/content/`, `docs/evidence/` | Codex hỗ trợ chuyển đổi, kiểm tra bố cục, chuẩn bị tài liệu và gói bàn giao |

Theo cách trình bày tác giả yêu cầu, sinh viên là người thực hiện nghiên cứu; AI hỗ trợ các công việc cụ thể nêu trên. Trách nhiệm về nội dung, phương pháp và khả năng giải thích kết quả thuộc về sinh viên. Hồ sơ hiện có chưa phân định tác giả từng dòng mã trước các lượt hỗ trợ này; tài liệu không khẳng định sinh viên tự viết toàn bộ mã lõi hoặc chưa từng dùng công cụ khác.

Nội dung đưa vào báo cáo nằm tại `report/content/contribution-statement.md` và `report/content/ai-disclosure.md`. Nhật ký ở `NHAT_KY_HO_TRO_AI.md`. Lượt hoàn thiện ngày 15/11 còn bổ sung bộ cài artifact, kiểm thử bộ cài và danh mục PDF tham khảo; mã thuật toán và số liệu nghiên cứu gốc được giữ nguyên.
