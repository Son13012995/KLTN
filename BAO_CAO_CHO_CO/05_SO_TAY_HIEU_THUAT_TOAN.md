# Sổ tay hiểu thuật toán và trả lời khi báo cáo

Ngày 08/10/2026. Tài liệu này phục vụ **học cơ chế, tính tay và đối chiếu code**, bổ sung cho các ghi chú đọc nguồn 01/02 và kịch bản trình chiếu 04. Không phải một thí nghiệm mới, không thay đổi kết quả đã lưu.

Mọi ví dụ nhỏ dưới đây được tự dựng để giảng giải, không phải dữ liệu hoặc kết quả trong paper. Nguồn khái niệm nằm trong ba PDF cô gửi; cách triển khai hiện tại được chỉ tới mã cục bộ. Không nhận các thuật toán chuẩn như LDA hoặc phân cụm phổ là phát minh của dự án.

## 1. Một khung để thực sự hiểu cả ba phương pháp

Với mỗi bài, phải trả lời được: **đầu vào là gì; một mẫu dữ liệu là gì; biểu diễn trung gian là gì; thuật toán tối ưu/tìm kiếm cái gì; đầu ra là gì; chấm ra sao; mất thông tin gì?**

| Câu hỏi | Duckworth B1 | LP-Mine | Rashidi 2007 |
| --- | --- | --- | --- |
| Dữ liệu thô | Khớp cơ thể, pose robot, vị trí vật thể theo thời gian | GPS có tọa độ và timestamp | Sự kiện thiết bị/trạng thái/timestamp |
| Đơn vị chính | Một clip tư thế đã phân đoạn | Một ngày/tuần/tháng của một người | Một chuỗi sự kiện trong log, cùng các lần xuất hiện |
| Biểu diễn | QSR, interval graph, graphlet counts | Stay point, địa điểm, chuỗi ghé, vector thời gian | Chuỗi sự kiện, vị trí xuất hiện, tần suất và khoảng lặp |
| Cơ chế | Học topic/cụm từ các graphwords | Khai phá mẫu thường xuyên/closed và chú thích thời gian | FPAM tìm mẫu thường xuyên/định kỳ; HAM tổ chức; AAM thích nghi |
| Đầu ra | Phân phối topic hoặc nhóm clip; chưa tự có tên hoạt động | Mẫu ghé địa điểm; chưa tự biết “đi làm” | Mẫu thiết bị và mô hình tự động hóa; chưa tự có nhãn sinh hoạt chắc chắn |
| Đánh giá | V-measure/H/C đối chiếu nhãn sau học | Độ ổn định support giữa hai phần dữ liệu và đánh giá người dùng | Khôi phục mẫu/kịch bản, phát hiện thay đổi, đánh giá giao diện |

Không có một bảng accuracy chung cho ba bài. “Hành vi” trong ba biểu diễn không cùng mức chi tiết. Một địa điểm, một chuỗi bật đèn và một nhóm tư thế không thể mặc nhiên coi là cùng loại nhãn.

## 2. Duckworth: từ tư thế đến topic hoạt động

Đọc kèm [01 mục 9–18](01_DOC_HIEU_DUCKWORTH.md), nguồn Duckworth chương 4–5, PDF 82–125; thiết lập B1 ở PDF 140–160. Những trang này giải thích thuật toán, không thay thế đọc bối cảnh và các nhánh khác trong tài liệu 01.

### 2.1. Vì sao không phân cụm trực tiếp tọa độ?

Cùng động tác với vật thể có thể được quan sát ở vị trí, tốc độ và góc nhìn khác nhau. Quan hệ “tay gần vật thể, rồi đi xa” có thể ổn định hơn tọa độ tuyệt đối. Đổi lại, lượng tử hóa làm mất chi tiết: hai khoảng cách khác nhau có thể thành cùng nhãn; hai hoạt động khác nhau cũng có thể có quan hệ giống nhau. Đây là động cơ thiết kế, không phải đảm bảo bất biến mọi góc nhìn.

Pipeline B1 hiện tại:

```text
Skeleton + robot pose + object centroids
  -> làm mượt, đổi hệ tọa độ
  -> QDC/QTC trong bản đồ và TPCC trong hệ camera
  -> các đoạn quan hệ liên tục và đồ thị quan hệ thời gian
  -> graphlets, mã cấu trúc, histogram mỗi clip
  -> giữ từ xuất hiện ở ít nhất 6 clip
  -> Gibbs LDA trên số đếm nguyên
  -> topic probabilities -> gán nhóm -> đọc nhãn để chấm
```

Code: `load_clip`, `filter_camera`, `camera_to_map` trong [observations.py](../duckworth_reproduction/src/duckworth/observations.py); `extract_clip` trong [features.py](../duckworth_reproduction/src/duckworth/features.py). Bộ tri giác từ RGB-D không được huấn luyện lại trong pipeline này: đầu vào là tư thế/pose đã công bố.

### 2.2. QDC, QTC và TPCC khác nhau thế nào?

| Quan hệ | Câu hỏi nó trả lời | Ví dụ và thông tin bị mất |
| --- | --- | --- |
| QDC | Hai thực thể cách nhau ở mức nào? | Với cấu hình B1, 0,18 m là Touch; 0,35 m là Near; 0,80 m là Away. Các khoảng cách trong cùng một vùng không còn phân biệt. |
| QTC | Quan hệ chuyển động giữa hai thời điểm là tiến gần, ra xa hay gần như không đổi? | Khoảng cách giảm đủ lớn cho quan hệ tiến gần; dấu trong cặp phụ thuộc thứ tự hai thực thể. “0” không nhất thiết là đứng yên, có thể chuyển động mà vẫn giữ khoảng cách. |
| TPCC | Một khớp nằm ở vùng nào so với hệ tham chiếu do hai điểm khác tạo ra? | Dùng đầu và thân làm tham chiếu, biểu diễn vị trí tương đối của tay/vai/đầu gối theo cấu hình mã nguồn. Không phải tọa độ 3D liên tục hay bất biến tuyệt đối theo góc nhìn. |

Cấu hình thật ở [author_2017.json](../duckworth_reproduction/configs/author_2017.json): median pose 11, median QSR 5; QDC có ngưỡng 0,25/0,5/1,0/10,0; QTC quantisation 0,1; graphlet `min_rows=1`, `max_rows=2`, `max_eps=4`. Không tự đổi các tên tham số này thành giới hạn đường đi của bản in: dự án kiểm tra tham số có hiệu lực tại nơi gọi QSRLib. Ghi chú 01 nêu rõ khác biệt giữa bản in và mã công khai.

### 2.3. Interval, đồ thị và graphlet

Ví dụ một hàng QSR có giá trị `Near, Near, Touch, Touch, Away`: nén thành `Near:[0,1]`, `Touch:[2,3]`, `Away:[4,4]`. Một hàng khác có interval `Touch:[1,3]` thì quan hệ thời gian của nó với hàng đầu có thể chồng lấn. Allen mô tả các quan hệ như trước, tiếp giáp, chồng lấn, chứa nhau; đồ thị của nguồn có quy tắc chọn cạnh riêng, không thêm mọi cặp interval tùy ý.

Graphlet là một cấu trúc nhỏ trích từ đồ thị quan hệ. Hai cấu trúc tương ứng tạo cùng từ mã theo cơ chế mã hóa của thư viện. **Mã hash không phải tên hoạt động.** Đếm số lần từng từ mã xuất hiện tạo histogram clip.

Ví dụ từ vựng `[g1,g2,g3]`, ba clip có vector `[2,0,1]`, `[1,0,2]`, `[0,3,0]`. Hai clip đầu cùng dùng g1/g3 theo tỷ lệ khác nhau; clip cuối dùng g2. Đây mới là dữ liệu đưa vào bộ học, không phải nhãn đúng sai.

Các graphlet giữ quan hệ cục bộ, nhưng việc gom vào histogram làm mất thứ tự toàn cục giữa các lần xuất hiện. Vì vậy **V7 không giải quyết được mất thứ tự chỉ bằng thay bộ phân cụm**. Muốn nghiên cứu thứ tự phải thay biểu diễn hoặc mô hình thời gian; V4/V5 là những thử nghiệm theo hướng đó nhưng chưa xác nhận lợi ích.

Code thư viện nằm trong `duckworth_reproduction/vendor/qsrlib/`; code giảng giải nhỏ ở [demo_thesis.py](../demonstrations/duckworth/demo_thesis.py) không thay thế QSRLib và không được dùng để tính điểm B1.

### 2.4. Đừng nhầm k-means, LSA và LDA là ba bước nối tiếp

| Bộ học | Cơ chế | Điểm cần phân biệt |
| --- | --- | --- |
| k-means | Gán vector vào tâm gần nhất, rồi cập nhật tâm để giảm tổng khoảng cách bình phương trong cụm | Gán cứng; không phải thuật toán tạo graphword codebook trong pipeline này |
| LSA | TF-IDF rồi xấp xỉ hạng thấp bằng SVD: `X ≈ U Σ V^T` | Vector có thể âm, không phải xác suất. Mã nguồn được tái lập gán bằng signed `argmax(U)`, không mặc nhiên thêm k-means |
| LDA | Mỗi clip là hỗn hợp topic; mỗi topic là phân phối graphwords; suy luận các biến topic ẩn | Latent Dirichlet Allocation, không phải Linear Discriminant Analysis; dùng số đếm nguyên trong baseline |

LSA và V7 dùng `log(1+count)*log(N/df)` theo mã công khai. **LDA nguồn không học trên ma trận TF-IDF này.** Xem `source_tfidf`, `fit_lsa`, `score_clusters` trong [learning.py](../duckworth_reproduction/src/duckworth/learning.py).

### 2.5. LDA thực sự học cái gì?

Gọi `C[d,w]` là số lần graphword w xuất hiện ở clip d; `K` là số topic, `W` là số loại graphword.

- `theta[d,k] = P(topic k | clip d)`: mỗi hàng cộng thành 1.
- `phi[k,w] = P(graphword w | topic k)`: mỗi hàng cộng thành 1.
- `z_i`: topic ẩn của một lần xuất hiện graphword, không phải nhãn hoạt động thật.
- Prior Dirichlet `alpha` làm trơn phân phối topic trong clip; `eta` làm trơn phân phối từ trong topic.

Mô hình sinh chọn phân phối topic cho mỗi clip và phân phối từ cho mỗi topic; với mỗi token, chọn topic rồi chọn từ theo topic. Khi học, từ và clip đã biết, topic chưa biết. Gibbs sampling lần lượt cập nhật topic của từng token, dựa trên những gán hiện tại của các token khác.

Với prior đối xứng, sau khi tạm bỏ token i khỏi các bộ đếm:

```text
P(z_i = k | các gán còn lại, dữ liệu)
  tỷ lệ với (n_dk + alpha) * (n_kw + eta) / (n_k + W * eta)
```

`n_dk`: số token còn lại của clip d đang thuộc topic k; `n_kw`: số token từ w thuộc topic k; `n_k`: tổng token thuộc topic k. Chuẩn hóa các giá trị qua K topic rồi lấy mẫu. Mẫu số theo tổng token của clip là chung cho mọi k nên đã bỏ khỏi biểu thức tỷ lệ.

**Ví dụ tính một lần cập nhật, không phải cấu hình benchmark:** K=2, W=3, alpha=0,5, eta=0,1; `n_d=(3,1)`, số đếm từ đang xét theo topic `(2,1)`, tổng token topic `(10,10)`. Trọng số là `3,5*2,1/10,3` và `1,5*1,1/10,3`. Sau chuẩn hóa được khoảng **(0,8167; 0,1833)**. Topic 1 có khả năng được lấy mẫu cao hơn vì vừa phổ biến trong clip vừa giải thích từ đang xét tốt hơn; không phải vì biết nhãn thật của clip.

Sau suy luận, cách làm trơn bằng bộ đếm có dạng:

```text
theta[d,k] = (n_dk + alpha) / (N_d + K*alpha)
phi[k,w]   = (n_kw + eta) / (n_k + W*eta)
```

Baseline hiện tại gọi thư viện `lda.LDA`, không dùng hàm Gibbs viết tay trong demo. Hàm `fit_lda` ở [run_lda_control.py](../duckworth_reproduction/run_lda_control.py) lọc từ, kiểm tra count nguyên, fit model rồi trả `document_topics`, `topic_words`, `assignments`, `accepted`.

**Tham số thực nghiệm thật:** [lda_control.json](../duckworth_reproduction/configs/lda_control.json): K=11, alpha=0,5, eta=0,03, 1.000 vòng, seed nguồn=1, `df>=6`, nhận clip khi `max(theta)>0,3`. Ví dụ trên dùng K=2/eta=0,1 chỉ để tính tay.

Topic chưa có tên “rửa cốc”. Có thể xem các graphword nổi bật, clip đại diện và đối chiếu nhãn sau khi học để diễn giải. Không đưa nhãn vào bước học rồi gọi đó là không giám sát.

## 3. LP-Mine: từ GPS đến mẫu chuỗi có thời gian

Đọc kèm [02 mục 2](02_DOC_HIEU_LP_MINE_VA_RASHIDI.md); PDF LP-Mine trang 4–8 cho biểu diễn, thuật toán và cách chấm.

### 3.1. Ba cấp dữ liệu phải phân biệt

```text
Điểm GPS (tọa độ, timestamp)
  -> stay point (tọa độ đại diện, giờ đến, giờ rời)
  -> cụm stay point = mã địa điểm
  -> mỗi ngày là chuỗi mã địa điểm và giờ/thời lượng ghé
  -> mẫu thường xuyên/closed
  -> khoảng giờ và thời lượng của mẫu
```

Một nghìn GPS gần cùng tòa nhà chưa phải một nghìn lần lặp thói quen. Stay detection nén một lần ở đủ lâu thành một lần ghé. OPTICS gom các lần ghé gần nhau trong không gian thành một địa điểm. OPTICS làm việc với cấu trúc mật độ và thứ tự reachability, không yêu cầu chọn trước K như k-means; cách rút cụm và tham số vẫn cần khai báo. Không nhận “không cần K” thành “không cần tham số”.

Nguồn dùng khoảng 200 m, hơn 30 phút cho stay point; bước gom cụm dùng khoảng 150 m và 4 điểm. Code ở `detect_stay_points`, `detect_stay_points_vectorized`, `cluster_stay_points` trong [geolife.py](../lp_mine_reproduction/src/lpmine/geolife.py). [preprocessing.py](../lp_mine_reproduction/src/lpmine/preprocessing.py) ghi rõ quy ước timestamp, ngày quan sát rỗng và cache. Ngày mất quan sát không mặc nhiên là một ngày chắc chắn không có hoạt động.

### 3.2. Support, subsequence, closed và maximal

Ví dụ tự dựng: `H=nhà`, `W=công ty`, `S=siêu thị`, `P=công viên`.

```text
D1: H W S
D2: H W
D3: H P W S
D4: H W
```

Support của mẫu là **số ngày chứa ít nhất một lần mẫu / số ngày được xét**. H→W có 4/4=1; W→S có 2/4=0,5. Ngày D3 khớp H→W dù có P chen giữa. Nếu một ngày ghé W nhiều lần, nó vẫn đóng góp một ngày, không được cộng nhiều lần vào support.

- `Closed`: không có mẫu dài hơn chứa nó với **cùng support**. H không closed vì H→W có cùng support 1. W→S không closed vì H→W→S cùng support 0,5.
- Với ngưỡng 0,5, H→W là closed nhưng không maximal, vì H→W→S vẫn frequent. Đây là cách phân biệt hai thuật ngữ bằng ví dụ cụ thể.

Nguồn gọi CLOSET+ cho mẫu tập mục và CloSpan cho mẫu chuỗi. Code dự án là **prefix-projected miner cho chuỗi singleton rồi lọc closure**, không được giới thiệu như nguyên mã CloSpan của tác giả. Trong [mining.py](../lp_mine_reproduction/src/lpmine/mining.py), đọc `is_subsequence`, `support_count`, `mine_frequent_sequences`, `closed_patterns`.

Với prefix H, cơ sở chiếu còn các hậu tố `W S`, `W`, `P W S`, `W`. W có mặt ở cả bốn nên mở rộng H→W; sau đó S chỉ còn ở hai. Lưu vị trí khớp sớm nhất đủ cho câu hỏi **có tồn tại chuỗi con hay không**, vì để lại hậu tố dài nhất. Nhưng nó không đủ để chọn thời gian tốt nhất khi có nhiều cách khớp: bước temporal cần xét các embeddings liên quan.

Lọc closed trên bộ mẫu đã cắt độ dài chỉ chứng minh closed trong bộ bị giới hạn ấy. Không được bỏ giới hạn này khi báo kết quả. Phần reference có kiểm tra miner với liệt kê độc lập; xem [REPRODUCTION_AUDIT.md](../lp_mine_reproduction/REPRODUCTION_AUDIT.md).

### 3.3. Temporal annotation không phải thêm timestamp cho đẹp

Một cách khớp mẫu gồm d địa điểm tạo vector `2d` chiều: giờ đến và thời lượng của từng lần ghé. Ví dụ hai nơi: `[540,30,1020,60]` phút, nghĩa là đến nơi đầu lúc 09:00, ở 30 phút; đến nơi sau lúc 17:00, ở 60 phút.

Tìm hộp `[lower,upper]` sao cho đủ số ngày có ít nhất một embedding nằm trong hộp, đồng thời tổng độ dài các cạnh nhỏ. Mục tiêu ở đây là **tổng độ rộng**, không phải tích thể tích hình học. Nhiều embedding của cùng một ngày không được làm tăng số ngày đáp ứng.

[temporal.py](../lp_mine_reproduction/src/lpmine/temporal.py) có `embeddings`, `temporal_vectors`, `fit_minimum_box`. Code này là bộ giải tham chiếu cho mục tiêu đã khai báo; nguồn dùng coreset xấp xỉ. Chứng nhận MILP tối ưu không chứng minh đã tái lập đúng coreset, hay hộp tối ưu trên dữ liệu học sẽ tổng quát tốt nhất.

### 3.4. Chấm LP-Mine và nói đúng mức đã thực nghiệm

```text
predictability = 1 - abs(s_train - s_test) / max(s_train, s_test)
```

Ví dụ support 0,5 và 0,4 cho predictability 0,8. Nó nói hai tỷ lệ gần nhau, không phải dự đoán đúng hoạt động của 80% người. Nguồn dùng ngày lẻ/chẵn; các quy ước chia ngày và timezone trong dự án được khai báo, chưa khôi phục chắc chắn thiết lập năm 2009.

Tại support 0,1, pilot có 39 người sinh 164 mẫu: symbolic 0,74191 nhưng temporal 0,25407. Không chọn số symbolic gần 0,73 của nguồn để tuyên bố tái lập. Thử lọc mẫu bằng CV cũng không vượt đối chứng top-support cùng số mẫu. Kết luận thực nghiệm chi tiết ở [LP RESULTS](../lp_mine_reproduction/RESULTS.md), không phải chứng minh paper sai hoặc LP-Mine kém Duckworth trên một nhiệm vụ chung.

## 4. Rashidi: FPAM, HAM và AAM có ba nhiệm vụ khác nhau

Đọc kèm [02 mục 3](02_DOC_HIEU_LP_MINE_VA_RASHIDI.md); PDF Rashidi 27–50 cho FPAM/HAM, 89–96 cho AAM, 125–139 cho thực nghiệm.

### 4.1. Theo dõi FPAM bằng một chuỗi nhỏ

Sự kiện là `(device, state, timestamp)`. Ví dụ `cửa mở -> đèn hành lang ON -> đèn bếp ON`, lặp ở những vị trí khác nhau trong log.

1. Quét cửa sổ hai sự kiện liền kề; mỗi cặp lưu số lần và vị trí/timestamp xuất hiện.
2. Đánh giá tính thường xuyên và các khoảng lặp; giữ ứng viên theo tiêu chí nguồn.
3. Từ các vị trí đã lưu, thử mở rộng trái/phải để tìm chuỗi dài hơn; không cần quét lại toàn log cho mọi ứng viên theo cách ngây thơ.
4. Tiếp tục đến khi không có mở rộng phù hợp; xử lý các mẫu nằm trong mẫu dài theo quy tắc nguồn.
5. Tách trigger khỏi phần có thể tự động điều khiển, chuyển mẫu và thống kê thời gian sang HAM.

Khác LP-Mine: bước cặp khởi đầu của FPAM dùng sự kiện liền kề. Không tự nhận thuật toán chịu được mọi sự kiện xen giữa. Một cảm biến phát xung chen vào có thể làm đổi các cặp quan sát được; luận văn có ghi nhận vấn đề này trong thử nghiệm thật.

### 4.2. Frequent và periodic khác nhau

Một điểm tần suất theo nguồn có dạng:

```text
score(a) = length(a) * occurrence_count(a) / observed_hours
```

Ví dụ mẫu dài 2, xuất hiện 4 lần trong 8 giờ cho điểm 1. Còn phải xét ngưỡng C và điều kiện cutoff/tần suất trung bình trong nguồn; không thấy điểm 1 rồi tự kết luận mẫu được giữ. Điểm này không phải xác suất và không phải support theo ngày như LP-Mine.

Chu kỳ xét khoảng cách giữa hai lần xuất hiện **toàn mẫu**. Ví dụ mốc bắt đầu 8; 32,1; 55,9; 80 giờ cho khoảng lặp 24,1; 23,8; 24,1 giờ, gần chu kỳ 24 giờ trong dung sai một giờ. Khoảng lặp đó khác thời lượng vài phút giữa các sự kiện bên trong mẫu.

Mẫu nhiều lần nhưng lặp bất quy tắc có thể frequent mà không periodic; mẫu hằng tuần có thể periodic dù không xuất hiện nhiều. FPAM còn quản lý chu kỳ ứng viên/đã củng cố, không chỉ lấy trung bình ba khoảng lặp.

**Giới hạn đặc tả:** bản in có mâu thuẫn giữa lời văn và công thức về kết hợp điều kiện frequent, hướng tỷ lệ actual/expected của chu kỳ, và mở rộng trái/phải trong mã giả. Tài liệu 02 chỉ rõ trang. Muốn cài baseline phải ghi nhận cách giải quyết, không tự sửa rồi coi là đã thực hiện chính xác paper.

### 4.3. Sau FPAM là gì?

| Thành phần | Đầu vào và cách xử lý | Cần giải thích được |
| --- | --- | --- |
| HAM | Nhận mẫu FPAM; tổ chức theo ngày trong tuần, khoảng giờ, hoạt động và sự kiện; giữ chuyển tiếp/thống kê thời gian | Không khai phá lại từ GPS hoặc pose; nguồn đã có mô hình nhiều phân bố thời gian |
| AAM, cấu trúc giữ nguyên | Theo dõi mẫu đã chọn, tìm các lần xuất hiện bằng máy trạng thái, kiểm tra đổi giờ/thời lượng/chu kỳ/trigger | “Bật đèn rồi tắt” 2 phút thành 1 phút là đổi thời lượng, không phải đổi cấu trúc |
| AAM, cấu trúc thay đổi | Tìm chuỗi ứng viên quanh thời gian mẫu cũ, đối chiếu và đề xuất thay đổi | Thêm sự kiện quạt ON có thể đổi cấu trúc; chưa chắc là cùng thói quen nếu chưa xét ngữ cảnh |
| CASA-U/phản hồi | Người dùng xem, đánh giá và chấp nhận/từ chối tự động hóa | Toàn hệ có phản hồi, không thể gọi toàn bộ là thuần không giám sát |

Vì HAM/AAM đã có mô hình thời gian và thích nghi, “thêm Gaussian” hoặc “thêm phát hiện thay đổi” chưa tự trở thành đóng góp mới.

### 4.4. Mức code hiện tại phải nói thẳng

[pattern_concepts.py](../demonstrations/pattern_concepts.py) chỉ minh họa support của LP-Mine và khoảng lặp có dung sai của Rashidi. Nó không có vòng mở rộng FPAM, quản lý chu kỳ củng cố, HAM hoặc AAM. **Không có file FPAM đầy đủ để trình diễn trong dự án hiện tại.**

Nguồn có dữ liệu SAG sinh một tháng và kịch bản phòng lab WSU. Chưa lấy được đúng realization/log đó. Tự sinh chuỗi hoặc dùng bộ CASAS khác có thể là thử nghiệm mới, không đáp ứng yêu cầu tái lập cùng dữ liệu nguồn. Đây là việc còn thiếu, không được thay bằng code DVSM/AL của tài liệu khác.

## 5. Cải tiến Duckworth V7: thay đúng bộ phận nào?

Đọc [MANIFOLD_EXTENSION.md](../duckworth_reproduction/MANIFOLD_EXTENSION.md) để thấy cả V6 thất bại và quyết định chuyển sang V7. Không kể V7 như giả thuyết đầu tiên chưa từng xem dữ liệu.

### 5.1. So sánh hai nhánh

```text
                   Cùng raw -> QSR -> graphlets -> counts, df>=6
                                             |
                         +-------------------+------------------+
                         |                                      |
                LDA trên count nguyên                 log-TF/log-IDF
                         |                                      |
                  theta và argmax                     L2 từng clip
                         |                                      |
                phân nhóm baseline                    kNN affinity graph
                                                                |
                                                      spectral + cluster_qr
                                                                |
                                                        phân nhóm V7
```

V7 không cần chạy LDA rồi đưa topic vào bộ học mới. Nhánh phối hợp word/topic graph là V6, không phải primary V7. Baseline vẫn được giữ nguyên để đối chứng. Cải tiến nằm ở cách dùng quan hệ giữa các clip trong bước phân nhóm, không ở cảm biến hay số dữ liệu.

### 5.2. Từ count sang trọng số và khoảng cách

```text
df[w]  = số clip có count[d,w] > 0
X[d,w] = log(1 + count[d,w]) * log(N / df[w])
u[d]   = X[d] / ||X[d]||_2
distance(i,j) = ||u[i] - u[j]||_2
```

Log-TF giảm ảnh hưởng của từ bị lặp nhiều; IDF giảm ảnh hưởng của từ có mặt ở nhiều clip. Một từ xuất hiện ở mọi clip có IDF=log(1)=0. L2 loại hệ số độ lớn chung của vector sau weighting, giúp so cấu hình tương đối. Vì log-TF là phi tuyến, **không nói L2 sau log-TF làm biểu diễn hoàn toàn bất biến với việc nhân đôi mọi count**.

Đây là TF-IDF theo mã nguồn đã có, không phải sáng kiến mới. Tham chiếu `source_tfidf` trong [learning.py](../duckworth_reproduction/src/duckworth/learning.py); `word_graph` trong [manifold/model.py](../duckworth_reproduction/manifold/model.py).

### 5.3. Dựng đồ thị k láng giềng

Với N=493, dùng `k=ceil(sqrt(N))=23`. Mỗi clip là một đỉnh. Có cạnh nếu i chọn j **hoặc** j chọn i trong k láng giềng gần nhất: đó là union kNN, không phải mutual kNN. `sigma_i` là khoảng cách từ i tới láng giềng thứ k.

```text
W[i,j] = exp(-distance(i,j)^2 / (sigma_i*sigma_j)) nếu có cạnh
W[i,j] = 0 nếu không có cạnh; W[i,i] = 0
```

Ví dụ minh họa riêng cho kernel: hai vector đơn vị `(1; 0)` và `(0,8; 0,6)` có khoảng cách bình phương 0,4. Nếu hai bandwidth đều bằng 1 thì trọng số trước chuẩn hóa là `exp(-0,4) ≈ 0,6703`. Khoảng cách lớn hơn so với thang cục bộ cho cạnh yếu hơn. Đây không phải một đồ thị benchmark hai đỉnh.

Code `local_graph` xử lý bandwidth 0 bằng trung vị các bandwidth dương, hoặc 1 khi không có giá trị dương; sau đó chuẩn hóa **tổng khối lượng cạnh bằng N**, không ép mọi đỉnh có cùng bậc. Cấu trúc tổng thể vẫn phụ thuộc cách chọn k và metric. K=11 nhóm được giữ từ nguồn, không tự khám phá số hoạt động.

### 5.4. Phân cụm phổ làm gì?

Gọi `D[i,i] = sum_j W[i,j]`. Laplacian chuẩn hóa có dạng `L = I - D^(-1/2) W D^(-1/2)`. Trực giác: tìm tọa độ phổ mà các đỉnh nối mạnh không thay đổi tùy tiện, qua đó làm lộ cấu trúc nhóm trên đồ thị. Đây không phải lời chứng minh rằng dữ liệu chắc chắn có 11 nhóm ngữ nghĩa đúng.

`cluster_graph` gọi `sklearn.cluster.SpectralClustering` với affinity có sẵn, 11 thành phần/nhóm, ARPACK và **`assign_labels="cluster_qr"`**. Không mô tả nhánh đang chạy là “eigenvectors rồi k-means” vì mã hiện tại dùng phép gán cluster_qr. Thư viện thực hiện thuật toán lõi; dự án xây biểu diễn/đồ thị, đối chứng và kiểm chứng trên nguồn.

Ma trận khoảng cách và affinity ở đây là dense N×N, nên bộ nhớ tăng theo N². Điểm tốt trên 493 clip không đủ để nói đã sẵn sàng xử lý luồng robot nhiều tháng. V7 cũng không còn trực tiếp cung cấp hỗn hợp topic theo nghĩa xác suất như LDA.

### 5.5. “LDA đồng thuận” trong bảng là gì?

Đây là **đối chứng bổ sung của dự án**, không phải con số nguyên bản của luận án. Trong mỗi nhóm mười seed:

1. Fit mười LDA với cùng dữ liệu và siêu tham số.
2. So độ đồng thuận giữa các phân hoạch bằng ARI giữa các lần chạy, không dùng nhãn hoạt động; chọn lần chạy trung tâm làm tham chiếu.
3. Căn hoán vị topic bằng Hungarian trên cosine của phân phối topic-word. Topic số 0 ở hai lần chạy không mặc nhiên cùng ý nghĩa.
4. Trung bình có trọng số các theta đã căn rồi argmax. Trọng số lấy từ đồng thuận giữa các run, có chặn dưới, không lấy từ V-measure đối với nhãn thật.

Hàm `consensus` ở [extension/learning.py](../duckworth_reproduction/extension/learning.py). Nếu lấy trung bình topic trước khi căn, việc hoán đổi tên topic có thể làm mất cấu trúc thật. V7 được so với đối chứng ổn định này và cả trung bình 40 fit LDA đơn lẻ, không chỉ chọn một seed LDA kém.

## 6. Hiểu phép kiểm chứng trước khi đọc con số

### 6.1. V-measure đo điều gì?

Gọi Y là nhãn tham chiếu, Z là phân hoạch học được. Homogeneity cao khi mỗi cụm ít trộn nhiều lớp; completeness cao khi các clip cùng lớp ít bị chia sang nhiều cụm.

```text
h = 1 - H(Y|Z)/H(Y)
c = 1 - H(Z|Y)/H(Z)
V = 2*h*c/(h+c)
```

Đây là dạng công thức khi các mẫu số có nghĩa; trường hợp suy biến được thư viện xử lý. Chia mỗi clip thành một cụm riêng có thể cho homogeneity cao nhưng completeness thấp. Cho tất cả vào một cụm có thể cho completeness cao nhưng homogeneity thấp.

Nhãn `[A,A,B,B]` và cluster `[1,1,0,0]` có V=1 dù tên khác nhau hoàn toàn. Vì vậy V=0,69794 **không phải accuracy 69,794%**, và không cần dùng nhãn thật để đặt tên cluster khi fit.

### 6.2. Hai câu hỏi, hai bảng chấm

| Câu hỏi | Điều kiện | Kết quả |
| --- | --- | --- |
| Có tái lập gần nguồn không? | LDA seed 1, fit 493 clip; chấm clip có max(theta)>0,3 | Nguồn V=0,63/487 clip; dự án V=0,62185/486 clip |
| Cải tiến có tốt hơn trên cùng mẫu không? | Mọi phương pháp chấm đủ cùng 493 clip, không từ chối clip riêng từng phương pháp | LDA 40 fit trung bình 0,62015; LDA đồng thuận trung bình 0,62514; V7 0,69794 |

Không lấy trực tiếp `0,69794 - 0,62185` làm mức tăng trong thiết kế so sánh này: cách nhận clip khác nhau. Tăng so với đối chứng đồng thuận đã khai báo là **0,07280 V** trên cùng cohort đầy đủ.

Đọc [reproduction_review.json](../duckworth_reproduction/outputs/lda_control/reproduction_review.json) và [V7 results.json](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/results.json). Dung sai để nhận tái lập gần đúng là tiêu chí kỹ thuật do dự án khai báo, không phải khoảng tin cậy do tác giả công bố. Sai khác từ vựng và nhánh LSA chưa qua coverage vẫn phải giữ trong kết luận.

### 6.3. Bốn nhóm seed và khoảng tin cậy nói được gì?

Nguồn dùng bốn nhóm 10 seed: 120–129, 130–139, 140–149, 150–159. Chênh V7 với bốn consensus lần lượt khoảng 0,06065; 0,09755; 0,05746; 0,07554. Trung bình 0,07280; khoảng tin cậy t ghép cặp 95% **[0,04371; 0,10190]**. Audit còn kiểm tra bootstrap có điều kiện.

Cả bốn vẫn dùng cùng corpus. V7 cho cùng phân hoạch qua các seed phổ trong thử nghiệm này. Khoảng đó phản ánh biến thiên đối chứng theo khởi tạo trên dữ liệu đang xét, **không phải khoảng dự báo cho người hay ngôi nhà mới**. Cấu hình V7 được chọn sau khi đã xem đối chứng V6 trên corpus này; seed mới không xóa được ảnh hưởng của lựa chọn mô hình theo dữ liệu.

### 6.4. Đối chứng cần giữ và giới hạn đóng góp

- **Đồ thị tráo chỉ số clip:** phá quan hệ giữa phân hoạch và danh tính clip dùng để chấm; mean V khoảng 0,04399. Với tráo đồng thời hàng/cột, đồ thị vẫn đẳng cấu: không được nói đã phá topology. Đây là đối chứng về sự tương ứng với clip/nhãn, không phải chứng minh cơ chế nhân quả của đồ thị.
- **Bandwidth toàn cục:** dùng cùng hỗ trợ cạnh nhưng một thang chung, V=0,70489, cao hơn primary. Không được kết luận local scaling là thành phần tạo ra lợi ích hay tối ưu.
- **Các nhánh V1–V6 thất bại:** giữ nguyên để công khai quá trình, không đổi tiêu chí sau khi xem điểm.
- **Nhãn chỉ dùng sau fit:** điều này đúng cho quá trình học, nhưng thiết kế vẫn có K=11, clip phân đoạn sẵn và phản hồi từ kết quả phát triển. Không gọi toàn hệ tự học không có giả định.

Đóng góp có thể bảo vệ ở mức: **một thay đổi bộ phân nhóm trên biểu diễn của nguồn, được kiểm chứng trên cùng benchmark và có đối chứng**. Chưa có căn cứ nhận đã phát minh một thuật toán phổ mới hoặc đủ tính mới cho mọi tiêu chuẩn công bố; cần cô đánh giá mức đóng góp phù hợp với khóa luận.

## 7. Mở code và bằng chứng theo câu hỏi của cô

| Cô hỏi | Mở gì và giải thích chỗ nào? |
| --- | --- |
| “Một clip đi qua hệ thế nào?” | `extract_clip` trong [features.py](../duckworth_reproduction/src/duckworth/features.py), sau đó `fit_lda` trong [run_lda_control.py](../duckworth_reproduction/run_lda_control.py) |
| “Đoạn nào dùng nhãn?” | Cuối `main` của run_lda_control và [run_manifold_confirmation.py](../duckworth_reproduction/run_manifold_confirmation.py): labels được đọc để chấm sau fit/lưu phân hoạch |
| “Em đổi chính xác thuật toán nào?” | `source_tfidf`, rồi `word_graph`, `local_graph`, `cluster_graph` trong [manifold/model.py](../duckworth_reproduction/manifold/model.py); chỉ rõ nhánh LDA không còn nằm trong primary V7 |
| “Em đã chạy hay chỉ có bảng?” | [fresh_replay/results.json](../_audit/fresh_replay/results.json) và `new_fits.npz`; lệnh fit mới trong 03 mục 5 |
| “Tại sao tin con số?” | [V7 independent_audit.json](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/independent_audit.json), [script audit](../duckworth_reproduction/scripts/audit_manifold_confirmation.py), kế hoạch và hash |
| “Cluster có ý nghĩa gì?” | [inspectable_patterns.json](../duckworth_reproduction/outputs/graphlet_manifold_confirmation_v7/inspectable_patterns.json): graphword/clip đại diện, không tự đặt tên ngữ nghĩa từ hash |
| “LP-Mine đã làm tới đâu?” | `mine_frequent_sequences`, `closed_patterns`, `fit_minimum_box`, rồi [LP REPRODUCTION_AUDIT](../lp_mine_reproduction/REPRODUCTION_AUDIT.md) để phân biệt reference với tái lập nguồn |
| “FPAM của em ở đâu?” | Nói chưa có baseline đầy đủ; mở [demo khái niệm](../demonstrations/pattern_concepts.py), không dùng nó thay câu trả lời |

Demo nhỏ giúp giải thích thuật toán; verify-only kiểm tra artifact có sẵn; replay học lại từ feature cache; trích lại toàn bộ raw là việc khác. Bốn mức này không được gọi chung là “chạy lại toàn bộ paper”. Các lệnh an toàn, thư mục làm việc và đầu ra được tập trung trong [03 mục 5](03_HUONG_DAN_CODE_VA_BANG_CHUNG.md).

## 8. Tự kiểm tra trước khi báo cáo

Che phần đáp án; nói hoặc viết câu trả lời, rồi mở code để kiểm tra. Đây là bài tự luyện, không phải một chứng chỉ hiểu bài.

| Câu hỏi | Ý chính phải trả lời được |
| --- | --- |
| 1. QDC khác QTC ở đâu? | Khoảng cách tại một thời điểm so với quan hệ chuyển động qua thời điểm; cùng Near chưa chắc cùng hướng |
| 2. Vì sao graphlet không phải nhãn hoạt động? | Là cấu trúc quan hệ cục bộ; nhiều graphword kết hợp trong một clip, tên topic diễn giải sau học |
| 3. Histogram còn giữ thời gian không? | Có thông tin quan hệ trong từng graphlet, mất thứ tự toàn cục của các lần xuất hiện |
| 4. Hãy tính một bước Gibbs trong ví dụ 2.5 | Bỏ token khỏi count; tính hai trọng số; chuẩn hóa ra khoảng 0,8167 và 0,1833 |
| 5. Có TF-IDF trước LDA benchmark không? | Không. LDA dùng count nguyên; LSA/V7 dùng weighting |
| 6. Một ngày chứa H→W ba lần thì support tăng mấy đơn vị? | Một ngày, không phải ba |
| 7. H→W trong ví dụ có closed không, maximal không? | Closed; không maximal ở ngưỡng 0,5 |
| 8. Vì sao một embedding sớm nhất chưa đủ cho phần thời gian? | Các cách khớp có giờ đến/thời lượng khác nhau; phải kiểm tra liệu có cách khớp thỏa hộp |
| 9. FPAM khác phép đếm chuỗi đơn giản ở đâu? | Lưu vị trí để mở rộng, tiêu chí frequent/periodic, quản lý chu kỳ và xử lý trigger |
| 10. HAM và AAM làm gì? | HAM tổ chức mẫu và ngữ cảnh; AAM theo dõi thay đổi mẫu; có phản hồi ngoài khối không giám sát |
| 11. V7 thay phần nào, không thay phần nào? | Thay learner cuối; giữ corpus, graphlets và bank từ; không tự khắc phục segmentation, pose hay mất thứ tự |
| 12. Union kNN khác mutual kNN thế nào? | Một phía chọn là đủ so với cả hai phía cùng chọn |
| 13. Có bước k-means ở cuối V7 hiện tại không? | Không; dùng cluster_qr trong SpectralClustering |
| 14. Vì sao cần căn topic trước consensus? | Topic ID có thể hoán vị; căn bằng nội dung topic-word, không dùng nhãn lớp |
| 15. V=0,69794 có phải nhận dạng đúng 69,794% không? | Không; là mức phù hợp hai phân hoạch theo H/C |
| 16. Tại sao 486 và 493 không mâu thuẫn? | Một bảng theo ngưỡng posterior; một bảng so sánh đủ cùng cohort |
| 17. Local scaling có được chứng minh cần thiết không? | Không; ablation toàn cục cao hơn |
| 18. Thử seed mới có phải test chưa nhìn thấy không? | Không; corpus vẫn đã dùng khi phát triển |
| 19. Căn cứ chọn Duckworth có phải chỉ vì robot? | Còn dữ liệu gốc kiểm tra được, mã tham chiếu, mốc chấm và khả năng cô lập cải tiến; không có xếp hạng accuracy chung |
| 20. Có được nói đã thực nghiệm đầy đủ cả ba không? | Chưa; Rashidi còn thiếu FPAM/HAM/AAM, LP-Mine chưa qua điều kiện tái lập nguồn |

Một bài tập cuối: tự viết lại ba pipeline trên giấy, tính support/closed của bốn ngày ở mục 3, cập nhật Gibbs ở mục 2, giải thích W/L ở mục 5, rồi chỉ đúng file kết quả cho hai câu hỏi ở mục 6. Chỗ nào chưa giải thích được thì quay lại nguồn và hàm tương ứng trước khi tập nói theo slide.
