"""Build the Vietnamese research readout from scored and independently verified evidence."""
from __future__ import annotations
import common as c
from collections import defaultdict
import json
import csv
from pathlib import Path
import numpy as np

NAMES={'lda':'Duckworth / Gibbs LDA','v7_2017':'V7–2017 / spectral',
       'histogram_medoids':'Histogram + k-medoids','graphlet_dtw':'Chuỗi graphlet + DTW (8 bước)',
       'graphlet_shuffled':'Chuỗi graphlet xáo thứ tự','skeleton_dtw':'Skeleton + DTW',
       'skeleton_object_dtw':'Skeleton + vật thể + DTW','graphlet_dtw_w4':'Chuỗi graphlet + DTW (4 bước)',
       'graphlet_dtw_w16':'Chuỗi graphlet + DTW (16 bước)'}

def build():
    result=c.read(c.OUT/'evaluation.json');verification=c.read(c.OUT/'verification.json')
    if not verification['passed']:raise ValueError('Report requires independent verification')
    summary=result['summary'];comparisons=result['comparisons'];prep=result['cohort']
    success=result['primary_success'];v7=result['beats_v7_with_positive_lower_bound']
    lines=['# Nghiên cứu chuỗi graphlet bằng phương pháp cổ điển',
       '', 'Báo cáo ngày 14/10/2026. Quan sát Leeds Kitchen được ghi tháng 4/2016.', '',
       '**Kết luận: '+('cấu hình chính đạt các điều kiện cải tiến đã đăng ký.' if success else 'cấu hình chính chưa đạt các điều kiện cải tiến đã đăng ký.')+'**', '',
       'Đã triển khai và hoàn tất 270 lượt học/đánh giá: 7 phương pháp chính cùng 2 cấu hình kiểm tra cửa sổ × 5 seed × 6 giao thức (toàn tập và 5 ngày giữ riêng). Không sử dụng mạng nơ-ron. Kết quả được kiểm chứng từ mô hình và phân hoạch đã lưu; đây không phải kế hoạch chưa chạy.', '',
       'Phát biểu “tốt hơn V7” '+('được hỗ trợ trong phép so sánh toàn tập của nghiên cứu này.' if v7 else 'chưa được hỗ trợ bởi khoảng chênh lệch toàn tập trong nghiên cứu này.'), '',
       '## Kết quả chính', '',
       'Trung bình ± độ lệch chuẩn mẫu trên năm seed. V-measure nằm trong [0,1], không phải accuracy. Cột tách ngày là trung bình V-measure tính riêng trên năm ngày; mã cụm không bị gộp lẫn giữa các fold.', '',
       '| Phương pháp | V toàn tập | ARI toàn tập | V tách ngày | ARI tách ngày |',
       '|---|---:|---:|---:|---:|']
    for key in NAMES:
        s=summary[key];a=s['full'];b=s['heldout_day_macro']
        lines.append(f"| {NAMES[key]} | {a['v_measure']['mean']:.5f} ± {a['v_measure']['sd']:.5f} | {a['ari']['mean']:.5f} | {b['v_measure']['mean']:.5f} ± {b['v_measure']['sd']:.5f} | {b['ari']['mean']:.5f} |")
    best_full=max(summary,key=lambda k:summary[k]['full']['v_measure']['mean'])
    best_held=max(summary,key=lambda k:summary[k]['heldout_day_macro']['v_measure']['mean'])
    lines+=['',f"Trong các cấu hình đã khóa, {NAMES[best_full]} có V trung bình toàn tập cao nhất; {NAMES[best_held]} cao nhất ở trung bình tách ngày. Đây là mô tả bảng, không tự chứng minh thắng có ý nghĩa thống kê mọi phương pháp.",
            '', 'Các điểm V7 ở đây thuộc nhánh V7–2017 với 5 seed mới, không phải số 0,69794 của V7 `cluster_qr` trước đó. Mọi hàng đều được tính lại trên cùng giao thức của đợt này.']
    lines+=['','## Chênh lệch của cấu hình chính','',
       'Chênh lệch = graphlet DTW 8 bước − đối chứng. Khoảng 95% từ 5.000 lần bootstrap lượt ghi hình, phân tầng theo ngày. Mỗi lần lấy lại mẫu tính lại V-measure theo từng seed rồi lấy trung bình seed. Đây là bất định có điều kiện trên mô hình đã học và cohort hiện có, không bao gồm việc học lại trong từng bootstrap.', '',
       '| Phép đánh giá | Đối chứng | ΔV | Khoảng 95% |','|---|---|---:|---:|']
    for r in comparisons:
        lines.append(f"| {'Toàn tập' if r['cohort']=='full' else 'Tách ngày'} | {NAMES[r['reference']]} | {r['delta_v']:+.5f} | [{r['lower_95']:+.5f}; {r['upper_95']:+.5f}] |")
    lines+=['','Điều kiện chính: tăng ít nhất 0,01 so với LDA và histogram + k-medoids; cận dưới chênh lệch dương so với cả hai và bản xáo thứ tự. Không chuyển sang cửa sổ 4/16 hoặc chọn seed cao nhất để đổi kết luận.','']
    for name,ok in result['primary_success_checks'].items():lines.append(f"- `{name}`: {'đạt' if ok else 'chưa đạt'}.")
    lines+=['','## Điều đã sửa so với thử nghiệm n-gram cũ','',
       f"- Đọc đúng dòng tên hành vi: {result['label_audit']['activities']} lớp. Cách đọc cả tệp cũ tạo {result['label_audit']['whole_file_pseudo_classes_in_old_script']} nhãn giả; điểm cũ không dùng để kết luận.",
       f"- {prep['tied_midpoint_pairs']:,}/{prep['adjacent_midpoint_pairs']:,} cặp liền nhau sau sắp midpoint bằng thời điểm ({100*prep['tied_midpoint_pairs']/prep['adjacent_midpoint_pairs']:.2f}%). Không ép chúng thành n-gram theo thứ tự phá hòa.",
       '- Graphlet đã chứa thời gian cục bộ. Phương án mới giữ vị trí tương đối giữa các cửa sổ; không nhận là thêm thời gian vào một biểu diễn hoàn toàn tĩnh.',
       '- Cùng công thức nguồn log(1+count) × log(N/df); từ vựng/IDF dựa trên clip huấn luyện. Nhãn chỉ được đọc sau khi toàn bộ mô hình đã lưu.',
       '- V4/V5/V7/V8, script cũ và điểm cũ được giữ nguyên; một ghi chú riêng đánh dấu kết quả n-gram không hợp lệ.','',
       '## Phương pháp và giao thức','',
       '- **Graphlet:** cửa sổ không chồng lấn 8 bước; giữ cửa sổ cuối ngắn. Mỗi occurrence góp tổng khối lượng 1, chia theo phần giao của khoảng thời gian. Xấp xỉ này phân bổ đều trên hull các episode, chưa khôi phục vị trí chi tiết của từng episode bên trong.',
       '- **So khớp:** DTW không ràng buộc băng, bước ngang/dọc/chéo; tối thiểu tổng chi phí rồi chia cho tổng độ dài hai chuỗi. Cosine cho graphlet; hai vector rỗng có chi phí 0, chỉ một rỗng có chi phí 1. Không bỏ mẫu khó.',
       '- **Skeleton:** sáu khớp so với thân, chia cho bề rộng vai tối thiểu 0,1 m; sai phân giữa bước quan sát; bản bổ sung có 28 khoảng cách từ hai bàn tay đến 14 tâm vật thể nguồn. Không gọi sai phân theo bước là vận tốc m/s. Median bù thiếu, trung bình và độ lệch chuẩn chỉ học từ frame train; thêm cờ thiếu; lấy trung bình trong cửa sổ. DTW dùng khoảng cách Euclidean chia căn số chiều.',
       '- **Phân cụm:** PAM k-medoids K=11, 10 khởi tạo mỗi seed, tối đa 100 vòng swap; chọn bằng tổng khoảng cách huấn luyện không nhãn. Năm seed 501–505. Các mô hình k-medoids dùng cùng ngân sách. Đối chứng spectral dùng 20 khởi tạo k-means theo V7–2017; LDA dùng 1.000 vòng Gibbs, alpha 0,5, eta 0,03.',
       '- **Xáo:** năm hoán vị độc lập gắn với seed mô hình và clip ID; xáo ở cả train/test, giữ từng vector cửa sổ. Phép thử kiểm tra thứ tự giữa cửa sổ, không loại bỏ thời gian bên trong graphlet.',
       '- **Tách ngày:** học trên bốn ngày và gán clip của ngày còn lại, không cập nhật bằng test. K-medoids dùng medoid train gần nhất. LDA/V7 dùng adapter 5NN của nghiên cứu trước, không gọi là posterior LDA hay Nyström nguyên bản.',
       '- **Nhãn và ngày:** metadata đọc dòng đầu của tệp nhãn; tên hành vi dòng hai chỉ được bộ chấm đọc. Một lượt ghi hình không xuất hiện ở cả train và test. K=11, biên clip và bản đồ vật thể nguồn là thông tin biết trước.','',
       '## Cụm tiêu biểu và trường hợp khó','',
       'Các ví dụ dưới đây dùng seed 501 đã cố định, không chọn seed đẹp nhất. Thành phần nhãn là phân tích sau huấn luyện, không phải độ chính xác của một bộ nhận dạng có giám sát.', '',
       '| Cụm | Clip medoid | Số clip | Nhãn phổ biến nhất | Tỷ lệ trong cụm |','|---|---|---:|---|---:|']
    clusters=[r for r in c.read(c.OUT/'cluster_examples.json') if r['seed']==501]
    for cluster in sorted(clusters,key=lambda r:r['majority_fraction']):
        most=max(cluster['activity_composition'],key=cluster['activity_composition'].get)
        lines.append(f"| {cluster['cluster']} | {cluster['medoid']} | {cluster['size']} | {most} | {cluster['majority_fraction']:.1%} |")
    lines+=['','Danh sách clip và toàn bộ thành phần hành vi của mỗi cụm nằm trong `outputs/v1/cluster_examples.json`. Các cụm có tỷ lệ thấp là bằng chứng cần khảo sát, không được gán một tên hành vi duy nhất rồi coi là phân loại đúng.','',
       '## Chi phí và kiểm chứng','',
       'Khoảng cách được tính một lần rồi dùng lại cho các seed; thời gian fit dưới đây không bao gồm bước đó. Thời gian suy luận đo lại qua API thật, đã nạp mô hình và dữ liệu, gồm biến đổi đặc trưng và so với medoid; chưa gồm nhận skeleton hoặc trích QSR. Không suy ra tốc độ robot đầu-cuối.','',
       '| Phương pháp | Fit toàn tập trung bình (s), không gồm khoảng cách | Tệp mô hình trung bình (MiB) | Median predict (ms) | p95 (ms) |',
       '|---|---:|---:|---:|---:|']
    for key in NAMES:
        entries=[c.read(p) for p in (c.OUT/'models/full').glob(key+'_*/fit.json') if c.method_key(c.read(p)['method'],c.read(p)['window'])==key]
        latency=verification['prediction_latency_ms'][key]
        lines.append(f"| {NAMES[key]} | {np.mean([r['fit_seconds_excluding_shared_distances'] for r in entries]):.3f} | {np.mean([r['model_bytes'] for r in entries])/2**20:.3f} | {latency['median']:.3f} | {latency['p95']:.3f} |")
    lines+=['','Chi phí tạo ma trận khoảng cách toàn tập (mỗi hàng chỉ tính một lần):','',
       '| Nhóm khoảng cách | Thời gian (s) | Peak RSS tiến trình lấy mẫu (MiB) |','|---|---:|---:|']
    for path in sorted((c.OUT/'distances/full').glob('*.json')):
        r=c.read(path);key=c.method_key(r['method'],r['window'])
        note=' (gồm 5 bản xáo)' if r['shuffle_count'] else ''
        lines.append(f"| {NAMES[key]}{note} | {r['wall_seconds']:.3f} | {r['process_peak_rss_bytes_sampled']/2**20:.1f} |")
    lines+=['','RSS bao gồm dữ liệu, thư viện và phần bộ nhớ có thể còn được giữ từ công việc trước của worker; không phải RAM riêng của mô hình. Đo lấy mẫu 50 ms có thể bỏ lỡ đỉnh ngắn. Tệp mô hình là dung lượng lưu trữ, không phải RAM. Các tác vụ chạy song song nên thời gian phụ thuộc tải máy.','',
       f"- {prep['clips']} clip, {prep['recordings']} lượt, {prep['frames']:,} frame; kiểm tra lại byte dữ liệu skeleton/robot cho toàn bộ clip trước khi dùng cache.",
       f"- Đối chiếu mọi histogram ở ba độ rộng cửa sổ; sai số khối lượng lớn nhất {verification['maximum_histogram_mass_error']:.3g}.",
       f"- Trích QSR mới từ dữ liệu gốc trên {len(verification['raw_qsr_reextractions'])} clip đại diện năm ngày; khớp histogram và occurrence intervals.",
       f"- {verification['models_verified']} mô hình được nạp lại; đối chiếu dự đoán qua API, preprocessing chỉ từ train và chỉ số bằng công thức độc lập. Sai số metric tối đa {verification['maximum_independent_metric_error']:.3g}.",
       '- 15 kiểm thử bao gồm tích phân khoảng thời gian, thứ tự đồng thời, từ chưa gặp, thiếu quan sát, DTW so với quy hoạch động độc lập, PAM so với vét cạn và chia lượt không chồng lấn.',
       f"- Số giá trị skeleton thiếu trong đặc trưng thực tế theo quy tắc hiện tại: {prep['skeleton_missing_values']}. Kiểm thử dữ liệu thiếu nhân tạo chỉ kiểm tra mã; chưa chứng minh khả năng chịu che khuất trong benchmark.",
       '- Các mã kiểm tra nguồn và cấu hình nằm trong registration; hash từng mô hình/phân hoạch lưu trong fit.json; không sửa cấu hình sau khi xem nhãn.','',
       '## Quyết định nghiên cứu tiếp','']
    if success:
        lines+=['Có cơ sở tiếp tục kiểm tra độ bền trước thiếu quan sát và thay đổi tốc độ. Chưa có căn cứ nhận đây là thuật toán mới hoặc tổng quát sang môi trường/người mới. Bước kế tiếp cần giao thức mới khóa trước khi chấm, rồi mới mở sang bộ dữ liệu thứ hai.']
    else:
        lines+=['Dừng việc coi cấu hình graphlet DTW hiện tại là một cải tiến đã thành công. Không thêm HMM/HSMM chỉ để tăng độ phức tạp hoặc chọn lại tham số từ điểm test. Nếu tiếp tục, trước hết cần xem hull graphlet và cách chia khối lượng có làm nhòe diễn biến hay không; mọi thiết kế thay thế phải được đăng ký như nghiên cứu thăm dò mới. Không suy rộng kết quả âm này thành việc mọi mô hình chuỗi đều vô ích.']
    lines+=['','Các nhánh HMM/HSMM, kiểm thử nhiễu có kiểm soát, dữ liệu thứ hai, phân đoạn liên tục và robot thật chưa được chạy trong nghiên cứu này; chúng là các bước tiếp nối có điều kiện trong kế hoạch.','',
       '## Giới hạn và bằng chứng','',
       '- Leeds đã được khảo sát nhiều lần: tách ngày trong lần fit này không biến dữ liệu thành external test hoàn toàn chưa xem. Danh tính người qua ngày chưa được xác minh.',
       '- Bản đồ và 14 tâm vật thể nguồn dùng chung; chỉ vocab/IDF/scaler/cụm được học từ ngày train. Không khẳng định map được khám phá độc lập ở mỗi fold.',
       '- Các clip đã có biên và K=11 biết trước; không có phát hiện số hành vi, phân đoạn liên tục hoặc suy luận nhân quả online.',
       '- Không so trực tiếp số V-measure này với Brier của V8. Không gọi ghép DTW và k-medoids là phát minh thuật toán.',
       '- [Protocol](protocol.json), [nguồn và đối chiếu](PRIOR_ART.md), [chi tiết lựa chọn thực thi](IMPLEMENTATION_NOTES.md), [hướng dẫn tái chạy](README.md).',
       '- [Kết quả đầy đủ](outputs/v1/evaluation.json), [270 lượt](outputs/v1/runs.csv), [chênh lệch](outputs/v1/comparisons.csv), [kiểm chứng](outputs/v1/verification.json).','']
    report=c.ROOT/'BAO_CAO_NGHIEN_CUU.md';report.write_text('\n'.join(lines),encoding='utf-8')
    artifacts={str(p.relative_to(c.ROOT)).replace('\\','/'):c.sha(p) for p in
               [report,c.ROOT/'README.md',c.ROOT/'PRIOR_ART.md',c.ROOT/'verify.py',c.ROOT/'test_study.py',c.ROOT/'report.py',
                c.OUT/'evaluation.json',c.OUT/'verification.json',c.OUT/'runs.csv',c.OUT/'comparisons.csv',c.OUT/'registration.json']}
    c.save(c.OUT/'delivery_manifest.json',artifacts)
    print(report,flush=True)

if __name__=='__main__':build()
