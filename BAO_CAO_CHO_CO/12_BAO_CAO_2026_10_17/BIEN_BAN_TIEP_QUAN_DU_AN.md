# Biên bản kiểm tra tiếp quản dự án KLTN

Ngày kiểm tra: 16/10/2026. Phạm vi: toàn bộ cây `D:/KLTN`, với phần tài liệu, mã nghiên cứu và kết quả đã lưu được ưu tiên đọc và kiểm tra trực tiếp. Tệp trong môi trường Python, `node_modules`, thư viện tham khảo và dữ liệu nhị phân được kiểm kê hoặc kiểm tra khả năng đọc; việc kiểm kê không đồng nghĩa với hiểu nội dung từng tệp hay tái lập mọi thí nghiệm.

## Kết luận tiếp quản

Có thể tiếp tục dự án từ workspace hiện tại. Dữ liệu Leeds, mã tái lập Duckworth, các nhánh thử nghiệm, kết quả lưu, bộ kiểm tra và bộ báo cáo 40 slide đều có mặt. Không cần lịch sử chat cũ để hiểu cấu trúc chính và tiếp tục các việc dựa trên bằng chứng đã lưu. Tuy nhiên, workspace không chứa toàn bộ lịch sử hội thoại của tài khoản trước; mọi phát biểu không lưu trong tệp phải coi là chưa được kiểm chứng.

Không thể coi mọi kết quả cũ là có thể tái chạy nguyên vẹn. Thư mục `_audit` được nhiều tài liệu và một số script dẫn tới đã không còn. Mốc PCA32 đánh giá theo ngày là ví dụ rõ nhất: kết quả lịch sử ghi `0,59581`, nhưng phép kiểm tra bằng adapter hiện còn cho `0,58012`. Hai phép thử không được coi là cùng giao thức. Không dùng `0,59581` như kết luận đã xác minh lại.

## Bản đồ dự án đã đối chiếu

| Nhánh | Vai trò và trạng thái đọc được |
| --- | --- |
| `duckworth_reproduction` | Dữ liệu Leeds Kitchen, pipeline QSR/graphlet, đối chứng LDA và các biến thể V1–V7, protocol và test. B1 là tái lập xấp xỉ, không gọi là tái lập tuyệt đối mọi thiết lập gốc. |
| `v7_pre2018_validation` | Kiểm tra cấu hình V7 và giới hạn tính mới; phân biệt V7 hồi cứu với cấu hình giới hạn công bố đến 2017. |
| `v8_predictive_structure` | Các thử nghiệm dự đoán, bảng kết quả và test toàn vẹn. V8 không đạt tiêu chí đặt trước; không gọi đây là cải thiện đã chứng minh. |
| `adaptive_graphlet_study` | Phân đoạn động, kết quả pha theo ngày/toàn cục; một số script còn phụ thuộc `_audit` đã mất. |
| `classical_sequence_study` | Đối chứng biểu diễn chuỗi cổ điển và các thử nghiệm phân đoạn 3/n đoạn. |
| `history_transition_study` | Nhánh chuyển tiếp theo lịch sử, online V7 và đánh giá theo mục tiêu tự giám sát. |
| `leeds_representation_study` | Thử nghiệm biểu diễn và neural. Dự án tổng thể đã từng huấn luyện neural; không mô tả toàn bộ lịch sử là chỉ dùng phương pháp cổ điển. |
| `lp_mine_reproduction` | LP-Mine/GeoLife; không khẳng định tái lập đúng Fig. 8 khi cohort và snapshot gốc chưa xác định. |
| `part1`, `part2`, `demonstrations`, `tools` | Tài liệu nguồn, minh họa và công cụ hỗ trợ. |
| `BAO_CAO_CHO_CO` | Tài liệu giải thích, báo cáo cũ và bộ báo cáo mới ngày 17/10/2026. |

## Kiểm tra đã thực hiện

- Kiểm kê toàn cây: **228.758 tệp, khoảng 9,45 GB**. Phần lớn là dữ liệu thô, môi trường chạy và gói phụ thuộc; đây là kiểm kê tệp, không phải số tệp tác giả tự viết.
- Trong đó, đã đọc hoặc kiểm tra trực tiếp **165.854 tệp, khoảng 6,42 GiB** ngoài các môi trường/gói phụ thuộc được loại khỏi kiểm tra sâu: **160.598 tệp văn bản được đọc hết byte**, **1.689 gói ZIP/NPZ/PPTX được kiểm CRC**, **1.210 tệp GZIP được giải nén hết**, **9 PDF mở được** và **2.348 tệp nhị phân khác được đọc hết byte**. Lượt quét đầu ghi lỗi giải mã cho mọi tệp văn bản do chính script kiểm tra gõ sai tên `utf-8-sig`; đây không phải lỗi dữ liệu. Lượt quét thứ hai giải mã/kiểm tra cú pháp **6.382 tệp mã và dữ liệu có cấu trúc** với **0 lỗi**, gồm **168 tệp Python**, **5.704 JSON** và **88 Markdown**. Tệp dữ liệu thô `.txt` và `.plt` đã được đọc byte ở lượt đầu, không được phân tích cú pháp hay hiểu nội dung từng bản ghi.
- Đọc README gốc, hướng dẫn từng nhánh, giao thức, tài liệu đối chiếu tính mới, tài liệu báo cáo và kết quả kiểm toán mới nhất. Đối chiếu chỉ số quan trọng với tệp kết quả và mã tính toán còn lại.
- Bộ kiểm tra hiện có: Duckworth **67**, V7 **5**, V8 **10**, chuỗi cổ điển **15**, phân đoạn thích nghi **10**, lịch sử **9**, LP-Mine **20**, Leeds representation **4**; tổng **140 bài kiểm tra đều đạt**. Điều này xác nhận các chức năng được test; không chứng minh mọi kết quả lịch sử có thể tái chạy.
- Kiểm toán kết quả báo cáo trước đó tính lại **480 phân hoạch**, **128.125 hàng Brier**, đối chiếu V-measure và Brier với sai số `0` trong tệp được lưu. Nhánh spectral pha 3 tái kiểm tra đúng V-measure toàn cục `0,71271` và trung bình tách ngày `0,59030`. PCA32 toàn cục `0,68519` được khớp; PCA32 tách ngày không khớp như đã nêu.
- Bộ báo cáo ngày 17/10 gồm **40 slide**, script hỏi đáp, hướng dẫn trình chiếu/chạy, bản PDF và gói ZIP. Phần cuối slide được ghi là hướng đề xuất, không phải kết quả thí nghiệm.

## Điểm cần giữ khi tiếp tục

1. Tài liệu gốc `README.md` và một số báo cáo cũ có nhận định mạnh hơn bằng chứng kiểm tra hiện tại, đặc biệt về PCA32 tách ngày. Khi cần trích dẫn, dùng bản báo cáo 17/10 và dữ liệu kiểm toán mới hơn; đối chiếu trực tiếp mã và kết quả.
2. Các đường dẫn tới `_audit/fresh_replay`, `_audit/temporal_phases_20261014`, `_audit/novelty_v7_20261011` và `06_BAO_CAO_SO_BO_2026_10_11.md` bị thiếu. Điều này ảnh hưởng khả năng mở bằng chứng cũ và chạy lại một số lệnh trong tài liệu. Không suy ra dữ liệu gốc Leeds bị mất.
   Kiểm tra liên kết Markdown xác nhận **6 đường dẫn đích thiếu thực sự**; các cảnh báo khác của bộ dò đơn giản là URL mã hóa tên PDF hoặc đường dẫn mã kèm số dòng, không phải tệp thiếu.
3. `D:/KLTN` không phải một Git repository ở cấp gốc. Không thể dựng lại lịch sử sửa đổi toàn dự án bằng Git từ thư mục này.
4. V7 là tổ hợp các thành phần đã biết, với cải thiện đo được trên cohort hiện có; chưa có cơ sở gọi là thuật toán mới. V8 là nhánh thử nghiệm chưa đạt tiêu chí. Chưa có bằng chứng thử trên robot hoặc dataset thứ hai.
5. Các phép đánh giá toàn cục, tách ngày, dự đoán online, phân cụm không giám sát và mục tiêu tự giám sát phải được ghi nhãn riêng. Không so các số đo khác giao thức như thể cùng một benchmark.

## Nguồn kiểm toán trong workspace

- `D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/_build/takeover_inventory.json`: danh mục cây tệp.
- `D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/_build/takeover_file_audit.json`: số lượng tệp đọc/kiểm tra nén và PDF. Trường `issue_count` ở lượt này là lỗi của script giải mã, đúng bằng số tệp văn bản, không phải số tệp hỏng.
- `D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/_build/takeover_structured_audit.json`: lượt kiểm tra cú pháp đã sửa, `issue_count = 0`.
- `D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/_build/evidence_audit.json`: kiểm toán các chỉ số được dùng trong báo cáo.
- `D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/DOC_TRUOC.md`: điểm vào bộ slide và tài liệu thuyết trình.
