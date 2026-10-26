# Rà soát Chương 2 và tài liệu tham khảo

Ngày kiểm tra: 26/10/2026. Phạm vi: `chuong2.md` và danh mục citekey dùng cho Chương 1–4. Không thay đổi mã nguồn hoặc kết quả thực nghiệm.

Đã tạo `bibliography_review.json` với 17 khóa; các khóa trích dẫn trong Chương 1–3 đều có mục tương ứng. Các bài hội nghị được ghi theo năm công bố chính thức; DOI/URL trỏ nguồn tác giả, nhà xuất bản hoặc cơ quan lưu trữ.

Không phát hiện lỗi nội dung cần sửa trong bản Chương 2 hiện có. Đã đối chiếu các điểm có khả năng gây nhầm lẫn sau:

- TW-FINCH: phân đoạn frame, dùng 1-nearest-neighbor graph có thời gian; không gán chi phí thấp của bước phân cụm cho toàn bộ hệ video.
- Kumar: CVPR 2022 dù preprint xuất hiện năm 2021; online là tối ưu từng mini-batch, không phải nhận biết nhân quả từ stream.
- Chua: nguồn dùng train/validation/test và các quan hệ thời gian, vị trí, hoạt động; không gọi toàn bộ quy trình là phân cụm không nhãn từ cảm biến thô. Mục 5–6 của bài xác nhận ba dataset được nêu.
- ActCLR: actionlet, transformation và pooling có căn cứ; linear evaluation dùng encoder cố định, không được diễn giải thành điểm phân cụm không giám sát.
- ASOT: fused unbalanced Gromov–Wasserstein, ràng buộc nhất quán thời gian và pseudo-label; không cần biết thứ tự hành vi không có nghĩa không có temporal prior.
- CLOT: ICCV 2025, cơ chế frame/segment và cross-attention; không trích điểm của bài làm benchmark Leeds.
- LapPLSI của Cai và NetPLSA của Mei là tiền lệ về đồ thị, không bị đổi tên thành LDA có prior của khóa luận. Bản CIKM chính thức Cai–Mei–Han–Zhai khác technical report tháng 1/2008 có Xiaofei He.
- Lý do chọn Duckworth dựa vào đầu vào, đầu ra, hiện thực CPU của dự án và khả năng thay biểu diễn có kiểm soát; chưa khẳng định nhanh hơn mọi mô hình sâu.
- Nhánh `source_gibbs` và bộ chuyển nhãn 5NN được nêu đúng là cấu hình của dự án; các Gibbs mới có posterior fold-in riêng.
- Rashidi: tên và tháng 12/2007 đọc từ bìa PDF người dùng cung cấp, đối chiếu kho Washington State University. LP-Mine: đủ năm tác giả đọc từ PDF gốc.

Một số trang HTML CVF trả lỗi truy cập trực tiếp trong lượt này. Metadata được kiểm tra từ kết quả CVF có BibTeX và nội dung phương pháp từ bản tác giả arXiv. Không thay bằng nguồn tổng hợp không xác định. Các nhận định riêng về hiệu quả của TriG-LDA vẫn cần trích bằng kết quả nội bộ ở Chương 4.
