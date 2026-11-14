# Rà soát quy định khóa luận và nguồn Pre_final

Ngày rà soát: 14/11/2026. **Kết luận: bản báo cáo đã được sửa nguồn và hình thức; toàn bộ hồ sơ chưa đủ bằng chứng để xác nhận sẵn sàng nộp/bảo vệ.**

## 1. Nguồn kiểm tra

- Quy định được đọc trực tiếp qua Google Docs: [QuyDinh_KhoaLuanTotNghiep_BoMonCNPM_2026-01](https://docs.google.com/document/d/1sdxKpDgRhgMJa1h-DnINqfbm6NV3VJnelVJ-15D81yQ/edit). Nội dung văn bản trùng các yêu cầu người dùng gửi đầu cuộc trò chuyện. Phần sơ đồ quy trình được đối chiếu ảnh người dùng đã gửi; công cụ trích văn bản Docs không trả nội dung ảnh.
- Nguồn nội dung được người dùng chốt trong lượt này: `KHOA_LUAN_TSSC_2026_10_29/Pre_final.docx`. Chỉ dẫn này thay lựa chọn bản 28/10 trước đây.
- Bản kiểm tra ban đầu: PDF 60 trang từ commit cục bộ `ba58708e`. Bản sửa: `submission/KHOA_LUAN_TSSC_LATEX_2026_11_14.pdf`, nguồn tại `report/latex/`.
- Hồ sơ kỹ thuật: `docs/TEST_REPORT.md`, `docs/evidence/`, `docs/DATA_MANIFEST.csv`, README, lịch sử Git cục bộ. Kết quả thực nghiệm đã có được sử dụng làm bằng chứng; lượt này không chạy lại huấn luyện.

## 2. Sai lệch đã xác nhận và sửa

| Phát hiện | Bằng chứng | Xử lý |
|---|---|---|
| Chọn sai bản nội dung | `prepare_delivery.py` dùng `_work` 28/10; assembler cũng dùng `front_matter.json` 28/10 | Chuyển nguồn thân bài sang 29/10 và đối chiếu DOCX |
| JSON cùng thư mục vẫn không phải tóm tắt đã chốt | Tóm tắt trong DOCX mở bằng “Các hệ thống nhà thông minh, thiết bị gia dụng và robot dịch vụ…”; JSON 29/10 mở bằng “Các dịch vụ nhà thông minh…” | Trích tóm tắt và từ khóa trực tiếp từ XML của DOCX, không viết lại câu văn |
| Chương 1 khác bản chốt | `_work/chuong1.md` 29/10 khác bản 28/10; các đoạn văn đã đối chiếu với DOCX | Dùng bản 29/10; giữ tên chương “Giới thiệu” |
| Bìa và abstract tiếng Anh không phù hợp yêu cầu người dùng | Mẫu có cả trang tiếng Anh; quy định không nói bắt buộc song ngữ | Bỏ bìa và include abstract tiếng Anh; giữ hai bìa tiếng Việt của mẫu |
| Lời cảm ơn bị để trắng, lời cam đoan bị thay bằng đoạn mới | DOCX đã có hai phần này | Khôi phục lời văn DOCX; tên người hướng dẫn để trống theo quy ước thông tin cá nhân |
| Trang AI chứa lời nhắc công việc trong báo cáo | Đoạn “Sinh viên cần rà soát…” do trợ lý bổ sung, không thuộc Pre_final | Đưa yêu cầu xác nhận vào hồ sơ rà soát; trang báo cáo chỉ mô tả phạm vi hỗ trợ đã ghi nhận |

Chương 2–5 trong `_work` 29/10 giống nguồn 28/10. Đối chiếu đoạn văn thường với DOCX sau chuẩn hóa trích dẫn/ký hiệu không phát hiện khác biệt nội dung; các khối danh sách, giả mã, phương trình và bảng có cấu trúc khác khi trích xuất. Không gọi phép đối chiếu văn bản này là chứng nhận từng ký tự/công thức của toàn DOCX. Mã kiểm tra và số lượng cấu trúc được ghi trong hồ sơ kỹ thuật; việc duyệt học thuật vẫn cần sinh viên thực hiện.

Các khác biệt có chủ đích còn giữ so với Pre_final:

1. Dùng template LaTeX chính thức, đánh số hình/bảng/phương trình và dẫn chéo tự động; bốn chương và phần Kết luận riêng. Đã sửa câu giới thiệu cấu trúc tương ứng. Đây là cách tổ chức hiện tại, không phải xác nhận của GVHD.
2. Mục “Tuyên bố về sự hỗ trợ của AI” và mục 4.6 về demo/kiểm thử là bổ sung sau Pre_final. Mục 4.6 có dữ liệu từ log thực tế, nhưng phần đóng góp cá nhân chưa được sinh viên xác nhận.
3. Giữ giải thích việc dùng lại nghiệm MAP khi phân hoạch khởi tạo trùng nhau; không coi số seed là số lần tối ưu độc lập.
4. Tên sinh viên/GVHD, ngày ký chưa được điền. Bản nguồn DOCX được giữ nguyên, không sửa trực tiếp.

## 3. Ma trận đối chiếu yêu cầu

“Đạt kỹ thuật” chỉ áp dụng phạm vi đã kiểm tra, không đồng nghĩa đạt tất cả điều kiện của Khoa.

| Yêu cầu | Trạng thái | Bằng chứng / phần còn thiếu |
|---|---|---|
| Soạn báo cáo LaTeX, xuất PDF | Đạt kỹ thuật | Có `.tex`, BibTeX, PDF và ZIP nguồn; DOCX chỉ dùng làm nguồn chuyển đổi |
| Dùng template chính thức | Đạt kỹ thuật | ZIP người dùng cung cấp; manifest hash nguồn gốc |
| Không đổi style/font | Đạt phạm vi đã kiểm | Không sửa nguồn mẫu; giữ các định nghĩa font, lề, cỡ chữ, giãn dòng. ZIP không có `.sty/.cls` tùy biến. Có hỗ trợ bảng/dẫn chéo và bỏ khai báo bibstyle trùng |
| Công thức, đoạn mã, tài liệu tham khảo chuẩn LaTeX | Đạt kỹ thuật | 29 phương trình, 4 giả mã, 19 mục BibTeX, 17 mục được trích; không lỗi tham chiếu ở build cuối. Không coi build là kiểm định toán học |
| Không lỗi trình bày nghiêm trọng | Qua kiểm tra hiện tại | Render toàn bộ trang, không chữ ngoài trang; không overfull, thiếu ký tự, thiếu citation/reference theo bộ lọc. Hình/bảng đã xem trong bản render |
| Báo cáo đúng bản tác giả chốt | Đã sửa các sai lệch xác nhận | Nguồn Pre_final 29/10; tóm tắt lấy trực tiếp DOCX; các bổ sung nêu rõ ở mục 2 |
| Mở đầu: vấn đề, lý do, mục tiêu, phạm vi | Có | Chương 1, đặc biệt 1.1–1.3 |
| Cơ sở lý thuyết và nghiên cứu liên quan | Có | Chương 2; lý thuyết QSR, LDA, Gibbs và các công trình liên quan |
| Phân tích/thiết kế, sơ đồ | Có theo hướng nghiên cứu | Chương 3 và Hình 3.1; đầu vào, đầu ra, giả định ở Chương 1. Chưa phải đặc tả UML/ERD cho sản phẩm |
| Hiện thực, công nghệ, demo, kiểm thử, đánh giá | Có nhưng cần hoàn tất phần cá nhân | Chương 4, mục 4.6 và Bảng 4.8; 9 kiểm thử lõi, 4 CLI, học mới đại diện. Chưa kiểm thử toàn bộ chuỗi từ ảnh thô |
| Mô tả tường minh đóng góp sinh viên | Chưa hoàn tất | `DONG_GOP_CA_NHAN.md` còn trạng thái chờ xác nhận; không thể suy tác giả từ việc code tồn tại |
| Kết luận, hạn chế, hướng mở rộng | Có | Phần Kết luận và giới hạn ngoại tuyến/toàn tập trong Chương 1, 4 |
| Cấu trúc nghiên cứu chuyên sâu theo GVHD | Chưa xác minh | Quy định cho phép cấu trúc nghiên cứu theo GVHD; chưa có xác nhận nên không tự kết luận vi phạm vì không giống khung sản phẩm, cũng không tự nhận đã được duyệt |
| Có GitHub, repository không rỗng | Có | Remote đã cấu hình `Son13012995/KLTN`; hai commit triển khai đầu từng được xác minh đã push. Không kiểm tra lại remote trong lượt này |
| Push thường xuyên, lịch sử ít nhất hai tháng | Chưa chứng minh | Git có ngày từ tháng 9, nhưng root `091f07ca` ngày 25/10 đứng trước commit con `7553b782` ngày 02/09. Ngày commit không chứng minh ngày push; cần bằng chứng tiến độ thực tế |
| Không upload code một lần cuối kỳ | Chưa đủ bằng chứng lịch sử push | Có nhiều commit nhưng không suy ra nhiều lần push chỉ từ số commit |
| README cài đặt/triển khai/chạy demo | Có hướng dẫn, tái lập ngoài máy còn điều kiện | Có venv, dependency, CLI, demo; kiểm tra clone độc lập trước đây cần nạp artifact cục bộ. Đây là phần mềm CLI chạy cục bộ, không phải dịch vụ web |
| `/src` chứa mã chương trình | Đáp ứng một phần cấu trúc | `/src` có CLI, mã nghiên cứu lõi còn ở các thư mục study để giữ đường dẫn/hash. Cần thống nhất cách bố trí nếu Khoa yêu cầu toàn bộ mã dưới `/src` |
| `/references` chứa bài báo PDF | Chưa đáp ứng trên Git | Git chỉ track README/catalogue; hiện thấy một PDF cục bộ `zelnik2004.pdf`, không được track. Cần hoàn tất bộ tài liệu và quyền phân phối phù hợp |
| Người chấm có thể chạy thử | Chưa hoàn tất bàn giao ngoài máy | 104 artifact chưa có nguồn phân phối đã xác nhận; cần cấp quyền/tệp và thử trên máy người nhận |
| Trùng lặp không vượt 20%, loại trừ theo quy định | Chưa kiểm tra | Chưa có báo cáo DoiT/công cụ Khoa chỉ định. Không dùng kiểm tra chuỗi hay AI để thay DoiT |
| Có tuyên bố hỗ trợ AI | Có, còn cần tác giả xác nhận tính đầy đủ | Trang đầu báo cáo và nhật ký AI; phải bổ sung các lần dùng công cụ khác nếu có |
| Không dùng AI thay hiểu biết, tuân thủ GVHD | Không thể kết luận từ PDF | Cần người học xác nhận và giải thích trực tiếp; không tự ghi chứng nhận tuân thủ |
| Vấn đáp lý thuyết, live demo/live coding | Chưa đánh giá | Chạy test tự động không thay thế việc sinh viên giải thích/sửa code trước giảng viên |
| Thông tin bìa và ký xác nhận | Chưa hoàn tất | Thông tin cá nhân/GVHD để trống theo chỉ dẫn hiện tại |

## 4. Mức trừ điểm cần lưu ý

Quy định nêu: sai LaTeX/template −50% hoặc làm lại; lỗi format nghiêm trọng −1 đến −2 điểm; không link GitHub/repository rỗng thì đình chỉ bảo vệ; lịch sử dưới hai tháng −50%; upload một lần 0 điểm; thiếu README cài đặt −20%; trùng lặp trên 20% 0 điểm theo bảng; không giải thích được có thể 0 phần đó hoặc trượt; dùng AI không khai báo −1 điểm. Đây là mức trong tài liệu, **không phải điểm đã chấm cho hồ sơ này**. Không có công thức để cộng các mức phạt và suy ra điểm hiện tại.

## 5. Quy trình bảo vệ và thứ tự hoàn tất

Sơ đồ người dùng cung cấp có các mốc: công bố lịch → kiểm tra demo và phản biện → kiểm tra vi phạm → bảo vệ → hội đồng xét đủ điều kiện → sinh viên xử lý yêu cầu phản biện/hội đồng → GVHD xác nhận chỉnh sửa → gửi chỉnh sửa và giải trình tới hội đồng kèm GVHD → hội đồng chấp nhận → hoàn tất điểm. Các nhánh vi phạm hoặc không được chấp nhận dẫn đến trượt. Lượt rà soát file này không chứng minh đã hoàn thành bất kỳ xác nhận nào trong sơ đồ.

Thứ tự xử lý đề nghị:

1. Sinh viên đọc bản PDF sửa và bảng khác biệt nguồn ở mục 2; xác nhận các phần bổ sung AI/demo và thông tin cá nhân. Không cần dịch bìa/tóm tắt sang tiếng Anh.
2. Hoàn tất bảng đóng góp bằng thao tác thực tế, commit/đầu ra và phần kế thừa; luyện giải thích công thức, pipeline và live coding.
3. Hoàn thiện tài liệu PDF tham khảo và cách cấp 104 artifact; thử cài/chạy bằng đúng gói người chấm nhận.
4. Đối chiếu bằng chứng push/tiến độ có thật; không sửa ngày commit để đạt thời gian. Chốt cách bố trí mã với GVHD nếu cần.
5. Xác nhận cấu trúc nghiên cứu và phạm vi AI theo hướng dẫn của GVHD; chạy DoiT theo quy trình Khoa.
6. Chốt PDF, ZIP nguồn, hash, commit bàn giao, rồi thực hiện quy trình demo/phản biện/bảo vệ/chỉnh sửa theo lịch.

## 6. Giới hạn của lượt kiểm tra

Không kiểm định lại từng công trình tham khảo, không chạy lại toàn bộ seed, không đo DoiT, không xác minh lịch sử push từ phía máy chủ, không đánh giá thay năng lực vấn đáp. Các điểm này được đánh dấu chưa xác minh thay vì coi là đạt. Kết quả build/render mới được ghi tại `docs/evidence/latex/`; nhật ký tiếp nối nằm ở `chatgpt.md`.
