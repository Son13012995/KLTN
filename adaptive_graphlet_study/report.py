"""Vietnamese report generated only from saved, verified evidence."""
import adaptive_common as a
import numpy as np

NAMES={'lda':'LDA/Duckworth tái lập','v7_2017':'V7–2017','pca32':'PCA32 + k-means',
       'phase3_spectral':'Ba phần cố định + spectral','phase3_medoids':'Ba phần cố định + k-medoids',
       'histogram_medoids':'Histogram toàn clip + k-medoids','graphlet_dtw':'Cửa sổ 8 cố định + DTW',
       'adaptive':'Chia thích nghi + DTW (cấu hình chính)','uniform_matched':'Chia đều, cùng số đoạn với thích nghi',
       'adaptive_shuffled':'Thích nghi nhưng xáo thứ tự đoạn','adaptive_half':'Thích nghi, mức phạt ×0,5',
       'adaptive_double':'Thích nghi, mức phạt ×2','fixed3_dtw':'Ba nhóm cửa sổ bằng nhau + DTW'}

def main():
    evaluation=a.read(a.OUT/'evaluation.json');verify=a.read(a.OUT/'verification.json')
    assert verify['status']=='passed'
    diag=a.read(a.OUT/'diagnosis.json');s=evaluation['summary'];p=diag['summary']['phase3'];st=diag['summary']['static']
    seg=a.read(a.OUT/'distances/full/adaptive/summary.json')
    lines=['# Kết quả chia đoạn graphlet thích nghi — 14/10/2026','',
        '**Đã hoàn tất 210 mô hình mới, đối chiếu các mô hình cũ, 10 kiểm thử và kiểm chứng độc lập. Không dùng mạng nơ-ron.**','',
        '## 1. Vì sao điểm ngày mới thấp?','',
        'Bản ba phần vẫn biết chia clip mới: dùng đúng một công thức chia đều đầu–giữa–cuối. Công thức không cần học lại theo ngày. Điều chưa được chứng minh là các mốc chia đều có trùng giai đoạn hành vi thực hay không; dataset không có nhãn giai đoạn để kiểm tra trực tiếp.','',
        '| Phép kiểm tra chẩn đoán | Histogram tĩnh + spectral | Ba phần + spectral |',
        '|---|---:|---:|',
        f"| Giữ nguyên lượt ghi hình, trộn ngày; số clip train/test khớp phép tách ngày | {st['mixed_pred_v']:.5f} | {p['mixed_pred_v']:.5f} |",
        f"| Giữ riêng cả ngày, mô hình chưa học ngày đó | {st['pred_v']:.5f} | {p['pred_v']:.5f} |",
        f"| Phần khối lượng graphlet test bị lọc do không đủ mẫu train | {100*st['discarded_mass_fraction_mean']:.1f}% | {100*p['discarded_mass_fraction_mean']:.1f}% |",'',
        'Giữ riêng cả ngày khó hơn rõ trong phép kiểm tra này, phù hợp với ảnh hưởng của khác biệt dữ liệu giữa ngày. Tuy vậy tập clip được chấm ở hai phép chia khác nhau, nên không coi đây là phép cô lập nhân quả hoàn hảo. Mã luôn giữ cả lượt ghi hình trong một bên để tránh rò rỉ giữa clip cùng lượt.','',
        f"Riêng các từ không xuất hiện trong train chiếm trung bình {100*p['unseen_mass_fraction_mean']:.1f}% khối lượng của bản ba phần, so với {100*st['unseen_mass_fraction_mean']:.1f}% của bản tĩnh. Thêm vị trí đầu/giữa/cuối làm biểu diễn cụ thể và thưa hơn; đây là một giới hạn đo được, chưa chứng minh nó giải thích toàn bộ mức giảm.",'',
        f"Cũng không được trừ trực tiếp 0,71271 toàn tập cho {p['pred_v']:.5f} tách ngày rồi quy toàn bộ chênh lệch cho mô hình. Nếu chấm phân hoạch toàn tập riêng trên từng ngày rồi trung bình đều, mốc tham khảo là {p['full_same_test_v']:.5f}. Mốc này đã nhìn các clip kiểm tra khi fit, chỉ dùng giải thích sự khác nhau trong cách tổng hợp, không phải điểm tổng quát hóa.",'',
        f"Kiểm tra phụ cho thấy bộ gán 5NN khớp khoảng {100*p['train_cluster_5nn_agreement']:.1f}% phân hoạch train khi loại hàng xóm cùng lượt ghi hình. Nếu dùng phân hoạch học từ toàn tập làm tham khảo có chủ ý, 5NN đạt V {p['teacher_transfer_v']:.5f} trên các ngày riêng. Phép phụ này có nhìn dữ liệu test và không được đưa vào bảng kết quả chính; nó cho thấy chưa thể đổ hết mức giảm cho riêng cơ chế 5NN.",'',
        '**Kết luận chẩn đoán:** chưa có căn cứ nói máy không biết chia đoạn ngày mới. Khác biệt theo ngày, từ vựng thưa và việc các cụm được học lại từ ít ngày hơn đều cần xét. Sai lệch ranh giới ngữ nghĩa vẫn là giả thuyết, chưa được xác nhận.','',
        '## 2. Đã triển khai gì?','',
        'Histogram QSR trong cửa sổ cơ sở 4 bước quan sát → tìm điểm thay đổi bằng quy hoạch động có mức phạt số đoạn → cộng histogram trong mỗi đoạn → DTW → k-medoids. Quy tắc tìm điểm đổi học mức biến động tham chiếu từ train; từng clip mới tự xác định số đoạn từ quan sát của nó.','',
        f"Trên toàn tập, số đoạn từ {int(seg['segments_quantiles'][0])} đến {int(seg['segments_quantiles'][-1])}, trung vị {seg['segments_quantiles'][2]:.0f}, trung bình {seg['mean_segments']:.2f}. Đây là đoạn ổn định về biểu diễn, chưa có tên ngữ nghĩa như chuẩn bị/thao tác/thu hồi.",'',
        'Giữ K=11, seed 501–505 và 10 lần khởi tạo mỗi seed. Các cửa sổ rỗng và clip ngắn được giữ. Tổng histogram các đoạn phải khôi phục histogram nguồn. Không đổi cấu hình chính sau khi xem điểm. Tìm điểm đổi là phương pháp cổ điển; bản này dùng quy hoạch động chính xác, không dùng tối ưu cắt tỉa PELT.','',
        '## 3. Kết quả cùng giao thức','',
        'V-measure càng cao càng tốt. Cột tách ngày là trung bình đều năm ngày, mỗi ngày chưa tham gia fit trong fold tương ứng. Mỗi số là trung bình năm seed.','',
        '| Phương pháp | V toàn tập | V tách ngày | ARI tách ngày |',
        '|---|---:|---:|---:|']
    order=['lda','v7_2017','pca32','phase3_spectral','phase3_medoids','histogram_medoids','graphlet_dtw',
           'adaptive','uniform_matched','adaptive_shuffled','fixed3_dtw','adaptive_half','adaptive_double']
    for method in order:
        row=s[method];lines.append(f"| {NAMES[method]} | {row['full']['v_measure']['mean']:.5f} | {row['heldout_day_macro']['v_measure']['mean']:.5f} | {row['heldout_day_macro']['ari']['mean']:.5f} |")
    lines+=['','Hai mức phạt ×0,5 và ×2 chỉ là độ nhạy; không dùng mức có điểm cao nhất để thay kết quả chính. Ba phần + k-medoids giữ cách nối histogram như báo cáo ba phần, thay bộ phân cụm để kiểm tra ảnh hưởng của thuật toán. Ba nhóm cửa sổ + DTW dùng cùng phép cộng khối lượng và DTW như nhánh thích nghi, ranh giới nằm trên lưới 4 bước.','',
        '## 4. Mức cải thiện có rõ không?','',
        '| Cấu hình chính trừ đối chứng, tại ngày chưa học | Chênh V | Khoảng 95% |',
        '|---|---:|---:|']
    for row in evaluation['comparisons']:
        if row['cohort']=='heldout_day_macro':lines.append(f"| So với {NAMES[row['reference']]} | {row['delta_v']:+.5f} | [{row['lower_95']:+.5f}; {row['upper_95']:+.5f}] |")
    conclusion='Đạt toàn bộ tiêu chí đã khóa cho cấu hình chính.' if evaluation['primary_success'] else 'Chưa đạt toàn bộ tiêu chí cải tiến đã khóa cho cấu hình chính.'
    lines+=['',f'**{conclusion}**','',
        'Tiêu chí yêu cầu tăng ít nhất 0,01 V so với histogram + k-medoids và DTW cửa sổ 8, đồng thời cận dưới chênh lệch dương so với hai đối chứng này, chia đều cùng số đoạn và xáo thứ tự. Không xem việc tăng điểm so với một đối chứng yếu hơn là đủ.','',
        'Khoảng bất định dùng 5.000 lần lấy mẫu lại theo lượt ghi hình, phân tầng ngày và giữ cố định mô hình. Chưa bao gồm bất định học lại, chọn cấu hình qua nhiều thí nghiệm hay chuyển sang bếp/người khác. Đây là dữ liệu đã được khảo sát nhiều lần.','',
        '## 5. DTW hiểu đơn giản','',
        '**DTW = Dynamic Time Warping:** ghép hai chuỗi theo đúng thứ tự dù một chuỗi làm nhanh hơn hoặc có nhiều đoạn hơn. Ví dụ “với → chạm → rút” có thể ghép với “với → với → chạm → chạm → rút”. DTW không tự chia đoạn và không phải mạng nơ-ron.','',
        'Đọc ví dụ và giới hạn tại [DTW_GIAI_THICH.md](DTW_GIAI_THICH.md).','',
        '## 6. Kiểm chứng và nơi lưu','',
        f"Đã nạp lại {verify['models_verified']} mô hình, kiểm tra {verify['public_api_predictions_checked']} dự đoán qua API; sai số metric tính độc lập tối đa {verify['max_independent_metric_error']:.3g}, sai số bảo toàn histogram {verify['max_mass_reconstruction_error']:.3g}. Kiểm tra từ vựng/IDF theo train và số đoạn của đối chứng khớp từng clip. Các tệp đăng ký của nghiên cứu trước giữ nguyên.",'',
        '- [Bảng từng lượt chạy](outputs/v1/runs.csv).',
        '- [Chẩn đoán theo từng ngày](outputs/v1/diagnosis.json).',
        '- [Điểm và khoảng bất định](outputs/v1/evaluation.json).',
        '- [Bằng chứng kiểm chứng](outputs/v1/verification.json).',
        '- [Hướng dẫn chạy lại và API](README.md).','',
        'Mô hình, phân hoạch và clip đại diện ở `outputs/v1/models`; vị trí cắt từng clip ở `outputs/v1/distances/<split>/<method>/segments.json`. Tệp cấu hình và mã được định danh trước khi fit.','',
        '## Nguồn phương pháp','',
        '- [Truong, Oudre & Vayatis — phát hiện điểm thay đổi ngoại tuyến](https://arxiv.org/abs/1801.00718).',
        '- [Müller — Dynamic Time Warping](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C3/C3S2_DTWbasic.html).','']
    (a.ROOT/'BAO_CAO.md').write_text('\n'.join(lines),encoding='utf-8')
    a.save(a.OUT/'delivery_manifest.json',{'artifacts':{str(p.relative_to(a.ROOT)):a.sha(p) for p in
        [a.ROOT/'BAO_CAO.md',a.ROOT/'DTW_GIAI_THICH.md',a.ROOT/'README.md',a.OUT/'evaluation.json',a.OUT/'verification.json',a.OUT/'diagnosis.json']}})
    print(a.ROOT/'BAO_CAO.md')

if __name__=='__main__':main()
