# Đối chiếu thành phần V8 với nghiên cứu trước

Phạm vi: các nguồn dưới đây đã được đọc/đối chiếu. Đây là đối chiếu có trọng tâm, không phải bằng chứng rằng không tồn tại công trình tương tự ở nơi khác. V8 hiện là giả thuyết và một triển khai thực nghiệm; chưa đủ căn cứ tuyên bố một thuật toán mới hay kết quả vượt nghiên cứu trước.

| Thành phần | Nguồn và phần kế thừa | Phần V8 cần chứng minh |
|---|---|---|
| Quan hệ người–vật thể, graphlet, mô hình chủ đề | [Duckworth 2017, luận án](https://etheses.whiterose.ac.uk/18850/1/final_thesis_PDuckworth2017.pdf). QSR/graphlet và học hành vi không nhãn đã có. | Giữ thứ tự quan sát để dự báo; đổi biểu diễn không tự tạo ra tính mới. |
| Học tăng dần | Duckworth chương 7 đã dùng online LDA. [Hoffman, Blei, Bach 2010](https://www.cs.columbia.edu/~blei/papers/HoffmanBleiBach2010d.pdf) cung cấp online variational Bayes. | Không tuyên bố cập nhật dữ liệu theo thời gian là đóng góp mới. |
| Prototype có ngữ cảnh, tăng nút, habituation | [Parisi et al. 2017](https://www2.informatik.uni-hamburg.de/wtm/publications/2017/PTWW17/1-s2.0-S0893608017302034-main.pdf). Gamma-GWR là nền tảng trực tiếp. [Mã tham khảo tác giả](https://github.com/giparisi/gwr-tb) được công bố sau bài báo; chỉ đối chiếu lõi Gamma, không dùng mô hình episodic 2018 làm nền tảng trước 2018. | Tách ứng viên dựa ngữ cảnh thay cho chỉ chèn nút theo khoảng cách; phải vượt Gamma-GWR được chạy lại. |
| Trạng thái từ lịch sử dự báo tương lai | [CSSR, Shalizi & Shalizi, UAI 2004](https://www.bactra.org/CSSR/). Ý tưởng gom/tách lịch sử theo phân phối tương lai đã có. | V8 không phải bản tái lập CSSR: dùng prototype liên tục và kiểm tra lợi ích trên các lượt ghi hình đến sau. Không tuyên bố “phân cụm xét tương lai” là mới. |
| Ghi nhớ và học liên tục sau 2017 | [Parisi et al. 2018, Lifelong Learning of Spatiotemporal Representations With Dual-Memory Recurrent Self-Organization](https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2018.00078/full). Có kiến trúc hai bộ nhớ và replay trong học liên tục. | Replay/chống quên không phải đóng góp mới. Bài này chỉ dùng đối chiếu tính mới, không làm nền tảng mô hình của benchmark. |
| Cơ chế đang đề xuất | Tạo tối đa một tách đôi, chỉ dùng ngữ cảnh đã quan sát; chạy ứng viên song song năm lượt ghi hình; duyệt bằng Brier và anchor riêng. | Chứng minh lợi ích vượt frozen, đối chứng đã chọn và decoder-only/no-split, đồng thời không làm hỏng audit độc lập. Nếu không đạt, chỉ báo cáo cơ chế đã được kiểm chứng nhưng chưa tạo cải tiến. |

## Các thích nghi phải công khai

- Lõi Gamma-GWR được triển khai độc lập bằng phương trình và mã tham khảo; không phải tái lập toàn bộ tầng thị giác và nhánh gắn nhãn của Parisi. Đầu vào là QSR/pose qua PCA32, ngữ cảnh dài 16 bước, đặt lại ở mỗi cửa sổ. Hai context descriptors, beta=0,5; khoảng cách tổng có trọng số của bình phương L2. Dùng recurrence trong Algorithm 1/mã huấn luyện tác giả khi cách viết Eq.9 không đồng nhất; cô lập nút được dọn cuối epoch.
- QSR mới là QDC một-hot với ngưỡng 0,25/0,5/1 m, biến thiên khoảng cách ngưỡng ±0,1 và pose tương đối; phần biến thiên là mô tả lấy cảm hứng từ QTC, không phải QTC-B/TPCC nguyên bản. Lọc trung vị chỉ dùng năm quan sát đã đến. PCA được học ở phần dữ liệu ban đầu cho phép, sau đó cố định.
- Online LDA dùng K=12, alpha=1,5, eta=0,65, minibatch 5, rho=(2+t)^−0,7; vocabulary ban đầu cố định (df≥6), không tăng chủ đề/vocabulary như toàn bộ thí nghiệm gốc. Dùng 14 tâm vật thể tự động Leeds đang có, khác 12 vật thể thủ công của thí nghiệm online trong luận án. Không lấy điểm của luận án thay cho benchmark.
- V7 dùng graphlet gốc và cách TF-IDF/đồ thị cục bộ của V7-2017, dự báo prefix qua 5 láng giềng. Mọi prefix được cắt trước các bộ lọc; các graphlet clip hoàn tất được phép dùng khi học. Các bản dự báo dùng bộ giải mã mới của giao thức V8, không phải chính sách suffix của V7 cũ.
- PCA+k-means của benchmark dự báo dùng PCA đầy đủ 32 chiều trên TF-IDF rồi k-means11; khác biến thể PCA ngẫu nhiên + chuẩn hóa lại của bảng phân cụm V7 lịch sử. Phần phân cụm bổ sung gọi đúng mã lịch sử và ghi riêng giao thức.
- K=11 ở V7/PCA là số cụm đã biết từ đề tài trước; V8/Gamma không dùng nhãn hành vi. Các con số này không được xem như hệ thống tự tìm số loại hành vi thực tế.
- Chỉ chọn đối chứng trên ngày 06/04, không tìm hyperparameter. So sánh phương pháp công bố trước 2018 ở đây là các bản thích nghi chạy lại trên cùng mục tiêu hình học, không phải so với điểm gốc trong bài báo.

Nguồn tải và SHA-256: `references/source_checks_complete.json`; nguồn Leeds và các cặp skeleton/robot: `cache/data_manifest.json`. Những lần truy cập nguồn thất bại vẫn được giữ lại.
