# Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người

Cấu trúc được tổ chức lại trong đợt `refactor` ngày 15/11/2026.

Mã thực nghiệm phân cụm hành vi từ quan sát khung xương/vật thể trong dữ liệu Leeds/QSR.

Đã dựng [PDF LaTeX 60 trang](submission/KHOA_LUAN_TSSC_LATEX_2026_11_15.pdf) theo template chính thức, kèm [ZIP nguồn tự chứa](submission/KHOA_LUAN_TSSC_LATEX_SOURCE_2026_11_15.zip). Xem [hướng dẫn build](report/README.md).

## 1. Cấu trúc và quá trình nghiên cứu

```text
research/         Các hướng nghiên cứu: YYYY-MM-DD_ten-huong
src/              Lệnh chạy demo và điều phối
thesis_protocol/  Giao thức thí nghiệm, môi trường và kết quả chạy mới
report/           Nguồn LaTeX và đầu vào của bản báo cáo hiện hành
submission/       PDF và ZIP LaTeX bàn giao
references/       Tài liệu tham khảo
tests/            Kiểm thử
tools/            Công cụ build, kiểm tra và cài mô hình
docs/             Manifest và bằng chứng máy đọc được
```

Ngày trong tên hướng là ngày xuất hiện đầu tiên của thư mục trong lịch sử Git hiện có; không mặc định là ngày hoàn tất thí nghiệm. Các mốc bên trong README, protocol và kết quả của từng hướng được giữ để tra cứu. Tên hướng dùng chữ thường, không dấu, nối bằng dấu gạch ngang.

| Mốc trong Git | Hướng nghiên cứu | Mã nguồn và kết quả |
|---|---|---|
| 2026-09-07 | duckworth-reproduction | [research/2026-09-07_duckworth-reproduction](research/2026-09-07_duckworth-reproduction/) |
| 2026-09-12 | classical-sequence | [research/2026-09-12_classical-sequence](research/2026-09-12_classical-sequence/) |
| 2026-09-18 | lp-mine-reproduction | [research/2026-09-18_lp-mine-reproduction](research/2026-09-18_lp-mine-reproduction/) |
| 2026-09-23 | tssc | [research/2026-09-23_tssc](research/2026-09-23_tssc/) |
| 2026-09-28 | spectral-validation | [research/2026-09-28_spectral-validation](research/2026-09-28_spectral-validation/) |
| 2026-10-05 | trig-lda | [research/2026-10-05_trig-lda](research/2026-10-05_trig-lda/) |
| 2026-10-11 | soft-gaussian-centroid | [research/2026-10-11_soft-gaussian-centroid](research/2026-10-11_soft-gaussian-centroid/) |
| 2026-10-11 | spectral-soft-transfer | [research/2026-10-11_spectral-soft-transfer](research/2026-10-11_spectral-soft-transfer/) |
| 2026-10-11 | hybrid-phase3 | [research/2026-10-11_hybrid-phase3](research/2026-10-11_hybrid-phase3/) |
| 2026-10-17 | adaptive-graphlet | [research/2026-10-17_adaptive-graphlet](research/2026-10-17_adaptive-graphlet/) |
| 2026-10-17 | cross-day-generalization | [research/2026-10-17_cross-day-generalization](research/2026-10-17_cross-day-generalization/) |
| 2026-10-17 | history-transition | [research/2026-10-17_history-transition](research/2026-10-17_history-transition/) |
| 2026-10-25 | leeds-representation | [research/2026-10-25_leeds-representation](research/2026-10-25_leeds-representation/) |
| 2026-10-26 | predictive-structure | [research/2026-10-26_predictive-structure](research/2026-10-26_predictive-structure/) |

Các bản thảo và báo cáo tiến độ cũ được gom cục bộ trong `archive/thesis-drafts/`, `archive/progress-reports/` và `archive/project-notes/`; không tiếp tục đưa cache bản thảo, trình chiếu và ghi chú riêng lên Git. Bản Pre_final 29/10 dùng để dựng báo cáo được giữ tại `report/source/2026-10-29_pre-final/`. `chatgpt.md` chỉ lưu cục bộ.

`docs/LAYOUT.json` ghi ánh xạ đường dẫn cũ–mới và commit xác định mốc. Các JSON/CSV đăng ký thí nghiệm và mô hình giữ nguyên byte. Mã đã sửa đường dẫn được kê hash trước/sau trong `docs/REFACTOR_SOURCE_CHANGES.json`; `project_layout.py` dịch đường dẫn và hash mã trong bộ nhớ khi kiểm tra hồ sơ cũ. Điều này không tạo ra một lần huấn luyện mới. Các kết quả chạy mới nằm trong `thesis_protocol/results/`.

## 2. Cài đặt và dữ liệu

Dùng Python 3.12 x64, Git và PowerShell trên Windows. Các phiên bản gói được khóa trong `thesis_protocol/requirements.txt`.

```powershell
git clone --branch refactor https://github.com/Son13012995/KLTN.git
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


`.gitattributes` cố định kiểu xuống dòng của các tệp đã đăng ký để clone giữ đúng hash. Không tự đổi LF/CRLF của các tệp này.

Các biến giới hạn luồng và cache Numba được protocol thiết lập khi nạp runtime. `.env_example` chỉ là tệp tham khảo; copy thành `.env` không tự làm Python đọc tệp đó.

## 3. Triển khai cục bộ và demo

Demo chạy bằng dòng lệnh, trên CPU, từ đặc trưng đã chuẩn bị.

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

`--section all` đối chiếu các phần lịch sử, có cả nhánh tách ngày/nested, **không học lại benchmark**. Dùng `--fresh` để học mới; xem [protocol đầy đủ](PROTOCOL_THUC_NGHIEM.md). Fit mới ở các lệnh trên khởi tạo/học lại mô hình từ đặc trưng đã chuẩn bị.
## 4. Kết quả đã xác minh

Toàn tập 493 clip, nhóm initial seed 501–505, chấm lại từ dự đoán lưu ngày 13/11/2026:

| Phương pháp / mã cấu hình | V-measure | SD V qua seed |
|---|---:|---:|
| Gibbs tái lập — `source_gibbs` | 0,61491 | 0,00570 |
| TSSC — `spectral_native` | 0,71271 | 0,00000 |
| TriG-LDA — `map_joint_spectral_r1` | 0,70806 | 0,00000 |
| MAP ghép không đồ thị — `map_joint_spectral` | 0,65920 | 0,00000 |

[bằng chứng](docs/evidence/verification_summary.json). SD bằng 0 ở nhóm seed này không bảo đảm độ ổn định trên dữ liệu khác; MAP có cơ chế dùng lại tối ưu xác định khi phân hoạch khởi tạo trùng nhau.

V-measure là độ đo phân cụm, không phải accuracy. Mốc Duckworth khoảng 0,63 thuộc tài liệu trên 487 clip có ngưỡng chấp nhận, khác đối chứng Gibbs tái lập trên cùng 493 clip. Báo cáo hiện hành chỉ trình bày đánh giá toàn tập.
## 5. Đối chiếu công thức và mã

| Thành phần | Tệp và hàm thật |
|---|---|
| Chia phân đoạn thời gian | `research/2026-09-23_tssc/core.py`: `memberships`, `phase_row` |
| IDF và biến đổi biểu diễn | Cùng tệp: `fit_idf`, `weighted`, `Encoder` |
| Đồ thị tự hiệu chỉnh | `spectral_geometry` gọi `research/2026-09-28_spectral-validation/pipeline.py:graph` |
| TSSC | `research/2026-09-23_tssc/core.py:cluster`, nhánh SpectralClustering |
| Biểu diễn ghép chủ đề | `research/2026-10-05_trig-lda/gt_core.py:TopicEncoder` |
| Khởi tạo, EM và tối ưu ràng buộc | Cùng tệp: `initialize`, `expectations`, `quadratic_row`, `graph_theta`, `fit_map` |
| API mô hình chủ đề | Cùng tệp: `GraphTemporalLDA.fit`, `fit_group` |

Biến đổi TF trong đường thực thi dùng `log1p(count)` = `ln(1+count)`, không phải `1+ln(count)`. Khởi tạo Theta dùng nền `(1-mass)/K` rồi cộng `mass` vào cụm được chọn; với `mass=0.9`, K=11, giá trị tương ứng khoảng 0,90909 và 0,00909.

## 6. Kiểm thử, đóng góp và liêm chính

- [Hướng dẫn triển khai chi tiết](archive/project-notes/2026-11-02/HUONG_DAN_TRIEN_KHAI_KLTN_THEO_QUY_DINH_2026_11_13.md).


Kiểm tra ngày 13/11/2026: clone độc lập từ Git cục bộ, bổ sung gói artifact và cài môi trường Python mới đã chạy qua hash, replay điểm và fit mới TriG-LDA. Xem [bằng chứng clone](docs/evidence/clean_clone/summary.json).
> Rà soát lại ngày 14/11: đã sửa nguồn từ bản 28/10 sang **Pre_final.docx 29/10**, bỏ bìa/abstract tiếng Anh. Xem `docs/RA_SOAT_QUY_DINH_KLTN_2026_11_14.md` (tính từ gốc repository). Hồ sơ chưa được xác nhận đủ điều kiện nộp.

Bổ sung ngày 15/11: bộ cài qua 7 kiểm thử, CLI qua 4 kiểm thử; cài 140 mô hình vào thư mục độc lập, kiểm 375 hash, check/scores và query qua. [Biên bản](docs/evidence/artifact_delivery/RESULT.json).
## Gói mô hình bàn giao

Gói `KLTN_ARTIFACTS_2026_11_15.zip` chứa 140 mô hình, kích thước 413220607 byte. SHA-256: `362ec4209973553ac642eeb8960b3113905e84709e0d6e24a64c24a43248384f`. Đã xuất bản trên [GitHub Release](https://github.com/Son13012995/KLTN/releases/tag/thesis-artifacts-2026-11-15); kích thước và SHA-256 phía GitHub khớp gói cục bộ.
Bộ cài kiểm hash gói và từng tệp trước khi ghi; giữ tệp cùng hash và dừng khi gặp nội dung khác. Gói cũ 104 mô hình thiếu 36 mô hình export cần cho query. Các kiểm tra từ thư mục độc lập đã chạy qua check, scores và query.

Dữ liệu nền: Duckworth, Alomari và Cohn, *Mobile robot observing kitchen activities – University of Leeds*, DOI https://doi.org/10.5518/86 (CC BY 4.0). Gói không chứa video thô. Danh mục và bằng chứng máy đọc được nằm trong `docs/`.

Gói Release giữ đường dẫn trước refactor để bảo toàn hash ZIP. Bộ cài hiện hành tự đặt 140 mô hình vào các thư mục `research/YYYY-MM-DD_...`; hãy dùng bộ cài thay vì giải nén thủ công ZIP vào gốc repo.

Kiểm tra sau refactor: 375 tệp qua kiểm hash; bản mã sạch cài đủ 140 mô hình, chạy check/scores/query và 15 kiểm thử; huấn luyện mới seed 501 cho Gibbs, TSSC, PAM và TriG-LDA thành công. [Bằng chứng](docs/evidence/refactor/RESULT.json).
