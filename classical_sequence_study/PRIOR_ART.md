# Phạm vi kế thừa và giới hạn tính mới

Nghiên cứu cải tiến thực nghiệm trên nền Duckworth 2017; không đổi bài gốc sang công trình khác và không dùng mạng nơ-ron. Các bài khác dưới đây là nguồn kỹ thuật/đối chiếu, không phải tuyên bố đã tái lập điểm của chúng.

| Nguồn | Điều đã có | Thiết kế hiện tại kế thừa / khác biệt |
|---|---|---|
| [Duckworth, luận án 2017](https://etheses.whiterose.ac.uk/id/eprint/18850/1/final_thesis_PDuckworth2017.pdf), Ch.4, Ch.6.2 B1, §8.3 | Graphlet chứa thứ tự thời gian cục bộ; histogram dựa vào exchangeability; tác giả đã đề xuất nới giả định này | Giữ nguyên graphlet và dữ liệu nguồn; phân phối khối lượng occurrence theo khoảng thời gian để tạo chuỗi cửa sổ |
| [QSRLib QSTAG](https://github.com/strands-project/strands_qsr_lib/blob/master/docs/rsts/handwritten/qsrs/qstag.rst) | Episode có khoảng thời gian; các graphlet có thể chồng lấn | Không diễn giải thứ tự liệt kê hoặc phá hòa midpoint như trình tự hành động thực |
| [Wallach, ICML 2006](https://people.cs.umass.edu/~wallach/publications/wallach06topic.pdf) | Topic model kết hợp thứ tự/bigram đã có | Không nhận việc bỏ giả định bag-of-words là ý tưởng mới |
| [Aksoy et al., IJRR 2011](https://www.iri.upc.edu/publications/show/1244) | Semantic event chains mô hình hóa thay đổi quan hệ vật thể | Chuỗi quan hệ và cấu trúc hành vi có tiền lệ; đầu vào/đánh giá khác nên không so điểm trực tiếp |
| [Petitjean et al., Pattern Recognition 2011](https://doi.org/10.1016/j.patcog.2010.09.013) | DTW và phân cụm chuỗi là công cụ cổ điển | Dùng DTW với đại diện medoid, không sử dụng thuật toán averaging DBA của bài |
| [Kaufman & Rousseeuw, Finding Groups in Data, 1990](https://doi.org/10.1002/9780470316801) | PAM/k-medoids chọn đại diện là quan sát thực | Tối ưu hoán đổi medoid theo tổng khoảng cách, không gọi triển khai tối ưu phép tính là đóng góp thuật toán |
| [Johnson & Willsky, JMLR 2013](https://www.jmlr.org/papers/v14/johnson13a.html) | HSMM mô hình hóa thời lượng trạng thái rõ ràng | Chỉ là hướng tiếp nối có điều kiện; không nằm trong benchmark hiện tại |

## Các điểm cần phân biệt

- Cửa sổ ở đây dài cố định theo bước quan sát, không phải bốn pha tương đối trên toàn clip như V4/V5.
- Chuỗi histogram không phải chuỗi hành động được gán nghĩa; các khoảng graphlet là hull của các episode nguồn. Phân bố đều khối lượng trong hull là xấp xỉ có thể làm nhòe thời gian.
- Xáo cửa sổ phá tổ chức thời gian giữa cửa sổ nhưng giữ nội dung và thứ tự cục bộ bên trong graphlet; đây không phải phép loại bỏ toàn bộ thời gian khỏi đầu vào.
- DTW, TF-IDF, spectral clustering và PAM đều đã có. Giá trị nghiên cứu hướng tới là đối chứng có kiểm soát và cải tiến thực nghiệm nếu số liệu hỗ trợ.
- Không viện dẫn điểm Brier của V8 để xếp hạng V-measure ở nghiên cứu này. V8/Gamma-GWR không đáp ứng ràng buộc loại toàn bộ mạng nơ-ron của nhánh mới.
- Đây là rà soát có mục tiêu, không phải tổng quan hệ thống chứng minh không có công trình trùng lặp.
