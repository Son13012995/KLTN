# Cơ sở nghiên cứu của phép kiểm tra lịch sử

Đây là phép chẩn đoán giá trị thông tin trên Leeds, chưa phải một thuật toán mới. Các mô hình hồi quy xác suất trong phép kiểm tra dùng mục tiêu hình học tự tạo, không dùng nhãn hành vi thủ công. Nên gọi chính xác phần dự báo này là học tự giám sát; V7/Gamma-GWR vẫn học biểu diễn không giám sát.

| Công trình | Điều đã có | Hệ quả đối với đề tài |
|---|---|---|
| [CSSR, Shalizi và Klinkner, UAI 2004](https://www.bactra.org/CSSR/) | Suy ra kiến trúc trạng thái dự báo từ chuỗi rời rạc | Gom lịch sử theo khả năng dự báo hoặc tách trạng thái không tự nó là tính mới. Phép kiểm tra hiện tại không phải bản chạy lại CSSR. |
| [Begleiter, El-Yaniv, Yona, JAIR 2004](https://www.cs.cmu.edu/afs/cs.cmu.edu/project/jair/pub/volume22/begleiter04a.pdf) | So sánh các mô hình Markov có độ dài ngữ cảnh thay đổi, gồm CTW, PPM, PST | Thêm nhiều bước quá khứ vào Markov đã có tiền lệ. Hồi quy trên lịch sử ở đây là đối chứng chẩn đoán, không được đổi tên thành đóng góp mới. |
| [Koppula và Saxena, ICML 2013](https://proceedings.mlr.press/v28/koppula13.html) | Quan hệ tư thế–vật thể và nhiều cấu trúc CRF cho phát hiện, dự báo hành vi | Dự báo tương tác cho robot đã có nền tảng trước 2018; cần phân biệt mục tiêu không nhãn của đề tài với nhãn hoạt động/affordance trong phương pháp công bố. |
| [Duckworth, luận án 2017](https://etheses.whiterose.ac.uk/18850/1/final_thesis_PDuckworth2017.pdf) | QSR graphlets, LDA và học tăng dần online LDA | Học lại/cập nhật bằng dữ liệu mới không phải ý tưởng mới. V7 học lại là đối chứng thực nghiệm của dự án. |
| [Parisi và cộng sự, 2017](https://www2.informatik.uni-hamburg.de/wtm/publications/2017/PTWW17/1-s2.0-S0893608017302034-main.pdf) | Gamma-GWR có ngữ cảnh thời gian và biểu diễn thích nghi | Decoder-only dùng bộ biểu diễn này ở dạng thích nghi đã ghi rõ trong V8, không tái tạo toàn bộ hệ thống thị giác của bài báo. |
| [Kontoyiannis và cộng sự, bản 2020–2022](https://arxiv.org/abs/2007.14900) | Bayesian context trees, suy luận về mô hình Markov có bộ nhớ thay đổi | Đối chiếu sau 2018: chọn độ sâu ngữ cảnh, lấy trung bình mô hình và kiểm soát độ phức tạp cũng có tiền lệ. |
| [StillFast, CVPR Workshops 2023](https://openaccess.thecvf.com/content/CVPR2023W/Precognition/html/Ragusa_StillFast_An_End-to-End_Approach_for_Short-Term_Object_Interaction_Anticipation_CVPRW_2023_paper.html) | Dự báo vật thể sắp tương tác, động từ và thời điểm bắt đầu từ ảnh/video | Dự báo vật thể tiếp theo là bài toán đã được nghiên cứu; không được nhận là bài toán mới. Khác đầu vào và supervision nên không so điểm trực tiếp. |

Nguồn được đọc trực tiếp từ tác giả/nhà xuất bản trong phiên nghiên cứu ngày 13/10/2026. Chỉ đây là đối chiếu có phạm vi, chưa phải tổng quan hệ thống chứng minh không tồn tại nghiên cứu trùng lặp.

Nếu lịch sử có lợi: cần kiểm chứng một cơ chế cụ thể khai thác nó hiệu quả hơn các mô hình ngữ cảnh đã có, hoặc cải tiến V7 về dự báo/cập nhật/tài nguyên với đối chứng đồng ngân sách. Nếu không có lợi: không thêm phân tầng/tách cụm chỉ để làm mô hình phức tạp hơn; kiểm tra chất lượng biểu diễn hình học, mục tiêu và nhu cầu robot trước.
