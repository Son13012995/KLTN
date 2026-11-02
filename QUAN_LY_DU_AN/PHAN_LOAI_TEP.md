# Bảng phân vai trò tệp của dự án KLTN

Ngày kiểm kê: 25/10/2026. Thư mục dự án: `C:\KLTN\KLTN`. Định hướng khóa luận: **Nghiên cứu tự học không giám sát hành vi con người**, phương pháp làm việc TriG-LDA (`map_joint_spectral_r1`).

## 1. Cách dùng bảng này

- Muốn chạy thực nghiệm đưa vào khóa luận: mở [protocol thống nhất](../PROTOCOL_THUC_NGHIEM.md) và [CHAY_THUC_NGHIEM.py](../CHAY_THUC_NGHIEM.py).
- Muốn tìm **một tệp cụ thể**: mở [DANH_MUC_TEP.csv](DANH_MUC_TEP.csv) bằng VS Code/Excel, lọc `path`, `branch`, `category`, `keep_code`, `presentation_code` hoặc `reviewed`. Mỗi tệp được kiểm kê có một dòng. Ý nghĩa mã và ánh xạ nhánh → chương nằm trong [TU_DIEN_VAI_TRO.json](TU_DIEN_VAI_TRO.json); [DANH_MUC_TEP_NGHIEN_CUU.csv](DANH_MUC_TEP_NGHIEN_CUU.csv) là bảng nhỏ để mở trước.
- Muốn xem từng mã Python/tài liệu/cấu hình do dự án quản lý: đọc [CHI_MUC_MA_VA_TAI_LIEU.md](CHI_MUC_MA_VA_TAI_LIEU.md). Mô tả được lấy từ nội dung thực, docstring, hàm/lớp, tiêu đề và trường JSON; không chỉ đoán theo tên.
- Muốn kiểm tra phạm vi và số lượng: [TONG_QUAN_KIEM_KE.json](TONG_QUAN_KIEM_KE.json), [CHI_MUC_NOI_DUNG.json](CHI_MUC_NOI_DUNG.json) và [BAN_SAO_TRUNG_HASH.json](BAN_SAO_TRUNG_HASH.json).

**Không cần trình bày trong thân bài không có nghĩa là được xóa.** Dữ liệu, mô hình, dự đoán, chia tập, hash và kết quả âm giúp chứng minh kết luận. Tệp cache đóng băng có thể là đầu vào bắt buộc của nhiều nhánh. Trong lần kiểm kê này không xóa hoặc di chuyển tệp nghiên cứu nào.

## 2. Phạm vi kiểm kê và mức độ đọc

<!-- STATS_START -->
Ảnh chụp metadata hoàn tất UTC: `2026-10-24T22:22:21.031954+00:00`; đối chiếu lại nhóm protocol/hồ sơ đang biên tập tới `2026-10-25T05:47:51.711267+00:00`.

Đã kiểm kê **241,962 tệp / 18.28 GiB**, không tính bảy bảng kiểm kê tự sinh. CSV đầy đủ còn liệt kê các bảng tự sinh như tệp quản lý.

Đọc tĩnh/chỉ mục **6,932 tệp văn bản**, trong đó **247 mã Python**. Lượt refresh chỉ quét lại metadata và bổ sung/cập nhật nhóm tệp mới; chỉ mục nội dung trước đó được dùng lại. Có **0 lỗi truy cập** được ghi và **1 ranh giới reparse không theo**.

| Nhóm lớn | Số tệp | Dung lượng GiB |
|---|---:|---:|
| `model_or_matrix` | 9,075 | 10.217 |
| `raw_data` | 154,209 | 1.955 |
| `dependency` | 65,401 | 2.357 |
| `git` | 208 | 2.948 |
| `result` | 6,869 | 0.294 |
| `derived_data_cache` | 3,108 | 0.084 |
| `cache_generated` | 217 | 0.005 |

Phép tìm bản sao có mục tiêu: 581 tệp đã được hash, 259 nhóm trùng. Không quét hash mọi mô hình hoặc raw data. Junction `v7_pre2018_validation/node_modules` không được theo; không đưa nội dung đích ngoài cây vào số lượng.
<!-- STATS_END -->

Các mức độ được ghi riêng trong CSV:

| Mức kiểm tra | Đã làm | Không suy ra từ mức này |
|---|---|---|
| Tên/loại/kích thước | Liệt kê mọi tệp truy cập được, kể cả dữ liệu, mô hình, môi trường, thư viện và metadata Git | Chưa phải đã đọc ý nghĩa từng dòng dữ liệu hay dịch ngược mọi nhị phân |
| Nội dung văn bản do dự án quản lý | Đọc tĩnh toàn văn các mã/tài liệu/cấu hình văn bản phù hợp, tối đa 5 MB/tệp; lấy cấu trúc, docstring, định nghĩa, import, tiêu đề và đường dẫn cũ | Chưa phải kiểm toán ngữ nghĩa từng dòng của mọi mã nguồn |
| Đọc sâu có định hướng | Bộ khung/ghi chú, yêu cầu cô, README các nhánh, METHODS, mã lõi, pipeline và nguồn số liệu chính đã đối chiếu | Không nhận là đã đọc sâu mọi thư viện trong `.venv`/`node_modules` hoặc mọi tệp tọa độ |
| Hash trùng có mục tiêu | So nội dung các tệp mã/tài liệu/hình/đầu ra trình bày có cùng kích thước; loại thư viện, raw và mô hình lớn khỏi phép này | Tệp trùng byte chưa chắc có thể xóa; nhiều đường dẫn được manifest và công cụ khác tham chiếu |
| Kiểm chứng mô hình | Lần tiếp quản trước đã kiểm tra hash 316 nhóm, 632 artifact và 36 mô hình xuất, 9 kiểm thử lõi, phát lại mô hình toàn tập và ngày 08/04 | Không phải học lại toàn bộ mô hình hoặc tái lập mọi bài khảo sát |

Scanner không theo symlink/junction/reparse directory sang nơi khác. CSV/JSON là ảnh chụp tại lúc quét; môi trường mới và kết quả protocol sinh sau đó sẽ làm số lượng thay đổi. Tệp kiểm kê tự sinh được tách khỏi tổng nguồn nghiên cứu để tránh dùng dung lượng bản kiểm kê làm “dữ liệu nghiên cứu”.

## 3. Tệp nào cần mở trước và nguồn nào là chuẩn?

| Tệp/nhóm | Vai trò/tác dụng | Cách giữ và dùng |
|---|---|---|
| `KHUNG_KHOA_LUAN_2026_10_22/GHI_CHU_DUYET_TRIG_LDA.md` | Ý kiến sinh viên về tên đề tài, phạm vi, chọn Duckworth và quy mô | Giữ cùng đề cương; xử lý ghi chú khi viết |
| `KHUNG_KHOA_LUAN_2026_10_22/DE_CUONG_CHI_TIET.md` | Bố cục năm chương, RQ1–RQ5, danh mục hình/bảng và phạm vi | Khung chính; chưa phải toàn văn |
| `KHUNG_KHOA_LUAN_2026_10_22/RA_SOAT_VA_DOI_CHIEU.md` | Đối chiếu yêu cầu cô, bản đồ nhánh và nguồn bằng chứng | Dùng kiểm tra độ đầy đủ; không chép thành chương |
| `KHUNG_KHOA_LUAN_2026_10_22/SO_DO_VA_MA_GIA.md` và `hinh/*.svg` | Mã giả train/query, bộ giải hàng, ví dụ tính tay và sơ đồ | Nguồn Chương 3/phụ lục; sửa kịch bản theo ghi chú sinh viên khi viết |
| `KHUNG_KHOA_LUAN_2026_10_22/TAI_LIEU_KHAO_SAT.md` | Danh mục khảo sát/nền tảng; phân biệt nghiên cứu mới và baseline đã chạy | Đọc sâu toàn văn, kiểm tra nguồn trước khi trích; chưa là Chương 2 hoàn chỉnh |
| `KHUNG_KHOA_LUAN_2026_10_22/BAN_DOC_DE_CUONG.html` | Bản đọc bốn Markdown nhúng, tìm kiếm và ghi chú trình duyệt | Mở offline; không thay tệp nguồn; sửa Markdown phải dựng lại HTML |
| `KHUNG_KHOA_LUAN_2026_10_22/TIEP_QUAN_DU_AN_2026_10_25.md` | Định hướng viết tiếp, xử lý ghi chú và kiểm tra mô hình lần trước | Giữ làm hồ sơ; bảng hiện tại bổ sung kiểm kê rộng hơn |
| `Part 3/yeucauchitiet.md`, `yeucaubosung.md` và hai PDF mẫu | Yêu cầu nội dung, tham chiếu bố cục/hình thức | Giữ; mẫu không thay quy định hiện hành của khoa |
| `graph_topic_duration_study/METHODS.md` | Đặc tả mô hình xác suất MAP/Gibbs, biểu diễn, suy luận và giới hạn | Nguồn Chương 3, đối chiếu mã |
| `graph_topic_duration_study/outputs/v1/registration.json` | Cấu hình, danh sách ứng viên, hash nguồn/đầu vào và phiên bản lịch sử | Giữ bất biến cho kết quả đã khóa |
| `graph_topic_duration_study/outputs/v1/initial_evaluation.json`, `initial_runs.csv`, `initial_comparisons.csv` | Tổng hợp, từng lượt và khoảng chênh lệch đợt 5 seed | Nguồn bảng đối sánh chính với Gibbs nguồn |
| `graph_topic_duration_study/outputs/v1/confirmation_evaluation.json`, `confirmation_runs.csv`, `confirmation_comparisons.csv` | Kết quả bổ sung và tổng 10 seed cho các ứng viên tương ứng | Nguồn kiểm tra độ nhạy; Gibbs nguồn vẫn chỉ có 5 seed |
| `graph_topic_duration_study/outputs/v1/nested_selection.json`, `inner_runs.csv` | Lựa chọn vòng trong và đánh giá quy trình chọn MAP | Giữ và công bố cùng điểm cấu hình cố định |
| `graph_topic_duration_study/outputs/v1/diagnostics.json` | Phân bố topic, chẩn đoán gộp hai hành vi in ngày 08/04 | Nguồn phân tích lỗi Chương 4 |
| `graph_topic_duration_study/outputs/convergence/*` | Kiểm tra kéo dài tối ưu riêng bốn mô hình toàn tập seed501 | Báo riêng; không thay âm thầm kết quả ngân sách 600 vòng |
| `graph_topic_duration_study/outputs/export/manifest.json`, `model_501.joblib` | 36 mô hình cố định có thể nạp lại và chứng cứ xuất | Giữ để chạy minh họa/suy luận; không chọn seed đẹp |
| `BAO_CAO_CHO_CO/17_TLDA_DO_THI_DURATION_2026_10_21.md` | Diễn giải kết quả hiện tại của lõi TriG-LDA | Nguồn đọc hiện tại; số vẫn lấy từ JSON/CSV gốc |
| `BAO_CAO_CHO_CO/13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md` | Căn cứ m=1…8 và cơ chế midpoint/độ thưa trên Spectral | Nguồn cho “vì sao ba đoạn”; quyết định chính lịch sử trong báo cáo không thay khung TriG-LDA |
| `BAO_CAO_CHO_CO/15_L2_TAM_CUM_GAUSSIAN_2026_10_20.md` | PAM/Hellinger/L2/Gaussian, số liệu 30 seed | Đối chứng và thảo luận; tách khỏi bảng 5/10 seed |
| `BAO_CAO_CHO_CO/16_GHEP_SPECTRAL_TAM_MEM_2026_10_20.md` | Đổi cách gán ngày mới khi giữ cụm Spectral và giới hạn hai hành vi in | Phân tích lỗi/phụ lục; không gọi Spectral là LDA |
| `README.md` gốc | Đã bổ sung điểm vào ngày 25/10: tên đề tài chính thức, protocol, phân loại và thiết lập môi trường; phía dưới giữ hồ sơ các giai đoạn cũ | Đọc phần chỉ dẫn mới trước; các bảng/lệnh lịch sử phía dưới vẫn cần đối chiếu báo cáo 17 và protocol hiện tại |

## 4. Vai trò từng tệp mã của nhánh chính

Đây là bản đồ cụ thể để biết bấm/chạy tệp nào làm gì. **Chạy protocol thống nhất trước**, vì một số script cũ tự ghi lại timestamp/manifest vào thư mục kết quả đã khóa.

| Tệp trong `graph_topic_duration_study/` | Tác dụng | Dùng trong khóa luận / lưu ý chạy |
|---|---|---|
| `gt_common.py` | Cấu hình 20 ứng viên, K/mask/prior/ngân sách/seed, đường dẫn, nạp dữ liệu và registration | Cấu hình chuẩn; import kéo theo các nhánh hỗ trợ |
| `gt_core.py` | `TopicEncoder`, generalized EM MAP, giải hàng simplex, Gibbs khởi tạo hợp lệ, query–train links, API `GraphTemporalLDA` | Lõi phương pháp Chương 3; giữ nguyên với các kết quả đã khóa |
| `gt_prepare.py` | Từ khoảng inclusive dựng overlap/duration/căn duration/shuffle, bảo toàn khối lượng và lưu prepared | Tiền xử lý dẫn xuất; không phải dữ liệu mới |
| `gt_run.py` | Fit/tái dùng các nhóm 5 seed đầu hoặc bổ sung; dùng nhãn Spectral nguồn; lưu mô hình/dự đoán/hoàn thành | Đợt chạy lịch sử; có kiểm tra hash; không sửa rồi ghi đè v1 |
| `gt_resume.py` | Dùng lại suy luận query khi Θ/Φ và tham số MAP trùng từng bit; giữ nguyên thuật toán | Tối ưu chi phí thực thi; không là mô hình mới hay mẫu dữ liệu độc lập |
| `gt_evaluate.py` | Sau fit đọc nhãn để chấm V/ARI/AMI, macro theo ngày, nested và bootstrap; tạo CSV/JSON | Nguồn bảng Chương 4; chạy lại có thể thay hash dẫn xuất |
| `gt_verify.py` | Phát lại đầu ra và kiểm tra số học, xác suất, Gibbs, mục tiêu và lựa chọn lồng | Bằng chứng kiểm chứng; có thể ghi audit mới |
| `gt_integrity.py` | Dựng lại biểu diễn bằng công thức vô hướng độc lập, audit tối ưu/hội tụ | Kiểm chứng dữ liệu/mục tiêu; không thay score bằng giá trị mới tùy chọn |
| `gt_convergence.py` | Kiểm tra ngân sách dài tối đa 2.000 vòng cho bốn MAP toàn tập seed501 | Kết quả bổ sung riêng, không quét mọi fold |
| `gt_export.py` | Đóng gói mô hình seed501, nạp lại, so đầu ra; có sáu fit API mới khi tạo bản xuất lịch sử | Lưu/nạp để sử dụng; chạy gốc có thể tạo lại artifact, không chỉ “mở xem” |
| `gt_diagnostics.py` | Topic/nhãn trội, ARI với khởi tạo và lỗi ngày 08/04 | Chẩn đoán sau thí nghiệm; không dùng nhãn test để chỉnh cấu hình tiếp |
| `gt_report.py` | Từ kết quả tạo báo cáo 17, README, bảng và hình `topic_results` | Trình bày; không phải bước học, có thể thay tài liệu/hash |
| `gt_delivery.py` | Kiểm tra tính nhất quán nguồn/mô hình/tài liệu/liên kết rồi lưu hồ sơ bàn giao | Docstring có “read-only” nhưng cuối vẫn ghi `outputs/delivery_verification.json` |
| `gt_test.py` | Chín kiểm thử lõi: interval/khối lượng, giải simplex so SLSQP, MAP, Gibbs, query đơn/batch, reuse | Chạy để xác nhận môi trường; không phải benchmark mới |

## 5. Phân vai trò toàn bộ các nhánh

| Thư mục | Giá trị còn dùng | Quyết định giữ | Trình bày |
|---|---|---|---|
| `graph_topic_duration_study` | Mô hình chính, ablation, 5/10 seed, nested, hội tụ, mô hình xuất | Giữ toàn bộ nguồn/kết quả đóng băng | Lõi Chương 3–4 |
| `duckworth_reproduction` | Dữ liệu Leeds gốc, QSRLib/graphlet, đặc trưng, Gibbs nguồn và lịch sử tái lập | Giữ raw/features/intervals/mã/config/provenance; không xóa các cache được nhánh sau tham chiếu | Nền tảng Chương 2–4; lịch sử chọn lọc phụ lục |
| `final_temporal_study` | Ma trận counts/hard3/overlap nguồn, splits, encoder, quét 1–8 đoạn | Giữ bắt buộc, là phụ thuộc trực tiếp | Căn cứ ba đoạn và Chương 4 |
| `classical_sequence_study` | `core.py` KMedoids, runtime lịch sử, baseline thống nhất, DTW đối chứng | Giữ mã/runtime/kết quả liên quan | Đối chứng chọn lọc/phụ lục |
| `v7_pre2018_validation` | Hàm graph/Spectral và nguồn metadata/chia ngày; mốc 0,68112 | Giữ, đang là phụ thuộc mã thật | Nền đồ thị và đối chứng |
| `cross_day_generalization` | Nạp temporal core, lựa chọn lồng, histogram/Hellinger | Giữ `cd_common.py` và phụ thuộc, kết quả lưu trữ | Giao thức/thảo luận; không liệt kê toàn bộ 47 cấu hình ở thân bài |
| `hybrid_phase3_study` | Cách kết hợp biểu diễn/gán ngày mới và thử độ bền thất bại | Giữ vì chuỗi import/dữ liệu/mô hình nguồn | Phụ lục và bài học độ bền |
| `soft_gaussian_centroid_study` | PAM/Hellinger/L2 mạnh, 30 seed, đối chứng Spectral dùng làm nguồn khởi tạo | Giữ mã/mô hình/biểu diễn liên quan | Đối chứng mạnh Chương 4 |
| `spectral_soft_transfer_study` | Mã nạp chung và hàm xác định nguồn model Spectral cho fit MAP; chẩn đoán in | Giữ, dù không phải phương pháp cuối | Phụ lục/thảo luận lỗi |
| `adaptive_graphlet_study` | Chia đoạn thích nghi + DTW, kết quả chưa vượt đối chứng | Lưu trữ nguồn/kết quả | Phụ lục E; không thêm vào pipeline TriG-LDA |
| `leeds_representation_study` | PCA/AE/contrastive và probe, rebuild histogram, log phần cứng nhánh đó | Lưu trữ; PyTorch chỉ cần nếu chạy lại nhánh này | Đối chứng chọn lọc; macro-F1 probe có nhãn không nhập bảng V |
| `v8_predictive_structure` | Dự báo trạng thái, Brier, thử cập nhật; CAD-120 chưa có benchmark xác minh | Lưu trữ; không là phụ thuộc fit TriG-LDA | Phụ lục E; tách bài toán/metric |
| `history_transition_study` | Dự báo chuyển vùng, đối chứng thứ tự/bag, cập nhật thống kê | Lưu trữ để giải thích các hướng không chọn | Phụ lục E; mức giảm CPU cập nhật không là tốc độ TriG-LDA |
| `lp_mine_reproduction` | Nhánh GPS/life-pattern và giới hạn tái lập đúng paper | Lưu trữ nguồn/dữ liệu/kết quả | Chọn nền tảng Chương 2/phụ lục; không coi là đối sánh V Leeds |
| `part1`, `part2` | PDF gốc, reference tác giả, ghi chú học thuật | Giữ bản gốc và provenance; render/trích xuất có thể tạo lại | Trích dẫn/khảo sát |
| `Part 3` | Yêu cầu cô, hai khóa luận mẫu | Giữ | Định hướng nội dung và dàn trang |
| `BAO_CAO_CHO_CO` | Báo cáo 01–17, slides, nguồn dựng, bản trình bày lịch sử | Giữ nguồn chuẩn; bản đóng gói/build phụ lưu trữ | Không biến thứ tự báo cáo thành chương khóa luận |
| `demonstrations` | Ví dụ QSR, graphlet, LDA/LSA và pattern | Giữ nếu dùng giảng giải; không coi dữ liệu ví dụ là benchmark | Ví dụ tính tay/phụ lục |
| `tools` | Kiểm kê/kiểm thử/link, dựng slide, replay baseline/V7 lịch sử | Giữ mã; chọn đúng script theo giai đoạn | Công cụ hỗ trợ, không là đóng góp thuật toán |
| `KHUNG_KHOA_LUAN_2026_10_22` | Bộ khung, ghi chú và nguồn hình | Giữ | Thiết kế toàn văn |
| `QUAN_LY_DU_AN`, `thesis_protocol` và tệp chạy mới ở gốc | Danh mục vai trò, protocol thống nhất, thiết lập môi trường | Giữ để vận hành/kiểm tra máy | Hướng dẫn tái lập/phụ lục D |

### Phụ thuộc dễ bị tưởng là “nhánh thừa”

Lõi hiện tại không phải một thư mục độc lập. `gt_common.py` nạp `spectral_soft_transfer_study/st_common.py`, rồi `soft_gaussian_centroid_study/sg_common.py`, `hybrid_phase3_study/hybrid_common.py`, `cross_day_generalization/cd_common.py` và `final_temporal_study/core.py`. Temporal core nạp KMedoids của `classical_sequence_study`, hàm graph của V7; dữ liệu/encoder còn dựa vào `duckworth_reproduction` và các ma trận đã chuẩn bị.

`gt_run.py` còn đọc phân hoạch Spectral nguồn trong `soft_gaussian_centroid_study/outputs/...` thông qua `st_common.source_dir`. Vì vậy, không xóa những nhánh này chỉ vì khóa luận không dành một chương riêng cho chúng. Một gói triển khai tối thiểu độc lập cần được trích xuất và kiểm chứng riêng; bảng này không tự tạo gói đó.

## 6. Tệp không cần đưa vào thân bài và ứng viên dọn sau

| Nhóm | Tác dụng hiện tại | Có thể dọn ngay không? | Cách xử lý hợp lý |
|---|---|---|---|
| `__pycache__`, `.pyc`, cache Numba `.nbi/.nbc` | Tăng tốc import/biên dịch; tự tái tạo | Chưa xóa trong lần kiểm kê; không ảnh hưởng nội dung khóa luận | Ứng viên dọn sau, khi không có process đang dùng; lần chạy đầu sẽ chậm hơn |
| `.chart-data-*` | Đầu ra trung gian công cụ biểu đồ | Chưa đủ căn cứ chỉ dựa tên | Đối chiếu hình/bảng cuối và script dựng; lưu trữ hoặc xóa riêng sau xác minh |
| `KHUNG.../_work/*png`, bản trích PDF, screenshot QA | Kiểm tra mục lục, layout, bản đọc; một số là bằng chứng duyệt | Không phải đầu vào mô hình nhưng vẫn có giá trị hồ sơ | Có thể lưu trữ ngoài bản nộp; giữ script và ảnh kiểm tra cần thiết |
| `.report_validation_20261017`, `BAO_CAO.../12.../_build` | Kiểm tra/build báo cáo cũ; có thể chứa thư viện cài riêng | Chưa xóa, cần phân biệt bản đóng gói giao với build tạm | Lưu trữ; chỉ loại bản trung gian sau khi có bản nguồn/bản giao và cách dựng được kiểm tra |
| `.venv*`, `_runtime`, `_plot_runtime`, `python_deps` | Môi trường thư viện nhiều phiên bản; một số nhánh chủ động ưu tiên import từ `_runtime` | Không dọn trước khi môi trường thay thế đạt kiểm tra tương ứng | Cài môi trường mới riêng; giữ manifest/requirements; không tính thư viện là mã tự viết |
| `node_modules`, mã/chrome của `report-app` | Phụ thuộc trình bày và runtime bảo vệ | Không sửa/xóa theo yêu cầu kiểm kê; tuân AGENTS | Không cần Node để fit TriG-LDA; Node dùng cho công cụ trình bày tương ứng |
| `dist`, slide/PDF/HTML copy trong bản đóng gói | Bản người xem mở; đôi khi trùng byte nguồn giao | Không mặc định là rác dù trùng hash | Chọn bản chuẩn và lưu trữ copy giao; kiểm tra manifest/liên kết trước khi dọn |
| `outputs/*/prepared.joblib`, `features.npz`, interval `cache/*.json` | Đặc trưng nguồn đóng băng để tái lập nhanh và khớp các nhánh | **Không** coi là cache rác | Giữ cùng hash, mã tạo và raw; xóa sẽ làm mất đường chạy/tăng chi phí trích lại |
| Model/dự đoán/kết quả âm/nested/seed phụ | Chứng minh bảng điểm, bất định, lựa chọn và hạn chế | **Không** xóa vì không đưa bảng đầy đủ vào thân bài | Giữ phụ lục số và hồ sơ tái lập; body chỉ chọn các bảng trả lời RQ |
| `BAO_CAO.../08_V7_2017/BANG_SO_LIEU/*` | Bảng số đã đóng gói cùng báo cáo V7; có giao thức và metric lịch sử riêng | Giữ để đối chiếu báo cáo; không tự coi là bản chuẩn hiện tại của TriG-LDA | Dẫn về JSON/CSV nguồn của nhánh khi cần dùng số; bản báo cáo dùng để đọc/trình bày |
| `run.log`, `evaluation.log`, `tests.log`, `scoring.log` và các log tương tự | Nhật ký chạy, chấm, kiểm thử hoặc dựng báo cáo | Giữ/lưu trữ để truy vết; không cần đưa nguyên log vào bản nộp | Chỉ trích thông tin có nguồn khi giải thích lỗi, ngân sách hoặc môi trường |
| `lp_mine_reproduction/cache_temporal/*` | Chuỗi vị trí/thời gian dẫn xuất cho LP-Mine, có cấu hình và khóa nguồn | Giữ nếu cần tái lập nhánh LP-Mine; không là dữ liệu của TriG-LDA | Phụ lục lịch sử/chọn nền tảng; không nhập số của nhánh này vào bảng V Leeds |
| `v8_predictive_structure/cad120_investigation_*/*.body`, `references/*json` | Phản hồi HTTP/DNS, kiểm tra nguồn và hồ sơ chưa tải/xác minh được CAD-120 | Lưu trữ để giữ bằng chứng về giới hạn nguồn | Không phải tập CAD-120 đã thu nhận hay kết quả benchmark thứ hai |
| `.git` | Lịch sử phiên bản | Không dọn thủ công | Giữ Git; không đưa vào hồ sơ nộp nếu không cần |

Danh sách trùng byte cụ thể được lưu trong `BAN_SAO_TRUNG_HASH.json`. Đây là danh sách **bản sao cần xem xét**, không phải lệnh xóa hoặc danh sách tất cả tệp “vô dụng”. Các mô hình MAP có thể trùng nghiệm hợp lệ giữa seed; chúng không được kiểm tra trùng ở đây và không nên tự rút gọn khi manifest đang ghi mỗi seed.

Một số bản sao thực sự đã đối chiếu hash trong lần kiểm kê đầu:

| Các đường dẫn cụ thể | Kết quả đối chiếu | Đề nghị |
|---|---|---|
| `.chart-data-iHHZis/candidate.pptx`; `BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/BAO_CAO_TIEN_DO_17_10_2026.pptx`; bản cùng tên trong `BO_BAO_CAO_17_10_2026/` | Ba bản trùng SHA-256, mỗi bản 1.500.265 byte | Bản chart-data là ứng viên tạm; bản gốc và bản đóng gói có vai trò biên tập/giao khác nhau |
| `BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/SCRIPT_THUYET_TRINH_VA_GIAI_DAP.pdf` và bản trong `BO_BAO_CAO_17_10_2026/` | Trùng SHA-256, mỗi bản 1.188.506 byte | Không cần đưa cả hai vào gói nộp; có thể lưu bản đóng gói riêng |
| `BAO_CAO_CHO_CO/08_V7_2017/TRINH_BAY_V7_2017.pptx` và `v7_pre2018_validation/output/TRINH_BAY_V7_2017_1791702776265.pptx` | Trùng SHA-256, mỗi bản 282.038 byte | Chọn bản báo cáo dễ tìm làm bản xem; không tự xóa bản được manifest liên kết |
| `BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/script_hinh/*.png` và các ảnh tương ứng trong `BO_BAO_CAO_17_10_2026/script_hinh/` | Có nhiều cặp hình trùng hash | Bản nguồn và bản đóng gói có thể lưu tách; không phải số liệu mới |

Phép hash có mục tiêu ban đầu tìm thấy khoảng **11 MB dung lượng sao thêm** trong các nhóm đã xét. Đây không phải toàn bộ mức dung lượng có thể tiết kiệm. Các thư mục lớn chủ yếu là mô hình/kết quả, dữ liệu và môi trường; không nên xóa bằng chứng nhiều GB chỉ để dọn các bản sao trình bày nhỏ.

## 7. Chỉ dẫn cũ hoặc tên dễ gây hiểu nhầm

| Vị trí | Điểm cần chú ý | Cách đọc/chạy hiện nay |
|---|---|---|
| Phần hồ sơ lịch sử trong README gốc và nhiều README/lệnh `.ps1` | Đường dẫn `D:\KLTN`, tài khoản `sorry` hoặc trạng thái phương pháp cũ; phần đầu README gốc đã được cập nhật | Dùng điểm vào mới và protocol có đường dẫn dựa theo vị trí file; giữ nguồn cũ để hash còn khớp |
| `.venv*/pyvenv.cfg` cũ | Python gốc trên máy cũ có thể không tồn tại dù thư mục packages còn | Môi trường mới do thiết lập hiện tại kiểm tra; không đánh đồng có file python.exe với chạy được |
| `tools/cleanup_project.ps1` | Kế hoạch dọn lịch sử cố định `D:\KLTN`; chứa danh sách mục đã được xem xét ở thời điểm khác | Không chạy `-Apply` trên cây hiện nay như một lệnh dọn chung |
| `tools/replay_baseline_and_improvement.py` | Fit Gibbs nguồn và cải tiến V7 lịch sử, không phải runner TriG-LDA | Dùng cho mục đích lịch sử; không gắn kết quả V7 thành TriG-LDA |
| Script `*_delivery.py`, `*_verify.py`, `*_evaluate.py` | Nhiều script có vẻ “chỉ kiểm tra” nhưng vẫn lưu JSON/timestamp/audit mới | Mặc định dùng protocol mới để đọc/phát lại; đợt fit/chấm mới phải tách output |
| Báo cáo 13, 14, 15, 16 | Chốt hướng ở các thời điểm khác nhau, khác số seed và cách gán | Dùng đúng câu hỏi/đối chứng/cohort; báo cáo 17 và khung là mốc TriG-LDA hiện tại |
| `source_gibbs` trong tổng hợp bổ sung | Có thể xuất hiện cạnh nhóm 10 seed, nhưng chính nó chỉ có 5 seed | Đọc `seed_count`, không tự đổi thành 10 seed |
| LP-Mine, V8, probes | Khác đầu vào/nhiệm vụ/metric với phân cụm clip Leeds | Giữ phần khảo sát/lịch sử; không xếp chung Brier/F1/accuracy với V |

## 8. Quy tắc chọn nội dung để viết

Thân bài nên trình bày: nguồn và phạm vi dữ liệu, mô hình chính, thuật toán train/query, đối sánh cùng 5 seed, kiểm tra 10 seed, ablation, nested, căn cứ ba đoạn trên Spectral, lỗi ngày 08/04 và giới hạn hội tụ. Phụ lục giữ bảng đầy đủ, các cấu hình không chọn, chi tiết seed/recording, mã tái lập và chỉ mục artifact.

Không cần đưa vào thân bài: mọi tệp source của thư viện, toàn bộ raw tọa độ, mọi model/seed dưới dạng ảnh hoặc listing, ảnh QA layout, log cài môi trường, từng lần build và nhật ký V1→V8. Các tệp này vẫn có thể phải giữ trong dự án vì vai trò dữ liệu, bằng chứng hoặc runtime.

Khi cần dọn thật, lập danh sách đường dẫn cụ thể theo bảng này và xác minh: có được mã/manifest khác tham chiếu không; đã có bản chuẩn và bản sao lưu chưa; có cách dựng lại đã chạy được không. Bảng kiểm kê hiện tại không thực hiện bước xóa đó.
