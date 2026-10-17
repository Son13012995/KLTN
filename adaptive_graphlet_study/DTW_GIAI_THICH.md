# DTW là gì? — Ghi chú dễ hiểu

**DTW (Dynamic Time Warping) là cách so sánh hai chuỗi diễn ra nhanh chậm khác nhau.** Nó tìm cách ghép các bước tương ứng theo đúng thứ tự, rồi tính mức khác nhau.

Ví dụ minh họa, hai người cùng làm một việc:

- Người A: **với tay → chạm vật → rút tay**.
- Người B: **với tay → với tay → chạm vật → chạm vật → rút tay**.

Người B giữ một số động tác lâu hơn. Nếu bắt bước số 2 của A so với bước số 2 của B thì chúng trông khác nhau: A đã chạm vật, B còn đang với tay.

DTW cho phép một bước của A ghép với nhiều bước của B:

| Vị trí trên đường ghép | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Bước của A được đối chiếu | với tay | với tay | chạm vật | chạm vật | rút tay |
| Bước của B | với tay | với tay | chạm vật | chạm vật | rút tay |

Đây là lặp lại **tham chiếu khi đối chiếu**, không tạo thêm quan sát thật. Hai chuỗi có thể gần nhau dù độ dài khác nhau. DTW vẫn giữ thứ tự: không đảo đầu clip thành cuối clip. [Giải thích của Meinard Müller](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C3/C3S2_DTWbasic.html).

## Trong nghiên cứu này

Máy không được cung cấp các tên “với tay”, “chạm vật” như trong ví dụ. Mỗi bước là một histogram graphlet mô tả quan hệ quan sát được.

1. Tự chia mỗi clip thành các đoạn có biểu diễn tương đối ổn định.
2. Tóm tắt mỗi đoạn bằng một histogram.
3. Dùng DTW đo sự khác nhau giữa các chuỗi histogram, kể cả khi số đoạn khác nhau.
4. Dùng k-medoids gom các clip gần nhau thành nhóm và chọn clip đại diện.

**DTW là bộ so khớp; k-medoids mới là bộ phân cụm.** DTW không phải mạng nơ-ron, không tự biết tên hành vi, cũng không tự quyết định ranh giới đoạn. Ranh giới được tìm ở bước trước.

## Vì sao có DTW vẫn có thể đạt điểm thấp?

- Đoạn đã chia có thể chứa thông tin không liên quan đến hành vi.
- Clip khác ngày có thể khác góc quan sát, cách thực hiện hoặc mẫu tương tác; DTW không tự loại bỏ các khác biệt đó.
- Ghép quá linh hoạt có thể làm hai hành vi khác nhau trông giống nhau.
- Khi gộp đoạn rồi chuẩn hóa histogram, một phần thông tin thời lượng bị giảm vai trò.

Vì vậy, DTW là một giả thuyết cần kiểm tra bằng đối chứng; không bảo đảm điểm cao hơn histogram toàn clip.

Chi tiết để tái lập: bản này dùng chi phí cosine giữa hai histogram, giữ đoạn rỗng, cho ba bước ghép chuẩn, tối thiểu tổng chi phí rồi chia cho tổng số đoạn của hai chuỗi. Đây là quy ước chuẩn hóa đã dùng ở nhánh trước, không tối ưu hoặc chọn lại theo điểm chấm.
