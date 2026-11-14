# Hướng dẫn hoàn tất yêu cầu khóa luận

Cập nhật 15/11/2026. Áp dụng cho bản LaTeX 60 trang lấy nội dung từ `KHOA_LUAN_TSSC_2026_10_29/Pre_final.docx`.

Quy định gốc: https://docs.google.com/document/d/1sdxKpDgRhgMJa1h-DnINqfbm6NV3VJnelVJ-15D81yQ/edit

Đây là checklist thực hiện dựa trên quy định đã đọc, không phải chứng nhận của Khoa. Các tên tệp, bảng bằng chứng và bài luyện tập bên dưới là cách tổ chức đề nghị, không phải biểu mẫu bắt buộc do Khoa ban hành.

**Cập nhật kỹ thuật:** phạm vi/cấu trúc đã được người dùng xác nhận, không cần mở lại mục này khi chưa có yêu cầu mới. PDF và ZIP nguồn hiện hành mang ngày 15/11. Gói bàn giao đã tăng từ 104 lên 140 mô hình để chạy được query; xem `BAN_GIAO_ARTIFACT.md`. Có 17 PDF tham khảo tại máy, trong đó 3 bản đủ căn cứ giấy phép để đưa lên Git. Khai báo AI và mô tả đóng góp đã tích hợp bản PDF. Chưa có kết quả DoiT, chưa xác minh tải artifact qua mạng hoặc bằng tài khoản người chấm. Các bước dưới đây là hướng dẫn kiểm tra, không tự động là trạng thái chưa làm của từng mục.

## 1. Xác minh lịch sử GitHub ngay, không chờ sửa xong báo cáo

**Hiện trạng:** có nhiều commit, nhưng chưa chứng minh đã push thường xuyên ít nhất hai tháng. Root `091f07ca` ghi ngày 25/10/2026, commit con `7553b782` ghi 02/09/2026; cần giải thích sự bất nhất bằng dữ kiện thực tế, không tự kết luận nguyên nhân.

- [ ] Xác định repository/nhánh nào đã dùng trong quá trình làm bài, kể cả kho cũ nếu có.
- [ ] Lập bảng: thời điểm — công việc thực hiện — commit/PR/run hoặc bản báo cáo tiến độ — đường dẫn bằng chứng — bằng chứng thể hiện commit hay hoạt động trên máy chủ.
- [ ] Tập hợp PR, workflow run, trao đổi tiến độ có link commit, phản hồi GVHD và hồ sơ máy chủ nếu có. Những chứng cứ này hỗ trợ xác minh tiến độ; không tự suy mỗi commit là một lần push.
- [ ] Đối chiếu thông tin thời gian tác giả/committer và quan hệ cha–con. Ghi nguyên nhân chỉ khi có cơ sở.
- [ ] Trình bày trung thực cho GVHD nếu không đủ hai tháng hoặc không tìm được bằng chứng. Xin hướng xử lý theo quy trình của Bộ môn; không coi trao đổi với GVHD là tự động được miễn quy định.

**Điều kiện đóng mục:** có hồ sơ lịch sử thực tế đủ để người có thẩm quyền kiểm tra yêu cầu thời gian/tần suất, hoặc có quyết định xử lý chính thức nếu thiếu. Tạo thêm commit hôm nay, backdate hoặc chia nhỏ một lần upload không thay thế được lịch sử đã thiếu.

**Đầu ra đề nghị:** `docs/BANG_CHUNG_TIEN_DO_GITHUB.md`; tài liệu trao đổi cá nhân lưu riêng, không mặc định công khai lên GitHub.

## 2. Chốt phạm vi nghiên cứu và hình thức với GVHD

- [ ] Chuẩn bị PDF hiện tại và bản rà soát `RA_SOAT_QUY_DINH_KLTN_2026_11_14.md`.
- [ ] Nêu rõ đề tài là nghiên cứu phương pháp; bản hiện tại gồm Giới thiệu, Nghiên cứu liên quan, Phương pháp, Thực nghiệm và Kết luận riêng.
- [ ] Xác nhận cấu trúc này phù hợp yêu cầu của GVHD dành cho khóa luận nghiên cứu chuyên sâu. Khung hệ thống/sản phẩm trong quy định là khung tham khảo; không tự thêm UML/ERD không liên quan chỉ để giống mẫu.
- [ ] Xác nhận demo CLI từ đặc trưng đã chuẩn bị là phạm vi được yêu cầu, hay còn phải bổ sung phần nào. Không giới thiệu là nhận video thô hoặc hệ thống trực tuyến khi chưa triển khai.
- [ ] Xác nhận yêu cầu bổ sung về AI và cách bố trí mã lõi: hiện `/src` chứa CLI, các bộ học nằm trong thư mục study. Nếu phải chuyển toàn bộ mã dưới `/src`, thực hiện di chuyển có kiểm tra import, đường dẫn và tái lập, không chỉ sao chép tạo hai bản mã khác nhau.
- [ ] Ghi lại yêu cầu sửa thực tế và mốc nộp từ GVHD/Khoa.

**Điều kiện đóng mục:** yêu cầu cụ thể đã rõ và các chỉnh sửa được thực hiện. Không cần tự làm thêm bìa/abstract tiếng Anh theo yêu cầu hiện tại của tác giả.

## 3. Hoàn thiện nội dung và thông tin bản PDF

- [ ] Điền đúng họ tên, mã sinh viên, ngành, lớp và GVHD; đồng hướng dẫn chỉ điền nếu thực sự có. Điền ngày ký khi phù hợp thủ tục.
- [ ] Đọc lại tóm tắt, Chương 1 và lời cảm ơn/cam đoan so với Pre_final. Tóm tắt phải lấy trực tiếp DOCX, không lấy `front_matter.json` 29/10 vì hai bản này khác nhau.
- [ ] Đọc riêng trang AI, mục 4.6 và Bảng 4.8: đây là các phần bổ sung sau Pre_final, không mặc định là lời văn tác giả đã duyệt.
- [ ] Đối chiếu từng số liệu chính và giới hạn: 493 clip; 14 tâm vật thể tự động; K=11 và ranh giới clip cho trước; không dùng nhãn hành vi trong bước học; đánh giá toàn tập.
- [ ] Giữ phân biệt mốc Duckworth khoảng 0,63 trên 487 clip với Gibbs tái lập trên 493 clip. V-measure không phải accuracy; SD bằng 0 trong nhóm seed không chứng minh tổng quát hóa.
- [ ] Đọc lại công thức, bảng, caption và dẫn nguồn. Kiểm tra định dạng tự động không thay việc xác minh đúng nghĩa của công thức và tài liệu.
- [ ] Sau mọi sửa đổi nội dung, build lại PDF và kiểm tra những trang thay đổi cùng mục lục, hình/bảng, bibliography. Nếu phân trang thay đổi nhiều, duyệt lại toàn bản.

**Điều kiện đóng mục:** không còn thông tin cần điền, sai nguồn hoặc nội dung chưa được tác giả kiểm tra; PDF/ZIP nguồn cùng phiên bản. Build/font/template đã qua kiểm tra ở bản hiện tại, chỉ cần kiểm tra lại phần bị tác động sau khi sửa.

## 4. Chốt đóng góp cá nhân và khai báo AI

- [ ] Mở `docs/DONG_GOP_CA_NHAN.md`, điền từng thành phần theo thực tế: kế thừa từ đâu, bản thân làm gì, sửa hàm nào, thử nghiệm nào, đầu ra/commit nào minh chứng.
- [ ] Phân biệt ý tưởng, cài đặt thuật toán, dùng thư viện, tái lập, tích hợp và kiểm thử. Không gọi bộ giải của scikit-learn hoặc code kế thừa là tự cài đặt toàn bộ.
- [ ] Với CLI/LaTeX/hồ sơ kiểm tra có Codex hỗ trợ, đọc mã và nội dung, chạy thử, sửa chỗ chưa hiểu; ghi đúng phạm vi hỗ trợ.
- [ ] Bổ sung những công cụ AI đã dùng ngoài các lượt trợ lý biết: tên công cụ, việc dùng, phần báo cáo/module liên quan và cách kiểm chứng. Không bắt buộc công khai toàn bộ hội thoại nếu Khoa/GVHD không yêu cầu; phải khai báo đầy đủ phạm vi thực tế.
- [ ] Sửa phần đóng góp trong báo cáo để khớp bảng đã xác nhận; sửa trang AI cho khớp nhật ký và quy định của GVHD.

**Điều kiện đóng mục:** không còn dòng chờ xác nhận; tác giả tự giải thích được phần nhận là đóng góp, khai báo AI phản ánh đúng quá trình. Việc có trang AI không tự chứng minh mọi cách sử dụng AI đều phù hợp quy định.

## 5. Hoàn tất tài liệu tham khảo và gói dữ liệu

### 5.1. Tài liệu tham khảo

- [ ] Đối chiếu 17 mục đang được trích trong PDF với 19 mục BibTeX; quyết định hai mục chưa dùng có cần giữ trong danh mục nguồn hay không. Không thêm trích dẫn chỉ để tăng số lượng.
- [ ] Lấy bản PDF phù hợp từ nguồn tác giả, hội nghị/tạp chí hoặc kho lưu trữ hợp lệ; kiểm tra tác giả, tiêu đề, năm, DOI/URL và nội dung thật sự được viện dẫn.
- [ ] Lưu PDF được phép phân phối trong `/references`, kèm bảng tên tệp — khóa BibTeX — nguồn — điều kiện sử dụng. Hiện `.gitignore` bỏ qua PDF ở thư mục này; khi track phải chỉnh ngoại lệ có chọn lọc.
- [ ] Với tài liệu không được phép phân phối lại, giữ link chính thức và trao đổi với GVHD về cách cung cấp đáp ứng yêu cầu. Không mặc định link URL thay thế được yêu cầu PDF.
- [ ] Sau khi push, kiểm tra trên GitHub rằng người chấm truy cập được đúng tài liệu cần có.

### 5.2. Dữ liệu/artifact cho demo

- [ ] Đối chiếu 104 artifact ngoài Git trong `docs/DATA_MANIFEST.csv` với gói cục bộ đã chuẩn bị.
- [ ] Chọn cách cấp thực tế cho người chấm: nguồn tải có quyền truy cập hoặc gói bàn giao được Khoa chấp nhận; không bắt buộc dữ liệu phải public nếu không được yêu cầu.
- [ ] Ghi trong README: nơi nhận/tải, quyền truy cập, dung lượng, SHA-256, cách giải nén và đường dẫn đích. Giữ cây thư mục theo manifest.
- [ ] Dùng tài khoản/máy người nhận để kiểm tra quyền truy cập. Không chỉ thử bằng tài khoản chủ sở hữu.

**Điều kiện đóng mục:** tài liệu và artifact cần thiết có cách cấp đã kiểm chứng; người chấm không cần nhờ lấy thêm từng tệp từ máy tác giả.

## 6. Chạy thử đúng gói mà người chấm sẽ nhận

Lần kiểm tra trước đã qua trên clone độc lập với artifact cục bộ. Bước này kiểm tra thêm việc lấy mã/dữ liệu qua cách bàn giao thật.

- [ ] Commit các thay đổi đã chốt, push đúng nhánh bàn giao và kiểm tra commit remote. Bản sửa Pre_final hiện còn cục bộ; commit cũ `ba58708e` chứa bản chọn sai nguồn nên không coi riêng commit đó là bản cuối.
- [ ] Dùng thư mục/máy sạch, clone đúng nhánh và ghi SHA. Cài Python/môi trường/dependency theo README.
- [ ] Nhận artifact bằng đường dẫn/quyền người chấm thực sự dùng, giải nén và kiểm hash.
- [ ] Chạy các lệnh dưới đây trong thư mục repository và lưu đầu ra cùng mã thoát. Khi đang ở máy khác, thay đường dẫn Python theo môi trường vừa tạo.

```powershell
.\.venv-thesis\Scripts\python.exe tools/verify_delivery_data.py
.\.venv-thesis\Scripts\python.exe src/run_thesis.py check
.\.venv-thesis\Scripts\python.exe src/run_thesis.py scores
.\.venv-thesis\Scripts\python.exe src/run_thesis.py tests
.\.venv-thesis\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-thesis\Scripts\python.exe src/run_thesis.py train --model tssc-controls --seed 501
.\.venv-thesis\Scripts\python.exe src/run_thesis.py train --model trig-lda --seed 501
```

- [ ] Kiểm tra `run_manifest.json`, `fresh_runs.csv`, `fresh_summary.csv` và đầu ra tương ứng; không chỉ nhìn dòng cuối “thành công”.
- [ ] Ghi thời gian thực chạy để sắp kịch bản demo. Replay là chấm lại dự đoán đã lưu; train là học mới từ đặc trưng. Trình bày đúng khác biệt.
- [ ] Sửa README nếu người chạy phải làm bước chưa được viết. Nếu chỉ sửa tài liệu, không cần huấn luyện lại vô ích; nếu sửa mã, môi trường hoặc đường dẫn, chạy lại kiểm tra bị tác động.

**Điều kiện đóng mục:** người khác làm theo README, lấy được dữ liệu và chạy được đúng đường demo từ commit đã chốt; bằng chứng ghi rõ môi trường, hash, thời gian, đầu vào/đầu ra. Chạy toàn bộ benchmark hoặc trích lại dữ liệu thô chỉ là việc thêm nếu phạm vi yêu cầu cần, không tự coi đó là quy định mặc định.

## 7. Kiểm tra DoiT trên đúng bản định nộp

- [ ] Xác nhận với GVHD/Khoa công cụ, tài khoản, cách nộp và cách loại trừ tài liệu tham khảo/định nghĩa kinh điển theo quy định.
- [ ] Gửi đúng PDF đã chốt nội dung, lưu bản PDF và mã hash đi kèm báo cáo kiểm tra.
- [ ] Đọc từng vùng trùng: nguồn, trích dẫn, diễn đạt, nội dung kế thừa. Có trích dẫn vẫn cần tuân thủ cách sử dụng và trình bày phù hợp.
- [ ] Nếu vượt 20% hoặc có đoạn sao chép không phù hợp, sửa bằng cách diễn đạt lại từ hiểu biết và bổ sung nguồn đúng; không dùng thay ký tự, chữ ẩn hoặc thủ thuật để né công cụ.
- [ ] Kiểm tra lại phiên bản đã sửa theo quy trình Khoa. Nếu PDF thay đổi sau kiểm tra, xác nhận có cần quét lại; không gắn báo cáo bản cũ cho bản mới như thể cùng một bản.

**Điều kiện đóng mục:** có báo cáo của công cụ được chấp nhận, tỷ lệ không vượt 20% theo cấu hình/quy tắc loại trừ hợp lệ, không còn lỗi liêm chính đã phát hiện. Đạt tỷ lệ không tự chứng minh tác giả hiểu nội dung.

## 8. Luyện vấn đáp, bảo vệ và hoàn tất sau bảo vệ

### Trước bảo vệ

- [ ] Tự giải thích không đọc lời soạn sẵn: vì sao ba đoạn; gán đoạn theo trung điểm; TF-IDF/log1p; đồ thị lân cận; phân cụm phổ; vai trò TriG-LDA; MAP/điều chuẩn; Gibbs đối chứng; V-measure/ARI; giới hạn dùng nhãn để đánh giá và chọn cấu hình.
- [ ] Mở một hàm bất kỳ trong `core.py`/`gt_core.py`, chỉ ra đầu vào, đầu ra, kích thước ma trận, luồng gọi và liên hệ công thức.
- [ ] Luyện một sửa đổi nhỏ trên bản làm việc riêng, chẳng hạn kiểm tra đầu vào hoặc thêm thông tin log; chạy kiểm tra liên quan. Không sửa trực tiếp kết quả thí nghiệm đã đóng băng để luyện.
- [ ] Tập demo theo thời lượng thực tế: kiểm tra dữ liệu → giải thích pipeline → chạy một đường phù hợp → mở kết quả → giải thích hạn chế. Các tác vụ lâu có thể chuẩn bị log, nhưng phải nói rõ đâu là chạy trực tiếp và đâu là kết quả lưu.
- [ ] Chốt slide và yêu cầu thiết bị/thời lượng theo lịch chính thức; kiểm tra lại link GitHub và quyền truy cập trước buổi bảo vệ.

### Sau bảo vệ

- [ ] Ghi đủ yêu cầu của phản biện/hội đồng.
- [ ] Lập bảng yêu cầu — sửa tại mục/trang nào — giải trình — trạng thái.
- [ ] Sửa PDF/mã nếu được yêu cầu, kiểm tra lại phần chịu tác động.
- [ ] Xin GVHD xác nhận chỉnh sửa và gửi hồ sơ giải trình đúng quy trình tới hội đồng.
- [ ] Theo dõi việc hội đồng chấp nhận và hoàn tất điểm; không coi việc đã nộp PDF là kết thúc toàn bộ quy trình.

**Điều kiện đóng mục:** sinh viên thực hiện được vấn đáp/demo và có các xác nhận thực tế theo quy trình bảo vệ, chỉnh sửa, hoàn tất điểm.

## Bảng theo dõi cuối cùng

| Mục | Người thực hiện/xác nhận chính | Bằng chứng để đánh dấu xong |
|---|---|---|
| Tiến độ GitHub | Sinh viên; GVHD/Bộ môn kiểm tra | Lịch sử thực tế và kết luận xử lý nếu thiếu |
| Cấu trúc/phạm vi/AI | Sinh viên và GVHD | Yêu cầu được chốt, các sửa đổi đã thực hiện |
| PDF và nguồn | Sinh viên; hỗ trợ kỹ thuật kiểm tra | PDF/ZIP cùng bản, build/render, thông tin đủ |
| Đóng góp và khai báo AI | Sinh viên | Bảng đóng góp, nhật ký/khai báo khớp thực tế |
| Tham khảo và dữ liệu | Sinh viên | PDF/nguồn phù hợp, quyền truy cập, manifest |
| Tái lập/demo | Người chạy thử và sinh viên | Log từ gói bàn giao thật, đúng commit |
| DoiT | Đơn vị/tài khoản được Khoa chấp nhận | Báo cáo kiểm tra đúng phiên bản |
| Bảo vệ/chỉnh sửa | Sinh viên, GVHD, phản biện/hội đồng | Kết quả kiểm tra và xác nhận theo quy trình |

Làm ngay song song: kiểm tra lịch sử GitHub và chốt yêu cầu GVHD. Tiếp theo hoàn thiện nội dung/đóng góp/tài liệu/dữ liệu, rồi kiểm tra bản bàn giao và DoiT. Luyện vấn đáp trong suốt quá trình. Chỉ gọi hồ sơ “đã kiểm tra đủ trước nộp” khi các mục trước bảo vệ có bằng chứng; “hoàn tất toàn bộ quy trình” còn phụ thuộc bảo vệ và xác nhận sau chỉnh sửa.
