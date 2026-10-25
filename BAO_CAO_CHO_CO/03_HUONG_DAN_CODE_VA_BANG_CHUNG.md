# Danh mục code và bằng chứng để báo cáo

Cập nhật hướng dẫn báo cáo ngày 08/10/2026; số liệu thực nghiệm giữ nguyên. Đọc [README toàn dự án](../README.md) trước. Đây là danh mục chính; không cần mang các bản báo cáo cũ vào buổi trình bày.

## 0. Chuẩn bị và trình bày theo thứ tự nào?

Thư mục tài liệu: **`D:\KLTN\BAO_CAO_CHO_CO`**. Không cần tìm lại các phiên bản cũ trong `part1/presentation` hoặc `part2/presentation`: chúng đã được thay bằng bộ này.

### Lộ trình tự học trước buổi gặp cô

1. Đọc tài liệu **01**, mở PDF Duckworth theo các trang được dẫn. Tập giải thích: quan sát robot thành QSR, interval graph, graphlet, histogram và topic như thế nào. Đọc cả phạm vi A/B/C/D để biết mình chỉ tái lập nhánh nào.
2. Đọc tài liệu **02**: mục 2 cho LP-Mine, mục 3 cho Rashidi, mục 4 để so sánh. Tập phân biệt support theo ngày với số lần mẫu cảm biến xuất hiện, frequent với periodic, FPAM với HAM/AAM.
3. Làm các ví dụ tính tay trong [**05: Sổ tay hiểu thuật toán**](05_SO_TAY_HIEU_THUAT_TOAN.md), sau đó mở các hàm code được chỉ ra. Không chỉ học thuộc sơ đồ pipeline.
4. Đọc [METHOD_COMPARISON.md](../duckworth_reproduction/METHOD_COMPARISON.md) và [METHOD_SELECTION_UPDATE.md](../duckworth_reproduction/METHOD_SELECTION_UPDATE.md), giải thích riêng hai quyết định: chọn Duckworth trong ba nguồn; chọn LDA trong các nhánh Duckworth.
5. Đọc [RESULTS.md](../duckworth_reproduction/RESULTS.md), [MANIFOLD_EXTENSION.md](../duckworth_reproduction/MANIFOLD_EXTENSION.md) và mục 3 bên dưới. Hiểu hai giao thức chấm trước khi nhớ số điểm.
6. Mở PowerPoint cùng **04**, tập trình bày rồi tự trả lời các câu hỏi cuối **05** mà không nhìn đáp án.

### Buổi báo cáo khoảng 20 đến 25 phút

| Phần | Slide | Cần nói được | File dùng khi cô hỏi sâu |
| --- | --- | --- | --- |
| Đề tài và đúng ba nguồn | 1–3 | Ba bài cùng phân tích hành vi nhưng khác đầu vào, đơn vị mẫu và đầu ra | 01, 02, PDF gốc |
| Duckworth | 4–8 | Quan hệ định tính, graphlets, các lựa chọn học; phân biệt toàn luận án với B1 đang chạy | 01 mục 9–18; 05 mục 2 |
| LP-Mine | 9–11 | Stay points, OPTICS, support, closed subsequences, thời gian và predictability | 02 mục 2; 05 mục 3 |
| Rashidi | 12–14 | FPAM mở rộng chuỗi, chu kỳ; HAM tổ chức; AAM thích nghi; chỗ có phản hồi | 02 mục 3; 05 mục 4 |
| Đã thử gì và chọn vì sao | 15–17 | Mức thực nghiệm không đồng đều; căn cứ về dữ liệu, code, giao thức, khả năng nâng cấp | METHOD_COMPARISON; LP RESULTS; 03 mục 3 |
| Tái lập Duckworth | 18–19 | Đúng Leeds, tham số nguồn, coverage 486/487 và V-measure gần nguồn | 05 mục 2 và 6; reproduction_review.json |
| Cải tiến và đối chứng | 20–24 | V1–V6 không được xác nhận; V7 thay bộ học cuối; cùng 493 clip; các giới hạn | 05 mục 5–6; MANIFOLD_EXTENSION; V7 results/audit |
| Code và bước tiếp | 25–27 | Chỉ được từ lời nói sang hàm, cấu hình, kết quả; chạy demo hoặc fit mới | 03 mục 2–5; 05 mục 7–8 |

### Mẫu mở đầu và kết luận

**Mở đầu:** “Em đã tìm hiểu ba tài liệu cô gửi theo cùng một khung: dữ liệu đầu vào, cách biểu diễn hành vi, thuật toán học/khai phá và phương pháp đánh giá. Về thực nghiệm, em có pipeline LP-Mine, phân tích cùng demo khái niệm Rashidi, và tái lập gần đúng nhánh B1 của Duckworth. Em xin phân biệt rõ phần đã đọc hiểu, phần minh họa thuật toán và phần có kết quả benchmark.”

**Chuyển sang lựa chọn:** “Em chọn Duckworth vì có thể đối chiếu dữ liệu robot gốc, mã tác giả và điều kiện chấm, đồng thời giữ nguyên biểu diễn để kiểm tra riêng một thay đổi thuật toán. Em không kết luận nó có điểm cao nhất trong ba bài vì ba bài không dùng cùng nhiệm vụ hay chỉ số.”

**Kết luận:** “Với Duckworth, baseline LDA gần mốc nguồn. Sau các thử nghiệm chưa đạt, em thay bước phân nhóm cuối bằng đồ thị graphlet và phân cụm phổ. Phép so sánh trên cùng toàn bộ 493 clip cho kết quả cải thiện có kiểm tra độc lập. Tuy nhiên em chưa có kết luận trên người/ngày mới, và chưa chạy đầy đủ FPAM/HAM/AAM của Rashidi.”

Đây là mẫu diễn đạt để tập nói sau khi hiểu tài liệu, không phải chứng nhận đã đọc toàn bộ. **Không nói “em đã tái lập thành công cả ba rồi mới chọn”**: hồ sơ không chứng minh điều đó. Cũng không lấy các kết quả Duckworth xuất hiện sau lựa chọn để kể thành bằng chứng đã có trước lựa chọn.

## 1. Các tài liệu phải đọc

| Tài liệu | Giá trị và giới hạn |
| --- | --- |
| [01: Duckworth](01_DOC_HIEU_DUCKWORTH.md) | Toàn cảnh luận án, QSR, graphlets, các bộ học, thí nghiệm A đến D, trang nguồn và câu hỏi. Chỉ B1 LDA được tái lập gần đúng trong dự án. |
| [02: LP-Mine và Rashidi](02_DOC_HIEU_LP_MINE_VA_RASHIDI.md) | Tiền xử lý GPS, support, temporal patterns; FPAM/HAM/AAM và phản hồi người dùng. Phân biệt phương pháp nguồn với mức cài đặt hiện có. |
| [So sánh phương pháp](../duckworth_reproduction/METHOD_COMPARISON.md) | Thuật toán, dữ liệu, chi phí, khả năng nâng cấp và bằng chứng thử thực tế. Không dùng chỉ số khác bài để xếp hạng trực tiếp. |
| [Điều chỉnh lựa chọn trong Duckworth](../duckworth_reproduction/METHOD_SELECTION_UPDATE.md) | Vì sao chuyển từ thử LSA sang nhánh Gibbs LDA của cùng luận án; không thay bằng paper thứ tư. |
| [Giao thức chấm](../duckworth_reproduction/BENCHMARK_PROTOCOL.md) | Dữ liệu, cách dùng nhãn, ngưỡng tái lập và điều kiện so sánh công bằng. |
| [Tóm tắt cho cô](../duckworth_reproduction/TOM_TAT_CHO_CO.md) | Câu trả lời ngắn về lựa chọn, tái lập, cải tiến và giới hạn. |
| [PowerPoint](BAO_CAO_NGHIEN_CUU.pptx) và [kịch bản 04](04_KICH_BAN_TRINH_BAY_VA_QA.md) | 27 slide thống nhất, ghi chú người trình bày, câu hỏi thường gặp. |
| [05: Sổ tay hiểu thuật toán](05_SO_TAY_HIEU_THUAT_TOAN.md) | Ví dụ tính tay, công thức, mã tương ứng, câu hỏi bảo vệ và bài tập tự kiểm tra. Dùng để học, không thay PDF gốc. |

PDF gốc: [Duckworth 2017](../part1/20217%20Unsupervised%20Human%20Activity%20Analysis%20for%20Intelligent%20mobile%20robots.pdf), [Rashidi 2007](../part2/p_rashidi_120707.pdf), [Mining Individual Life Pattern Based on Location History](../part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf). Hai tài liệu đầu là luận án dài; không thay chúng bằng bài báo cùng tác giả hoặc cùng tên ở năm khác.

## 2. Mở code nào khi cô hỏi?

Các đường dẫn sau nằm trong `duckworth_reproduction/`, trừ nơi ghi khác.

| Câu hỏi | File cần mở |
| --- | --- |
| Quan sát robot được đọc như thế nào? | [observations.py](../duckworth_reproduction/src/duckworth/observations.py) |
| QSR và graphlets thành histogram như thế nào? | [features.py](../duckworth_reproduction/src/duckworth/features.py), `vendor/qsrlib/` và provenance/license đi kèm |
| Thuật toán baseline và chấm nằm ở đâu? | `fit_lda` trong [run_lda_control.py](../duckworth_reproduction/run_lda_control.py) gọi thư viện Gibbs LDA; [learning.py](../duckworth_reproduction/src/duckworth/learning.py) chứa TF-IDF, LSA và hàm chấm; [cấu hình LDA](../duckworth_reproduction/configs/lda_control.json) |
| Cải tiến thực sự thay phần nào? | [manifold/model.py](../duckworth_reproduction/manifold/model.py), [run_manifold_confirmation.py](../duckworth_reproduction/run_manifold_confirmation.py), [cấu hình V7](../duckworth_reproduction/configs/manifold_confirmation_v7.json) |
| Kiểm tra kết quả có độc lập với code chạy chính không? | [audit_manifold_confirmation.py](../duckworth_reproduction/scripts/audit_manifold_confirmation.py), [review_manifold_improvement.py](../duckworth_reproduction/scripts/review_manifold_improvement.py) |
| Cả dự án chạy bằng gì? | [run_pipeline.py](../duckworth_reproduction/run_pipeline.py), [README kỹ thuật](../duckworth_reproduction/README.md), [requirements.lock](../duckworth_reproduction/requirements.lock) |
| LP-Mine đã cài gì? | `lp_mine_reproduction/src/lpmine/`: `geolife.py`, `preprocessing.py`, `mining.py`, `temporal.py`, `coreset.py`; [README](../lp_mine_reproduction/README.md) |
| Rashidi đã chạy gì? | [pattern_concepts.py](../demonstrations/pattern_concepts.py): minh họa chu kỳ có dung sai; **không phải FPAM/HAM/AAM đầy đủ**. |

## 3. Bằng chứng số liệu, không chỉ lời kể

| Khẳng định | File kết quả/kiểm chứng |
| --- | --- |
| Dùng cohort Leeds gốc, 493 clip, 11 lớp | [leeds_cohort_verification.json](../duckworth_reproduction/outputs/leeds_cohort_verification.json), [observation_acquisition.json](../duckworth_reproduction/outputs/observation_acquisition.json), [current_inputs_audit.json](../duckworth_reproduction/outputs/current_inputs_audit.json) |
| Baseline gần nguồn | [reproduction_review.json](../duckworth_reproduction/outputs/lda_control/reproduction_review.json), [RESULTS.md](../duckworth_reproduction/RESULTS.md), models `outputs/lda_control/seed_*.npz` |
| Cải tiến trên cùng toàn bộ clip | [V7 results.json](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/results.json), [plan.json](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/plan.json), các thư mục `batch_0` đến `batch_3` |
| Phép tính và mô hình được kiểm tra lại | [V7 independent_audit.json](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/independent_audit.json), [goal_completion_review.json](../duckworth_reproduction/outputs/goal_completion_review.json) |
| Nhóm hoạt động có mẫu để xem | [inspectable_patterns.json](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/inspectable_patterns.json) |
| Có fit mới trong đợt kiểm tra này | [fresh_replay/results.json](../_audit/fresh_replay/results.json), cùng thư mục có `new_fits.npz`; baseline seed 1 và phân hoạch cải tiến khớp model đã lưu |
| Từng chạy ở thư mục khác, không cần ROS/code bên cạnh | [portability_check.json](../duckworth_reproduction/outputs/portability_check.json), [V7 portability_fit_check.json](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/portability_fit_check.json). Bản sao tạm đã dọn; log được giữ. |
| LP-Mine đã chạy nhưng chưa tái lập được nguồn | [RESULTS.md](../lp_mine_reproduction/RESULTS.md), [REPRODUCTION_AUDIT.md](../lp_mine_reproduction/REPRODUCTION_AUDIT.md), `outputs_temporal_legacy_cohort/`, `outputs_selection_audit/` |

**Hai bảng chấm khác nhau:** tái lập theo nguồn dùng posterior > 0,3: V=0,62185 trên 486 clip đạt ngưỡng so với 0,63/487 của nguồn. Cải tiến chấm cùng toàn bộ 493 clip, không loại clip riêng từng phương pháp: LDA đồng thuận trung bình 0,62514; V7 0,69794. Không trộn hai mẫu số thành một phép so sánh.

Chênh lệch V7 là +0,07280; khoảng tin cậy ghép cặp 95% [0,04371; 0,10190] qua bốn nhóm khởi tạo nguồn. Đây là độ ổn định trên **cùng corpus đã sử dụng khi phát triển**, không phải kiểm chứng người/ngày mới. Phân cụm phổ là thuật toán có sẵn. Đối chứng bandwidth toàn cục đạt 0,70489: chưa chứng minh local scaling cần thiết hoặc tối ưu.

## 4. Vì sao giữ V1 đến V6?

- [EXTENSION.md](../duckworth_reproduction/EXTENSION.md): V1/V2 trọng số độ tin cậy, cân bằng thang và đồng thuận; không xác nhận cải thiện.
- [BACKGROUND_EXTENSION.md](../duckworth_reproduction/BACKGROUND_EXTENSION.md): V3 foreground/background thất bại; dùng môi trường dependency riêng.
- [TEMPORAL_EXTENSION.md](../duckworth_reproduction/TEMPORAL_EXTENSION.md): V4/V5 pha thời gian và xác nhận; khoảng chênh lệch còn chứa 0.
- [MANIFOLD_EXTENSION.md](../duckworth_reproduction/MANIFOLD_EXTENSION.md): V6 fusion thất bại, nhánh word-only dẫn đến V7 được khai báo riêng.

Các bản này là thí nghiệm khác nhau, không phải tài liệu trùng. Giữ cấu hình, kế hoạch, kết quả và audit để giải thích tiến trình, không chọn lại seed tốt nhất sau khi chấm. Một số JSON lịch sử có `goal_complete=false` hoặc `improvement_verified=false`: không sửa lịch sử; kết luận cuối nằm ở `goal_completion_review.json` với giới hạn trong [COMPLETION_AUDIT.md](../duckworth_reproduction/COMPLETION_AUDIT.md).

## 5. Các lệnh trình diễn

Đứng tại `D:\KLTN`. Dùng môi trường đã có trên máy này:

```powershell
.\duckworth_reproduction\.venv\Scripts\python.exe .\demonstrations\duckworth\demo_thesis.py --section all
.\duckworth_reproduction\.venv\Scripts\python.exe .\demonstrations\pattern_concepts.py
.\duckworth_reproduction\.venv\Scripts\python.exe .\tools\verify_project.py --group duckworth
.\duckworth_reproduction\.venv\Scripts\python.exe .\tools\verify_project.py --group lpmine
.\duckworth_reproduction\.venv\Scripts\python.exe .\tools\verify_project.py --group demos
```

Kiểm tra hash không phải fit mới. Để **thực sự học lại** LDA seed 1 và V7 trên ma trận đặc trưng đã đóng băng, ghi ra thư mục mới:

```powershell
.\duckworth_reproduction\.venv\Scripts\python.exe .\tools\replay_baseline_and_improvement.py --output-dir .\_audit\replay_buoi_bao_cao
```

Lệnh từ chối ghi đè kết quả đã có; chọn tên thư mục mới cho mỗi lần. Nó học trước rồi mới đọc nhãn để chấm, đối chiếu phân phối/phân hoạch với model đã lưu. Nó **không trích lại toàn bộ 135.465 file raw**. Kết quả replay dùng baseline seed 1, không thay thế thí nghiệm xác nhận 40 fit.

Để chạy pipeline chính, đứng tại `D:\KLTN\duckworth_reproduction`:

```powershell
.\.venv\Scripts\python.exe run_pipeline.py --with-manifold --verify-only
.\.venv\Scripts\python.exe run_pipeline.py --with-manifold --workers 8 --model-workers 4
```

Pipeline tái sử dụng thí nghiệm đóng băng nếu đã có, không mặc nhiên học lại mọi model. Cài máy mới theo `README.md` và `requirements.lock`; môi trường ảo của Windows không phải gói dependency di động. Audit đối chiếu tác giả cần `part1/reference`, còn chạy mô hình chính không cần thư mục này hay ROS.

## 6. Phần còn thiếu so với yêu cầu mở rộng

1. Để nói “đã thực nghiệm đủ cả ba phương pháp”: cần cài và kiểm tra FPAM của đúng Rashidi 2007, không dùng DVSM/AL thay thế; muốn tái lập con số nguồn còn cần dữ liệu/giao thức gốc.
2. LP-Mine chưa khôi phục cohort, coreset và toàn bộ quy ước chấm của nguồn. Điểm symbolic gần 0,73 không đủ để tuyên bố tái lập.
3. Duckworth còn sai khác từ vựng và LSA coverage; chỉ kết luận gần đúng cho nhánh Gibbs LDA theo mã công khai.
4. Muốn kết luận tổng quát/ứng dụng: thiết kế kiểm chứng người/ngày chưa dùng, phân đoạn chuỗi liên tục và đánh giá trực tuyến. Không đổi tên thử nghiệm seed mới thành dữ liệu mới.

## 7. Dựng lại báo cáo

`source/slides.json` là nội dung và lời thuyết trình; `source/build_presentation.mjs` lấy số từ kết quả thực nghiệm rồi dựng PPTX, biểu đồ/bảng chỉnh sửa được và kịch bản 04. Ảnh có nguồn ở `assets/SOURCE_MANIFEST.json`. Builder dùng runtime artifact-tool của Codex trên máy này, không phải dependency của pipeline khoa học. Đặt `REPORT_PPTX_NAME` khác để không ghi đè bộ đã duyệt. Kiểm tra package/layout và bản xem từng slide nằm trong `_audit/presentation_build/`.
