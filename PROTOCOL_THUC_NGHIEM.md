# Protocol chạy thực nghiệm khóa luận

Điểm chạy duy nhất: **`CHAY_THUC_NGHIEM.py`** ở cùng thư mục với tài liệu này. Protocol dùng Python và môi trường riêng `.venv-thesis`; phần thuật toán và mô hình đã khóa không bị sửa. Node chỉ phục vụ các công cụ web/trình bày của dự án, không tham gia học TriG-LDA.

**Bấm tam giác Run với cấu hình mặc định không huấn luyện lại.** `quick` và `all` đều đối chiếu kết quả đã lưu; `query` suy luận bằng mô hình cũ. Vì vậy thời gian 10–20 giây và điểm giống báo cáo là bình thường. Đầu/cuối Terminal và `new_benchmark_fits` trong manifest ghi rõ có bao nhiêu lượt học mới. Kết quả trùng nhau sau một lượt `--fresh` vẫn có thể đúng vì giữ nguyên dữ liệu, cấu hình và seed; cần phân biệt bằng nhật ký fit và mô hình mới, không bằng việc điểm có thay đổi hay không.

## 1. Cách chạy bằng nút Run của VS Code

1. Mở VS Code, chọn **File → Open Folder → `C:\KLTN\KLTN`**. Đây là thư mục có `CHAY_THUC_NGHIEM.py`, không phải thư mục ngoài `C:\KLTN`.
2. Mở `CHAY_THUC_NGHIEM.py`.
3. Chọn interpreter **`.venv-thesis\Scripts\python.exe`** nếu VS Code hỏi. Cấu hình `.vscode/settings.json` đã đặt interpreter mặc định; điểm chạy cũng tự chuyển sang môi trường này khi người dùng bấm Run từ Python khác.
4. Bấm **Run Python File** (nút tam giác của phần mở rộng Python). Mặc định chạy `quick`: kiểm tra môi trường/hash, tính lại bảng điểm từ dự đoán đã lưu, kiểm tra mô hình chủ đề và thực hiện lại suy luận ngày 08/04.
5. Xem dòng **HOÀN TẤT** và đường dẫn kết quả trong Terminal. Mỗi lần có thư mục mới tại `thesis_protocol/results/replay_<thời điểm>/`, kèm `run_manifest.json`.

Muốn chọn phần khác bằng giao diện, mở **Run and Debug** rồi chọn một cấu hình **KLTN**. Hai cấu hình học mới toàn tập/ngày 08/04 chỉ học một mô hình mỗi lượt. Cấu hình **“KLTN: học mới Chương 4 — 5 seed, 1730 lượt fit (chạy lâu)”** học lại khối chính gồm 1.400 lượt topic, 90 lượt đối chứng và 240 lượt Spectral số đoạn. Nó dùng đặc trưng đã chuẩn bị, chưa gồm seed bổ sung 601–605, kéo dài hội tụ hoặc bootstrap; các bước này được mô tả riêng phía dưới.

**Vị trí chính xác của cấu hình học mới:**

1. Chọn **File → Open Folder**, mở đúng `C:\KLTN\KLTN`. Nếu mở thư mục ngoài `C:\KLTN`, VS Code không tự đọc `.vscode/launch.json` nằm trong thư mục con.
2. Nhấn **Ctrl+Shift+D** để mở thanh **Run and Debug** bên trái.
3. Ở đầu thanh này, mở danh sách cấu hình cạnh nút tam giác màu xanh và chọn **“KLTN: học mới Chương 4 — 5 seed, 1730 lượt fit (chạy lâu)”**.
4. Nhấn **Ctrl+F5** (chạy không gỡ lỗi) hoặc **F5**. Đây là cấu hình do dự án cung cấp trong [launch.json](.vscode/launch.json), không phải tên một nút mặc định của VS Code.

Nút tam giác **Run Python File** ở góc phải trình soạn thảo chạy tệp với cấu hình `quick` mặc định; nó không tự lấy các tham số của cấu hình học mới trong `launch.json`.

Cũng có thể đổi dòng `RUN_SECTION = "quick"` đầu tệp thành `"all"`, `"ablation"`, `"segments"`… rồi bấm tam giác. Học mới chỉ bật bằng tham số `--fresh` hoặc cấu hình Run and Debug có tên học mới.

## 2. Cài môi trường nếu dùng máy mới

Máy hiện tại đã được kiểm tra ngày **25/10/2026**: Python **3.12.10**, Node **24.22.1**, npm **11.19.1**, VS Code **1.141.2**, phần mở rộng Python và Python Debugger đã cài. Môi trường `.venv-thesis` có đủ 13 gói đã khóa trong requirements; `pip check` không thấy phụ thuộc lỗi. Biên bản: [môi trường hiện tại](thesis_protocol/environment/MOI_TRUONG_2026_10_25.json).

Python của kết quả lịch sử là 3.12.14; máy hiện tại cài 3.12.10 cùng dòng 3.12. Việc chạy được và khớp số được kiểm tra bằng replay và fit mới, không suy từ số phiên bản. Mô hình và môi trường cũ vẫn được giữ để truy vết.

Mở PowerShell trong `C:\KLTN\KLTN`, chạy:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\thesis_protocol\setup_windows.ps1
```

Script cài/check Python 3.12, Node theo trạng thái máy và tạo môi trường độc lập. Các thư viện cho protocol nằm trong `thesis_protocol/requirements.txt`; không dùng trình khởi chạy `.venv` cũ vì nó còn đường dẫn tài khoản máy trước.

Nếu máy đã có Python 3.12 và muốn cài thủ công:

```powershell
py -3.12 -m venv .venv-thesis
.\.venv-thesis\Scripts\python.exe -m pip install -r .\thesis_protocol\requirements.txt
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --check
```

Cài Python/Node bằng winget khi chưa có:

```powershell
winget install --id Python.Python.3.12 --exact --source winget --accept-package-agreements --accept-source-agreements
winget install --id OpenJS.NodeJS.LTS --exact --source winget --accept-package-agreements --accept-source-agreements
```

Đóng/mở lại Terminal sau cài để nhận PATH mới. Run Python File cần phần mở rộng **Python** (`ms-python.python`); Run and Debug dùng **Python Debugger** (`ms-python.debugpy`). Không cần kích hoạt PowerShell environment để chạy bằng đường dẫn `.\.venv-thesis\Scripts\python.exe`.

## 3. Phần nào của khóa luận chạy bằng lựa chọn nào?

Các lệnh dưới đây đều dùng cùng một điểm chạy. Thay `<python>` bằng `.\.venv-thesis\Scripts\python.exe` trong PowerShell.

| Nội dung trong khung | Lựa chọn | Mã thực sự được thực thi | Tệp mới để đọc |
|---|---|---|---|
| Kiểm tra môi trường và nguồn | `--check` | Kiểm tra Python/thư viện và hash 10 tệp đăng ký, dữ liệu chuẩn bị | `run_manifest.json` |
| Đối sánh cùng 5/10 seed, mục 4.4.2 và 4.4.4 | `--section scores` | Nạp các `assignments.npz`, tính lại V/ARI/AMI từng seed; kiểm tra với CSV gốc; lấy trung bình đều ngày | `scores_initial.csv`, `scores_confirmation.csv`, `replayed_score_rows.csv` |
| Mô hình chủ đề thực, mục 4.4.1 | `--section topic` | Nạp bốn mô hình MAP toàn tập; kiểm tra Θ/Φ dương/tổng hàng, trace mục tiêu, topic cuối khác Spectral | `topic_validity.csv`, `objective_traces.csv` |
| Loại bỏ thành phần, mục 4.4.3 | `--section ablation` | Tính lại ΔV trên seed ghép cặp; xuất các khoảng bootstrap lịch sử kèm nguồn | `ablation_initial.csv`, `ablation_confirmation.csv` |
| Chuyển ngày, mục 4.4.4 | `--section days` | Tổng hợp điểm từng ngày từ CSV từng lượt; không gộp topic ID khác mô hình | `per_day.csv` |
| Thất bại ngày 08/04, mục 4.4.5 | `--section failure` | Nạp dự đoán của cả 10 seed; dựng bảng nhãn tham chiếu × topic cho TriG-LDA, bỏ graph, PAM | `april8_label_topic_counts.csv` |
| Căn cứ ba đoạn, mục 4.4.6 | `--section segments` | Tính lại V từ 240 tập dự đoán m=1…8 × 6 tập × 5 seed, đúng pipeline Spectral | `segments_1_to_8.csv`, `segments_replayed_rows.csv` |
| Chọn cấu hình vòng trong, mục 4.3.4/4.4.4 | `--section nested` | Tính lại inner mean và 5 quyết định chọn MAP; lấy điểm outer của cấu hình được chọn | `nested_selection_recomputed.csv` |
| Hội tụ, mục 4.4.7 | `--section convergence` | Đếm lại tối ưu MAP thực từ log; đọc riêng kiểm tra kéo dài bốn mô hình toàn tập | `convergence.json` |
| Suy luận clip ngày giữ riêng, Chương 3.4 | `--section query --query-day 2016-04-08` | Nạp mô hình đúng fold và gọi `transform` thật; so Θ/dự đoán với bản lưu, so query đơn/batch, giữ train cố định | `query_2016-04-08.npz`, manifest |
| Kiểm thử lõi | `--section tests` | Chạy lại 9 test có sẵn: nghiệm simplex so SLSQP, tổng biên Gibbs, tính đơn điệu, mask train và batch | `core_tests.log` |
| Kiểm tra sâu nguồn/kết quả | `--section integrity` | Hash mã/ma trận, 493 interval cache, 316 nhóm fit và artifact khai báo | `run_manifest.json` |
| Tất cả các phần đối chiếu trên | `--section all` | Chạy các section scores tới tests; chưa học lại toàn bộ benchmark | Toàn bộ tệp tương ứng |

`replay` là **đọc/đối chiếu kết quả đã lưu**, trong đó section query thực hiện lại suy luận, section tests chạy lại test nhỏ. Nó không được gọi là một đợt huấn luyện mới. Các khoảng bootstrap trong bảng ablation là khoảng đã lưu từ đợt cũ; tính lại ΔV không đồng nghĩa tính lại bootstrap.

Các bảng điểm có SD toàn tập qua seed và SD tách ngày qua **macro năm ngày riêng cho từng seed**. Không coi 50 cặp ngày–seed là 50 ngày độc lập.

## 4. Học lại bằng mã thuật toán thật, ghi kết quả riêng

Các lệnh `--fresh` dưới đây **fit mới**, sử dụng ma trận graphlet/occurrence đã chuẩn bị và được kiểm tra hash. Đây không phải trích lại 135.465 tệp text hoặc xây lại QSR toàn bộ từ raw. Các bước nguồn đó thuộc pipeline kế thừa trong `duckworth_reproduction` và vẫn có mã/hồ sơ riêng.

Ở mức mô hình, `--fresh` tạo đối tượng mới, học lại mask/IDF trên train, dựng đồ thị/khởi tạo và tối ưu các tham số; không nạp Θ/Φ hay nhãn dự đoán của mô hình cũ để thay cho fit. Vì thế có thể gọi là **huấn luyện lại từ đầu trên đặc trưng đã chuẩn bị**, không gọi là **dựng lại toàn bộ pipeline từ dữ liệu thô**. Việc xác nhận đường chạy này không thay thế việc kiểm tra kết quả sau khi cả đợt lớn hoàn thành.

Lần đầu nên chạy một mô hình để kiểm tra tốc độ và kết quả:

```powershell
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --profiles map_joint_spectral_r1 --split full --seeds 501
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --profiles map_joint_spectral_r1 --split 2016-04-08 --seeds 501
```

Kết quả nằm ở `thesis_protocol/results/fresh_<thời điểm>/models/<split>/<profile>/<seed>/`; có mô hình, Θ/dự đoán và `fit.json`. `fresh_runs.csv` ghi điểm, vòng lặp, hội tụ và thời gian; `fresh_summary.csv` chỉ báo macro ngày đủ ý nghĩa khi `evaluated_days=5`. Gọi `labels_` để chấm toàn tập; gọi `transform` với mô hình đúng fold để chấm ngày giữ lại.

Các nhóm học mới:

```powershell
# Phương pháp chính: toàn tập + 5 ngày giữ riêng, 5 seed 501–505.
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --profiles map_joint_spectral_r1 --split outer --seeds initial

# Loại bỏ đồ thị, overlap và duration; cùng dữ liệu/chia tập/seed.
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --profiles map_joint_spectral_r1,map_joint_spectral,map_overlap_spectral_r1,map_duration_spectral_r1 --split outer --seeds initial

# Các đối chứng trong bảng chính: Gibbs nguồn, Spectral ba đoạn, PAM/Hellinger/L2.
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --family controls --split outer --seeds initial

# Căn cứ số đoạn: học lại Spectral m=1..8; không phải TriG-LDA.
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --family segments --split outer --seeds initial

# Toàn bộ 20 cấu hình, split ngoài và inner: dài; sau fit sẽ tính chọn MAP lồng từ mô hình mới.
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --family topic --profiles all --split all --seeds initial

# Tiếp tục tối ưu 4 MAP toàn tập seed 501 từ mô hình đã lưu, tối đa tổng 2.000 vòng.
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --family convergence

# Một lệnh dài cho 20 cấu hình + inner, 3 đối chứng + m=1…8 trên các tập ngoài, rồi chọn lồng.
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --family chapter4 --profiles all --split all --seeds initial
```

Kiểm tra kéo dài `--family convergence` thực sự tiếp tục các vòng tối ưu chưa hội tụ của bốn mô hình toàn tập seed 501; đây là tính toán mới từ checkpoint lịch sử, không gọi là học lại từ đầu. Kết quả ở `fresh_convergence.csv`, không thay bảng ngân sách 600 vòng.

Muốn **tính lại** khoảng bootstrap từ các dự đoán đã lưu, thay vì chỉ đọc khoảng cũ:

```powershell
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section ablation --bootstrap --bootstrap-cohort initial
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section ablation --bootstrap --bootstrap-cohort confirmation
```

Mặc định 5.000 lần, lấy lại recording phân tầng ngày và giữ mô hình cố định. `--bootstrap-repetitions 100` chỉ là kiểm tra nhanh, không thay phép tính 5.000 lần dùng cho bảng chính. Với `--fresh ... --bootstrap`, phép bootstrap chỉ dùng mô hình mới trong cùng thư mục chạy; chỉ tính những cặp có đủ seed và split chung. `--bootstrap-cohort initial` giới hạn seed trong 501–505; `confirmation` giới hạn trong 501–505 và 601–605. Danh sách cặp so lấy từ cohort lịch sử, còn cột `seed_count` ghi đúng giao các seed thực sự có ở cả hai phương pháp. Không gán nhãn “tương đương” khi khoảng chứa 0.

`--seeds confirmation` chọn 501–505 và 601–605. Với `--family controls`, Gibbs nguồn chỉ dùng 501–505 khi chạy khối này để giữ rõ đối chứng 5 seed; Spectral và PAM dùng đủ 10 seed. Cấu hình topic với `--profiles all --seeds confirmation` là chạy rộng hơn lịch sử, vì lịch sử chỉ bổ sung 6 cấu hình tới 10 seed. Để tái hiện đúng nhóm 10 seed đã có, dùng danh sách sáu cấu hình:

```powershell
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --profiles gibbs_joint_spectral,map_joint_spectral_r1,map_duration_spectral_r1,map_joint_spectral,gibbs_joint_random,map_overlap_spectral_r1 --split outer --seeds confirmation
```

Đối chứng `source_gibbs` dùng đúng bộ học Gibbs nguồn của benchmark hiện tại và **adapter 5NN lịch sử trên ngày giữ lại**, như `classical_sequence_study/protocol.json`. Không gọi adapter này là fold-in posterior Gibbs. Gibbs thuộc họ TriG-LDA trong `gt_core` dùng fold-in riêng; hai phép này được giữ đúng tên.

Không sửa siêu tham số, seed hay ngân sách bằng cách mở mã đã khóa. Chạy mới luôn ghi riêng; nếu đổi thiết kế cần phiên bản nghiên cứu riêng và nêu rõ đã xem kết quả cũ. Việc có thể fit lại không tự làm dữ liệu Leeds thành kiểm tra độc lập.

## 5. Đọc kết quả và xử lý khi báo lỗi

- Dòng **HOÀN TẤT** tương ứng `status=passed` trong manifest. Có lỗi thì `status=failed` và lý do cụ thể; không báo hoàn thành giả khi thiếu một section.
- Manifest ghi interpreter, phiên bản thư viện, đường dẫn thực của các module khoa học, các nguồn/hash đã đọc và mã Python thực sự được nạp, thời gian và section đã chạy. Các ghi nhận thời gian mới là phép đo máy hiện tại, không thay thời gian lịch sử. JIT cache nằm riêng ở `thesis_protocol/_cache`, có thể tạo lại.
- Báo thiếu Python/thư viện: chạy lại script setup hoặc dùng đúng `.venv-thesis`. `python.exe` trong WindowsApps có thể là lối mở Microsoft Store, không phải Python đã cài.
- Báo hash khác: kiểm tra bản sao dự án; không sửa registration để làm khớp. Các file raw, prepared, splits, model, prediction và manifest không phải tệp thừa dù không đưa hết vào thân bài.
- Số seed, số ngày và loại mô hình luôn được giữ trong tên/cột. Không ghép điểm toàn tập của MAP có graph với điểm tách ngày của MAP bỏ graph; V không phải accuracy.

Phần kiểm kê và quyết định giữ/lưu trữ tệp nằm riêng trong `QUAN_LY_DU_AN/PHAN_LOAI_TEP.md`. Protocol này là hướng dẫn chạy thống nhất; README của các study vẫn là hồ sơ chi tiết của các đợt nghiên cứu cũ.

## 6. Những gì đã chạy kiểm chứng trên máy hiện tại

Ngày 25/10/2026, đã chạy thực tế bằng Python cài cho người dùng và `.venv-thesis`, với các kết quả sau:

| Kiểm tra | Kết quả và bằng chứng |
|---|---|
| `--section all` | Qua tất cả các phần, gồm tính lại bảng điểm, 240 điểm số đoạn, 5 quyết định nested, suy luận và 9 kiểm thử lõi. [Manifest](thesis_protocol/results/replay_20261025_051654_409615/run_manifest.json) |
| Điểm chạy mặc định gọi từ Python ngoài môi trường, thư mục làm việc `C:\KLTN` | Tự chuyển đúng `.venv-thesis`, chạy quick thành công. Toàn bộ 11 module khoa học được kiểm tra đều nạp từ môi trường mới. [Manifest](thesis_protocol/results/replay_20261025_052350_774732/run_manifest.json) |
| Fit mới TriG-LDA, toàn tập và fold 08/04, seed 501 | Θ train, Θ query, Φ và nhãn khớp tuyệt đối bản lịch sử; V lần lượt 0,7080577147 và 0,2600134097. [Đối chiếu độc lập](thesis_protocol/results/fresh_20261025_051851_353624/independent_comparison.json) |
| Kiểm tra riêng việc không tái dùng mô hình/dự đoán cũ | Chặn nạp model, assignments và CSV điểm lịch sử trong lượt thử; TriG-LDA toàn tập seed 501 vẫn fit mới thành công, 580 vòng, V=0,70806. Chỉ một fit được thử, không phải đợt 1.730 fit. [Biên bản](thesis_protocol/results/fresh_20261025_124549_645472/guarded_training_check.json) |
| Fit mới 3 đối chứng, toàn tập và fold 08/04, seed 501 | 6 phân hoạch Gibbs nguồn/Spectral/PAM đều khớp bản lịch sử. [Đối chiếu độc lập](thesis_protocol/results/fresh_20261025_052039_873844/independent_comparison.json) |
| Fit mới Spectral m=1…8, toàn tập, seed 501 | Cả 8 phân hoạch khớp bản lịch sử. [Đối chiếu độc lập](thesis_protocol/results/fresh_20261025_052417_417703/independent_comparison.json) |
| Tiếp tục tối ưu 4 MAP toàn tập seed 501 | Θ/Φ khớp kết quả kiểm tra dài lịch sử; số vòng cuối 991/580/526/669. [Đối chiếu độc lập](thesis_protocol/results/fresh_20261025_052340_482034/independent_comparison.json) |
| Đường chạy bootstrap mới | Chạy thử 20 lần cho 46 phép so thành công; đây là kiểm tra đường chạy, chưa thay các khoảng 5.000 lần. [Manifest](thesis_protocol/results/replay_20261025_052206_442187/run_manifest.json) |

Chưa học lại toàn bộ 1.580 mô hình trong lần chuẩn bị protocol. Việc kiểm tra từng điểm chạy đại diện cùng hash và các kết quả đã lưu giúp xác nhận máy hiện tại có thể chạy mã; nó không tự biến toàn bộ lịch sử thành một đợt fit mới.

Phạm vi đã học mới để kiểm tra môi trường: **16 mô hình** = 2 TriG-LDA + 6 đối chứng + 8 Spectral số đoạn. Kiểm tra bốn checkpoint hội tụ chỉ thực hiện thêm vòng tối ưu ở hai mô hình chưa hội tụ; hai mô hình còn lại đã dừng trước đó. Đây không phải một đợt chạy lại đầy đủ 1.580 mô hình topic theo seed trong báo cáo.
