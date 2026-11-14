# Code để trả lời câu hỏi phương pháp

Đây là **code mới phục vụ giảng giải luận án Duckworth (2017)**, không phải mã gốc của tác giả. Các kết quả A1–D1 trên slide được chép từ luận án, không do code này tạo ra. Không dùng ví dụ hai quan sát để báo cáo hiệu năng.

## Chạy nhanh

Mở thư mục `D:\KLTN\src/demos\duckworth`, chạy:

```powershell
python demo_thesis.py --section all
python test_demo.py
```

Yêu cầu Python 3 và NumPy. Nếu Python cá nhân chưa có NumPy, cài bằng `python -m pip install numpy`. Trên máy hiện tại, có thể dùng runtime đã kiểm tra sẵn, không cần cài thêm:

```powershell
& 'D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe' 'D:\KLTN\src/demos\duckworth\demo_thesis.py' --section all
& 'D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe' 'D:\KLTN\src/demos\duckworth\test_demo.py'
```

Code không đọc dữ liệu cá nhân, không tải mạng, chỉ ghi đè các kết quả minh họa trong `src/demos/duckworth/outputs/`. Đường dẫn output không phụ thuộc thư mục đang đứng.

Dùng tên hàm và tên output để tra cứu, không dùng số slide của bộ cũ. Code minh họa được giữ nguyên; các nghiên cứu B1 thực tế nằm trong `research/2026-09-07_duckworth-reproduction`.

## Khi cô hỏi, mở phần nào?

| Câu hỏi | Lệnh (sau `python demo_thesis.py`) | Hàm cần xem | Kết quả |
|---|---|---|---|
| Tọa độ/khoảng cách biến thành QDC–QTC thế nào? | `--section qsr` | `qdc`, `qtc_static`, `demo_qsr` | `qsr.json` |
| Vì sao phải căn hai chuỗi? | `--section qsr` | `aligned` trong `demo_qsr` | Bỏ QDC đầu, QTC có T−1 phần tử |
| Gom nhãn và xác định nối tiếp/chồng lấn thế nào? | `--section graph` | `intervals`, `allen`, `interval_graph` | `graph.json` |
| Đường đi thành từ thế nào? | `--section graph` | `paths`, `canonical_word` | Có chênh lệch 13/14 được ghi rõ |
| Cụ thể vector C được đếm thế nào? | `--section histogram` | `SOURCE_BAGS`, `source_histogram` | `source_C.csv`, `histogram.json` |
| k-means, LSA và LDA khác nhau ở phép tính nào? | `--section learning` | `kmeans`, `lsa`, `lda_gibbs` | `learning.json` |
| V-measure và accuracy khác nhau thế nào? | `--section metrics` | `v_measure`, `cosine`, `demo_metrics` | `metrics.json` |

## Nguồn và quy ước của từng ví dụ

1. **QDC–QTC:** chuỗi khoảng cách `[4.5, 3.0, 1.5, 0.8, 0.8, 1.5]` mét được tạo để minh họa. Ngưỡng `[1,2,4,8]` lấy từ cấu hình quỹ đạo tr.107/PDF131. Dấu QTC theo §4.2.1; vật thể thứ hai đứng yên. Demo gán `d <= ngưỡng` vào vùng phía trong. Không có lọc trung vị, hệ thống theo dõi người, hay xử lý sai số đo thực tế.
2. **Khoảng thời gian:** `intervals` gom nhãn theo chỉ số khung hình, dùng đoạn đóng `[s,e]`. Hàm `allen` dùng đoạn nửa mở `[s,e)` và gọi bằng `(s,e+1)` khi đầu vào là khung hình đóng. Cách ghi rõ này tránh nhầm nối tiếp với chồng lấn tại cùng khung. Các quy tắc đồ thị dựa §4.4.1, tr.70–73/PDF94–97.
3. **Đồ thị Hình 4.9:** năm đỉnh được gán các mốc thời gian minh họa giữ đúng thứ tự của Hình 4.7, **không phải timestamp lấy từ bản ghi robot**. Mã tạo đúng năm cạnh của hình. Duyệt đường có hướng tối đa hai cạnh và hai tập thực thể cho 14 đường, trong khi Hình 4.10 chỉ liệt kê 13. Đường chênh lệch là `(1,4,2)`. Chưa xác định được quy tắc loại trừ từ phần mô tả đã đối chiếu. Không tự thêm quy tắc để ép kết quả.
4. **Từ mã:** `canonical_word` minh họa khóa gồm nhãn đỉnh và nhãn cạnh, không dùng ID đỉnh làm bản sắc của từ. Đây là khóa đơn giản cho ví dụ, không tái lập thuật toán graph hashing của QSRLib.
5. **Ma trận C:** sao đúng hai túi từ và ma trận tại Hình 5.1, tr.80–81/PDF104–105. C được dựng từ các túi từ **đã liệt kê trong nguồn**, không từ kết quả duyệt 14 đường nói trên. Hai ví dụ hình 4.9 và 5.1 không phải cùng một đồ thị.
6. **k-means:** chuẩn hóa L1 từng histogram trong demo rồi dùng khoảng cách Euclid bình phương để gán cụm, cập nhật trung bình. Chọn k=2 và seed=42 chỉ để minh họa hai hàng đầu vào. Không chạy lựa chọn k bằng silhouette như nhánh quỹ đạo của luận án. §5.2 có cách diễn đạt/ký hiệu chuẩn hóa cần đối chiếu khi tái lập; không xem lựa chọn demo là xác nhận mã gốc.
7. **LSA:** Binary TF, IDF=`log(M/df)`, rồi SVD. Demo trả toàn bộ hai thành phần để nhìn phép phân rã, chưa lựa chọn hạng tối ưu. Giá trị LSA không phải xác suất; tính trực giao không có nghĩa các từ của hai thành phần không thể trùng nhau. Nguồn §5.3.
8. **LDA:** Gibbs sampling thu gọn với `K=2`, `alpha=beta=0.5`, `iterations=200`, `seed=42`. Đây là lựa chọn giảng giải, không phải bộ tham số B1 hoặc D1. Xác suất cập nhật tỷ lệ với `(n_dk+alpha)*(n_kw+beta)/(n_k+V*beta)`. Sau cùng, θ chuẩn hóa bằng `N_d+K*alpha`, φ bằng `n_k+V*beta`. Code dùng đầy đủ tổng prior để xác suất cộng thành 1; các ký hiệu công thức in trong nguồn cần đối chiếu nếu tái lập nguyên bản. Không có burn-in/đánh giá hội tụ/ước lượng trung bình nhiều mẫu trong demo này. **Không cài online variational Bayes của D1.** Nguồn khái niệm §5.4, D1 §7.2.
9. **Chỉ số:** nhãn `[0,0,1,1]` và `[1,1,0,0]` là ví dụ tự tạo. Accuracy không ánh xạ nhãn bằng 0, V-measure bằng 1 vì chỉ hoán đổi tên cụm. Cosine của `[1,2,0]` và `[2,4,0]` bằng 1. Hàm từ chối vector 0 vì cosine không xác định ở đó.

## Một cuộc demo 3–5 phút

1. Mở `outputs/source_C.csv`, chỉ rõ hai quan sát và chín từ mã. So với PDF105.
2. Chạy `--section qsr`, mở `qsr.json`; hỏi tại sao 0,8 rồi 0,8 cho QTC `(0,0)`.
3. Chạy `--section graph`, mở `edges` và `extra_paths`; so với PDF96 và PDF99. Nếu cô chỉ hỏi cơ chế, không cần sa đà tranh luận chi tiết chưa xác minh.
4. Chạy `--section learning`, mở `idf` (từ chung có trọng số 0), `theta` và `phi` (mỗi hàng tổng 1).
5. Chạy `--section metrics`, giải thích hoán đổi tên cụm không làm chất lượng phân cụm thay đổi.

Các JSON đã được tạo sẵn để đọc khi không muốn chạy trực tiếp. Các số đầu ra LDA phụ thuộc bộ sinh số ngẫu nhiên và phiên bản thư viện; ý nghĩa chính cần kiểm tra là phân phối hợp lệ, không phải một giá trị topic cố định.

## Các kiểm tra đã chạy

`test_demo.py` có 6 nhóm kiểm tra: biên/căn QSR; đủ 13 quan hệ Allen và quan hệ nghịch; đúng năm cạnh cùng chênh lệch đường đi; đúng ma trận C công bố; bất biến số học của các mô hình và seed; tính bất biến theo đổi nhãn của V-measure. Cả 6 nhóm đều qua trên runtime hiện tại. Đây là kiểm tra tính nhất quán của **demo**, không phải kiểm chứng các kết quả nghiên cứu A1–D1.
