# Kết quả pilot LP-Mine: chưa tái lập đúng thực nghiệm nguồn

Cập nhật hồ sơ: 07/10/2026. Báo cáo này là kết luận hiện hành cho nhánh LP-Mine. Bản kết luận cũ đã bị thu hồi và xóa khi dọn dự án; các CSV/model lịch sử cần cho đối chứng vẫn được giữ. Nhánh chính hiện được chọn là [Duckworth](../duckworth_reproduction/TOM_TAT_CHO_CO.md).

## 1. Kết luận có bằng chứng

**Chưa tái lập đúng Hình 8 của LP-Mine; chưa chứng minh cải tiến thuật toán.** Các kết quả 0,7837 và 0,8743 trước đây thuộc phép thử chỉ dùng chuỗi ký hiệu trên các lát GeoLife tự chọn. Chúng thiếu arrival/duration, khác chính sách ngày và chưa xác nhận đúng cohort của paper.

LP-Mine có dữ liệu công khai để thử triển khai, nhưng chưa xác nhận đúng cohort và protocol gốc. Sau khi phục hồi được Leeds Kitchen và mã tác giả, dự án chọn Duckworth cho mục tiêu tái lập và cải tiến. Ba tài liệu dùng bài toán và metric khác nhau, nên không thể xếp hạng trực tiếp bằng các số liệu công bố.

## 2. Kiểm tra lại cải tiến lọc pattern

Đã so sánh CV với việc **giữ cùng số pattern có support train cao nhất**, trên đúng cùng cache, train/test và trọng số. Việc xếp hạng dùng train. Tất cả kết quả dưới đây là hậu kiểm dữ liệu đã từng xem, chưa phải một tập kiểm chứng mới.

Ở support 0,1, phiên bản lịch sử có giới hạn độ dài 4:

| Lát dữ liệu | Tất cả pattern | CV giữ 25% | Top-support cùng số lượng | CV trừ top-support, CI 95% |
|---|---:|---:|---:|---|
| 2007-04 đến 2008-08 | 0,7837 | 0,8304 | 0,8440 | -0,0136; [-0,0471; 0,0170] |
| 2008-09 đến 2009-08 | 0,7893 | 0,8743 | 0,8819 | -0,0076; [-0,0255; 0,0097] |

CI là bootstrap ghép cặp 5.000 lần theo **người dùng**, seed 20261006; mỗi lần tính lại trung bình có trọng số số ngày. Chưa hiệu chỉnh kiểm định nhiều ngưỡng. Đây không phải CI theo từng occurrence độc lập.

CV không thể hiện lợi ích so với baseline đơn giản top-support. Khoảng tin cậy chứa 0, nên không kết luận CV khác top-support có ý nghĩa thống kê.

Độ phủ ngày test bởi ít nhất một pattern:

| Lát dữ liệu | Tất cả pattern | CV | Top-support |
|---|---:|---:|---:|
| 2007-04 đến 2008-08 | 95,43% | 71,93% | 77,75% |
| 2008-09 đến 2009-08 | 94,11% | 80,05% | 85,00% |

Đây là trung bình độ phủ theo user có trọng số số ngày, chỉ trên các user có pattern. Việc giảm số pattern đã làm mất độ phủ đáng kể. Vì vậy kết luận cũ về cải thiện Pareto cũng chưa đứng vững nếu tính độ phủ.

## 3. Kiểm tra miner

Đã bỏ giới hạn độ dài trong chế độ mặc định. Miner được đối chiếu với liệt kê độc lập mọi subsequence trên 343 cơ sở dữ liệu nhỏ, gồm phần tử lặp và ngày rỗng.

Một counterexample xác nhận rằng giới hạn length=4 có thể làm mẫu chưa closed bị gọi là closed vì không xét superpattern dài hơn.

Trên lát sau, tại support 0,1, miner toàn độ dài trả 404 closed patterns thay cho 423 mẫu ở chế độ lịch sử. CV đạt 0,8750, top-support đạt 0,8820; kết luận không đổi. Lát đầu ở ngưỡng này không đổi số pattern.

Bằng chứng: `outputs_selection_audit/summary.csv`, `per_user.csv` và `lineage.json`. Audit xác nhận tái tính số liệu lịch sử khớp trong sai số 1e-12 khi dùng chế độ length=4.

## 4. Phần thời gian đã bổ sung

Code mới giữ giờ đến, thời lượng lưu trú và mọi embedding. Mỗi ngày chỉ đóng góp một đơn vị support, dù có nhiều occurrence.

Bộ giải tối thiểu hóa tổng độ dài các cạnh rectangle trong không gian arrival/duration, đúng mục tiêu mô tả ở V.C. Trường hợp hai chiều dùng boundary scan chính xác; nhiều chiều dùng MILP/HiGHS. Cả hai được đối chiếu với oracle vét cạn độc lập và trường hợp có nhiều embedding trong cùng ngày. Đây là **bộ giải tham chiếu mục tiêu**, chưa phải thuật toán coreset của tác giả.

Lượt temporal smoke trên user 010,051,052 có 2 user tạo pattern ở support 0,1; 11/11 pattern được chứng nhận tối ưu. Predictability khi khớp temporal box là 0,0890. Con số này chỉ là chẩn đoán trên sample nhỏ; không so như một replication với 0,73.

Lượt trên 41 user lịch sử được lưu riêng ở `outputs_temporal_legacy_cohort`. Cấu hình có UTC+8, giữ ngày quan sát rỗng, parity theo ngày lịch, và history liên tục. Các giả định này được công khai để đánh giá độ nhạy; chưa chứng minh đó là cấu hình gốc.

Lượt cuối đã hoàn thành cả 8 ngưỡng; mọi temporal box đều đạt điều kiện tối ưu và support đã kiểm tra lại. Kết quả:

| Min support | User có pattern | Pattern | Chỉ ký hiệu | Có arrival/duration |
|---:|---:|---:|---:|---:|
| 0,1 | 39 | 164 | 0,7419 | 0,2541 |
| 0,2 | 38 | 88 | 0,8021 | 0,4499 |
| 0,3 | 35 | 62 | 0,8265 | 0,5876 |
| 0,4 | 28 | 42 | 0,8485 | 0,6716 |
| 0,5 | 23 | 31 | 0,8556 | 0,6617 |
| 0,6 | 14 | 16 | 0,8763 | 0,7423 |
| 0,7 | 9 | 9 | 0,8597 | 0,7778 |
| 0,8 | 2 | 2 | 0,8578 | 0,8594 |

Số user thay đổi theo ngưỡng vì người không có pattern không được chấm điểm; không diễn giải đường cong như cố định population. Tại 0,1, con số ký hiệu 0,7419 gần 0,73, nhưng phần có thời gian là 0,2541, nên sự gần nhau chưa chứng minh tái lập đúng protocol.

Audit dữ liệu ghi 2.264 ngày quan sát, trong đó 635 ngày không có place được cluster; 819/5.535 stay kéo dài trên 24 giờ. Những khoảng mất GPS dài là yếu tố cần kiểm tra độ nhạy trước khi diễn giải duration là hành vi thực.

Project được kiểm tra trong venv sạch Python 3.12 với dependencies khóa phiên bản: 14 test pass, temporal smoke chạy từ bên ngoài thư mục project, và runner dừng đúng khi Python trả exit code khác 0.

Verifier độc lập đã kiểm tra 414 boxes, 188 dòng theo user/ngưỡng và toàn bộ số liệu tổng hợp. Experiment liệt kê embeddings; verifier dùng greedy matching với bounds cố định cho từng vị trí, nên không chỉ gọi lại hàm tính support của experiment. Bằng chứng ở `outputs_temporal_legacy_cohort/verification.json`.

## 5. Vì sao chưa đối chiếu được 0,73

- GeoLife public release 1.3 là bản năm 2012; paper công bố năm 2009. Chưa xác định đúng user ID và snapshot.
- User Guide mục 4.1 xác nhận timestamp là GMT và ghi cách biểu diễn timezone đã thay đổi giữa các release. Code legacy dùng thẳng ngày GMT.
- Paper V.C dùng coreset/geometric approximation; epsilon và lựa chọn embedding thực nghiệm chưa rõ. Một nghiệm rectangle chính xác có thể có độ rộng và khả năng tổng quát khác nghiệm xấp xỉ.
- VI.B nói gắn annotation trên timestamp/span. Một cách đọc hợp lý từ ngữ cảnh VI.D là thực nghiệm không thành công ở đó liên quan khả năng diễn giải; đây là suy luận chưa được tác giả xác nhận, không nhất thiết mâu thuẫn với phép đo objective ở VI.B. Không dùng VI.D để bỏ phần thời gian khỏi Hình 8.
- Đọc liên tục GPS qua nhiều ngày không quan sát có thể tạo stay kéo dài hàng tuần. Ví dụ user 010 có gap tối đa khoảng 2.109,64 giờ. Detector giữ đúng quy tắc đã khai báo nhưng đó chưa phải bằng chứng người dùng đứng yên trong cả khoảng.
- Hiện chưa tái lập đường non-sequential, subjective user study, conditional patterns hay CASA-U; chúng không được ngầm tính là đã làm.

Các điểm trên ngăn kết luận “tác giả đúng/sai” từ con số hiện tại. Không điều chỉnh cửa sổ hoặc preprocessing chỉ để ép kết quả sát 0,73.

## 6. Độ nhạy của bước coreset

Đã lưu protocol trước khi chạy trong `CORESET_PROTOCOL.md`. PDF trang 7 ghi hệ số nới `1 + 1/epsilon`, trong khi tài liệu hình cầu được trích dẫn dùng `1 + epsilon`. Paper không cho epsilon thực nghiệm hay hằng số của kích thước subset `O(1/epsilon)`. Vì vậy chưa có căn cứ để chọn một giá trị là bản gốc.

Phép thử mới dùng subset tối đa 2 điểm, nới quanh tâm bounding box, giữ nguyên chiều có độ rộng 0 và đếm support theo ngày. Đây là tham số tính toán tự khai báo, không phải kích thước coreset đã phục hồi. Đã chạy 6 cấu hình trên 164 pattern cố định ở support 0,1: 909 box khả thi, 75 model không có nghiệm. Chỉ so sánh trên **27 user, 98 pattern** thành công ở mọi cấu hình; 12/39 user bị loại công khai.

| Cấu hình | Hệ số nới | Predictability | Tổng độ rộng trung bình, phút |
|---|---:|---:|---:|
| Exact reference, cùng 27 user | Không nới | 0,2341 | 521,96 |
| PDF, epsilon 0,25 | 5,00 | 0,4533 | 2.047,87 |
| PDF, epsilon 0,5 | 3,00 | 0,4150 | 1.292,79 |
| Hai cách đọc, epsilon 1 | 2,00 | 0,3913 | 1.081,68 |
| Độ nhạy `1 + epsilon`, epsilon 0,25 | 1,25 | 0,3313 | 892,98 |
| Độ nhạy `1 + epsilon`, epsilon 0,5 | 1,50 | 0,3396 | 857,46 |

Đây là trung bình pattern trong user, rồi lấy trọng số số ngày theo user. Không so 0,2341 trên cohort chung này với 0,2541 trên cả 39 user như thể cùng population. Hệ số 5 tăng điểm 0,2193, CI bootstrap user 95% [0,1491; 0,2883], nhưng độ rộng trung bình tăng khoảng 3,92 lần. CI mang tính thăm dò, chưa hiệu chỉnh nhiều phép so sánh; dữ liệu đã được xem trước.

Kết quả củng cố rằng nghiệm minimum rectangle chính xác không thay thế được bước nới của paper khi đánh giá predictability. Nó **không** chứng minh cải tiến mới: nới vùng có thể làm khớp test dễ hơn nhưng giảm độ cụ thể của pattern. Chưa có cấu hình nào trong grid này tái lập được khoảng 0,73 với protocol và dữ liệu gốc đã xác nhận.

Verifier độc lập không gọi hàm search; kiểm tra bounds từ subset lưu, support qua greedy matching, cohort chung, các mean có trọng số và CI. Bộ test hiện có **20 test pass** trong venv sạch. Báo cáo máy đọc được ở `outputs_coreset_sensitivity/verification.json`.

## 7. Điều kiện còn phải đạt

1. Xác nhận hoặc phục hồi bộ dữ liệu/cohort và protocol của kết quả công bố; nếu không có, phải nêu yêu cầu cần bổ sung, không đổi tên proxy thành dữ liệu gốc.
2. Hoàn thiện nhánh temporal theo quy ước có chứng cứ, đối chiếu thuật toán và kiểm tra độ nhạy ngày, timezone, missing GPS.
3. Thực hiện cải tiến có động cơ và độ phức tạp đủ cho khóa luận. Biến thể lọc CV hiện tại không đạt yêu cầu này qua phép đối chứng.
4. So với baseline và các đối chứng đơn giản trên cùng dữ liệu, có ablation, độ phủ/độ gọn và thống kê bất định, rồi đánh giá trên phần chưa dùng để chọn phương pháp.

Nhánh LP-Mine chưa tái lập đúng nguồn và cần bổ sung thông tin trong `SOURCE_REQUEST.md`. Các kết quả ở đây giải thích việc lựa chọn hướng nghiên cứu; tiếp tục thử tham số trên dữ liệu thay thế không giải quyết được nút thắt nhận diện dataset. Trạng thái của mục tiêu nghiên cứu tổng thể được báo cáo riêng trong thư mục Duckworth.

## Nguồn

[PDF LP-Mine gốc](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf), trang PDF 1, 5-10; [GeoLife chính thức](https://www.microsoft.com/en-us/download/details.aspx?id=52367) và `User Guide-1.3.pdf`, mục 4.1/release history. Tên tác giả được lấy từ trang đầu PDF: Yang Ye, Yu Zheng, Yukun Chen, Jianhua Feng, Xing Xie.
