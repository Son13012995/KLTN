# Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người

Cấu trúc được tổ chức lại trong đợt `refactor` ngày 15/11/2026.

Mã thực nghiệm phân cụm hành vi từ quan sát khung xương/vật thể trong dữ liệu Leeds/QSR.

Đã dựng [PDF LaTeX 60 trang](submission/KHOA_LUAN_TSSC_LATEX_2026_11_15.pdf) theo template chính thức, kèm [ZIP nguồn tự chứa](submission/KHOA_LUAN_TSSC_LATEX_SOURCE_2026_11_15.zip). Xem [hướng dẫn build](report/README.md).

## 1. Cấu trúc và quá trình nghiên cứu

```text
research/         Các hướng nghiên cứu
src/              Lệnh chạy demo và điều phối
thesis_protocol/  Giao thức thí nghiệm, môi trường và kết quả chạy mới
report/           Nguồn LaTeX và đầu vào của bản báo cáo hiện hành
submission/       PDF và ZIP LaTeX bàn giao
references/       Tài liệu tham khảo
tests/            Kiểm thử
tools/            Công cụ build, kiểm tra và cài mô hình
docs/             Manifest và bằng chứng máy đọc được
```

Tên thư mục hướng nghiên cứu dùng chữ thường, không dấu, nối bằng dấu gạch ngang.

| STT | Hướng nghiên cứu | Mã nguồn và kết quả |
|---|---|---|
| 01 | duckworth-reproduction | [research/duckworth-reproduction](research/duckworth-reproduction/) |
| 02 | classical-sequence | [research/classical-sequence](research/classical-sequence/) |
| 03 | lp-mine-reproduction | [research/lp-mine-reproduction](research/lp-mine-reproduction/) |
| 04 | tssc | [research/tssc](research/tssc/) |
| 05 | spectral-validation | [research/spectral-validation](research/spectral-validation/) |
| 06 | trig-lda | [research/trig-lda](research/trig-lda/) |
| 07 | soft-gaussian-centroid | [research/soft-gaussian-centroid](research/soft-gaussian-centroid/) |
| 08 | spectral-soft-transfer | [research/spectral-soft-transfer](research/spectral-soft-transfer/) |
| 09 | hybrid-phase3 | [research/hybrid-phase3](research/hybrid-phase3/) |
| 10 | adaptive-graphlet | [research/adaptive-graphlet](research/adaptive-graphlet/) |
| 11 | cross-day-generalization | [research/cross-day-generalization](research/cross-day-generalization/) |
| 12 | history-transition | [research/history-transition](research/history-transition/) |
| 13 | leeds-representation | [research/leeds-representation](research/leeds-representation/) |
| 14 | predictive-structure | [research/predictive-structure](research/predictive-structure/) |

Các bản thảo và báo cáo tiến độ cũ được gom cục bộ trong `archive/thesis-drafts/`, `archive/progress-reports/` và `archive/project-notes/`; không tiếp tục đưa cache bản thảo, trình chiếu và ghi chú riêng lên Git. Bản Pre_final 29/10 dùng để dựng báo cáo được giữ tại `report/source/2026-10-29_pre-final/`. `chatgpt.md` chỉ lưu cục bộ.

`docs/LAYOUT.json` ghi ánh xạ đường dẫn cũ–mới và commit xác định mốc. Các JSON/CSV đăng ký thí nghiệm và mô hình giữ nguyên byte. Mã đã sửa đường dẫn được kê hash trước/sau trong `docs/REFACTOR_SOURCE_CHANGES.json`; `project_layout.py` dịch đường dẫn và hash mã trong bộ nhớ khi kiểm tra hồ sơ cũ. Điều này không tạo ra một lần huấn luyện mới. Các kết quả chạy mới nằm trong `thesis_protocol/results/`.

## 2. Cài đặt và dữ liệu

Dùng Python 3.12 x64, Git và PowerShell trên Windows. Các phiên bản gói được khóa trong `thesis_protocol/requirements.txt`.

```powershell
git clone --branch defense-readiness https://github.com/Son13012995/KLTN.git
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

# Chỉ fit TSSC trên toàn tập
.\.venv-thesis\Scripts\python.exe src/run_thesis.py train --model tssc --seed 501

# Chỉ fit Gibbs-LDA đối chứng cùng giao thức 493 clip
.\.venv-thesis\Scripts\python.exe src/run_thesis.py train --model gibbs-lda --seed 501

# Fit cả 3 đối chứng trên toàn tập: Gibbs, TSSC, PAM
.\.venv-thesis\Scripts\python.exe src/run_thesis.py train --model tssc-controls --seed 501

# Fit mới TriG-LDA trên toàn tập
.\.venv-thesis\Scripts\python.exe src/run_thesis.py train --model trig-lda --seed 501

# Suy luận ngày đã định nghĩa bằng mô hình được lưu; không fit mới
.\.venv-thesis\Scripts\python.exe src/run_thesis.py query --day 2016-04-08
```

Mỗi lượt protocol tạo thư mục mới trong `thesis_protocol/results/`, có `run_manifest.json`. Lượt scores có `scores_initial.csv`, `scores_confirmation.csv` và điểm từng lượt. Fit mới có `fresh_runs.csv`, `fresh_summary.csv`, model/assignments và `fit.json`. Manifest ghi trạng thái, số fit mới, môi trường, nguồn/hash và thời gian thực đo. Không ghi đè kết quả đóng băng.

Xuất bảng toàn tập từ thư mục scores đã qua kiểm tra, thay `TEN_LUOT_SCORES` bằng tên thư mục thực vừa được in:

```powershell
.\.venv-thesis\Scripts\python.exe src/run_thesis.py report --run thesis_protocol/results/TEN_LUOT_SCORES --output thesis_protocol/results/BAO_CAO_TOAN_TAP_MOI.md
```

Lệnh report từ chối ghi đè tệp đã có và không xuất cột tách ngày. Các lệnh protocol cũ vẫn dùng được:

```powershell
.\.venv-thesis\Scripts\python.exe CHAY_THUC_NGHIEM.py --section all
```

`--section all` đối chiếu các phần lịch sử, có cả nhánh tách ngày/nested, **không học lại benchmark**. Dùng `--fresh` để học mới; xem `python CHAY_THUC_NGHIEM.py --help`. Fit mới ở các lệnh trên khởi tạo/học lại mô hình từ đặc trưng đã chuẩn bị.
### Chọn lệnh khi bảo vệ

| Yêu cầu | Lệnh sau `python src/run_thesis.py` | Nội dung cần giải thích |
|---|---|---|
| Kiểm tra môi trường, tệp đầu vào | `check` | Kiểm hash/nguồn, chưa học |
| Xem lại kết quả đăng ký | `scores` | Chấm dự đoán lưu sẵn, chưa học |
| Chạy phương pháp chính | `train --model tssc --seed 501` | Count theo ba đoạn → TF-IDF → đồ thị → phân cụm phổ |
| Chạy đối chứng LDA | `train --model gibbs-lda --seed 501` | Gibbs sampling, số đếm topic và phân phối topic |
| Chạy mở rộng TriG-LDA | `train --model trig-lda --seed 501` | Count ghép, khởi tạo phổ, MAP và phạt đồ thị |
| Suy luận từ mô hình đã học | `query --day 2016-04-08` | Nhánh chuyển nhãn 5NN hoặc suy luận topic với Phi cố định; không gọi lại benchmark training |

Các lượt fit riêng ở bản mã tách riêng ngày 15/11 mất khoảng 12 giây (TSSC), 57 giây (Gibbs-LDA), 43 giây (TriG-LDA). Đây là thời gian đo trên máy kiểm tra và môi trường đã cài; lần đầu biên dịch Numba hoặc máy khác có thể lâu hơn. `query` là nhánh nghiên cứu bổ sung; kết quả của nó không nằm trong các bảng đánh giá toàn tập của khóa luận.

### Tái lập Duckworth từ quan sát thô

Chỉ clone Git và cài gói 140 mô hình chưa có 134.972 tệp skeleton/robot. Gói bổ sung `KLTN_RAW_OBSERVATIONS_2026_11_15.zip` chứa 67.486 cặp quan sát thuộc 493 clip, 493 tệp nhãn và `objects.json` với 14 tâm vật thể. Nhãn chỉ được dùng khi chấm kết quả. Tải ZIP raw trong cùng [GitHub Release](https://github.com/Son13012995/KLTN/releases/tag/thesis-artifacts-2026-11-15); [manifest raw](docs/RAW_OBSERVATION_BUNDLE.json) ghim kích thước và SHA-256. Sau đó cài:

```powershell
.\.venv-thesis\Scripts\python.exe tools/install_raw_observations.py --archive "C:/DUONG_DAN/KLTN_RAW_OBSERVATIONS_2026_11_15.zip"

# Demo nhanh trích QSR/graphlet của một clip; không fit mô hình
.\.venv-thesis\Scripts\python.exe tools/run_duckworth_reproduction.py --clips vid1 --extract-only --workers 1

# Trích mới toàn bộ 493 clip rồi fit Gibbs seed 1 trong điều kiện tái lập nguồn
.\.venv-thesis\Scripts\python.exe tools/run_duckworth_reproduction.py --workers 4 --seed 1
```

Gói raw có 135.466 tệp dữ liệu, kích thước 72.435.444 byte; đã tải lại từ Release bằng tài khoản đang có quyền truy cập và kiểm đúng SHA-256. [Bằng chứng phân phối](docs/RAW_OBSERVATION_DISTRIBUTION.json). Repository giữ chế độ riêng tư; tài khoản người chấm cần quyền đọc và chưa được thử trực tiếp.

Bộ cài raw kiểm hash ZIP, manifest và từng tệp; giữ tệp giống hệt, từ chối ghi đè tệp khác nội dung. Thêm `--check-only` để chỉ kiểm tra. Gói giữ nguyên byte quan sát hiện có, không chứa video. Dữ liệu có nguồn [University of Leeds, DOI 10.5518/86](https://archive.researchdata.leeds.ac.uk/235/) theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); ghi công Duckworth, Alomari và Cohn. `objects.json` là biểu diễn tâm vật thể đã suy ra trong dự án.

Lệnh raw tạo thư mục mới trong `thesis_protocol/results/duckworth_raw_*` với `run_manifest.json`, JSON từng clip, `fresh_features.npz` và (khi fit) `gibbs_model.npz`. Nó đọc đặc trưng đóng băng **sau** bước trích mới để đối chiếu; không dùng chúng làm đầu vào thay cho raw. Lượt kiểm đầy đủ 493 clip đã tạo ma trận 493 × 20.647 khớp dữ liệu đăng ký, rồi fit lại Gibbs thành công. Lượt này mất khoảng 7 phút 39 giây với 4 worker. Seed 1 cho V=0,62185 trên 486 clip qua ngưỡng; điểm toàn bộ 493 clip là 0,61761. Đây là điều kiện tái lập nguồn, khác `gibbs-lda --seed 501` và khác mốc 0,63/487 clip trong tài liệu.

**Phạm vi mã gốc:** các lệnh trên chạy bản tái lập Python 3 của dự án. Kho [PDuckworth/thesis_repo](https://github.com/PDuckworth/thesis_repo), commit `1269d134fdf398f0755265e06aedf67bbcd9148d`, là mã tác giả tham chiếu; các script Python 2/ROS không chạy trực tiếp bằng môi trường Python 3.12 này. Chưa xác nhận một môi trường Python 2/ROS độc lập. Nếu hội đồng yêu cầu chạy nguyên chương trình của tác giả, cần môi trường và phụ thuộc gốc riêng; không gọi bản tái lập là lần chạy mã nguyên gốc.

Để lấy đúng mã tham chiếu ở thư mục ngoài repository hiện hành:

```powershell
git clone https://github.com/PDuckworth/thesis_repo.git ../duckworth-original
git -C ../duckworth-original checkout 1269d134fdf398f0755265e06aedf67bbcd9148d
```

Mã gốc cần Python 2, ROS/catkin (`ch6_2`), QSRlib/QSTAG, ROS `tf` và các phiên bản NumPy/SciPy/scikit-learn/`lda` tương thích API cũ; checkout không có lockfile đủ để đưa ra bộ phiên bản đã xác minh. Luồng tác giả là `prepare_folders.py` → `rosrun ch6_2 qsr_ecai.py` → `rosrun ch6_2 learn_topics.py RUN_NUMBER`. Cần xử lý đường dẫn cố định `/home/<user>/Datasets/ECAI_Data/dataset_segmented_15_12_16/`, cung cấp `point_cloud_object_clusters/cluster_<id>.txt` và skeleton/robot/label. Các lệnh copy dữ liệu trong `prepare_folders.py` đang bị comment. Histogram/model Python 3 không tự thay được các pickle QSR mà mã gốc đọc. Đây là các điểm còn phải thiết lập và thử trước khi chạy nguyên chương trình tác giả.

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
| Chia phân đoạn thời gian | `research/tssc/core.py`: `memberships`, `phase_row` |
| IDF và biến đổi biểu diễn | Cùng tệp: `fit_idf`, `weighted`, `Encoder` |
| Đồ thị tự hiệu chỉnh | `spectral_geometry` gọi `research/spectral-validation/pipeline.py:graph` |
| TSSC | `research/tssc/core.py:cluster`, nhánh SpectralClustering |
| Biểu diễn ghép chủ đề | `research/trig-lda/gt_core.py:TopicEncoder` |
| Khởi tạo, EM và tối ưu ràng buộc | Cùng tệp: `initialize`, `expectations`, `quadratic_row`, `graph_theta`, `fit_map` |
| API mô hình chủ đề | Cùng tệp: `GraphTemporalLDA.fit`, `fit_group` |

Biến đổi TF trong đường thực thi dùng `log1p(count)` = `ln(1+count)`, không phải `1+ln(count)`. Khởi tạo Theta dùng nền `(1-mass)/K` rồi cộng `mass` vào cụm được chọn; với `mass=0.9`, K=11, giá trị tương ứng khoảng 0,90909 và 0,00909.

## 6. Bằng chứng kiểm thử



Kiểm tra ngày 13/11/2026: clone độc lập từ Git cục bộ, bổ sung gói artifact và cài môi trường Python mới đã chạy qua hash, replay điểm và fit mới TriG-LDA. Xem [bằng chứng clone](docs/evidence/clean_clone/summary.json).

Bổ sung ngày 15/11: bộ cài qua 7 kiểm thử, CLI qua 4 kiểm thử; cài 140 mô hình vào thư mục độc lập, kiểm 375 hash, check/scores và query qua. [Biên bản](docs/evidence/artifact_delivery/RESULT.json).
## Gói mô hình bàn giao

Gói `KLTN_ARTIFACTS_2026_11_15.zip` chứa 140 mô hình, kích thước 413220607 byte. SHA-256: `362ec4209973553ac642eeb8960b3113905e84709e0d6e24a64c24a43248384f`. Đã xuất bản trên [GitHub Release](https://github.com/Son13012995/KLTN/releases/tag/thesis-artifacts-2026-11-15); kích thước và SHA-256 phía GitHub khớp gói cục bộ.
Bộ cài kiểm hash gói và từng tệp trước khi ghi; giữ tệp cùng hash và dừng khi gặp nội dung khác. Gói cũ 104 mô hình thiếu 36 mô hình export cần cho query. Các kiểm tra từ thư mục độc lập đã chạy qua check, scores và query.

Dữ liệu nền: Duckworth, Alomari và Cohn, *Mobile robot observing kitchen activities – University of Leeds*, DOI https://doi.org/10.5518/86 (CC BY 4.0). Gói không chứa video thô. Danh mục và bằng chứng máy đọc được nằm trong `docs/`.

Gói Release giữ đường dẫn trước refactor để bảo toàn hash ZIP. Bộ cài hiện hành tự đặt 140 mô hình vào các thư mục `research/...`; hãy dùng bộ cài thay vì giải nén thủ công ZIP vào gốc repo.

Kiểm tra sau refactor: 375 tệp qua kiểm hash; bản mã sạch cài đủ 140 mô hình, chạy check/scores/query và 15 kiểm thử; huấn luyện mới seed 501 cho Gibbs, TSSC, PAM và TriG-LDA thành công. [Bằng chứng](docs/evidence/refactor/RESULT.json).

Bổ sung kiểm tra sẵn sàng bảo vệ ngày 15/11: bản mã tách riêng dùng môi trường độc lập đã cài mô hình, kiểm 375 hash, chạy 9 test lõi, fit riêng TSSC/Gibbs-LDA/TriG-LDA và query. Lượt raw 493 clip trích đặc trưng mới và Gibbs khớp hồ sơ đã đăng ký. [Bằng chứng hiện hành](docs/evidence/defense_readiness/RESULTS.json) ghi rõ phạm vi, lệnh và thời gian; đây không phải bằng chứng DoiT hoặc khả năng truy cập của tài khoản người chấm.

Kiểm tra đầy đủ từ gói raw ngày 16/11: cài và so byte đủ 135.466 tệp trong bản mã tách riêng; trích mới 493 clip, fit Gibbs seed 1 và đối chiếu ma trận, phân phối chủ đề cùng phân hoạch đều khớp hồ sơ đăng ký. Lượt cài được tiếp tục sau gián đoạn; các tệp kiểm thử ghi dở đã được giữ riêng rồi cài lại qua bộ kiểm hash. [Bằng chứng bàn giao raw](docs/evidence/defense_readiness/RAW_DELIVERY_INTEGRATION.json).
