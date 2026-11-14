"""Build Vietnamese deliverables from verified saved results, never model fitting."""
from common import *
import numpy as np
import re
from datetime import datetime,timezone
import report_snapshot

LABEL={'current_region':'Giữ vùng hiện tại','global_prior':'Phân phối vùng phổ biến','markov_duration':'Markov + thời gian lưu','v7_frozen':'V7 cố định','v7_refit':'V7 học lại','pca_kmeans':'PCA + k-means','online_lda':'Online LDA','gamma_gwr':'Gamma-GWR','v8_frozen':'V8 cố định','decoder_only':'Chỉ cập nhật bộ giải mã','v8_no_split':'V8 không tách','v8_no_guard':'V8 bỏ kiểm tra bảo toàn','v8_shuffle':'V8 xáo thứ tự','v8':'V8 đầy đủ'}
def fmt(x):return f'{x:.5f}'
def interval(a):return f'[{a[0]:.5f}; {a[1]:.5f}]'
def table(headers,rows):return '| '+' | '.join(headers)+' |\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)

def run():
    e=read(OUT/'evaluation.json');a={r['method']:r for r in e['aggregate']};c={r['comparator']:r for r in e['comparisons']}
    instr=read(OUT/'instrumentation.json');cohort=read(OUT/'cohort_audit.json');details=read(OUT/'stratified_metrics.json');secondary=read(OUT/'secondary_clip_metrics.json')
    decisions=read(OUT/'v8_update_decisions.json');cases=read(OUT/'failure_cases.json');v=a['v8'];stats=instr['v8']
    summary=f'''## Kết luận sơ bộ gửi cô

**V8 đã được triển khai và chạy trên dữ liệu Leeds gốc, nhưng chưa chứng minh được cải tiến phương pháp theo tiêu chí đặt trước.**

- Brier V8 là **{v['brier']:.5f}**, giảm **{100*c['v8_frozen']['relative_gain']:.2f}%** so với V8 cố định ({a['v8_frozen']['brier']:.5f}); chưa đạt mục tiêu giảm 5%.
- V8 có lỗi cao hơn **{-100*c['v7_refit']['relative_gain']:.2f}%** so với V7 học lại ({a['v7_refit']['brier']:.5f}), đối chứng đã chọn trên ngày phát triển. V8 cũng kém bản chỉ cập nhật bộ giải mã ({a['decoder_only']['brier']:.5f}); chưa chứng minh giá trị bổ sung của việc tách trạng thái.
- Có **{sum(v['accepted_updates_per_seed'])} cập nhật được duyệt**, trong đó **{sum(v['accepted_splits_per_seed'])} lần tách trạng thái** cộng trên năm seed. Lỗi audit cũ thay đổi **{v['forgetting']:+.5f}**, đạt ngưỡng bảo toàn trên bộ dữ liệu này.

Giá trị đã đạt được là một cơ chế thử–duyệt cập nhật có thể kiểm tra, cùng benchmark tái lập và bằng chứng định lượng về giới hạn của nó. Chưa nên trình bày V8 là thuật toán mới đã vượt V7 hoặc nghiên cứu trước. CAD-120 chưa có kết quả vì chưa lấy được dữ liệu gốc có thể xác minh.'''
    main_table=table(['Phương pháp','Brier ↓','Khoảng 95%','Δ lỗi audit ↓','Tách duyệt theo seed 101–105'],[[LABEL[r['method']],fmt(r['brier']),interval(r['brier_ci95']),f"{r['forgetting']:+.5f}",'/'.join(map(str,r['accepted_splits_per_seed']))] for r in e['aggregate']])
    comparison_table=table(['Đối chứng','Brier đối chứng − V8','Khoảng 95% chênh lệch','Cải thiện tương đối của V8'],[[LABEL[m],f"{c[m]['brier_gain']:+.5f}",interval(c[m]['gain_ci95']),f"{100*c[m]['relative_gain']:+.2f}%"] for m in ['v8_frozen','v7_refit','gamma_gwr','decoder_only','v8_no_split','v8_shuffle']])
    data_text=f'''## Dữ liệu, phạm vi và giao thức

Nguồn là [Leeds Kitchen của tác giả, DOI 10.5518/86](https://archive.researchdata.leeds.ac.uk/235/): **493 clip, 210 lượt ghi hình, 67.486 frame**, cùng 14 tâm vật thể tự động từ point cloud. Dùng skeleton và vị trí robot có sẵn; đây không phải hệ thống tự học trực tiếp từ video thô. Tâm vật thể mô tả vùng hình học, không cung cấp tên hành vi hay affordance cho mô hình.

Ngày 05/04 dùng phát triển, ngày 06/04 chọn đối chứng bằng Brier. Không tìm hyperparameter sau khi khóa. Khởi tạo lại từ phần được phép của 05+06/04; dự báo từng lượt 07, 08 và 11/04 trước khi học lượt đó. Năm seed cố định 101–105, không chọn seed tốt nhất. Leeds đã được xem xét ở V7, nên đây là đánh giá hồi cứu.

Trong 119 lượt ban đầu, 12 lượt (ceil 10%) dành riêng cho audit chống quên; 16 lượt khác dành riêng cho anchor; còn 91 lượt có thể huấn luyện. Phép chọn dùng SHA-256 mã lượt, không nhãn. Anchor thực có226 cửa sổ đủ điều kiện, dưới trần256; không dùng để cập nhật trọng số. Audit chỉ được chấm sau khi khóa; không tham gia chọn đối chứng hoặc duyệt cập nhật.

91 lượt thuộc các ngày đánh giá: 86 lượt có ít nhất một dự báo đủ chân trời; **chỉ 81 lượt, 147 clip và 2.397 cửa sổ** thuộc chỉ số chính h16/grid. Trên cả năm ngày, 18/493 clip không đủ chân trời ở các điểm cắt quy định. Mọi phương pháp dùng cùng mặt nạ; danh sách loại chi tiết được công bố trong cohort_audit.json. Không gán điểm0 cho mẫu không có mục tiêu.

Kiểm tra hữu hạn và độ sâu dương tìm được **0 frame unknown**, 33.667 frame none. Do đó không có bằng chứng mất bàn tay theo kiểm tra này gây thất bại V7/V8. Có4.579 bước timestamp giảm và717 bước bằng nhau khi đọc số thực; chưa xác định được nguyên nhân mã hóa. Dùng thứ tự chỉ số frame và **bước quan sát**, không quy đổi chân trời thành giây.

Grid: lịch sử16, stride8, dự báo16 bước là chính và32 bước là phụ. Prefix25%,50%,75% chấm riêng, giả định biết ranh giới và độ dài clip. Nếu clip kết thúc trước đủ chân trời thì loại. Bộ lọc QSR/pose chỉ dùng hiện tại/quá khứ; việc cắt prefix graphlet xảy ra trước lọc.'''
    method_text='''## Cơ chế đã triển khai

Quan hệ tay–vật thể gồm QDC, chiều biến thiên khoảng cách và pose tương đối; PCA32 học ở dữ liệu ban đầu rồi giữ cố định. Lõi Gamma-GWR không nhánh nhãn tạo prototype ngữ cảnh; context được đặt lại trong mỗi cửa sổ16 bước. Bộ giải mã chung đếm phân phối vùng tương lai theo trạng thái, vùng hiện tại, nhóm thời gian lưu; làm trơn về Markov rồi phân phối toàn cục.

Mỗi năm lượt đủ điều kiện tạo tối đa một ứng viên: cập nhật trọng số bằng dữ liệu vừa hoàn tất và replay, chọn trạng thái có lỗi cao với ít nhất20 cửa sổ từ3 lượt, rồi tách bằng k-means2 trên ngữ cảnh đã đến. Mỗi nhánh cần ít nhất5 cửa sổ. Tương lai đã hoàn tất chỉ dùng tính lỗi và học bộ giải mã, không nằm trong đặc trưng suy luận.

Ứng viên và mô hình hiện hành dự báo song song năm lượt tiếp theo. Chỉ duyệt khi Brier giảm ít nhất0,005 và lỗi anchor tăng không quá0,01. Thiếu năm lượt có mục tiêu grid thì từ chối; ứng viên cuối luồng chưa đủ kiểm chứng không được duyệt. Có thể duyệt một cập nhật trọng số/giải mã không có tách; hai loại được đếm riêng.

Tối đa64 trạng thái ban đầu,128 đang hoạt động; replay2048 cửa sổ, tối đa16 mỗi lượt. Mỗi đợt dùng tối đa80 cửa sổ mới và128 replay. API predict / update_completed_recording / snapshot có nhật ký phiên bản, mốc đã học, xác suất và quyết định. Đây là ngưỡng thực nghiệm, không phải bảo đảm lý thuyết chống quên.

Các nền tảng trước2018 và những thích nghi được ghi trong PRIOR_ART.md. Gamma-GWR ở đây là lõi thích nghi QSR/PCA, không tái lập toàn bộ tầng thị giác của bài gốc. Online LDA được chạy lại với alpha1,5, eta0,65, K12 và vocabulary cố định,14 vật thể tự động; khác điều kiện online với12 vật thể thủ công trong luận án. V7/PCA dùng lịch sử tăng dần không cùng ngân sách nhớ V8; no-split/decoder-only là đối chứng thành phần phù hợp hơn để xét đóng góp cấu trúc.'''
    score_text='''## Cách chấm và độ bất định

Mục tiêu là tần suất15 vùng (14 vật thể + none) trong chân trời sau điểm cắt. Unknown bị loại riêng. Brier được tính như trung bình lỗi dự báo one-hot trên các frame tương lai: Σp² − 2p·y + 1, miền0–2. Đây không phải Σ(p−y)² với y là histogram. Trung bình cửa sổ trong từng lượt ghi hình rồi trung bình các lượt; Brier thấp hơn tốt hơn.

Khoảng95% dùng5.000 lần bootstrap theo lượt ghi hình, cùng chỉ số lấy mẫu cho hai phương pháp. Năm seed được trung bình trong từng lượt trước bootstrap, không được coi là năm bộ dữ liệu độc lập. Khoảng này không chứng minh khái quát sang người hoặc căn bếp mới. Chỉ số phụ/prefix/thí nghiệm phân cụm không dùng đổi quyết định chính.

Mức quên là Brier audit cuối trừ ban đầu. Giá trị âm là cải thiện, không phải thiếu dữ liệu. Kiểm tra cuối độc lập với anchor dùng duyệt cập nhật.'''
    gate_text=f'''## Vì sao kết quả chưa thuyết phục

{comparison_table}

Chênh lệch dương là có lợi cho V8. Khoảng của so sánh V8 với V7 học lại và decoder-only đều nằm phía bất lợi. Chênh lệch với no-split là nhỏ và khoảng95% chứa0: chưa có bằng chứng tách trạng thái mang lại lợi ích. Cải thiện so với bản cố định có thể đo được nhưng chỉ2,19%, chưa đạt5%.

V8 và bản bỏ kiểm tra anchor có **kết quả giống hệt nhau ở cả năm seed**: không có ứng viên nào bị loại do tăng lỗi anchor quá0,01 trong lượt đánh giá này. Vì vậy không được tuyên bố kiểm tra bảo toàn đã tạo lợi ích thực nghiệm. Trong80 quyết định đã kiểm chứng qua năm seed có33 được duyệt,32 không đạt mức giảm Brier và25 thiếu đủ năm lượt có mục tiêu chính; các lý do có thể cùng xuất hiện. 23/33 cập nhật được duyệt thực sự có tách.

Trên audit12 lượt độc lập, thay đổi Brier trung bình {v['forgetting']:+.5f}, khoảng95% {interval(next(x['ci95'] for x in instr['forgetting_ci'] if x['method']=='v8'))}. Seed có tăng lỗi lớn nhất là {max(v['forgetting_per_seed']):+.5f}, vẫn dưới0,01. Điều này đạt điều kiện bảo toàn trong tập đã đo, nhưng không bù cho việc chưa chứng minh ích lợi cấu trúc.

Không điều chỉnh ngưỡng, chọn seed hoặc thay đối chứng sau khi thấy các kết quả này.'''
    day_rows=[]
    for m in ['v8','v8_frozen','v7_refit','gamma_gwr','decoder_only','v8_no_split']:
        vals=[]
        for day in protocol()['test_days']:
            ds=[d for d in details if d['method']==m and d['horizon']==16 and d['tag']=='grid' and d['day']==day]
            vals.append(fmt(np.mean([d['brier'] for d in ds])))
        day_rows.append([LABEL[m]]+vals)
    day_table=table(['Phương pháp','07/04','08/04','11/04'],day_rows)
    horizon_rows=[]
    for m in ['v8','v7_refit','decoder_only']:
        vals=[]
        for h,tag in [(32,'grid'),(16,'prefix_0.25'),(16,'prefix_0.5'),(16,'prefix_0.75')]:
            vals.append(fmt(np.mean([d['brier'] for d in details if d['method']==m and d['horizon']==h and d['tag']==tag and d['day']=='all'])))
        horizon_rows.append([LABEL[m]]+vals)
    horizon_text='## Chân trời dài hơn và prefix\n\n'+table(['Phương pháp','h32 grid','h16 prefix25%','h16 prefix50%','h16 prefix75%'],horizon_rows)+'\n\nCác cột có tập đủ điều kiện khác nhau, không so trực tiếp chúng như cùng một tập mẫu. Bảng đầy đủ14 phương pháp ×5 seed × từng ngày ×2 chân trời ×4 kiểu điểm cắt nằm trong stratified_metrics.csv.'
    robot_table=table(['Phương pháp','Đúng vật thể khi có tương tác','Đúng vật thể mới khi chuyển vùng','Chọn none'],[[LABEL[m],f"{100*a[m]['object_accuracy_macro']:.2f}%",f"{100*a[m]['new_object_accuracy_macro']:.2f}%",f"{100*a[m]['none_choice_rate_macro']:.2f}%"] for m in ['current_region','v7_refit','gamma_gwr','decoder_only','v8']])
    robot_text=f'''## Giá trị cho robot còn hạn chế

{robot_table}

Tỷ lệ đúng vật thể là tổng khối lượng mục tiêu trên vật thể được chọn chia khối lượng trên tất cả vật thể, tính từng lượt rồi trung bình. Chọn none được0 thành công vật thể. Cột chuyển vùng chỉ xét khối lượng tương lai thuộc vật thể khác vùng hiện tại; cửa sổ không có khối lượng đó bị loại khỏi mẫu số. Các cửa sổ có thể chồng lặp. Chọn none là một chỉ báo không đưa ra vật thể, chưa phải cơ chế từ chối theo độ tin cậy.

V8 chọn đúng vật thể khi có tương tác {100*v['object_accuracy_macro']:.2f}%, thấp hơn quy tắc giữ vùng hiện tại {100*a['current_region']['object_accuracy_macro']:.2f}%. Với vật thể mới khi chuyển vùng, V8 chỉ đạt {100*v['new_object_accuracy_macro']:.2f}%. Do đó chưa chứng minh giá trị điều hướng quan sát cho robot, dù Brier thấp hơn quy tắc giữ vùng. Lỗi xác suất và quyết định argmax là hai tiêu chí khác nhau; không lấy dự báo none làm thành công quan sát vật thể.'''
    memory_text=f'''## Thời gian và bộ nhớ thực đo

V8 có {min(v['final_states_per_seed'])}–{max(v['final_states_per_seed'])} trạng thái cuối. Replay đạt2048 cửa sổ; anchor226; buffer cuối16. Snapshot đầy đủ khoảng{np.mean([s['checkpoint_bytes'] for s in stats])/2**20:.2f} MiB; riêng tham số mô hình{min(s['model_pickle_bytes'] for s in stats)/1024:.1f}–{max(s['model_pickle_bytes'] for s in stats)/1024:.1f} KiB. Dung lượng lưu trữ không đồng nghĩa RAM.

Đo lại trên300 cửa sổ thực mỗi seed: trung vị dự báo một cửa sổ h16 là{min(s['single_window_h16_ms_median'] for s in stats):.2f}–{max(s['single_window_h16_ms_median'] for s in stats):.2f} ms; p95 là{min(s['single_window_h16_ms_p95'] for s in stats):.2f}–{max(s['single_window_h16_ms_p95'] for s in stats):.2f} ms. Bao gồm PCA, hồi quy ngữ cảnh GWR và bộ giải mã, chưa gồm thu skeleton/robot hay trích QSR. Không phải độ trễ robot đầu-cuối.

Khởi tạo GWR đo riêng{min(s['measured_initial_fit_seconds'] for s in stats):.2f}–{max(s['measured_initial_fit_seconds'] for s in stats):.2f}s; V8 chạy luồng đánh giá và ghi kết quả trung bình{v['wall_seconds_mean']:.2f}s/seed, trong đó cập nhật và kiểm tra ứng viên khoảng{v['update_seconds_mean']:.2f}s. Một số biến thể dùng bản sao cùng mô hình khởi tạo nên initial_fit_seconds nhỏ trong runner không phải thời gian huấn luyện từ đầu.

Runner không đo được peak RSS (để null). Phép đo Windows riêng sau benchmark ghi peak working set{min(s['peak_working_set_bytes'] for s in stats)/2**20:.1f}–{max(s['peak_working_set_bytes'] for s in stats)/2**20:.1f} MiB, gồm Python, thư viện, dữ liệu đã nạp và mô hình audit. Không gán số này thành peak huấn luyện riêng của từng phương pháp. Thời gian chịu ảnh hưởng máy và tải đồng thời; không có phép đo robot vật lý.'''
    sec_rows=[]
    sec_labels={'v7_2017':'V7-2017','pca32_kmeans':'PCA32+k-means (giao thức clip)','v8_initial_clip':'V8 biểu diễn ban đầu → histogram trạng thái → k-means','v8_final_clip':'V8 biểu diễn cuối → histogram trạng thái → k-means'}
    for m,label in sec_labels.items():
        ss=[s for s in secondary['results'] if s['method']==m]
        sec_rows.append([label,fmt(np.mean([s['v_measure'] for s in ss])),fmt(np.mean([s['ari'] for s in ss]))])
    clip_text='''## Phân cụm clip: kết quả phụ thăm dò

Giao thức này được khai báo sau khi khóa benchmark dự báo; không dùng chọn V8. Toàn bộ493 clip tham gia học đầu phân cụm và chấm điểm (transductive), K=11 đã biết. V8 dùng biểu diễn cố định ở checkpoint ban đầu/cuối, histogram số lần trạng thái xuất hiện trong clip, chuẩn hóaL2, rồi k-means11 với20 khởi tạo. V7/PCA gọi lại mã lịch sử trên cùng493 clip. Mọi gán cụm được lưu trước khi đọc nhãn hành vi để chấm.

'''+table(['Phương pháp','V-measure','ARI'],sec_rows)+'''

Đây là phép đánh giá clip riêng, không xem một trạng thái trung gian như một lớp hành vi hoàn chỉnh và không chứng minh tổng quát hóa trên clip mới. Toàn bộ kết quả từng seed và gán cụm đã lưu. Điểm V7 lịch sử thắng LDA ở phép phân cụm không có nghĩa V8 thắng trong dự báo.'''
    case_rows=[]
    for label,group in [('Bất lợi',cases['largest_v8_disadvantages'][:3]),('Có lợi',cases['largest_v8_advantages'][:2])]:
        for row in group:case_rows.append([label,', '.join(row['clips']),fmt(row['v8']),fmt(row['v7_refit']),f"{row['v8_minus_v7']:+.5f}"])
    case_text='## Trường hợp thất bại và phản ví dụ\n\n'+table(['Loại so với V7','Clip trong lượt','V8','V7 học lại','V8 − V7'],case_rows)+'''\n\nVí dụ được chọn hậu nghiệm theo chênh lệch Brier từng lượt, trung bình5 seed, để mô tả cả hai chiều; không dùng chọn tham số. Mã lượt đầy đủ và mọi trường hợp trong failure_cases.json. Chưa phân tích video bằng người đánh giá để kết luận nguyên nhân ngữ nghĩa; không tự gán câu chuyện “tay ở bồn rửa” cho các clip này.'''
    verify_text=f'''## Kiểm chứng và giới hạn kết luận

Mười kiểm tra đạt: tính nhân quả, không dùng nhãn, ánh xạ unknown, khoảng cách GWR/vector hóa, lưu–chạy tiếp, không duyệt sớm, tách lượt, giới hạn nhớ và Brier. Tính lại **{e['verification']['saved_active_predictions_rescored']:,} dự báo** của140 lượt chạy; sai lệch Brier lớn nhất {e['verification']['maximum_brier_discrepancy']:.2e}. Mục tiêu đã lưu cũng khớp lại chuỗi vùng nguồn; **{e['verification']['gates_recomputed']} quyết định** ứng viên được tính lại.35 checkpoint GWR được kiểm tra lại bộ nhớ và lỗi audit. Băm mã đã khóa vẫn khớp.

Các kiểm tra này giảm nguy cơ lỗi triển khai đã xét, không chứng minh mọi lỗi đều vắng mặt. Tập audit chỉ12 lượt; dữ liệu cùng môi trường, ranh giới clip được cho trước; mapping vùng từ khoảng cách không đồng nghĩa tiếp xúc vật thể hay hiểu affordance. Một số lượt quá ngắn không tham gia chấm chính, các cửa sổ chồng lặp. Chưa có thí nghiệm CAD-120, người mới hoặc robot thực.

Nguồn CAD-120 được lần theo [trang tác giả](https://cs.stanford.edu/~asaxena/projects-page.html): host pr.cs.cornell.edu không phân giải được ở môi trường này; đường dẫn Cornell được tác giả liên kết trả404. Không tải được archive gốc để kiểm tra, nên số lần chạy CAD-120 bằng0. Không dùng bản đóng gói không rõ nguồn, dữ liệu giả hoặc chuyển bounding box2D thành tọa độ3D.

V8 đầy đủ và các đối chứng dùng nền tảng trước2018. Bảng đối chiếu công trình trước/sau2018 trong PRIOR_ART.md phân biệt phần kế thừa và phần đề xuất; chưa có cơ sở tuyên bố không trùng với mọi nghiên cứu trước.'''
    next_text='''## Hướng nghiên cứu tiếp theo có căn cứ

Giữ V8 này làm kết quả âm và đường chuẩn. Vấn đề cần giải là học được dự báo chuyển sang vật thể mới mà chỉ cập nhật decoder hiện đã làm tốt hơn việc đổi prototype. Một phiên bản kế tiếp nên thử tách theo khác biệt phân phối chuyển tiếp của các lịch sử, với bộ định tuyến quá khứ ổn định và kiểm tra riêng đóng góp cấu trúc; các ý tưởng này còn cần thực nghiệm, không phải kết quả đã đạt.

Trước lượt đánh giá mới phải đăng ký lại cấu hình trên phần phát triển và đối chiếu mạnh với decoder-only/no-split, duy trì audit độc lập. Không tiếp tục chỉnh V8 theo điểm các ngày07/08/11 đã công bố rồi gọi chúng là kiểm tra chưa thấy. CAD-120 chỉ chạy khi có archive tác giả xác minh được và bộ chuyển đổi đúng hình học dữ liệu.'''
    title='V8 có học thêm nhưng chưa chứng minh được lợi ích của việc tách trạng thái'
    report='\n\n'.join(['# '+title,'Báo cáo sơ bộ · Leeds Kitchen · dữ liệu ghi tháng04/2016 · phiên bản thực nghiệm v2\n\nThời điểm tổng hợp UTC: '+datetime.now(timezone.utc).isoformat(),summary,
      '## Kết quả chính đầy đủ\n\n'+main_table,score_text,gate_text,'## Kết quả từng ngày\n\n'+day_table,horizon_text,robot_text,data_text,method_text,memory_text,clip_text,case_text,verify_text,next_text,
      '## Mã nguồn, bằng chứng và chạy lại\n\nMã và hướng dẫn: `D:\\KLTN\\research/2026-10-26_predictive-structure\\README.md`. Dự báo, nhật ký và bảng số: `D:\\KLTN\\research/2026-10-26_predictive-structure\\outputs\\v2`. Tài liệu gốc, nguồn tải, mã băm: `references` và `cache/data_manifest.json`. V7 và lượt lỗi v1 được giữ nguyên. Báo cáo tương tác cùng số liệu: thư mục `report-app` cạnh tài liệu này. Chưa gửi báo cáo cho cô hoặc công bố bên ngoài.',
      (ROOT/'PRIOR_ART.md').read_text(encoding='utf-8').replace('# Đối chiếu','## Đối chiếu',1)])+'\n'
    dest=WORK/'archive/progress-reports/09_V8';(dest/'BAO_CAO_V8.md').write_text(report,encoding='utf-8')
    report_snapshot.run();snapshot=read(ROOT/'reviewed_report.json');app=dest/'report-app';prior=read(app/'src/data.json')
    snapshot['id']=prior['id'];snapshot['title']=title;snapshot['buildStatus']='complete'
    # Static prose is still editable in the report; measured values live in queries.
    sections=[('ablation:body',gate_text),('robot:body',robot_text),('horizons:body',horizon_text),('data:body',data_text),('method:body',method_text),('score:body',score_text),('resources:body',memory_text),('clustering:body',clip_text),('cases:body',case_text),('verification:body',verify_text),('next:body',next_text),('prior:body',(ROOT/'PRIOR_ART.md').read_text(encoding='utf-8').replace('# Đối chiếu','## Đối chiếu',1))]
    # RichNarrative supports prose but not GFM tables. Quantitative tables use
    # reviewed rows in real DataComponents; literature table becomes readable prose.
    authored=[]
    source_files={'ablation:body':'comparisons.csv','robot:body':'evaluation.json','horizons:body':'stratified_metrics.csv','clustering:body':'secondary_clip_metrics.json','cases:body':'failure_cases.json'}
    for ident,text in sections:
        parts=[];cursor=0
        pattern=re.compile(r'^\|.*\|\n\|[-| ]+\|\n(?:\|.*\|\n?)+',re.M)
        for index,match in enumerate(pattern.finditer(text)):
            if match.start()>cursor:parts.append({'kind':'text','text':text[cursor:match.start()].strip()})
            lines=match.group().strip().splitlines();cells=lambda line:[c.strip() for c in line.strip('|').split('|')]
            headers=cells(lines[0]);values=[cells(line) for line in lines[2:]]
            if ident=='prior:body':
                parts.append({'kind':'text','text':'\n\n'.join('**'+v[0]+'**. '+v[1]+'\n\nPhần V8 cần chứng minh: '+v[2] for v in values)})
            else:
                query=ident.replace(':','_')+'_table_'+str(index);component=ident+'-table-'+str(index)
                structured=[{str(i):value for i,value in enumerate(row)} for row in values]
                snapshot['queries'][query]={'rows':structured,'source':{'label':'Bảng thực nghiệm V8 đã đối soát',
                    'files':[str(OUT/source_files[ident])],
                    'evidenceFlow':[{'title':'Bảng báo cáo','detail':'build_report.py reads verified result files, averages the five locked seeds where stated, and rounds displayed values. No model fitting or parameter selection.'}]}}
                parts.append({'kind':'table','queryId':query,'id':component,'headers':headers,'title':text.splitlines()[0].lstrip('# ')})
            cursor=match.end()
        if cursor<len(text):parts.append({'kind':'text','text':text[cursor:].strip()})
        authored.append({'id':ident,'parts':parts})
    save(app/'src/data.json',snapshot)
    save(app/'src/content/report/narrative.json',{'summary':summary,'sections':authored,
      'sourcePreviews':{
        'https://www.bactra.org/CSSR/':{'title':'CSSR: Causal State Splitting Reconstruction','summary':'Tài liệu phương pháp xây dựng trạng thái dự báo từ lịch sử; vì vậy ý tưởng gom/tách theo tương lai không tự nó là mới.','source':'Trang nghiên cứu CSSR','approvedForReport':True},
        'https://www.cs.columbia.edu/~blei/papers/HoffmanBleiBach2010d.pdf':{'title':'Online Learning for Latent Dirichlet Allocation','summary':'Online variational Bayes cho LDA; nền tảng đối chứng online LDA được thích nghi trong benchmark này.','source':'Hoffman, Blei & Bach, 2010','approvedForReport':True}}})
    print('Report written:',dest/'BAO_CAO_V8.md')

if __name__=='__main__':run()
