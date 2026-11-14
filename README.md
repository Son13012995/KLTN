# Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người

Nhánh triển khai: `thesis-delivery-2026-11-13`; chưa hợp nhất vào `main`.

Mã thực nghiệm phân cụm hành vi từ quan sát khung xương/vật thể trong dữ liệu Leeds/QSR. **TSSC là phương pháp phân cụm chính; TriG-LDA là mở rộng chủ đề**. Học không dùng nhãn hành vi; ranh giới clip và số cụm `K=11` được cho trước. Dữ liệu dùng 14 tâm vật thể học tự động.

Đã dựng [PDF LaTeX 60 trang](submission/KHOA_LUAN_TSSC_LATEX_2026_11_15.pdf) theo template chính thức, kèm [ZIP nguồn tự chứa](submission/KHOA_LUAN_TSSC_LATEX_SOURCE_2026_11_15.zip). Bản build qua kiểm tra trình bày; thông tin cá nhân, xác nhận nội dung/AI và DoiT vẫn cần hoàn tất trước khi nộp. Xem [hướng dẫn build](report/README.md).

## 1. Cấu trúc

| Đường dẫn | Vai trò |
|---|---|
| `src/thesis_app/` | CLI nhận tham số, điều phối bộ học hiện có và xuất báo cáo toàn tập |
| `src/run_thesis.py` | Điểm vào demo, chạy được từ thư mục làm việc khác |
| `final_temporal_study/` | Biểu diễn thời gian và TSSC |
| `v7_pre2018_validation/` | Đồ thị tự hiệu chỉnh và mã nghiên cứu đối chứng |
| `graph_topic_duration_study/` | Bộ học chủ đề TriG-LDA, cấu hình và kết quả lịch sử |
| `duckworth_reproduction/` | Pipeline QSR/graphword và Gibbs nguồn tái lập |
| `thesis_protocol/` | Điều phối replay, fit mới, kiểm tra hash và môi trường |
| `references/` | Danh mục nguồn, PDF có giấy phép chia sẻ và bản đọc cục bộ |
| `report/latex/` | Bộ nguồn báo cáo đã ghép template, biên dịch pdfLaTeX/BibTeX |
| `report/content/` | Fragment và Markdown trung gian từ Pre_final 29/10 |
| `docs/` | Manifest dữ liệu, bằng chứng kiểm tra, đóng góp và nhật ký AI |
| `CHAY_THUC_NGHIEM.py` | Điểm vào protocol trước đây, tiếp tục được hỗ trợ |

Mã các study đã khóa được giữ ở vị trí cũ để bảo toàn đường dẫn, hash và hồ sơ nghiên cứu. `/src` gọi bộ học đó; không chứa bản thuật toán thay thế. Các nghiên cứu khác trong kho là hồ sơ lịch sử, không bị xóa để thu hẹp cách trình bày báo cáo.

## 2. Cài đặt và dữ liệu

Dùng Python 3.12 x64, Git và PowerShell trên Windows. Các phiên bản gói được khóa trong `thesis_protocol/requirements.txt`.

```powershell
git clone --branch thesis-delivery-2026-11-13 https://github.com/Son13012995/KLTN.git
Set-Location -LiteralPath KLTN
py -3.12 -m venv .venv-thesis
.\.venv-thesis\Scripts\python.exe -m pip install -r thesis_protocol/requirements.txt
.\.venv-thesis\Scripts\python.exe -m pip check
```

**Cần cài thêm gói mô hình sau khi clone.** Phần cài đặt này sử dụng gói ngày 15/11 gồm 140 mô hình: 104 tệp kiểm kê ban đầu và 36 mô hình xuất để chạy query. Gói đã có trên [GitHub Release](https://github.com/Son13012995/KLTN/releases/tag/thesis-artifacts-2026-11-15). Tải ZIP tại đó, chạy bộ cài có kiểm hash rồi kiểm tra nguồn. [ARTIFACT_MANIFEST.csv](docs/ARTIFACT_MANIFEST.csv) ghi từng mô hình; [DATA_MANIFEST.csv](docs/DATA_MANIFEST.csv) giữ kiểm kê gốc 375 dòng.

```powershell
.\.venv-thesis\Scripts\python.exe tools/install_delivery_artifacts.py --archive "C:/DUONG_DAN/KLTN_ARTIFACTS_2026_11_15.zip"
```

```powershell
.\.venv-thesis\Scripts\python.exe tools/verify_delivery_data.py
.\.venv-thesis\Scripts\python.exe src/run_thesis.py check
```

Manifest này mô tả đường chạy đại diện, không phải toàn bộ 135.000 tệp quan sát thô hay mọi nghiên cứu lịch sử. Khi thiếu tệp, chương trình phải báo lỗi; không sửa registration để bỏ qua kiểm tra. Chỉ nạp model joblib từ nguồn tin cậy của dự án. Không tự tải và thực thi pickle/model không rõ nguồn.

`.gitattributes` cố định kiểu xuống dòng của các tệp đã đăng ký để clone giữ đúng hash. Không tự đổi LF/CRLF của các tệp này.

Các biến giới hạn luồng và cache Numba được protocol thiết lập khi nạp runtime. `.env_example` chỉ là tệp tham khảo; copy thành `.env` không tự làm Python đọc tệp đó.

## 3. Triển khai cục bộ và demo

Demo chạy bằng dòng lệnh, trên CPU, từ đặc trưng đã chuẩn bị. Không cần API key, máy chủ web hay cloud. Chưa phải API nhận video thô bất kỳ hoặc nhận dạng online.

```powershell
# Trợ giúp
.\.venv-thesis\Scripts\python.exe src/run_thesis.py --help

# Kiểm tra môi trường và nguồn; không fit mới
.\.venv-thesis\Scripts\python.exe src/run_thesis.py check

# Replay: chấm lại dự đoán lưu sẵn; không fit mới
.\.venv-thesis\Scripts\python.exe src/run_thesis.py scores

# Chạy 9 kiểm thử lõi
.\.venv-thesis\Scripts\python.exe src/run_thesis.py tests

# Fit mới 3 đối chứng trên toàn tập: Gibbs, TSSC, PAM
.\.venv-thesis\Scripts\python.exe src/run_thesis.py train --model tssc-controls --seed 501

# Fit mới TriG-LDA trên toàn tập
.\.venv-thesis\Scripts\python.exe src/run_thesis.py train --model trig-lda --seed 501
```

Mỗi lượt protocol tạo thư mục mới trong `thesis_protocol/results/`, có `run_manifest.json`. Lượt scores có `scores_initial.csv`, `scores_confirmation.csv` và điểm từng lượt. Fit mới có `fresh_runs.csv`, `fresh_summary.csv`, model/assignments và `fit.json`. Manifest ghi trạng thái, số fit mới, môi trường, nguồn/hash và thời gian thực đo. Không ghi đè kết quả đóng băng.

Xuất bảng toàn tập từ thư mục scores đã qua kiểm tra, thay `TEN_LUOT_SCORES` bằng tên thư mục thực vừa được in:

```powershell
.\.venv-thesis\Scripts\python.exe src/run_thesis.py report --run thesis_protocol/results/TEN_LUOT_SCORES --output docs/BAO_CAO_TOAN_TAP_MOI.md
```

Lệnh report từ chối ghi đè tệp đã có và không xuất cột tách ngày. Các lệnh protocol cũ vẫn dùng được:

```powershell
.\.venv-thesis\Scripts\python.exe CHAY_THUC_NGHIEM.py --section all
```

`--section all` đối chiếu các phần lịch sử, có cả nhánh tách ngày/nested, **không học lại benchmark**. Dùng `--fresh` để học mới; xem [protocol đầy đủ](PROTOCOL_THUC_NGHIEM.md). Fit mới ở các lệnh trên khởi tạo/học lại mô hình từ đặc trưng đã chuẩn bị, không trích lại toàn bộ QSR từ dữ liệu thô.

## 4. Kết quả đã xác minh

Toàn tập 493 clip, nhóm initial seed 501–505, chấm lại từ dự đoán lưu ngày 13/11/2026:

| Phương pháp / mã cấu hình | V-measure | SD V qua seed |
|---|---:|---:|
| Gibbs tái lập — `source_gibbs` | 0,61491 | 0,00570 |
| TSSC — `spectral_native` | 0,71271 | 0,00000 |
| TriG-LDA — `map_joint_spectral_r1` | 0,70806 | 0,00000 |
| MAP ghép không đồ thị — `map_joint_spectral` | 0,65920 | 0,00000 |

[bằng chứng](docs/evidence/verification_summary.json). SD bằng 0 ở nhóm seed này không bảo đảm độ ổn định trên dữ liệu khác; MAP có cơ chế dùng lại tối ưu xác định khi phân hoạch khởi tạo trùng nhau.

V-measure là độ đo phân cụm, không phải accuracy. Mốc Duckworth khoảng 0,63 thuộc tài liệu trên 487 clip có ngưỡng chấp nhận, khác đối chứng Gibbs tái lập trên cùng 493 clip. Báo cáo hiện hành chỉ trình bày đánh giá toàn tập; không suy ra tổng quát hóa sang ngày/người/môi trường mới.

## 5. Đối chiếu công thức và mã

| Thành phần | Tệp và hàm thật |
|---|---|
| Chia phân đoạn thời gian | `final_temporal_study/core.py`: `memberships`, `phase_row` |
| IDF và biến đổi biểu diễn | Cùng tệp: `fit_idf`, `weighted`, `Encoder` |
| Đồ thị tự hiệu chỉnh | `spectral_geometry` gọi `v7_pre2018_validation/pipeline.py:graph` |
| TSSC | `final_temporal_study/core.py:cluster`, nhánh SpectralClustering |
| Biểu diễn ghép chủ đề | `graph_topic_duration_study/gt_core.py:TopicEncoder` |
| Khởi tạo, EM và tối ưu ràng buộc | Cùng tệp: `initialize`, `expectations`, `quadratic_row`, `graph_theta`, `fit_map` |
| API mô hình chủ đề | Cùng tệp: `GraphTemporalLDA.fit`, `fit_group` |

Biến đổi TF trong đường thực thi dùng `log1p(count)` = `ln(1+count)`, không phải `1+ln(count)`. Khởi tạo Theta dùng nền `(1-mass)/K` rồi cộng `mass` vào cụm được chọn; với `mass=0.9`, K=11, giá trị tương ứng khoảng 0,90909 và 0,00909.

## 6. Kiểm thử, đóng góp và liêm chính

- [Hướng dẫn triển khai chi tiết](QUAN_LY_DU_AN/HUONG_DAN_TRIEN_KHAI_KLTN_THEO_QUY_DINH_2026_11_13.md).

Mã lõi và dữ liệu đóng băng được giữ nguyên trong đợt chuẩn bị này. Đã có PDF LaTeX để rà soát và bộ nguồn kiểm chứng được. Chưa có kết quả DoiT hoặc xác nhận GVHD/HĐ; thông tin cá nhân vẫn để trống. Các DOCX/PDF slide là tài liệu đối chiếu.

Kiểm tra ngày 13/11/2026: clone độc lập từ Git cục bộ, bổ sung gói artifact và cài môi trường Python mới đã chạy qua hash, replay điểm và fit mới TriG-LDA. Xem [bằng chứng clone](docs/evidence/clean_clone/summary.json). Việc cung cấp artifact ngoài máy cho người chấm vẫn cần chốt.

> Rà soát lại ngày 14/11: đã sửa nguồn từ bản 28/10 sang **Pre_final.docx 29/10**, bỏ bìa/abstract tiếng Anh. Xem `docs/RA_SOAT_QUY_DINH_KLTN_2026_11_14.md` (tính từ gốc repository). Hồ sơ chưa được xác nhận đủ điều kiện nộp.

Bổ sung ngày 15/11: bộ cài qua 7 kiểm thử, CLI qua 4 kiểm thử; cài 140 mô hình vào thư mục độc lập, kiểm 375 hash, check/scores và query qua. [Biên bản](docs/evidence/artifact_delivery/RESULT.json). Đây là kiểm tra gói cục bộ, chưa kiểm tra quyền tải của người chấm. DoiT tạm bỏ qua theo yêu cầu tác giả; cấu trúc và phạm vi giữ nguyên.

## Gói mô hình bàn giao

Gói `KLTN_ARTIFACTS_2026_11_15.zip` chứa 140 mô hình, kích thước 413220607 byte. SHA-256: `362ec4209973553ac642eeb8960b3113905e84709e0d6e24a64c24a43248384f`. Đã xuất bản trên [GitHub Release](https://github.com/Son13012995/KLTN/releases/tag/thesis-artifacts-2026-11-15); kích thước và SHA-256 phía GitHub khớp gói cục bộ. Repo private yêu cầu người nhận có quyền đọc.

Bộ cài kiểm hash gói và từng tệp trước khi ghi; giữ tệp cùng hash và dừng khi gặp nội dung khác. Gói cũ 104 mô hình thiếu 36 mô hình export cần cho query. Các kiểm tra từ thư mục độc lập đã chạy qua check, scores và query; chưa kiểm chứng tải qua tài khoản người chấm. Phạm vi đã kiểm tra bắt đầu từ đặc trưng chuẩn bị sẵn, chưa chứng minh toàn bộ pipeline Duckworth từ video/quan sát thô.

Dữ liệu nền: Duckworth, Alomari và Cohn, *Mobile robot observing kitchen activities – University of Leeds*, DOI https://doi.org/10.5518/86 (CC BY 4.0). Gói không chứa video thô. Danh mục và bằng chứng máy đọc được nằm trong `docs/`; các ghi chú làm việc và trình chiếu được giữ cục bộ.
