"""Render a dated research readout only from saved verified measurements."""
from datetime import datetime,timezone
from pathlib import Path
import json
import study as s

DEST=s.HERE.parent/'archive/progress-reports/10_HUONG_SAU_V8'
APP=DEST/'report-app'

def label(method):
    named={'decoder_only':'Gamma-GWR: chỉ cập nhật bộ giải mã','global_prior':'Phân phối phổ biến','markov_duration':'Markov vùng + thời gian lưu','no_transition':'Luôn dự báo không chuyển sang vật thể mới','v7_frozen':'V7 cố định cả cụm và giải mã','v7_refit':'V7 học lại cả cụm và giải mã',
        'v7_refit_growing':'V7 xây lại cụm, lịch sử tăng dần','v7_decoder_growing':'V7 giữ cụm, tính lại giải mã từ lịch sử','v7_refit_bounded':'V7 xây lại cụm, bộ nhớ giới hạn','v7_decoder_bounded':'V7 giữ cụm, giải mã từ bộ nhớ giới hạn'}
    if method in named:return named[method]
    forest=method.startswith('forest_');method=method.removeprefix('forest_')
    suffix=' — học lại' if method.endswith('_refit') else ' — cố định';kind=method.rsplit('_',1)[0]
    names={'region_dwell':'Vùng hiện tại + thời gian lưu','region_bag':'Lịch sử vùng bỏ thứ tự','region_order':'Lịch sử vùng giữ thứ tự','region_shuffled':'Lịch sử vùng xáo thứ tự','qsr_current':'QSR/tư thế hiện tại','qsr_bag':'Lịch sử QSR lấy trung bình','qsr_order':'Lịch sử QSR giữ thứ tự','qsr_shuffled':'Lịch sử QSR xáo thứ tự'}
    return ('Extra-Trees: ' if forest else 'Logistic: ')+names.get(kind,kind)+suffix

def main():
    e=s.read(s.OUT/'evaluation.json');n=s.read(s.HERE/'outputs/nonlinear_v1/evaluation.json');v=s.read(s.HERE/'outputs/v7_update_v1/evaluation.json');inc=s.read(s.HERE/'outputs/incremental_v1/evaluation.json')
    api=(s.HERE/'online-api-tests.log').read_text(encoding='utf-8',errors='replace')
    assert 'OK' in api
    a={r['method']:r for r in e['overall'] if r['horizon']==16};ii={r['target']:r for r in inc['overall']}
    snapshot_checks=s.read(s.OUT/'fresh_process_snapshot_checks.json')
    queries={};sections=[];markdown=[]
    title='V7 có thể cập nhật rẻ hơn; lợi ích của thứ tự hành vi vẫn chưa được chứng minh'
    def text(identity,body):
        sections.append({'id':identity,'kind':'text','text':body});markdown.append(body)
    def table(identity,title,headers,rows,source,definition):
        reviewed=[{headers[i]:str(value) for i,value in enumerate(row)} for row in rows]
        queries[identity]={'rows':reviewed,'source':{'label':title,'files':[str(source)],'sourceUrls':['https://archive.researchdata.leeds.ac.uk/235/'],
            'metricDefinitions':[{'label':title,'definition':definition,'componentIds':[identity]}],
            'evidenceFlow':[{'title':'Dữ liệu gốc','detail':'Leeds skeleton/robot text + 14 object centres; original archive and source hashes preserved in research/2026-09-07_duckworth-reproduction/source_manifest.json.'},
                            {'title':'Giao thức','detail':'Recording-disjoint development and retrospective final days; five seeds 101–105. Future geometry is a target only after the recording completes.'},
                            {'title':'Kiểm tra số liệu','detail':'Saved probabilities rescored, averaged within recording and across five seeds. Paired recording bootstrap 5000 draws where intervals are shown.'}]},
            'methods':[{'language':'text','code':f'Read {Path(source).name}; select the documented rows; format numeric values for this table. {definition}'}]}
        first_numeric=2 if identity in ('history-ci','v7-factor-results','v7-days') else 1
        sections.append({'id':identity,'kind':'table','title':title,'headers':headers,'queryId':identity,'numericColumns':list(range(first_numeric,len(headers)))})
        markdown.append('### '+title+'\n\n| '+' | '.join(headers)+' |\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows))
    text('summary',f'''Thực nghiệm ngày 13/10/2026; báo cáo hoàn thiện ngày 14/10/2026. Dữ liệu ghi hình tháng 4/2016.

## Kết luận gửi cô

**Chưa có bằng chứng để tiếp tục coi tách trạng thái theo thứ tự quá khứ của V8 là hướng cải tiến đã thành công.** Lịch sử quan sát có thêm thông tin, nhưng trên các mô hình được thử, giữ thứ tự chưa cho lợi ích đáng tin cậy so với bỏ hoặc xáo thứ tự. Mô hình phi tuyến Extra-Trees cũng chưa đảo ngược kết luận này.

**Đã triển khai một cải tiến cụ thể về chi phí cập nhật cho V7:** giữ bộ biểu diễn ban đầu, chỉ cộng dồn thống kê tương lai. So với bản giữ cùng bộ biểu diễn nhưng tính lại bộ giải mã từ toàn bộ lịch sử, xác suất dự báo trùng nhau trên mọi mẫu đã kiểm tra; CPU cập nhật giảm **{100*ii['occupancy']['cpu_saving_fraction']:.2f}%** ở mục tiêu cũ và **{100*ii['new_event']['cpu_saving_fraction']:.2f}%** ở mục tiêu vật thể mới. Không cần phát lại cửa sổ cũ để cập nhật bộ giải mã.

**Giới hạn quan trọng:** đây chưa phải cải tiến độ chính xác so với V7 xây lại cả cụm. Brier cũ là **{ii['occupancy']['brier']:.5f}**, so với **0,33989** của V7 học lại toàn bộ. Phép cộng dồn thống kê là nguyên lý đã biết; không được trình bày nó như một thuật toán thống kê mới. Giá trị hiện có là một hệ thống cập nhật rẻ hơn có kiểm chứng tương đương, cùng nghiên cứu đối chứng chỉ ra thành phần nào chưa có lợi ích.

Báo cáo này ghi kết quả thực nghiệm và một hướng phát triển khả thi. **Chưa đủ để tự khẳng định đã hoàn tất đóng góp phương pháp mới hoặc kiểm chứng robot thực tế cho khóa luận.**''')
    text('question','''## Câu hỏi, dữ liệu và điều đã khóa

Câu hỏi trước khi thêm cơ chế mới: biết quá khứ có giúp dự báo vật thể tiếp theo hơn chỉ biết vùng hiện tại và thời gian lưu lại không? Sau đó: lợi ích của V7 học lại đến từ xây lại cụm hay từ bổ sung thống kê tương lai?

Nguồn là [Leeds Kitchen gốc](https://archive.researchdata.leeds.ac.uk/235/): 493 clip, 210 lượt ghi hình, 67.486 frame và 14 tâm vật thể tự động. Dùng skeleton, vị trí robot và các tâm vật thể được cung cấp, không học trực tiếp toàn bộ từ video. Nhãn hành vi không đi vào huấn luyện hoặc chọn tham số. Gần một tâm trong 0,5 m chỉ là quy tắc hình học; không đồng nghĩa tiếp xúc thật hay biết affordance.

Phần được phép của ngày 05/04 phát triển mô hình; 06/04 chọn tham số; khởi tạo lại bằng 05+06 rồi dự báo các ngày 07, 08 và 11/04 trước khi học từng lượt. Giữ nguyên 12 lượt audit và 16 lượt anchor ngoài huấn luyện/chọn tham số. Năm seed 101–105 đều được công bố. Đây là đánh giá **hồi cứu**, do Leeds đã được xem xét từ V7/V8. Kiểm tra phi tuyến và tách thành phần V7 là các nghiên cứu tiếp nối thăm dò, không phải một tập kiểm tra mới chưa từng được nhìn thấy.

Chỉ số chính có 2.397 cửa sổ từ 81 lượt, trong đó 486 cửa sổ có sự kiện vật thể mới, thuộc 60 lượt. Các cửa sổ có thể chồng lặp. Tính trung bình trong mỗi lượt rồi trung bình lượt; năm seed được trung bình trong lượt trước bootstrap 5.000 lần. Không coi 5 seed là 5 bộ dữ liệu độc lập. Tập audit nhỏ nên các khoảng bất định về quên còn rộng.''')
    text('targets','''## Hai loại Brier đang trả lời hai câu hỏi khác nhau

**Mục tiêu cũ — tỷ lệ vùng trong tương lai:** một phân phối xác suất được chấm trên từng frame của 16 bước kế tiếp rồi lấy trung bình. Với histogram tương lai q, điểm là `sum(p²) − 2 p·q + 1`. Thứ tự trong cửa sổ tương lai không ảnh hưởng điểm này.

**Mục tiêu mới — vật thể khác đầu tiên:** lấy vật thể khác vùng hiện tại xuất hiện ít nhất ba quan sát tương lai liên tiếp, với cả ba nằm trong chân trời 16 bước. Nếu đang ở `none`, lấy vật thể đầu tiên đáp ứng điều kiện. Nếu không có, mục tiêu là `không có vật thể mới trong chân trời`. Brier là `sum((p − onehot(y))²)` với 15 khả năng. Ví dụ hiện tại A, tương lai `B B A C C C ...` thì đích là C, vì B chưa đủ ba bước liên tiếp. Nếu tương lai thiếu đủ 16 bước, loại mẫu, không gán “không có sự kiện”.

Không so con số Brier giữa hai mục tiêu để kết luận phương pháp tốt lên. `none` là một quan sát hình học; “không có vật thể mới” là một kết quả tương lai khác. `unknown` bị loại riêng. Cả hai giao thức dùng bước quan sát, chưa đổi sang giây. H32 được báo cáo riêng trong bảng dữ liệu đầy đủ.''')
    text('methods','''## Các tên phương pháp có nghĩa gì?

**V7 học lại:** QSR graphlet của các clip đã hoàn tất → log-count/TF-IDF → đồ thị lân cận và spectral clustering 11 cụm. Khi dự báo, graphlet chỉ lấy phần clip đã đến; dùng 5 lân cận để gán cụm. Bộ giải mã thống kê tương lai theo cụm, vùng hiện tại và thời gian lưu lại, làm trơn về Markov rồi phân phối chung. “Học lại” nghĩa là sau mỗi năm lượt ghi hình, xây lại từ vựng, trọng số, đồ thị, cụm và bộ giải mã. “Cố định” giữ tất cả thành phần như ban đầu.

**Gamma-GWR chỉ cập nhật bộ giải mã:** dùng biểu diễn ngữ cảnh Gamma-GWR đã học ban đầu; giữ các nguyên mẫu và chỉ sửa thống kê dự báo. Đây là đối chứng `decoder_only` từ V8. Nó khác **V7 giữ cụm, chỉ cập nhật giải mã** trong phép tách thành phần mới: hai mô hình dùng bộ biểu diễn khác nhau.

**Các phép thử lịch sử:** dùng cùng hồi quy logistic đa lớp với điều chuẩn L2, mục tiêu tự tạo từ hình học. Bản vùng/thời gian lưu là đối chứng đơn giản. Bản “bỏ thứ tự” thêm histogram 16 vùng đã qua hoặc trung bình QSR. Bản “giữ thứ tự” thêm chuỗi 16 vùng, hoặc bốn nhóm QSR theo thứ tự, mỗi nhóm bốn bước. Bản “xáo” xáo 15 quan sát quá khứ, giữ quan sát hiện tại, ở cả huấn luyện lẫn suy luận. QSR hiện tại đã chứa bộ lọc nhân quả ngắn và sai phân, nên không phải tín hiệu hoàn toàn không có lịch sử.

“Cố định” ở các phép thử này nghĩa là không học thêm trong các ngày đánh giá; “học lại” nghĩa là học trên bộ nhớ tối đa 2.048 cửa sổ, tối đa 16 mỗi lượt, sau mỗi năm lượt đã dự báo xong. Cả tám cấu hình logistic chọn C=0,3 trên ngày phát triển. Extra-Trees là mô hình cây phi tuyến đã công bố năm 2006, dùng để kiểm tra giới hạn của phép thử tuyến tính; 128 cây, chọn kích thước lá trong 4/16/64 bằng ngày phát triển, kết quả chọn 64.

Phần tạo cụm của V7/Gamma-GWR không dùng nhãn hành vi. Tuy vậy K=11 là cấu hình kế thừa từ V7, không phải số hành vi mới do hệ thống tự khám phá trong thực nghiệm này. Phần dự báo có đích học tự tạo từ dữ liệu tương lai đã hoàn tất, nên gọi chính xác là **tự giám sát bằng dự báo**.''')
    def f(x):return 'Không xác định' if x is None else f'{x:.5f}'
    table('history-results','Dự báo vật thể mới: các phép thử lịch sử và đối chứng',['Phương pháp','Brier ↓','Δ lỗi audit ↓'],[[label(r['method']),f(r['brier']),f(r['audit_forgetting'])] for r in e['overall'] if r['horizon']==16],s.OUT/'evaluation.json','H16 event one-hot Brier, recording macro, five seeds. Audit change = final minus initial. Lower is better; 0 for frozen models.')
    text('history-meaning','''Cấu hình có thứ tự được chọn trên tập phát triển là QSR theo bốn nhóm thời gian. Nó giảm Brier **4,81%** so với vùng hiện tại + thời gian lưu, nhưng không tốt hơn QSR lấy trung bình. Nghĩa là có bằng chứng cho **thêm thông tin quá khứ**, chưa có bằng chứng cho **giá trị riêng của thứ tự** đủ để biện minh việc tách thêm trạng thái như V8.

Các mô hình logistic học lại giảm lỗi mới nhưng làm tăng lỗi audit khoảng 0,05–0,07. Không thể đánh giá tự học chỉ bằng điểm trên dữ liệu mới. Kiểm tra phi tuyến bên dưới cũng không chứng minh lợi ích riêng của thứ tự; đây không phải bằng chứng rằng mọi dạng lịch sử đều vô ích, vì chỉ thử một số biểu diễn và họ mô hình trong lịch sử 16 bước.''')
    table('history-ci','Kiểm tra phần đóng góp riêng của thứ tự',['Ứng viên','Đối chứng','Brier đối chứng − ứng viên','Khoảng 95%'],[[label(r['candidate']),label(r['reference']),f(r['gain_reference_minus_candidate']),f"[{r['ci95'][0]:.5f}; {r['ci95'][1]:.5f}]"] for r in e['comparisons'][:6]],s.OUT/'evaluation.json','Positive gain favours the candidate; paired recording bootstrap 5000. Candidate selected using development, not final scores. Intervals not adjusted for all exploratory comparisons.')
    table('forest-results','Kiểm tra bằng mô hình phi tuyến đã có — Extra-Trees',['Phương pháp','Brier vật thể mới ↓'],[[label(r['method']),f(r['brier'])] for r in n['overall']],s.HERE/'outputs/nonlinear_v1/evaluation.json','Fixed encoder/predictor, same event target and cohort; CIs and all development leaf-size scores retained in nonlinear_v1.')
    text('v7-factorial','''## V7 cần xây lại cụm đến mức nào?

Để tách đúng nguyên nhân, bốn phiên bản bắt đầu từ cùng một V7. Hai bản dùng lịch sử tăng dần; hai bản cập nhật từ bộ nhớ giới hạn. Trong mỗi cặp, một bản xây lại cả biểu diễn và giải mã, bản còn lại giữ biểu diễn ban đầu và chỉ tính lại giải mã. Kết quả trên cùng chính sách lưu dữ liệu mới là phép so sánh thành phần thích hợp.

Với mục tiêu cũ, giữ cụm làm Brier tăng trung bình 0,00098; khoảng 95% là [−0,00151; 0,00350]. Điều này ủng hộ việc nghiên cứu cách giảm chi phí cập nhật khi chấp nhận biên kém hơn không quá 0,005 đã đặt cho phép chẩn đoán. Với mục tiêu vật thể mới, khoảng tăng lỗi là [−0,00052; 0,00912], nên chưa chứng minh được biên tương đương 0,005.

V7 xây lại từ bộ nhớ giới hạn đạt Brier vật thể mới tốt hơn về điểm trung bình, nhưng audit tăng 0,01727 và seed xấu nhất tăng 0,02740. Chưa thể nhận đây là phương pháp giữ kiến thức cũ thành công.''')
    table('v7-factor-results','Tách chi phí xây lại cụm khỏi cập nhật bộ giải mã',['Mục tiêu','Phương pháp','Brier ↓','Δ audit ↓','CPU cập nhật (s)'],[[('Tỷ lệ vùng' if r['target']=='occupancy' else 'Vật thể mới'),label(r['method']),f(r['brier']),f(r['forgetting']),f"{r['update_cpu_seconds']:.3f}"] for r in v['overall']],s.HERE/'outputs/v7_update_v1/evaluation.json','Mean CPU seconds across seeds for all updates of that stream; no source feature extraction included. Different targets must not be compared by Brier magnitude.')
    table('v7-days','V7 theo từng ngày dữ liệu — Brier H16',['Mục tiêu','Phương pháp','07/04','08/04','11/04'],[[('Tỷ lệ vùng' if r['target']=='occupancy' else 'Vật thể mới'),label(r['method']),*[f(r['day_brier'][day]) for day in s.CFG['final_days']]] for r in v['overall']],s.HERE/'outputs/v7_update_v1/evaluation.json','Recording-macro Brier within each day, five seeds. These are descriptive day means; overall score weights recordings, not days equally. Incremental version has exactly the same forecasts as v7_decoder_growing. No causal attribution of day differences.')
    text('incremental-method','''## Cải tiến đã triển khai: cập nhật thống kê đủ, không tính lại lịch sử

Khi bộ biểu diễn giữ nguyên, một cửa sổ cũ luôn thuộc cùng cụm. Bộ giải mã chỉ cần các tổng đếm cho ba cấp: toàn cục; vùng hiện tại + thời gian lưu; và cụm + vùng hiện tại + thời gian lưu. Vì vậy có thể giữ những tổng này và cộng phần dữ liệu mới sau khi lượt ghi hình kết thúc. Không cần phân cụm lại từng cửa sổ cũ rồi tính tổng từ đầu.

Ví dụ một trạng thái từng có tổng 7 lần hướng tới A, 3 lần hướng tới B. Sau lượt mới quan sát thêm 2 lần A và 1 lần B, chỉ cần cập nhật thành 9 và 4. Bộ làm trơn và công thức xác suất giữ nguyên. Với mục tiêu tỷ lệ vùng, mỗi cửa sổ đóng góp một vector tỷ lệ thay cho một lần đếm one-hot; phép cộng vẫn áp dụng.

Trong triển khai, sau mỗi năm lượt đã hoàn tất, gán cụm tối đa 80 cửa sổ mới một lần rồi cộng thống kê. Lưu bộ mã hóa ban đầu và các bảng đếm hữu hạn; không giữ cửa sổ cũ để replay. Từ điển histogram toàn clip ban đầu được bỏ khỏi gói suy luận vì không được dùng sau khi encoder đã cố định. Số cụm và từ vựng không tăng: đây là giới hạn khi gặp hành vi hoặc quan hệ mới ngoài biểu diễn ban đầu.

Đã cung cấp giao diện `predict`, `update_completed_recording`, `snapshot` và nạp lại snapshot. Lưu giữa một đợt cập nhật rồi chạy tiếp được kiểm tra trên dữ liệu thật; từ chối lượt bị trộn, lặp hoặc đến sai thứ tự. Dự báo chỉ nhận danh sách trường quan sát cho phép, không nhận mục tiêu tương lai hay nhãn hành vi.''')
    table('incremental-results','Cập nhật cộng dồn so với tính lại cùng bộ giải mã',['Mục tiêu','Brier','CPU cộng dồn (s)','CPU tính lại (s)','Giảm CPU','Sai khác xác suất lớn nhất'],[[('Tỷ lệ vùng' if r['target']=='occupancy' else 'Vật thể mới'),f(r['brier']),f"{r['incremental_update_cpu_seconds']:.5f}",f"{r['replay_reference_update_cpu_seconds']:.5f}",f"{100*r['cpu_saving_fraction']:.2f}%",f"{r['max_probability_difference']:.1e}"] for r in inc['overall']],s.HERE/'outputs/incremental_v1/evaluation.json','Same-process paired CPU measurements: classify new windows and add counts versus classify all retained windows and refit counts, using same frozen V7 encoder. Averaged across five seeds. Not total end-to-end robot latency or comparison to graph refit.')
    text('resource-limits',f'''Bản cộng dồn có Brier hoàn toàn trùng bản V7 giữ cụm và tính lại giải mã từ lịch sử trên 2.397 cửa sổ mỗi seed. Tính cả hai mục tiêu và năm seed, đã so **23.970 phân phối dự báo**, sai khác xác suất lớn nhất bằng 0 trong lần chạy này. Đây **không phải** so với V7 xây lại cả cụm.

Thời gian wall trung bình của cập nhật mục tiêu cũ là 0,16274 s so với 9,87191 s; mục tiêu mới là 0,14767 s so với 7,70821 s, tính toàn bộ luồng mỗi seed. Gói tham số cuối khoảng {ii['occupancy']['final_model_bytes']/2**20:.2f} MiB và {ii['new_event']['final_model_bytes']/2**20:.2f} MiB. Đây là dung lượng tuần tự hóa của lõi mô hình, không phải RAM của toàn tiến trình. Bộ chờ thực đo tối đa 78/75 cửa sổ mới, trần 80; không có cửa sổ cũ dùng để replay. Trình benchmark vẫn giữ lịch sử cho đối chứng và nạp dữ liệu, nên không gán RAM tiến trình đó cho riêng bản triển khai.

Thời gian nêu trên chỉ đo bước cập nhật thống kê và gán cụm cần thiết, không gồm camera, tracking, trích QSR/graphlet hoặc chạy robot. CPU có độ phân giải hữu hạn và chịu ảnh hưởng phần cứng. Không suy ra rằng toàn bộ hệ thống robot nhanh hơn 98%.''')
    text('robot','''## Giá trị cho robot: còn khoảng trống lớn

Trong bài toán vật thể mới, V7 học lại chọn đúng đích **63,38% khi buộc chọn trong 14 vật thể và chỉ chấm các cửa sổ thật sự có sự kiện**. Nhưng nếu lấy argmax trên cả 15 khả năng, gồm “không có sự kiện”, tỷ lệ chọn đúng đích trên các cửa sổ có sự kiện chỉ **4,82%**. Hai mẫu số/cách ra quyết định khác nhau; không được nói robot dự báo đúng 63% toàn bộ tương tác.

V7 học lại chọn khả năng không có sự kiện ở **98,31%** cửa sổ theo trung bình lượt. Điều này cho thấy cần nghiên cứu chính sách quan sát có chi phí, độ tin cậy và khả năng từ chối rõ ràng. Chưa đo robot vật lý, chuyển camera, va chạm hoặc thời gian phục vụ; không suy diễn các hiệu quả đó từ Brier. Bản cộng dồn giữ cùng xác suất với bộ giải mã tham chiếu, nên tự nó không giải quyết hạn chế ra quyết định này.''')
    text('novelty','''## Phần kế thừa và phần có thể làm thành nghiên cứu

[CSSR 2004](https://www.bactra.org/CSSR/) đã nghiên cứu trạng thái dự báo; [mô hình Markov có độ dài ngữ cảnh thay đổi](https://www.cs.cmu.edu/afs/cs.cmu.edu/project/jair/pub/volume22/begleiter04a.pdf) cũng có nền tảng trước 2018. [Koppula và Saxena 2013](https://proceedings.mlr.press/v28/koppula13.html) đã nghiên cứu quan hệ người–vật thể cho dự báo. Gamma-GWR, online LDA và cập nhật thống kê đủ đều là kiến thức kế thừa. Extra-Trees là [phương pháp năm 2006](https://doi.org/10.1007/s10994-006-6226-1), được dùng làm phép thử, không phải đóng góp mới.

Hướng có bằng chứng để phát triển tiếp là **học tăng dần hiệu quả về tài nguyên trên biểu diễn hành vi ổn định**, đánh đổi độ thích nghi cấu trúc và giữ kiến thức cũ. Có thể phát biểu câu hỏi khóa luận: khi nào cần học lại cấu trúc hành vi, và khi nào chỉ cập nhật tri thức dự báo là đủ? Bản cộng dồn là một mốc đối chứng mạnh, rẻ và có chứng minh tương đương về thống kê. Muốn nhận một cơ chế mới là đóng góp chính, phải phát triển và kiểm chứng chính sách thay đổi biểu diễn khi thật sự cần, vượt cập nhật giải mã đơn giản và giải quyết được quên; phần đó **chưa được chứng minh ở đây**.

Không tiếp tục thêm tách trạng thái V8 theo mặc định. Không gọi việc thay Brier cũ bằng mục tiêu mới là một cải tiến mô hình. Cần kiểm chứng ngoài Leeds và đánh giá chính sách quan sát phù hợp nhu cầu robot trước khi kết luận giá trị ứng dụng. CAD-120 vẫn chưa có benchmark đã xác minh nguồn gốc trong dự án; không thay bằng dữ liệu giả.''')
    text('verification',f'''## Kiểm chứng, nguồn và các giới hạn còn lại

Đã tính lại **497.640** dự báo của phép thử tuyến tính, **95.880** dự báo Extra-Trees, **95.880** dự báo tách thành phần V7 và **23.970** dự báo cộng dồn. Đây là số dòng của nhiều phương pháp/seed, không phải số mẫu dữ liệu độc lập. Sai khác khi tính lại điểm tuyến tính tối đa 6,66×10⁻¹⁶; các giao thức dùng cùng tập mẫu trong mỗi mục tiêu. Mã V8 và kết quả cũ giữ nguyên. Tái chạy V7 đầy đủ trong phép tách thành phần cho Brier cũ 0,3398898762594921, khớp kết quả lịch sử.

{snapshot_checks['count']} mô hình đã được nạp trong tiến trình kiểm tra riêng và cho xác suất audit khớp tuyệt đối. Các kiểm tra nhân quả, không dùng nhãn, thiếu chân trời, giới hạn bộ nhớ, dữ liệu không trộn lượt và lưu giữa đợt rồi chạy tiếp đã được thực hiện. Các kiểm tra không chứng minh mọi lỗi đều vắng mặt.

Một chẩn đoán hậu nghiệm đọc lại 67.486 chuỗi timestamp cho thấy diễn giải phần sau dấu chấm như số nanogiây nguyên loại bỏ cả 4.579 bước lùi của cách đọc float; vẫn có 717 cặp trùng thời gian. Chưa xác minh được mã xuất dữ liệu để khẳng định định dạng, nên đây là giả thuyết được dữ liệu ủng hộ, không phải căn cứ thay benchmark sang giây. Chỉ số frame của các clip được đánh lại từ 1; không tự nối các clip thành một chuỗi liên tục.

Các tệp cấu hình khóa, nhật ký, xác suất, nguồn, kiểm tra và hướng dẫn chạy lại được lưu trong thư mục nghiên cứu `research/2026-10-17_history-transition`. Báo cáo này giữ rõ kết quả âm, đánh đổi tài nguyên và phần công việc chưa xong; không chọn seed đẹp hoặc tuyên bố thắng nghiên cứu trước.''')
    DEST.mkdir(parents=True,exist_ok=True)
    (DEST/'BAO_CAO_HUONG_SAU_V8.md').write_text('# '+title+'\n\n'+'\n\n'.join(markdown)+'\n',encoding='utf-8')
    snapshot={'surface':'report','title':title,'generatedAt':datetime.now(timezone.utc).isoformat(),'status':'reviewed','buildStatus':'creating','report':{'asOf':'2016-04-11'},'filters':[],'queries':queries}
    if (APP/'src/data.json').exists():snapshot['id']=s.read(APP/'src/data.json')['id']
    previews={
        'https://www.bactra.org/CSSR/':{'title':'CSSR — trạng thái dự báo từ chuỗi','summary':'Trang tác giả giới thiệu CSSR và công trình UAI 2004 về học kiến trúc trạng thái từ dữ liệu rời rạc. Đây là tiền lệ của đề tài.','source':'Trang tác giả','approvedForReport':True},
        'https://www.cs.cmu.edu/afs/cs.cmu.edu/project/jair/pub/volume22/begleiter04a.pdf':{'title':'On Prediction Using Variable Order Markov Models','summary':'Bài JAIR 2004 so sánh các bộ dự báo có độ dài ngữ cảnh khác nhau, gồm CTW, PPM và PST.','source':'JAIR / bản lưu CMU','approvedForReport':True},
        'https://proceedings.mlr.press/v28/koppula13.html':{'title':'Quan hệ người–vật thể cho dự báo hành vi','summary':'Koppula và Saxena, ICML 2013: suy luận nhiều cấu trúc CRF để phát hiện và dự báo hoạt động trên CAD-120.','source':'PMLR','approvedForReport':True},
        'https://doi.org/10.1007/s10994-006-6226-1':{'title':'Extremely randomized trees','summary':'Geurts, Ernst và Wehenkel, 2006: phương pháp cây ngẫu nhiên hóa mạnh, được dùng ở đây làm phép thử phi tuyến.','source':'Machine Learning / Springer','approvedForReport':True}}
    s.save(s.HERE/'reviewed_followup.json',snapshot)
    s.save(s.HERE/'followup_narrative.json',{'sections':sections,'sourcePreviews':previews})
    if APP.exists():
        s.save(APP/'src/data.json',snapshot);s.save(APP/'src/content/report/narrative.json',{'sections':sections,'sourcePreviews':previews})
    print(str(DEST))

if __name__=='__main__':main()
