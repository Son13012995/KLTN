# Hướng dẫn triển khai KLTN từ hiện trạng đến hồ sơ nộp và bảo vệ

**Cập nhật triển khai:** các việc đã làm và điểm còn vướng được ghi tại [trạng thái hiện hành](../docs/KE_HOACH_NOP_KLTN.md). Các nhận xét hiện trạng bên dưới ghi nhận trước khi triển khai.

**Đề tài:** Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người
**Ngày rà soát:** 13/11/2026
**Thư mục làm việc:** `C:\KLTN\KLTN`
**Thông tin sinh viên, GVHD và lịch bảo vệ:** để trống đến khi được cung cấp.

Tài liệu này tổng hợp quy định do người dùng cung cấp và chuyển thành các bước triển khai dựa trên mã nguồn, bản thảo và hồ sơ thực nghiệm đang có. Đây là kế hoạch để sinh viên thực hiện; việc tạo tài liệu này chưa đồng nghĩa đã chuyển báo cáo sang LaTeX, sửa README, tổ chức lại mã nguồn hay push lên GitHub.

## 1. Cách sử dụng tài liệu

Ba loại thông tin được phân biệt trong toàn bộ hướng dẫn:

- **Bắt buộc theo quy định:** nội dung người dùng cung cấp về LaTeX, GitHub, liêm chính và quy trình bảo vệ.
- **Đã kiểm tra tại máy:** phát hiện từ tệp, mã nguồn, Git cục bộ và hai lệnh kiểm tra thực sự đã chạy ngày 13/11/2026.
- **Đề xuất triển khai:** cách tổ chức công việc, tên thư mục, lịch làm việc và tiêu chí nội bộ. Đây không phải quy định bổ sung của Khoa.

Thực hiện theo thứ tự các bước ở mục 5. Mỗi bước có thao tác và điều kiện hoàn tất. Chỉ đánh dấu `[x]` sau khi có đầu ra kiểm chứng được. Các đường dẫn mới dưới `docs/`, `src/`, `references/`, `report/` và `submission/` là **đề xuất, chưa được tạo**. Các khối PowerShell là lệnh để bạn thực hiện về sau, trừ hai lượt kiểm tra được ghi rõ ở mục 3.

Ưu tiên trước mắt: **chốt bản nguồn → sửa các sai khác giữa tài liệu và mã → lấy template → chuyển sang LaTeX → kiểm tra tái lập từ bản clone → luyện demo và vấn đáp**. Việc kiểm tra lịch sử GitHub cần bắt đầu ngay, song song với các bước này.

## 2. Quy định cần đáp ứng

### 2.1. Báo cáo, mã nguồn và nội dung

| Nhóm | Yêu cầu bắt buộc | Bằng chứng cần chuẩn bị |
|---|---|---|
| Công cụ viết | Báo cáo được soạn bằng LaTeX; không chấp nhận báo cáo Word | Bộ nguồn `.tex`, tài liệu tham khảo `.bib` và PDF biên dịch từ bộ nguồn đó |
| Template | Sử dụng template chính thức được cung cấp | Bản template tải về và ghi nhận cấu hình biên dịch |
| Style và font | Không tự ý thay đổi cấu trúc `.sty` hoặc font quy định | Đối chiếu tệp style và cấu hình font với bản gốc |
| Thành phần kỹ thuật | Công thức, code snippet và tài liệu tham khảo được định dạng chuẩn LaTeX/BibTeX | Công thức dạng toán; mã dạng văn bản; trích dẫn tự động, không gõ số thủ công |
| Bản nộp cuối | Xuất bản phẩm cuối cùng là PDF | PDF mở được, đúng nội dung, không lỗi font hoặc tràn lề |
| GitHub | Có repository, push thường xuyên, lịch sử commit ít nhất hai tháng | Link repository và bằng chứng quá trình phát triển thật |
| Cách nộp mã | Không chỉ upload một lần hoặc đưa một ZIP mã nguồn lên vào cuối kỳ | Các commit theo tiến độ với thay đổi có ý nghĩa |
| Cấu trúc repository | Có `/src`, `/references`, `README.md` | Mã chương trình, bài báo/tài liệu PDF và hướng dẫn sử dụng |
| README | Hướng dẫn chi tiết cài đặt, triển khai và chạy thử/demo | Người khác làm theo được từ bản clone và dữ liệu được cung cấp hợp lệ |
| Nội dung báo cáo | Đặt vấn đề; nền tảng và nghiên cứu liên quan; phương pháp/thiết kế; hiện thực và đánh giá; kết luận | Cấu trúc phù hợp đề tài và yêu cầu GVHD |
| Đóng góp | Mô tả tường minh phần sinh viên thực hiện trong cài đặt demo | Bảng phân định phần kế thừa, phần tự triển khai và bằng chứng |

Template được chỉ định: [Overleaf – template KLTN](https://www.overleaf.com/read/bdhkzjskdjqt#af8b28).

**Giới hạn xác minh:** công cụ đọc web không truy cập được nội dung dự án Overleaf trên trong lượt rà soát này. Vì vậy chưa xác định tên tệp chính, compiler, font, `.sty`, `.cls`, cấu trúc chương hay kiểu bibliography của template. Không lấy một mẫu khác để thay thế và không đoán các cấu hình này.

Cấu trúc ba chương trong thông báo là cấu trúc **tham khảo cho đề tài hệ thống/sản phẩm**. Chính thông báo cho phép khóa luận nghiên cứu chuyên sâu có cấu trúc theo GVHD. Với đề tài TSSC, cần chốt cấu trúc nghiên cứu trước khi đổi số chương; không tự xem việc đang có năm chương là vi phạm.

### 2.2. Liêm chính, sử dụng AI và vấn đáp

1. Báo cáo được kiểm tra bằng DoiT hoặc công cụ tương đương do Khoa chỉ định. Tỷ lệ trùng lặp không vượt quá **20%**, với phần tài liệu tham khảo và các định nghĩa kinh điển được loại trừ theo thông báo. Cách cấu hình loại trừ phải theo đơn vị kiểm tra, không tự chỉnh để làm giảm điểm.
2. AI được phép hỗ trợ sửa ngữ pháp tiếng Anh/cấu trúc câu, giải thích lỗi code, gợi ý thuật toán tối ưu và tạo dữ liệu mẫu để kiểm thử.
3. Không sao chép nguyên văn toàn bộ chương lý thuyết hoặc kết luận từ AI. Không nhờ AI viết toàn bộ các chức năng cốt lõi mà sinh viên không hiểu cơ chế hoạt động.
4. Các cách sử dụng AI khác phải theo quy định GVHD. Việc có khai báo không tự làm một cách sử dụng bị cấm trở nên hợp lệ.
5. Nếu có sử dụng AI, báo cáo phải có mục **“Tuyên bố về sự hỗ trợ của AI”**, mô tả đúng phạm vi sử dụng thực tế.
6. Sinh viên phải giải thích được lý thuyết, luồng code và thực hiện sửa đổi nhỏ khi được yêu cầu trong vấn đáp/live demo.

### 2.3. Mức xử lý được cung cấp

| Vi phạm | Mức xử lý trong bảng quy định |
|---|---|
| Không dùng LaTeX, nộp Word hoặc sai template | Trừ 50% điểm hoặc yêu cầu làm lại |
| Lỗi format nghiêm trọng: tràn lề, lỗi font, ảnh mờ, bảng/ảnh/ký pháp | Trừ 1–2,0 điểm |
| Không có link GitHub hoặc repository rỗng | Đình chỉ bảo vệ |
| Lịch sử commit dưới hai tháng | Trừ 50% điểm |
| Upload code một lần, không có lịch sử commit | 0 điểm |
| Thiếu README hướng dẫn cài đặt | Trừ 20% điểm |
| Trùng lặp trên 20% | 0 điểm |
| Không giải thích được code/nội dung | 0 điểm cho phần đó hoặc trượt môn |
| Sử dụng AI mà không khai báo | Trừ 1,0 điểm |

Phần diễn giải thông báo còn nêu “viết lại hoặc điểm F” đối với trùng lặp và “điểm F” đối với upload một lần. Giữ nguyên sự khác nhau giữa phần diễn giải và bảng; không tự đặt công thức cộng dồn mức phạt hoặc cam kết một mức xử lý cụ thể. Nếu phát sinh trường hợp vi phạm, cần đối chiếu văn bản áp dụng chính thức với GVHD/Khoa.

## 3. Hiện trạng đã kiểm tra

### 3.1. Những gì đã có và còn thiếu

| Hạng mục | Bằng chứng hiện có | Đánh giá cho kế hoạch triển khai |
|---|---|---|
| Git repository | Gốc Git là `C:/KLTN/KLTN`; nhánh `main`; 19 commit trên `HEAD` tại thời điểm kiểm tra | Dùng tiếp repository này; thư mục ngoài `C:/KLTN` không phải gốc Git |
| Remote | `origin` cấu hình tới `https://github.com/Son13012995/KLTN.git` | Chưa kiểm tra trực tiếp quyền truy cập và lịch sử push trên GitHub |
| Ngày commit | Ngày tác giả nhỏ nhất 02/09/2026, lớn nhất 10/11/2026 | Khoảng ngày ghi trong commit chưa chứng minh push thường xuyên hai tháng |
| Thứ tự ngày | Commit gốc `091f07ca` ghi 25/10; commit con `7553b782` ghi 02/09 | Cần kiểm tra và giải thích nguồn gốc lịch sử; chưa kết luận nguyên nhân |
| Bản thảo theo quy ước dự án | `KHOA_LUAN_TSSC_2026_10_28/KHOA_LUAN_TSSC_BAN_SUA.docx` và `_work/chuong1.md`…`chuong5.md` | Là nguồn nền theo quy ước hiện hành |
| Bản thảo được README gọi là chính thức | `KHOA_LUAN_TSSC_2026_10_29/Pre_final.docx` và các tệp `_work/` | Có sửa phần mở đầu ngày 29/10; phải đối chiếu trước khi chọn nguồn chuyển đổi |
| LaTeX | Chưa tìm thấy bộ `.tex`, `.bib`, `.sty`, `.cls` trong phạm vi quét mã/bản thảo, loại trừ môi trường phụ thuộc | Cần lấy template và xây bộ nguồn LaTeX |
| Công cụ biên dịch cục bộ | Không tìm thấy `latexmk`, `pdflatex`, `xelatex`, `lualatex` qua PATH hiện tại | Có thể bắt đầu trên Overleaf; không suy ra chắc chắn máy chưa cài TeX ở nơi khác |
| Cấu trúc quy định | Chưa có `src/` và `references/` ngay ở gốc repository | Cần bổ sung, có mã chương trình/tài liệu thực tế |
| README | Đã có khá nhiều nội dung và lệnh | Cần sửa các sai khác ở mục 3.3, bổ sung cài mới, dữ liệu và demo |
| Mã nghiên cứu | Có `final_temporal_study`, `v7_pre2018_validation`, `graph_topic_duration_study`, `duckworth_reproduction` và các nghiên cứu khác | Tái sử dụng, bảo toàn nghiên cứu và kết quả lịch sử |
| Điểm vào chạy | Có `CHAY_THUC_NGHIEM.py`, `thesis_protocol/runner.py`, requirements và script setup | Có cơ sở xây demo; phải phân biệt kiểm tra/replay/fit mới |
| Dữ liệu trên Git | `final_temporal_study/outputs/v1/prepared.joblib` không xuất hiện trong `git ls-files`; bản prepared của `graph_topic_duration_study` có được track | Chưa thể cam kết clone xong chạy ngay; cần danh mục dữ liệu thiếu và cách lấy |
| Slide hiện có | Có nhiều bản, gồm các thư mục V7/V8; một số thư mục trình chiếu chưa được track | Chốt một bản để bảo vệ, kiểm tra trước khi commit |
| Khai báo AI | Chưa thấy mục có đúng tên trong nhóm Markdown chương và bản text đã tìm | Cần kiểm tra tiếp bản thảo cuối và bổ sung nếu thiếu; đây chưa phải kiểm toán toàn bộ DOCX |
| DoiT, lịch và xác nhận GVHD | Chưa có bằng chứng được xác minh trong lượt rà soát | Để trạng thái chưa xác nhận, không tự điền ngày hoặc kết quả |

### 3.2. Kiểm tra thực sự đã chạy ngày 13/11/2026

Chạy tại `C:\KLTN\KLTN` bằng môi trường hiện có:

```powershell
.\.venv-thesis\Scripts\python.exe -B .\CHAY_THUC_NGHIEM.py --check
.\.venv-thesis\Scripts\python.exe -B .\CHAY_THUC_NGHIEM.py --section scores
```

| Lượt kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| Kiểm tra môi trường/nguồn | `status=passed`; 11 mục mã/dữ liệu/hồ sơ khớp bản khóa | [Manifest kiểm tra](C:/KLTN/KLTN/thesis_protocol/results/replay_20261113_193246_264881/run_manifest.json) |
| Replay điểm | `status=passed`; chấm lại 600 dòng từ dự đoán lưu sẵn | [Manifest replay](C:/KLTN/KLTN/thesis_protocol/results/replay_20261113_193336_050429/run_manifest.json) |

Cả hai lượt có `new_benchmark_fits=0`. Lượt scores không tính lại bootstrap. Chưa chạy cài môi trường trên máy sạch, chưa chạy bộ test lõi hoặc fit mới trong lần lập hướng dẫn này. Các thư mục kết quả trên bị loại khỏi Git theo `.gitignore`; cần chọn hồ sơ nhẹ để lưu cùng bản nộp về sau.

Kết quả **toàn tập, nhóm initial năm seed**, lấy từ `scores_initial.csv` của lượt replay:

| Cấu hình trong mã | Cách gọi trong báo cáo | V-measure | SD V qua seed |
|---|---|---:|---:|
| `source_gibbs` | Gibbs LDA tái lập cùng giao thức | 0,61491 | 0,00570 |
| `spectral_native` | TSSC, phương pháp phân cụm chính | 0,71271 | 0,00000 |
| `map_joint_spectral_r1` | TriG-LDA, mở rộng chủ đề | 0,70806 | 0,00000 |
| `map_joint_spectral` | Cấu hình MAP ghép, khởi tạo Spectral, không đồ thị | 0,65920 | 0,00000 |

Các SD được làm tròn năm chữ số. Không diễn giải SD bằng 0 trên các seed này thành bảo đảm cho mọi dữ liệu hoặc mọi điều kiện. Hồ sơ có cơ chế dùng lại tối ưu MAP xác định khi phân hoạch khởi tạo trùng nhau; phải phân biệt số seed được báo cáo với số lần tối ưu thực.

### 3.3. Các sai khác cần xử lý trước khi chuyển báo cáo

1. **Chế độ chạy:** README gọi `--section all` là chạy lại toàn bộ thực nghiệm từ đầu. Mã và `PROTOCOL_THUC_NGHIEM.md` xác định đây là replay; cần `--fresh` để fit mới.
2. **Tên hồ sơ đầu ra:** README nêu `protocol_summary.json` và `BAO_CAO_CHAY.md`, trong khi các lượt vừa chạy tạo `run_manifest.json` cùng CSV theo section. Cập nhật theo đầu ra thực tế.
3. **Số liệu:** README ghi SD Gibbs 0,03142, trong khi replay nhóm initial cho khoảng 0,00570. README ghi cấu hình không đồ thị 0,71010, còn `map_joint_spectral` cho 0,65920. Nếu 0,71010 thuộc thí nghiệm khác, phải có cấu hình và bằng chứng riêng; không gán sang cấu hình này.
4. **Tên hàm:** một số hàm trong bảng README không hiện diện ở tệp được dẫn, như `build_mid_segment_counts`, `sublinear_tfidf`, `self_tuning_affinity`, `spectral_cluster`, `run_trig_lda`. Dùng bảng ánh xạ mã thực ở bước 5 bên dưới.
5. **Công thức TF:** mã `weighted()` dùng `log1p(count)`, tức `ln(1+count)`; README mô tả `1+ln(count)`. Hai biểu thức không đồng nhất. Cần truy vết đúng cấu hình `legacy32` rồi sửa phần mô tả tương ứng.
6. **Khởi tạo chủ đề:** `initialize()` dùng nền `(1-mass)/K` và cộng `mass` vào cụm được chọn. Với `mass=0,9`, `K=11`, các phần tử là khoảng 0,00909 và 0,90909; khác mô tả 0,01 và 0,9 trong README. Kiểm tra các công thức tương ứng trong bản thảo.
7. **Nguồn bản thảo:** một số tệp trạng thái lịch sử vẫn mô tả TriG-LDA là phương pháp chính. Không dùng các ghi chú cũ để ghi đè hướng TSSC hiện hành.
8. **Khai báo AI:** `.gitignore` có chú thích “Dấu vết AI & công cụ trợ lý (tránh gây nghi ngờ học thuật)”. Cần sửa cách giải thích thành phạm vi tệp công cụ/cấu hình cục bộ và bảo đảm hồ sơ khai báo AI được lưu. Không dùng ignore để thay cho nghĩa vụ minh bạch. Không cần đưa mọi cache hoặc cấu hình trợ lý lên GitHub.

Đây là các mục phải đối chiếu, không phải kết luận toàn bộ báo cáo sai. Trong lần lập hướng dẫn này, README, công thức, mã nghiên cứu và lịch sử Git chưa bị sửa.

## 4. Những nội dung khoa học phải giữ nhất quán

| Thuật ngữ/nội dung | Cách dùng thống nhất |
|---|---|
| TSSC | Phân cụm phổ ba phân đoạn thời gian; phương pháp phân cụm chính |
| TriG-LDA | Mô hình chủ đề điều chuẩn đồ thị ba phân đoạn; nhánh mở rộng chủ đề từ TSSC |
| Không giám sát | Bước học không sử dụng nhãn hành vi; không đồng nghĩa mọi đầu vào đều được suy ra tự động |
| Điều kiện đầu vào | Ranh giới clip và số cụm có trước; cấu hình hiện tại dùng `K=11` |
| Vật thể | 14 tâm vật thể học tự động; không đổi thành 12 vật thể SOMa chú giải thủ công |
| Giao thức báo cáo | Đánh giá toàn tập 493 clip; không biến thành kết luận tổng quát hóa trên ngày/người/môi trường chưa thấy |
| Đối chứng trực tiếp | Gibbs LDA tái lập trên cùng 493 clip và cùng giao thức |
| Duckworth 0,63 | Mốc tài liệu trên 487 clip có ngưỡng chấp nhận; không phải đối chứng cùng giao thức |
| V-measure | Độ đo chất lượng phân cụm; không gọi là accuracy nhận dạng |
| Dữ liệu mẫu | Dùng kiểm thử hoặc giải thích; không thay dữ liệu thật để báo cáo hiệu năng |
| Hồ sơ nghiên cứu khác | Giữ trong repository/hồ sơ; việc thu hẹp nội dung báo cáo không phải lý do xóa chúng |

## 5. Các bước triển khai

### Bước 1 — Chốt đầu vào và lập sổ theo dõi

**Mục tiêu:** biết chính xác đang chuyển bản nào và còn những quyết định nào phải chốt.

1. Làm việc từ `C:\KLTN\KLTN`, không dùng thư mục ngoài làm gốc dự án.
2. Đọc quy ước dự án và ghi lại tiêu đề chính thức ở đầu tài liệu này.
3. Đối chiếu bản 28/10 với `Pre_final.docx` 29/10 và `DOI_CHIEU_VA_SUA_MO_DAU.md`. Lập bảng phần nào giữ, phần nào nhận chỉnh sửa; không mặc định mọi tệp `_work` đều là nội dung cuối.
4. Tạm dùng bản 28/10 làm nguồn nền theo quy ước; bản 29/10 là nguồn đối chiếu. Ghi quyết định cuối trước khi chuyển toàn văn, đặc biệt phần mở đầu và kết luận.
5. Tạo sổ theo dõi đề xuất `docs/KE_HOACH_NOP_KLTN.md` với các cột: việc, mức ưu tiên, người xử lý, hạn, trạng thái, bằng chứng.
6. Ghi các mục chưa có: bản nguồn được chọn, cấu trúc được GVHD chấp nhận, ngày demo/bảo vệ/nộp sửa, quy định AI bổ sung, nơi nộp và quyền truy cập repository.

Kiểm tra ban đầu:

```powershell
Set-Location -LiteralPath 'C:\KLTN\KLTN'
git rev-parse --show-toplevel
git status --short
git remote -v
git log -8 --date=iso-strict --format='%h %ad %s'
```

**Hoàn tất khi:** có danh sách nguồn được chọn và danh sách quyết định còn chờ; không có thay đổi vô ý vào bản thảo, dữ liệu hoặc kết quả cũ.

### Bước 2 — Kiểm tra điều kiện GitHub và giữ bằng chứng tiến độ

1. Mở [repository đang cấu hình](https://github.com/Son13012995/KLTN). Kiểm tra đúng chủ sở hữu/dự án, nhánh làm việc và các commit trên web.
2. Kiểm tra người chấm có quyền đọc repository và dữ liệu liên quan theo cách Khoa yêu cầu. Có remote URL không chứng minh người khác truy cập được.
3. Cập nhật thông tin remote rồi so nhánh. Nếu fetch lỗi, xử lý xác thực/mạng; không kết luận nhánh đã đồng bộ từ dữ liệu cache.

```powershell
git fetch origin
git status -sb
git log --all --format='%h %p %aI %cI %s'
git log --reverse --format='%h %aI %cI %s' | Select-Object -First 5
git log --format='%aI' | Sort-Object | Select-Object -First 1 -Last 1
```

4. Lưu bằng chứng phát triển đã có: commit, nội dung thay đổi, issue/PR nếu có, lịch sử gửi báo cáo hoặc nhật ký công việc thật. Không lấy ngày sửa file trên máy làm bằng chứng duy nhất về ngày push.
5. Kiểm tra sự không nhất quán ngày cha–con được nêu ở mục 3.1. Ghi nguyên nhân nếu có bằng chứng; nếu không rõ thì để chưa xác định và trao đổi với GVHD. Không sửa timestamp để tạo vẻ đủ hai tháng.
6. Từ thời điểm này, commit theo phần việc hoàn thành và push đều trong quá trình làm. Mỗi commit phải phản ánh thay đổi thật; không tạo commit rỗng để tăng số lượng.
7. Nếu chưa đủ điều kiện hai tháng hoặc không chứng minh được lịch sử, báo sớm để nhận hướng xử lý. Kế hoạch tăng tốc dưới đây không thay thế điều kiện lịch sử.

**Hoàn tất khi:** link đọc được với quyền phù hợp, lịch sử được kiểm tra và các điểm chưa rõ được ghi nhận trung thực. Không đánh dấu “đủ hai tháng” chỉ từ ngày nhỏ nhất/lớn nhất trong Git.

### Bước 3 — Lấy template chính thức và biên dịch nguyên bản

1. Mở đúng link Overleaf ở mục 2.1 bằng tài khoản có quyền truy cập.
2. Tạo bản sao làm việc hoặc tải source ZIP theo chức năng được phép. Nếu link hỏng hoặc thiếu quyền, xin lại template từ người cung cấp; tiếp tục các bước mã nguồn trong khi chờ.
3. Giữ một bản template nguyên trạng và ghi ngày tải, URL nguồn, tên tệp chính, compiler, phiên bản TeX Live và cơ chế bibliography đang dùng.
4. Đặt bản làm việc ở thư mục đề xuất `report/latex/`, giữ nguyên cây tệp bên trong template. Tên này là thư mục bao ngoài, không phải yêu cầu đổi cấu trúc template.
5. Compile template nguyên bản trước khi sửa nội dung. Lưu PDF mẫu và log để phân biệt lỗi template/môi trường với lỗi do chuyển nội dung.
6. Ghi hash `.sty`, `.cls` và font đi kèm nếu có. Ghi riêng vị trí cấu hình font trong tệp chính; hash `.sty` không phát hiện được mọi thay đổi font ở preamble.
7. Giữ font, lề, giãn dòng và kiểu tiêu đề của template. Không thêm lệnh ghi đè font hoặc thông số trình bày để lách quy định dù không sửa trực tiếp `.sty`.

Overleaf hỗ trợ tải bộ nguồn ZIP và tải PDF thành phẩm; source ZIP thông thường không bao gồm mọi tệp sinh ra trong quá trình biên dịch. Xem [hướng dẫn tải dự án của Overleaf](https://docs.overleaf.com/managing-projects-and-files/downloading-a-project) và [tệp sinh ra khi biên dịch](https://docs.overleaf.com/navigating-in-the-editor/generated-files).

**Hoàn tất khi:** template nguyên bản biên dịch được, có bản gốc để so sánh và đã biết compiler chính xác. Chưa đạt bước này thì chưa chốt một câu lệnh build cục bộ theo phỏng đoán.

### Bước 4 — Chốt cấu trúc nghiên cứu và ánh xạ nội dung cũ

Đề xuất giữ logic năm phần đang có, tùy cách đánh số và vị trí mở đầu trong template/GVHD:

| Nội dung hiện có | Vai trò trong bản LaTeX | Việc cần làm |
|---|---|---|
| `chuong1.md` — Giới thiệu | Mở đầu: vấn đề, động cơ, mục tiêu, phạm vi | Chọn bản đã đối chiếu; giữ giả định đầu vào và ranh giới đóng góp |
| `chuong2.md` — Nghiên cứu liên quan | Cơ sở lý thuyết và nghiên cứu liên quan | Bổ sung định nghĩa cần cho phương pháp; dẫn nguồn đã đọc |
| `chuong3.md` — TSSC và TriG-LDA | Phương pháp/thiết kế | TSSC trước, TriG-LDA sau; công thức khớp mã thực thi |
| `chuong4.md` | Hiện thực và đánh giá | Dữ liệu, giao thức toàn tập, đóng góp cài đặt, demo, test, kết quả và giới hạn |
| `chuong5.md` | Kết luận và hướng phát triển | Chỉ kết luận từ bằng chứng đã trình bày |

1. Lập bảng ánh xạ tới **tên tệp thật của template** sau bước 3.
2. Nếu GVHD chấp nhận cấu trúc nghiên cứu năm chương, giữ logic đó và dùng template để trình bày.
3. Nếu cần theo bố cục ba chương tham khảo, ánh xạ: mở đầu ← phần giới thiệu; chương 1 ← nền tảng/liên quan; chương 2 ← phương pháp/thiết kế; chương 3 ← hiện thực/đánh giá; kết luận ← chương 5 cũ.
4. Không tạo UML/ERD chỉ để đủ một danh sách mẫu. Với chương trình nghiên cứu này, sơ đồ pipeline, cấu trúc dữ liệu và luồng học/đánh giá có thể phù hợp hơn. Nếu có cơ sở dữ liệu hoặc module phần mềm thực sự cần ERD/UML thì bổ sung tương ứng.
5. Đưa mục đóng góp cài đặt và các test case vào cấu trúc đã chọn; đây là phần cần làm rõ dù đề tài thiên về nghiên cứu.

**Hoàn tất khi:** có một bảng ánh xạ chương duy nhất và cấu trúc phù hợp yêu cầu GVHD; không viết hai bản cấu trúc cạnh tranh song song.

### Bước 5 — Chốt số liệu và đối chiếu công thức với code

1. Dùng lượt replay đã kiểm tra ở mục 3.2 làm điểm bắt đầu. Nếu mã hoặc kết quả nguồn thay đổi sau đó, chạy lại `--section scores` và ghi mã commit tương ứng.
2. Chọn đúng nhóm `initial`, năm seed `501..505`, cột toàn tập. Không trộn số của nhóm confirmation hoặc trung bình ngày vào cùng bảng.
3. Với h, c, ARI, AMI và từng dòng ablation, truy từ dự đoán/CSV thực nghiệm tới bảng báo cáo. Không lấy một JSON trung gian hoặc README làm nguồn duy nhất khi các nguồn đang bất đồng.
4. Tạo bảng đề xuất `docs/DOI_CHIEU_SO_LIEU.csv`: mã cấu hình, tập đánh giá, seed, độ đo, giá trị đầy đủ, giá trị hiển thị, nguồn, mã commit và vị trí sử dụng trong báo cáo/slide.
5. Lập bảng công thức–mã bằng các tên thật đã kiểm tra:

| Thành phần | Tệp hiện có | Hàm/lớp cần đọc |
|---|---|---|
| Phân bổ lần xuất hiện vào các phân đoạn | `final_temporal_study/core.py` | `memberships`, `phase_row` |
| Lọc từ vựng, IDF và biến đổi biểu diễn | `final_temporal_study/core.py` | `fit_idf`, `weighted`, `Encoder.fit`, `Encoder.transform` |
| Dựng đồ thị TSSC | `final_temporal_study/core.py` → `v7_pre2018_validation/pipeline.py` | `spectral_geometry` → `graph` |
| Phân cụm phổ | `final_temporal_study/core.py` | `cluster`, nhánh `backend='spectral'` gọi `SpectralClustering` |
| Biểu diễn đầu vào chủ đề | `graph_topic_duration_study/gt_core.py` | `TopicEncoder` |
| Khởi tạo và tối ưu MAP | `graph_topic_duration_study/gt_core.py` | `initialize`, `expectations`, `quadratic_row`, `graph_theta`, `objective`, `fit_map` |
| Luồng mô hình TriG-LDA | `graph_topic_duration_study/gt_core.py` | `GraphTemporalLDA.fit`, `fit_group` |
| Chấm điểm/replay/fit mới | `thesis_protocol/runner.py` | `scores`, `fresh`, `fresh_controls`, `run` |

6. Sửa mô tả TF, khởi tạo chủ đề, ánh xạ hàm và số liệu sai trong tài liệu. Không sửa code đã khóa chỉ để làm cho khớp một công thức viết sai.
7. Nếu phát hiện lỗi thuật toán thật, tạo phiên bản sửa riêng và đánh giá lại theo giao thức; lưu cả bằng chứng trước/sau, không ghi đè kết quả lịch sử.

**Hoàn tất khi:** mỗi kết quả chính truy được về nguồn và đúng cấu hình; công thức dùng trong báo cáo phản ánh đúng đường thực thi.

### Bước 6 — Hoàn thiện `/src` mà vẫn bảo toàn nghiên cứu

Hiện mã lõi nằm trong nhiều study, có đường dẫn tương đối và kiểm tra hash. Di chuyển hàng loạt ngay vào `src/` có thể làm hỏng tái lập. Đề xuất triển khai theo hai lớp:

```text
KLTN/
├── src/
│   └── thesis_app/             # Mã chương trình demo/điều phối mới
│       ├── __init__.py
│       ├── cli.py              # Tham số, trợ giúp, thông báo chế độ chạy
│       ├── pipeline.py         # Gọi pipeline có sẵn và kiểm tra đầu vào
│       └── reporting.py        # Đọc/xuất kết quả, nguồn và cấu hình
├── references/                # PDF được phép lưu + danh mục nguồn
├── report/
│   └── latex/                 # Cây template chính thức
├── docs/                      # Hướng dẫn và bằng chứng kiểm tra
├── final_temporal_study/      # Giữ nguyên mã/hồ sơ nghiên cứu đã khóa
├── v7_pre2018_validation/
├── graph_topic_duration_study/
├── duckworth_reproduction/
├── thesis_protocol/
├── CHAY_THUC_NGHIEM.py
└── README.md
```

1. Tạo `src/thesis_app/` để chứa mã chương trình thực sự phục vụ demo: nhận tham số, kiểm tra đầu vào, điều phối chạy và xuất kết quả có nguồn.
2. Tái sử dụng các bộ học hiện có, không viết lại TSSC/TriG-LDA chỉ để đổi thư mục. Giữ `CHAY_THUC_NGHIEM.py` hoạt động trong giai đoạn chuyển tiếp.
3. Ghi rõ trong README phần nào ở `src`, phần lõi nào được gọi từ các study, và lý do giữ vị trí các study.
4. Không để `src/` chỉ chứa README, `.gitkeep` hoặc bản sao không được chương trình sử dụng. Có thư mục tên đúng chưa đủ chứng minh tổ chức mã hợp lý.
5. Kiểm tra lại đường vào cũ và mới cho kết quả tương đương trên cùng đầu vào. Đường mới phải hiển thị rõ replay hay fit mới.
6. Nếu Khoa/GVHD yêu cầu toàn bộ mã chương trình phải nằm trong `src`, lập một đợt chuyển cấu trúc riêng: giữ bản nghiên cứu cũ, đưa bản phát triển vào `src`, sửa import/đường dẫn, kiểm tra tương đương và lập bảng ánh xạ. Không đổi hash đăng ký lịch sử để che việc đã di chuyển/sửa mã.

**Hoàn tất khi:** `/src` có mã chạy thật, luồng gọi truy được, các test liên quan qua và cách bố trí đáp ứng cách hiểu của GVHD/Khoa về cấu trúc yêu cầu.

### Bước 7 — Tổ chức `/references` và dữ liệu tái lập

1. Lập `references/README.md` liệt kê bài báo/tài liệu: tác giả, năm, tiêu đề, DOI/URL, tên PDF, khóa BibTeX, phần báo cáo sử dụng.
2. Đưa PDF có quyền lưu/chia sẻ vào `references/`. Với tài liệu hạn chế phân phối, ghi link nguồn hợp lệ và cách truy cập; nếu cần xử lý khác yêu cầu PDF của Khoa, xác nhận với GVHD. Không coi một thư mục rỗng hoặc chỉ có link là đã đáp ứng mặc nhiên yêu cầu PDF.
3. Phân biệt tài liệu tham khảo với dữ liệu thí nghiệm. Dữ liệu không cần chuyển vào `references/`.
4. Lập `docs/DATA_MANIFEST.csv` gồm đường dẫn tương đối, vai trò, kích thước, SHA-256, nơi lấy, quyền sử dụng và lệnh kiểm tra. Đánh dấu file nào có trong Git và file nào phải lấy riêng.
5. Truy vết ít nhất: `prepared.joblib`, metadata/clip ID, từ vựng, splits, cấu hình, assignments và model cần cho từng chế độ demo. `--check` qua chưa chứng minh mọi file cho scores/fresh đều đã có.
6. Chọn cách cấp dữ liệu phù hợp dung lượng và quyền sử dụng: tải từ nguồn được phép, kho lưu trữ bổ sung hoặc bản cung cấp cho người chấm. Nếu dùng Git LFS, kiểm tra quota và quyền tải tại thời điểm triển khai.
7. Lưu hướng dẫn đặt dữ liệu vào đúng vị trí. Không yêu cầu người chấm tự đoán những file bị `.gitignore` loại bỏ.

**Hoàn tất khi:** người mới xác định được từng đầu vào cần tải, nguồn hợp lệ và cách xác thực; có danh mục tham khảo tương ứng các trích dẫn.

### Bước 8 — Kiểm tra cài đặt từ một bản clone độc lập

1. Chọn thư mục mới chưa tồn tại, ví dụ `C:\KLTN\KLTN_KIEM_THU_SACH`. Không clone đè lên dự án đang làm.
2. Clone repository đã có các thay đổi cần kiểm thử; tải và đặt dữ liệu đúng manifest. Không âm thầm lấy cache từ thư mục làm việc cũ.
3. Tạo môi trường mới theo Python 3.12 ghi trong requirements hiện có:

```powershell
git clone https://github.com/Son13012995/KLTN.git C:\KLTN\KLTN_KIEM_THU_SACH
Set-Location -LiteralPath 'C:\KLTN\KLTN_KIEM_THU_SACH'
py -3.12 -m venv .venv-thesis
.\.venv-thesis\Scripts\python.exe -m pip install -r .\thesis_protocol\requirements.txt
.\.venv-thesis\Scripts\python.exe -m pip check
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --check
```

4. Nếu cài dependency thất bại, giữ log và xử lý đúng nguyên nhân. Không tự nâng đồng loạt các phiên bản đã khóa rồi tuyên bố tương đương môi trường cũ.
5. Chạy thêm `--section scores`, `--section tests` và một lượt fit mới nhỏ theo bước 12. Ghi thời gian thực đo trên máy kiểm thử; không chép thời gian trong README cũ.
6. Ghi hướng dẫn triển khai **cục bộ/offline** nếu đó là phạm vi demo. Không cần tự bổ sung dịch vụ cloud/web chỉ để có chữ “deploy”.
7. Nếu dùng `.env_example`, ghi rõ cách chương trình nhận biến môi trường. Việc copy sang `.env` tự nó không chứng minh Python sẽ nạp tệp đó.
8. Quay lại `C:\KLTN\KLTN` trước khi tiếp tục chỉnh dự án chính.

**Hoàn tất khi:** một bản clone độc lập chạy được theo README và dữ liệu được mô tả đầy đủ; lỗi còn lại được ghi rõ, không che bằng máy đã chuẩn bị sẵn.

### Bước 9 — Sửa README thành hướng dẫn người chấm có thể làm theo

Viết README theo thứ tự sử dụng:

1. Tên đề tài, mục tiêu và phạm vi; TSSC chính, TriG-LDA mở rộng.
2. Điều kiện đầu vào, dữ liệu và giới hạn; không quảng bá là nhận video bất kỳ hoặc chạy thời gian thực nếu chưa có.
3. Cây thư mục và điểm vào chương trình; đường dẫn đúng trên bản clone.
4. Python, dependency và cách cài môi trường từ đầu.
5. Cách lấy dữ liệu ngoài Git và kiểm tra hash.
6. Cách triển khai cục bộ, chạy kiểm tra, replay, fit mới và demo.
7. Kết quả đầu ra: `run_manifest.json`, CSV và nơi lưu model theo chế độ.
8. Bảng kết quả đã chốt ở bước 5; phân biệt tài liệu Duckworth và đối chứng tái lập.
9. Phần đóng góp cài đặt, phần kế thừa và thư viện sử dụng.
10. Test case, lỗi thường gặp và cách xử lý.
11. Link báo cáo PDF biên dịch từ LaTeX, bộ nguồn báo cáo và bản slide được chọn.
12. Nguồn dữ liệu/tài liệu và khai báo AI phù hợp phạm vi thực tế.

Sửa các đường dẫn cũ như `D:/KLTN` thành lệnh chạy từ gốc repository khi phù hợp. Bỏ cách gọi DOCX là bản nộp chính thức sau khi PDF LaTeX đã hoàn tất. Không ghi “cài xong chạy được ngay” trước khi bước 8 qua.

**Hoàn tất khi:** người kiểm thử làm theo được, các tên hàm/lệnh/số liệu đúng với mã và liên kết tới bản giao hiện hành.

### Bước 10 — Chuyển nội dung sang LaTeX từng phần

1. Điền đúng tiêu đề chính thức; giữ trống họ tên, MSSV, GVHD và thông tin cá nhân chưa được cung cấp.
2. Dùng các trang đầu/mục lục/danh sách hình bảng của template; điền nội dung theo hướng dẫn, không dựng lại bằng cách tự chỉnh style.
3. Chuyển một phần ngắn trước, compile và kiểm tra rồi mới chuyển phần tiếp theo. Thứ tự đề xuất: phương pháp đã đối chiếu → đánh giá → nền tảng → mở đầu → kết luận/tóm tắt.
4. Chuyển công thức thành toán LaTeX; gắn `\label{...}` và tham chiếu bằng `\ref`/`\eqref` theo package template. Không dùng ảnh chụp công thức Word.
5. Chuyển bảng thành bảng LaTeX, giữ rõ đơn vị, tập đánh giá và chú thích. Không chụp ảnh bảng để né xử lý tràn lề.
6. Dùng hình gốc đang có trong `_work/figures/` làm nguồn. Với hình vector, xuất sang định dạng tương thích compiler như PDF khi phù hợp; kiểm tra font, nét và nguồn dữ liệu sau chuyển đổi. Không mặc định mọi SVG đều được template nạp trực tiếp.
7. Chèn code bằng môi trường mà template hỗ trợ. Nếu chưa có hỗ trợ, xác định cách thêm package trong tệp nội dung/preamble được cho phép; không tự sửa `.sty`. Giữ đúng code cần giải thích và dẫn tới tệp nguồn đầy đủ.
8. Chuyển danh mục tài liệu sang `.bib`; đối chiếu tác giả, năm, tên bài, nơi xuất bản và DOI với nguồn thật. Dùng `\cite{...}` với khóa ổn định, không gõ tay `[1]`, `[2]`.
9. Giữ cơ chế bibliography do template chọn. Nếu dùng BibTeX, chạy đúng chuỗi build của template; nếu thấy backend khác, đối chiếu với yêu cầu Khoa trước khi thay. Không tự đổi citation style theo sở thích.
10. Sau mỗi chương, kiểm tra các dấu tiếng Việt, ký hiệu toán, dẫn chéo, ảnh, bảng và mục lục trên PDF.

Ví dụ về **cách gắn nhãn**, không phải tên tệp hay cấu trúc bắt buộc của template:

```latex
\begin{equation}
  H = [H_0, H_1, H_2]
  \label{eq:three-segment-representation}
\end{equation}
```

Đối với báo cáo hiện hành, chỉ đưa đánh giá toàn tập vào phần kết quả. Giữ các nghiên cứu tách ngày/nested trong hồ sơ mã và thực nghiệm; không xóa chúng và không dùng chúng làm bằng chứng tổng quát hóa của bản báo cáo đã thu hẹp phạm vi.

**Hoàn tất khi:** toàn bộ nội dung đã chọn có trong bộ nguồn LaTeX và PDF, các bảng/công thức/trích dẫn không còn phụ thuộc việc mở Word.

### Bước 11 — Ghi rõ đóng góp cài đặt và khai báo AI

1. Tạo bảng `docs/DONG_GOP_CA_NHAN.md` với mẫu:

| Thành phần | Nguồn/kế thừa | Phần sinh viên thực hiện | Tệp/commit bằng chứng | Cách kiểm tra |
|---|---|---|---|---|
| Biểu diễn QSR/graphword | Điền nguồn đã sử dụng | Điền phần thực tế | Điền đường dẫn | Điền thao tác |
| TSSC | Phân biệt thuật toán nền và thiết kế của đề tài | Điền phần thực tế | Điền đường dẫn | Điền thao tác |
| TriG-LDA | Điền nguồn và phần mở rộng | Điền phần thực tế | Điền đường dẫn | Điền thao tác |
| Demo, điều phối, xuất kết quả | Điền thư viện/mã kế thừa | Điền phần thực tế | Điền đường dẫn | Điền thao tác |

2. Sinh viên tự kiểm tra từng dòng; không nhận toàn bộ mã thư viện, mã tác giả khác hoặc phần do trợ lý tạo là mình tự viết.
3. Lập nhật ký AI đề xuất `docs/NHAT_KY_HO_TRO_AI.md`: công cụ, ngày, nhiệm vụ, tệp/phần ảnh hưởng, mức hỗ trợ, cách sinh viên kiểm chứng và sửa lại.
4. Ghi cả hỗ trợ vượt quá sửa ngữ pháp nếu thực tế đã dùng, như chuyển đổi định dạng, kiểm tra mã hoặc lập kế hoạch. Nếu việc sử dụng có thể ngoài phạm vi được phép, đối chiếu yêu cầu GVHD thay vì khai báo thu hẹp cho thuận lợi.
5. Thêm mục **“Tuyên bố về sự hỗ trợ của AI”** vào vị trí phù hợp template/quy định GVHD. Chỉ điền các hoạt động và việc kiểm chứng đã thật sự diễn ra.

Khung để sinh viên hoàn thiện, **không chép nguyên khi chưa điền và xác nhận**:

> Tôi có sử dụng [công cụ] để hỗ trợ [nhiệm vụ cụ thể] tại [chương/module/tệp]. Tôi đã kiểm tra phần được hỗ trợ bằng [cách đối chiếu nguồn, đọc mã hoặc thực nghiệm thực tế] và thực hiện [các chỉnh sửa thực tế]. Phạm vi hỗ trợ khác, nếu có: [mô tả]. Tôi chịu trách nhiệm về tính chính xác của nội dung và mã nguồn nộp trong khóa luận.

Riêng tài liệu hướng dẫn này được lập với sự hỗ trợ của Codex để tổng hợp quy định, rà soát tệp/mã hiện có và xây kế hoạch triển khai. Không dùng câu “AI chỉ sửa ngữ pháp” để mô tả lượt hỗ trợ này.

**Hoàn tất khi:** phần đóng góp có bằng chứng, khai báo khớp thực tế và sinh viên giải thích được nội dung đã nhận hỗ trợ.

### Bước 12 — Chuẩn bị demo theo đúng chế độ chạy

Các lệnh dưới đây dùng **điểm vào hiện có**, chưa phụ thuộc lớp `src` được đề xuất.

```powershell
Set-Location -LiteralPath 'C:\KLTN\KLTN'

# A. Kiểm tra môi trường/nguồn, không học mới
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --check

# B. Tính lại điểm từ dự đoán đã lưu, không học mới
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section scores

# C. Chạy bộ test lõi có sẵn
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --section tests

# D. Fit mới ba đối chứng trên toàn tập, một seed
# Gồm source_gibbs, spectral_native (TSSC), pam_l2
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --family controls --split full --seeds 501

# E. Fit mới TriG-LDA trên toàn tập, một seed
.\.venv-thesis\Scripts\python.exe .\CHAY_THUC_NGHIEM.py --fresh --profiles map_joint_spectral_r1 --split full --seeds 501
```

1. Chạy thử D và E trước buổi demo để biết thời gian và các đầu vào cần thiết. Hai lệnh này chưa được chạy trong lượt lập hướng dẫn.
2. Đọc `run_manifest.json`, `fresh_runs.csv`, thư mục model và `fit.json`. Với D, dự kiến có ba fit benchmark; với E, dự kiến có một fit benchmark. Chỉ ghi “đã học mới” khi log và đầu ra xác nhận.
3. Giải thích rõ `--fresh` ở đây học mới **trên đặc trưng đã chuẩn bị**; không phải trích lại toàn bộ khung xương/QSR từ dữ liệu thô.
4. Trong demo, lần lượt chỉ đầu vào → cấu hình → điểm vào → bộ học → đầu ra → cách chấm điểm sau học. Nhãn tham chiếu phục vụ đánh giá, không được đưa thành đầu vào học hành vi.
5. Cho thấy `spectral_native` là TSSC. Đừng chỉ chạy TriG-LDA rồi giới thiệu đó là demo đầy đủ của phương pháp chính.
6. Dùng replay để kiểm tra nhanh và đối chiếu; fit mới để chứng minh đường học thực. Nếu dùng video hoặc kết quả lưu sẵn làm dự phòng, ghi rõ là bản ghi trước.
7. Các demo trong `demonstrations/` là ví dụ minh họa khái niệm; không dùng số liệu giả của chúng để thay benchmark Leeds.

**Hoàn tất khi:** demo chạy được trên dữ liệu có nguồn, sinh viên biết đâu là mã thật đang chạy và không nhầm kiểm tra nhanh với huấn luyện mới.

### Bước 13 — Lập bảng test case và hồ sơ tái lập

| Mã | Tình huống | Kỳ vọng/bằng chứng |
|---|---|---|
| T01 | Cài theo README trên bản clone mới | Dependency hợp lệ; không phụ thuộc đường dẫn máy cũ |
| T02 | Chạy `--check` | Manifest `passed`, số fit mới bằng 0 |
| T03 | Replay điểm | Điểm khớp nguồn trong dung sai có giải thích; vẫn ghi 0 fit benchmark mới |
| T04 | Chạy `--section tests` | Bộ test lõi qua; lưu log và phạm vi thực sự được kiểm tra |
| T05 | Fit mới nhóm controls toàn tập seed 501 | Có model/assignments/fit log mới cho ba đối chứng, gồm TSSC |
| T06 | Fit mới TriG-LDA toàn tập seed 501 | Có model và tham số mới; kiểm tra chuẩn hóa/hội tụ theo bộ test và log |
| T07 | Thiếu tệp dữ liệu bắt buộc | Thông báo lỗi có thể hiểu, không báo hoàn thành giả; thử trên bản sao kiểm thử |
| T08 | Tham số CLI không hợp lệ | Bị từ chối và có hướng dẫn; không tạo báo cáo thành công |
| T09 | Giới hạn không dùng nhãn hành vi khi học | Đọc luồng truyền biến/đầu vào và có kiểm tra phù hợp; không chỉ dựa vào câu khai báo |
| T10 | Sinh kết quả mới | Thư mục mới, không ghi đè kết quả đóng băng |
| T11 | Tính nhất quán tài liệu | README, PDF, slide dùng đúng cấu hình, số liệu, thuật ngữ và nguồn |
| T12 | Biên dịch báo cáo | PDF từ template, đủ trích dẫn/dẫn chéo, style/font đúng và không lỗi bố cục nghiêm trọng |

1. Ghi trạng thái thực cho từng test: chưa chạy, qua, lỗi hoặc không áp dụng có lý do.
2. Với test phá vỡ đầu vào, dùng fixture/bản sao riêng; không xóa hoặc sửa dữ liệu gốc để thử.
3. Lưu lệnh, mã commit, môi trường, dữ liệu/hash, kết quả mong đợi/thực tế, log và ngày kiểm tra trong `docs/TEST_REPORT.md`.
4. Các file model nặng có thể lưu ở nơi được chỉ định; Git nên giữ manifest, log cần thiết và cách lấy artifact. Không ép đưa toàn bộ cache lên GitHub.
5. Khi thay đổi thuật toán hoặc cách tiền xử lý, chạy lại kiểm tra liên quan trước khi cập nhật số liệu. Khi chỉ sửa câu chữ, kiểm tra nhất quán tài liệu là đủ nếu mã/dữ liệu không đổi.

**Hoàn tất khi:** từng kết luận “chạy được”, “đúng số”, “không dùng nhãn” có bằng chứng phù hợp phạm vi, không chỉ một ảnh terminal thành công.

### Bước 14 — Kiểm tra PDF và trùng lặp

1. Biên dịch từ bộ nguồn LaTeX đã chọn, bằng cấu hình template đã xác nhận.
2. Đọc log: lỗi compile, font/ký tự bị thiếu, citation/reference chưa xác định, bảng/hình quá lớn và cảnh báo tràn hộp. Sửa nguyên nhân trong nội dung/bố cục được phép.
3. Mở PDF kiểm tra **từng trang**: bìa, trang đầu, mục lục, thân bài, hình, bảng, công thức, tài liệu tham khảo và phụ lục.
4. Kiểm tra tiếng Việt có thể tìm kiếm/copy, ảnh đủ rõ, số trang và dẫn chéo đúng. Xử lý bảng dài bằng cấu trúc phù hợp template; không thu nhỏ đến mức khó đọc.
5. So hash/style và cấu hình font với bản template gốc. Nếu có khác biệt cần thiết, phải có căn cứ cho phép; không tự lờ đi vì PDF trông đẹp.
6. Gửi đúng bản PDF qua DoiT hoặc công cụ Khoa chỉ định theo quy trình được cấp. Lưu kết quả và cấu hình loại trừ được chấp nhận.
7. Nếu trùng lặp vượt ngưỡng, đọc từng đoạn: sửa dựa trên hiểu biết, dẫn nguồn, dùng trích dẫn trực tiếp đúng cách khi cần. Không thay từ đồng nghĩa máy móc hoặc làm sai văn bản để né công cụ.
8. Sau khi sửa, biên dịch, kiểm tra lại trang thay đổi và chạy lại kiểm tra trùng lặp theo yêu cầu. Không tuyên bố dưới 20% khi chưa có báo cáo kiểm tra thật.

**Hoàn tất khi:** PDF từ LaTeX đạt kiểm tra trình bày và có kết quả trùng lặp theo quy định; không còn placeholder bắt buộc trước khi nộp chính thức.

### Bước 15 — Luyện vấn đáp và sửa code trực tiếp

Mỗi câu dưới đây phải trả lời được bằng lời, chỉ ra công thức/mã liên quan và nêu giới hạn:

1. Đầu vào và đầu ra của đề tài là gì? Ranh giới clip và `K` lấy từ đâu?
2. “Không giám sát” áp dụng ở đâu? Nhãn hành vi được đọc vào thời điểm nào?
3. Vì sao dùng ba phân đoạn? Bằng chứng nào hỗ trợ lựa chọn và điều gì chưa được chứng minh?
4. Một lần xuất hiện graphword được đưa vào phân đoạn nào? Xử lý biên ra sao?
5. Lọc từ vựng và trọng số đang dùng là gì? `log1p(x)` khác `1+log(x)` thế nào?
6. Đồ thị dùng láng giềng, thang đo cục bộ và chuẩn hóa nào?
7. Phân cụm phổ giải bài toán gì, thư viện xử lý phần nào và sinh viên triển khai phần nào?
8. TriG-LDA bổ sung gì ngoài nhãn cụm của TSSC? Vai trò của `Theta`, `Phi` và điều chuẩn đồ thị?
9. Vì sao 0,63 của Duckworth không phải đối chứng trực tiếp với kết quả trên 493 clip?
10. V-measure, ARI, AMI khác nhau thế nào? Vì sao V-measure không phải accuracy?
11. `--section all`, `--fresh` và dựng lại dữ liệu thô khác nhau thế nào?
12. Kết quả toàn tập cho phép kết luận đến đâu? Vì sao chưa chứng minh chạy online/tổng quát hóa sang môi trường khác?

Thực hành sửa nhỏ trên nhánh/bản thử riêng: thêm cột mô tả vào báo cáo kết quả, kiểm tra tham số sai, đổi seed qua CLI, hoặc xuất thêm metadata nguồn. Với thay đổi số phân đoạn, chỉ làm trong phiên bản thực nghiệm mới nếu mã hiện hành không có tham số phù hợp; không sửa bản khóa ngay trước bảo vệ.

Mỗi lượt luyện: đọc code → giải thích luồng → sửa một yêu cầu nhỏ → chạy kiểm tra → giải thích tác động tới kết quả. Ghi các câu chưa trả lời được để đọc lại tài liệu gốc.

**Hoàn tất khi:** có thể giải thích đoạn code được chọn bất kỳ trong phạm vi mình nhận đóng góp và thực hiện thay đổi nhỏ mà không phụ thuộc câu trả lời chuẩn bị sẵn.

### Bước 16 — Commit, push và đóng gói bản nộp

1. Kiểm tra `git status`; hiện kho có nhiều slide/tệp chưa track. Chỉ stage những tệp thuộc phần việc đã rà soát.
2. Xem diff, bảo đảm không có dữ liệu cần hạn chế chia sẻ, tệp môi trường hoặc nội dung ngoài phạm vi bị đưa lên nhầm.
3. Commit theo thay đổi thật, push và kiểm tra lại trên GitHub. Ví dụ sau chỉ dùng khi đã tạo/sửa các tệp tương ứng:

```powershell
git status --short
git diff -- README.md
git add -- README.md docs/TEST_REPORT.md docs/DONG_GOP_CA_NHAN.md
git diff --cached --stat
git diff --cached
git commit -m "docs: update verified setup, tests and contribution records"
git push origin main
```

4. Nếu làm trên nhánh khác, push đúng nhánh và hợp nhất theo quy trình repository; không force-push để thay lịch sử.
5. Tạo hồ sơ đề xuất `submission/` gồm PDF cuối, bản nguồn LaTeX, link GitHub/mã commit, hướng dẫn demo, biên bản test và các xác nhận Khoa yêu cầu. ZIP nguồn LaTeX dùng bàn giao hồ sơ không thay cho lịch sử mã chương trình trên GitHub.
6. Chốt một bản slide phù hợp giới hạn thời gian được thông báo. Đối chiếu tiêu đề, phương pháp chính, bảng điểm và giới hạn với PDF. Ghi bản nào được chọn, không chỉ gọi chung là “bản mới nhất”.
7. Lưu danh mục bàn giao và SHA-256 các tệp cuối; thử mở liên kết bằng quyền truy cập tương đương người nhận.

**Hoàn tất khi:** bộ hồ sơ có thể mở và tái lập theo hướng dẫn; GitHub phản ánh đúng bản được demo/nộp và không thiếu tệp vì chỉ tồn tại cục bộ.

## 6. Quy trình các giai đoạn theo sơ đồ được cung cấp

GVHD: giảng viên hướng dẫn; GVPB: giảng viên phản biện; HĐ: hội đồng. Sơ đồ đặt kiểm tra demo và phản biện trước quyết định về vi phạm; không thể suy ra chỉ từ ảnh rằng hai việc bắt buộc diễn ra nối tiếp hay có hạn cụ thể.

```mermaid
flowchart TD
    A[1. Lịch bảo vệ được công bố] --> B[2. Kiểm tra demo]
    A --> C[3. Phản biện]
    B --> D{Có vi phạm?}
    C --> D
    D -- Có --> F1[Trượt]
    D -- Không --> E[4. Bảo vệ KLTN]
    E --> G{HĐ OK có điều kiện?}
    G -- Không --> F2[Trượt]
    G -- Có --> H[5. SV xử lý yêu cầu của GVPB và HĐ]
    H --> I[6. GVHD xác nhận chỉnh sửa]
    I --> J{GVHD OK?}
    J -- Không --> F3[Trượt]
    J -- Có --> K[7. Gửi chỉnh sửa và giải trình tới HĐ, kèm GVHD]
    K --> L{HĐ OK?}
    L -- Không --> F4[Trượt]
    L -- Có --> M[8. Hoàn tất điểm KLTN]
    M --> N[Xong]
```

Nếu trình đọc Markdown không hiển thị Mermaid, dùng bảng thao tác bên dưới. Các nhánh “Trượt” phản ánh ảnh người dùng gửi, không phải suy diễn mức phạt cho từng lỗi riêng lẻ. Ảnh không nêu nhánh thông qua vô điều kiện hay số lượt được nộp sửa; cần theo thông báo thực tế của HĐ/Khoa.

| Giai đoạn | Việc sinh viên cần làm | Bằng chứng/đầu ra |
|---|---|---|
| 1. Công bố lịch | Ghi ngày, giờ, địa điểm/nền tảng, thời lượng, hạn nộp và người liên hệ | Lịch chính thức và kế hoạch đếm ngược |
| 2. Kiểm tra demo | Chuẩn bị môi trường, dữ liệu, README, đường chạy thật; giải thích code | Biên bản/demo và các yêu cầu bổ sung nếu có |
| 3. Phản biện | Cung cấp đúng PDF/GitHub theo yêu cầu; tiếp nhận nhận xét và kiểm tra vi phạm | Phiếu/nhận xét phản biện, danh sách vấn đề |
| 4. Bảo vệ | Trình bày đúng phạm vi; trả lời lý thuyết, demo và live coding | Ghi nhận kết luận và các điều kiện của HĐ |
| 5. Xử lý yêu cầu | Sửa từng ý của GVPB/HĐ; chạy lại kiểm tra nếu sửa mã hoặc số liệu | PDF/mã mới, bảng giải trình và bằng chứng |
| 6. GVHD xác nhận | Gửi đúng bản sửa và bảng giải trình; nhận xác nhận | Xác nhận theo hình thức Khoa quy định |
| 7. Gửi HĐ | Gửi bản sửa + giải trình, kèm GVHD theo sơ đồ/quy trình thông báo | Bằng chứng đã nộp và kết quả xem xét của HĐ |
| 8. Hoàn tất điểm | Kiểm tra HĐ đã chấp thuận và thủ tục hoàn tất | Xác nhận hoàn tất, không chỉ việc đã gửi file |

### Mẫu bảng giải trình sau bảo vệ

| STT | Người/nguồn góp ý | Yêu cầu nguyên ý | Cách xử lý | Vị trí PDF mới / tệp mã | Kiểm tra lại | Trạng thái |
|---|---|---|---|---|---|---|
| 1 | Điền sau khi nhận | Điền đúng nội dung | Đã sửa / đề nghị giữ và lý do | Trang/mục, đường dẫn/commit | Log hoặc đối chiếu | Chờ GVHD / chờ HĐ / chấp thuận |

Giữ cả bản trước bảo vệ và bản sửa. Nếu không đồng ý một nhận xét, giải trình bằng bằng chứng và chờ quyết định; không ghi “đã xử lý” chỉ vì đã đọc nhận xét. Việc gửi email/tài liệu tới GVHD/HĐ là bước sinh viên thực hiện theo địa chỉ và quy trình được cung cấp; tài liệu này không tự gửi thay.

## 7. Lịch thực hiện đề xuất từ hiện tại

Chưa biết hạn nộp nên dùng **ngày làm việc tương đối**. Điều chỉnh theo lịch chính thức và khối lượng chuyển đổi thực tế; đây không phải cam kết hoàn thành trong một thời hạn cố định.

| Khoảng thời gian | Công việc ưu tiên | Điều kiện chuyển bước |
|---|---|---|
| Ngày 1 | Bước 1–3: chốt nguồn, kiểm tra GitHub, lấy/compile template | Có template chạy được; biết các quyết định còn chờ |
| Ngày 2 | Bước 4–5: chốt cấu trúc, đối chiếu công thức/số liệu | Có bản ánh xạ và nguồn số liệu thống nhất |
| Ngày 3–4 | Bước 6–9: tổ chức mã/tài liệu/dữ liệu, kiểm tra cài mới, sửa README | Bản clone chạy được theo hướng dẫn |
| Ngày 5–8 | Bước 10–11: chuyển LaTeX, ghi đóng góp và AI | Bộ nguồn đầy đủ, compile được, khai báo đúng |
| Ngày 9–10 | Bước 12–14: demo, test, so PDF và kiểm tra trùng lặp | Có bằng chứng test/format; đã xử lý hoặc ghi nhận điểm chặn |
| Ngày 11–12 | Bước 15–16: luyện vấn đáp, chốt slide và hồ sơ | Sẵn sàng demo, liên kết/tệp bàn giao đầy đủ |
| Sau bảo vệ | Thực hiện giai đoạn 5–8 theo hạn HĐ | Có xác nhận GVHD và chấp thuận HĐ |

Nếu có thể bắt đầu từ 13/11/2026, coi đó là ngày 1 thực hiện kế hoạch; không tự suy ra ngày bảo vệ. Với lịch gấp, ưu tiên LaTeX/template, minh bạch lịch sử Git, khả năng chạy từ README, khai báo AI và năng lực giải thích. Giảm mở rộng tính năng mới trước khi giảm các kiểm tra bắt buộc.

## 8. Checklist trước khi tự đánh dấu “sẵn sàng nộp”

- [ ] Đã chốt bản nguồn 28/10 hay bản hợp nhất có các sửa đổi 29/10; lưu quyết định.
- [ ] Đúng tiêu đề chính thức; thông tin cá nhân được điền từ dữ liệu xác nhận trước hạn nộp.
- [ ] Đã lấy đúng template và biên dịch nguyên bản thành công.
- [ ] Báo cáo nộp là PDF từ LaTeX; có bộ nguồn để tái biên dịch.
- [ ] Style, font, cấu trúc và các phần tự động tuân thủ template.
- [ ] Cấu trúc nội dung phù hợp hướng nghiên cứu và yêu cầu GVHD.
- [ ] Công thức, bảng, hình, code snippet và BibTeX được kiểm tra trên PDF.
- [ ] TSSC là phương pháp chính; TriG-LDA là mở rộng chủ đề.
- [ ] Giữ đúng 14 tâm vật thể, ranh giới clip và số cụm cho trước.
- [ ] Chỉ đưa đánh giá toàn tập vào báo cáo hiện hành; giữ nguyên nghiên cứu khác trong hồ sơ.
- [ ] Duckworth 487 clip có ngưỡng chấp nhận được phân biệt với Gibbs tái lập 493 clip.
- [ ] Số liệu, SD, công thức TF, khởi tạo và tên hàm khớp mã/hồ sơ đã chốt.
- [ ] GitHub có quyền truy cập phù hợp; lịch sử phát triển thật được kiểm tra, các bất nhất được giải thích.
- [ ] Có `/src` chứa mã thực, `/references` với tài liệu hợp lệ và README đầy đủ.
- [ ] Clone độc lập, lấy dữ liệu, cài môi trường và chạy theo README đã được thử.
- [ ] Demo thể hiện đúng replay/fit mới; không giả định đang xử lý video thô/online.
- [ ] Có bảng đóng góp cá nhân và bằng chứng phần triển khai của sinh viên.
- [ ] Có mục “Tuyên bố về sự hỗ trợ của AI”, khớp sử dụng thực tế và yêu cầu GVHD.
- [ ] Có kết quả DoiT/công cụ được chỉ định, đáp ứng ngưỡng theo cấu hình được chấp nhận.
- [ ] Đã luyện giải thích lý thuyết, chỉ luồng code và sửa nhỏ trực tiếp.
- [ ] Đã chọn bản slide, PDF, mã commit và hồ sơ demo cùng một phiên bản nội dung.
- [ ] Có lịch, nơi nộp, hạn sửa và cách xin xác nhận GVHD/HĐ.
- [ ] Sau bảo vệ, có giải trình, xác nhận GVHD và chấp thuận HĐ trước khi coi là hoàn tất.

## 9. Nguồn để tiếp tục triển khai

### Nguồn quy định và hướng dẫn công cụ

- Nội dung quy định KLTN và ảnh sơ đồ quy trình do người dùng cung cấp trong yêu cầu ngày 13/11/2026. Chưa có đường dẫn văn bản quy định công khai để xác minh độc lập phiên bản áp dụng.
- [Template Overleaf được chỉ định](https://www.overleaf.com/read/bdhkzjskdjqt#af8b28): cần mở bằng tài khoản có quyền; chưa đọc được nội dung template trong lượt này.
- [Overleaf: tải source/PDF](https://docs.overleaf.com/managing-projects-and-files/downloading-a-project).
- [Overleaf: tệp sinh ra khi biên dịch](https://docs.overleaf.com/navigating-in-the-editor/generated-files).

### Nguồn cục bộ đã dùng để kiểm tra

- [Quy ước dự án](C:/KLTN/AGENTS.md).
- [README hiện tại](C:/KLTN/KLTN/README.md): là đối tượng cần sửa, không phải nguồn chuẩn duy nhất.
- [Protocol thực nghiệm](C:/KLTN/KLTN/PROTOCOL_THUC_NGHIEM.md): hữu ích về lệnh và chế độ; còn mô tả các nhánh lịch sử ngoài phạm vi báo cáo hiện hành.
- [Điểm vào hiện tại](C:/KLTN/KLTN/CHAY_THUC_NGHIEM.py) và [runner](C:/KLTN/KLTN/thesis_protocol/runner.py).
- [Biểu diễn thời gian và phân cụm](C:/KLTN/KLTN/final_temporal_study/core.py), [đồ thị](C:/KLTN/KLTN/v7_pre2018_validation/pipeline.py), [bộ học chủ đề](C:/KLTN/KLTN/graph_topic_duration_study/gt_core.py).
- [Đối chiếu mở đầu ngày 29/10](C:/KLTN/KLTN/KHOA_LUAN_TSSC_2026_10_29/DOI_CHIEU_VA_SUA_MO_DAU.md).
- [Bảng replay năm seed ngày 13/11](C:/KLTN/KLTN/thesis_protocol/results/replay_20261113_193336_050429/scores_initial.csv).

**Phạm vi đã hoàn thành khi lập tài liệu:** tổng hợp yêu cầu; kiểm tra hiện trạng; xác minh môi trường/11 mục nguồn; replay 600 dòng điểm; lập hướng dẫn và checklist. **Chưa hoàn thành thay cho sinh viên:** chuyển LaTeX, chỉnh README/mã, tổ chức lại repository, xác minh lịch sử push trực tiếp trên GitHub, cài từ clone sạch, fit mới, DoiT và các xác nhận của GVHD/HĐ.
