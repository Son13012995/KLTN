"""Build scientific figures and the final Vietnamese research record from verified files."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from pathlib import Path
import json,csv,sys
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1]
sys.path.insert(0,str(WORK/'research/2026-09-23_tssc/_plot_runtime'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def read(p):return _layout_json.loads(Path(p).read_text(encoding='utf-8'))
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,row))+' |' for row in rows])
def f(x):return f'{x:.5f}'


def main():
    v1=read(ROOT/'outputs/v1/evaluation.json');ev=read(ROOT/'outputs/ensemble_v2/evaluation.json');s=ev['summary']
    checks=[read(ROOT/p) for p in ['outputs/v1/verification.json','outputs/ensemble_v2/verification.json','outputs/phase3_average_export/manifest.json']]
    stress=read(ROOT/'outputs/frozen_candidate/evaluation.json');stable=read(ROOT/'outputs/frozen_candidate/phase_transfer_stability.json');abl=read(ROOT/'outputs/ablation/evaluation.json')
    with (ROOT/'outputs/ensemble_v2/per_day.csv').open(encoding='utf-8-sig') as file:dayrows=list(csv.DictReader(file))
    days=sorted({r['day'] for r in dayrows});pick='coassociation0.5_ridge_labels'
    def values(method):return np.array([float(next(r['v'] for r in dayrows if r['method']==method and r['day']==d)) for d in days])
    def comparison(m,ref,cohort):return next(r for r in ev['comparisons'] if r['candidate']==m and r['reference']==ref and r['cohort']==cohort)
    def ci(r):return f"[{r['lower95']:+.5f}; {r['upper95']:+.5f}]"
    base=values('phase3_baseline');hybrid=values(pick);gain=hybrid-base;share=gain[3]/gain.sum()
    stablemeans={mode:float(np.mean([r['day_v'] for r in stable['blocks'] if r['method']==mode])) for mode in ['knn5','global_average']}
    assets=ROOT/'assets';assets.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
    fig,axes=plt.subplots(1,2,figsize=(13,5.1),layout='constrained')
    points=ev['pareto'];axes[0].scatter([p['full_v'] for p in points],[p['day_v'] for p in points],s=24,c='#bdc6d2',alpha=.8,label='59 cấu hình khảo sát')
    highlight=[('phase3_baseline','3 đoạn gốc','#365d8d','o'),('phase3_global_average','3 đoạn + gán theo histogram','#329179','s'),(pick,'Đồng thuận 50/50 — bộ seed ban đầu','#bf651e','D'),('global_mix_reference','Hellinger + 3 đoạn, medoids','#8560aa','^')]
    for m,label,color,marker in highlight:axes[0].scatter(s[m]['full']['v'],s[m]['day']['v'],s=78,color=color,marker=marker,zorder=5,label=label)
    axes[0].axvline(s['phase3_baseline']['full']['v'],ls=':',color='#365d8d',alpha=.6);axes[0].axhline(s['phase3_baseline']['day']['v'],ls=':',color='#365d8d',alpha=.6)
    axes[0].set(title='A. Hai chỉ số của cùng một cấu hình',xlabel='V toàn tập',ylabel='V tách ngày (trung bình đều 5 ngày)',xlim=(.662,.718),ylim=(.57,.702))
    axes[0].text(.663,.697,'59 cấu hình khảo sát',fontsize=8,color='#667384')
    for m,label,xytext,color in [('phase3_baseline','3 đoạn gốc',(.699,.577),'#365d8d'),('phase3_global_average','3 đoạn + gán histogram',(.697,.620),'#329179'),(pick,'Đồng thuận 50/50\n(seed ban đầu)',(.694,.691),'#bf651e'),('global_mix_reference','Hellinger + 3 đoạn\nmedoids',(.663,.649),'#8560aa')]:
        axes[0].annotate(label,xy=(s[m]['full']['v'],s[m]['day']['v']),xytext=xytext,fontsize=8,color=color,arrowprops={'arrowstyle':'-','color':color,'lw':.8})
    blocks=stress['blocks'];x=np.arange(6)
    axes[1].plot(x,[r['day_v'] for r in blocks],'-D',color='#bf651e',label='Đồng thuận 50/50')
    for mode,label,color in [('knn5','3 đoạn gốc','#365d8d'),('global_average','3 đoạn + gán theo histogram','#329179')]:
        axes[1].plot(x,[r['day_v'] for r in stable['blocks'] if r['method']==mode],'-o',color=color,label=label)
    axes[1].set(title='B. Thử khởi tạo mới: 0,6845 không bền',xlabel='Nhóm 5 seed cố định',ylabel='V tách ngày',xticks=x,xticklabels=['501–505','601–605','701–705','801–805','901–905','1001–1005'],ylim=(.58,.70));axes[1].tick_params(axis='x',labelrotation=25);axes[1].legend(fontsize=8,frameon=False)
    for ax in axes:ax.grid(alpha=.18)
    fig.suptitle('Ba đoạn kết hợp toàn clip: điểm số cao cần vượt qua kiểm tra độ ổn định',fontsize=13)
    fig.savefig(assets/'joint_and_stability.png',dpi=180);fig.savefig(assets/'joint_and_stability.svg');plt.close(fig)
    methods=['phase3_baseline','phase3_global_average',pick,'global_mix_reference'];labels=['3 đoạn gốc','3 đoạn + gán theo histogram','Đồng thuận 50/50, seed ban đầu','Hellinger + 3 đoạn, medoids']
    matrix=np.stack([values(m) for m in methods]);fig,ax=plt.subplots(figsize=(11.5,4.1),layout='constrained');im=ax.imshow(matrix,cmap='Blues',vmin=.2,vmax=.8,aspect='auto')
    ax.set_xticks(range(5),['05/04\n146 clip','06/04\n175 clip','07/04\n36 clip','08/04\n31 clip','11/04\n105 clip']);ax.set_yticks(range(4),labels);ax.set_title('Kết quả từng ngày — không bỏ ngày khó, không gộp nhãn cụm giữa các mô hình',pad=15)
    for i in range(4):
        for j in range(5):ax.text(j,i,f'{matrix[i,j]:.4f}',ha='center',va='center',color='white' if matrix[i,j]>.59 else '#17324d')
    fig.colorbar(im,ax=ax,label='V-measure',shrink=.8);fig.savefig(assets/'per_day.png',dpi=180);fig.savefig(assets/'per_day.svg');plt.close(fig)
    selected=[('3 đoạn gốc + spectral','phase3_baseline'),('Giữ cụm 3 đoạn; gán clip mới bằng histogram','phase3_global_average'),('Hellinger + 3 đoạn mềm + medoids (mốc cũ)','global_mix_reference'),('Đồng thuận hai phân hoạch 50/50, bộ seed ban đầu',pick),('Trộn đồ thị 3 đoạn với đồng thuận toàn clip','consensus0.5_ridge_labels')]
    resulttable=table(['Phương pháp','V toàn tập','V tách ngày','ARI tách ngày'],[[label,f(s[m]['full']['v']),f(s[m]['day']['v']),f(s[m]['day']['ari'])] for label,m in selected])
    seedtable=table(['Nhóm seed','3 đoạn gốc: V ngày','3 đoạn + gán histogram: V ngày','Đồng thuận: V toàn tập','Đồng thuận: V ngày'],[[f"{r['seed_start']}–{r['seed_start']+4}",f(next(z['day_v'] for z in stable['blocks'] if z['method']=='knn5' and z['seed_start']==r['seed_start'])),f(next(z['day_v'] for z in stable['blocks'] if z['method']=='global_average' and z['seed_start']==r['seed_start'])),f(r['full_v']),f(r['day_v'])] for r in blocks])
    daytable=table(['Ngày giữ lại','3 đoạn gốc','3 đoạn + gán histogram','Đồng thuận, seed ban đầu','Chênh lệch đồng thuận − gốc'],[[d,f(base[j]),f(matrix[1,j]),f(hybrid[j]),f'{gain[j]:+.5f}'] for j,d in enumerate(days)])
    names=[('phase_phase','Cụm 3 đoạn','Kernel 3 đoạn'),('phase_joint','Cụm 3 đoạn','Kernel hai biểu diễn'),('joint_phase','Đồng thuận 50/50','Kernel 3 đoạn'),('joint_global','Đồng thuận 50/50','Kernel toàn clip'),('global_global','Cụm toàn clip','Kernel toàn clip'),('global_joint','Cụm toàn clip','Kernel hai biểu diễn'),('joint_joint','Đồng thuận 50/50','Kernel hai biểu diễn')]
    abltable=table(['Cách tạo cụm','Cách gán clip mới','V toàn tập','V tách ngày'],[[label,transfer,f(abl['summary'][m]['full']['v']),f(abl['summary'][m]['day']['v'])] for m,label,transfer in names])
    alltable=table(['Cấu hình','V toàn tập','V tách ngày','ARI tách ngày'],[[m,f(v['full']['v']) if 'full' in v else '—',f(v['day']['v']),f(v['day']['ari'])] for m,v in s.items()])
    chosen=read(ROOT/'outputs/ensemble_v2/nested_selection.json')['decisions']
    nestedtable=table(['Ngày','Chọn theo V ngày vòng trong','Chọn kèm ràng buộc V train'],[[d,next(r['chosen'] for r in chosen if r['day']==d and r['policy']=='nested_joint_day'),next(r['chosen'] for r in chosen if r['day']==d and r['policy']=='nested_joint_preserve')] for d in days])
    cg=comparison('phase3_global_average','phase3_baseline','day');ch=comparison(pick,'phase3_baseline','day');cf=comparison(pick,'phase3_baseline','full');cm=comparison(pick,'global_mix_reference','day')
    text=f'''# Nghiên cứu cuối: giữ ba phân đoạn và cải thiện khả năng tách ngày — 18/10/2026

**Kết luận:** Chưa tìm được phương án tăng bền vững cả V toàn tập và V tách ngày. Có một sửa đổi nhỏ, giữ nguyên cụm học bằng ba đoạn, đưa V tách ngày từ **0,59030 lên 0,60634**, V toàn tập giữ **0,71271**. Mức tăng này ổn định hơn khi đổi khởi tạo, nhưng khoảng bootstrap theo lượt ghi hình vẫn chứa 0. Một phương án kết hợp hai phân hoạch từng đạt **0,71184 / 0,68451**, song V tách ngày tụt còn **0,59992–0,60677** trên năm nhóm khởi tạo mới. Không chọn điểm 0,68451 làm kết quả chính của khóa luận.

Đây là phần bổ sung sau [khảo sát số đoạn và căn cứ chọn ba đoạn](13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md). Mục tiêu của đợt này là **cùng một cấu hình** phải có kết quả tốt ở cả hai phép đánh giá; không lấy V toàn tập của một phương pháp ghép với V tách ngày của phương pháp khác. Mỗi phép tách ngày vẫn học lại mô hình trên bốn ngày còn lại.

## 1. Đã khảo sát gì?

Giữ dữ liệu QSR nguồn, 493 clip, 210 lượt ghi hình, 5 ngày, K = 11. Trong mỗi phép tách, từ vựng, ngưỡng df, IDF, đồ thị, cụm và bộ gán clip mới chỉ được fit từ train. Không dùng các clip khác của ngày kiểm tra khi dự đoán một clip. V toàn tập chấm phân hoạch của toàn bộ tập; V tách ngày chấm các clip được gán vào cụm đã học từ ngày khác. Hai cột phản ánh hai bài toán khác nhau, không phải hai cách đo accuracy.

- **Vòng 1:** 44 cấu hình, 16 tập train/validation, 5 seed = **3.520 mô hình cuối**, cộng **720 lượt PAM phụ trợ** cho các nhánh đồng thuận. Có trộn đồ thị, trộn khoảng cách, ghép đồ thị với phân hoạch toàn clip; các cách gán 5NN, Nyström, ridge vào mã cụm, ridge vào tọa độ phổ, và trung bình tương đồng toàn clip.
- **Vòng 2:** 15 cấu hình kết hợp phân hoạch, **240 mô hình cuối**; dùng lại các phân hoạch vòng 1. Phân hoạch đại diện và average linkage là tất định khi các phân hoạch thành viên đã cố định. Vòng này được đăng ký sau khi xem kết quả vòng 1, nên là khảo sát hồi cứu.
- **Kiểm tra độ bền:** giữ nguyên cấu hình đồng thuận, huấn luyện lại sáu nhóm, mỗi nhóm năm seed, trên sáu cohort: **36 mô hình đồng thuận**, 360 lượt fit thành viên. Năm nhóm mới không phải dữ liệu mới. Đồng thời kiểm tra lại hai cách gán của ba đoạn trên toàn bộ 30 seed, dùng lại các cụm đã fit.
- **Bỏ thành phần:** 7 cấu hình cố định × 6 cohort = **42 bộ gán/phân hoạch**, dùng lại biểu diễn và phân hoạch thành viên, để giải thích cơ chế. Không dùng các điểm này thay thế cấu hình đã chọn cho kiểm tra độ bền.

Trước đó có nhánh riêng `research/2026-10-17_cross-day-generalization` thử 47 cấu hình histogram/ngày. Kết quả đó được lưu riêng, không dùng thay thế câu hỏi về ba đoạn. Mọi điểm trong báo cáo này đều có dự đoán, dấu vết mô hình và mã tái lập.

## 2. Kết quả hai mục tiêu

{resulttable}

Các dòng vòng 1 là trung bình năm seed; dòng đồng thuận vòng 2 dùng một phân hoạch kết hợp từ năm thành viên mỗi loại. Đây không phải năm lần thử độc lập của toàn bộ thuật toán đồng thuận. Bảng kiểm tra sáu nhóm seed bên dưới mới đánh giá thay đổi khởi tạo của thuật toán đó.

Không cấu hình nào trong 59 cấu hình khảo sát tăng nghiêm ngặt cả hai điểm so với ba đoạn gốc. Phương án chính đã đăng ký ở vòng 1 (`graph0.25_nystrom`) thất bại: V toàn tập 0,69389, V ngày 0,60171. Phương án chính vòng 2 (`coassociation0.15_global_average`) giữ V toàn tập 0,71271 và V ngày 0,60803; nó cũng không đạt điều kiện tăng cả hai có cận dưới dương. Không đổi giả thuyết chính sang cấu hình có điểm cao sau khi chấm.

![Hai mục tiêu và độ nhạy khởi tạo](../research/2026-10-11_hybrid-phase3/assets/joint_and_stability.png)

## 3. Cải thiện nhỏ có thể giữ lại: đổi cách gán ngày mới

Giữ nguyên cách mã hóa trung điểm thành ba phần, TF–IDF và spectral. Khi có clip mới, bản cũ lấy năm láng giềng trong không gian ba đoạn rồi bỏ phiếu. Bản bổ sung dùng histogram toàn clip đã nhân IDF, chuẩn hóa L1 và lấy căn bậc hai; tính **độ tương đồng trung bình với các clip trong từng cụm đã học**, rồi chọn cụm có điểm lớn nhất. Cân bằng tổng trọng số giữa các ngày train để ngày nhiều clip không chi phối phép trung bình.

Với `g(x)` là vector Hellinger toàn clip, `z_i` là cụm của clip train i, `w_i = 1/n_day(i)` đến một hệ số chung:

`score_k(x) = Σ[i: z_i=k] w_i · <g(x), g(x_i)> / Σ[i: z_i=k] w_i`

`predict(x) = argmax_k score_k(x)`.

Các tâm trung bình này không chuẩn hóa L2 lại: chuẩn hóa lại sẽ thành một thuật toán khác. Không học nhãn hành vi; mã cụm là kết quả spectral. Toàn bộ phân hoạch train giữ nguyên, nên V toàn tập không đổi theo thiết kế. Histogram đóng vai trò giúp chuyển cụm sang clip mới, còn ba đoạn vẫn quyết định cụm được học.

Với năm seed ban đầu: ΔV ngày **{cg['delta_v']:+.5f}**, khoảng bootstrap 95% **{ci(cg)}**. Với toàn bộ 30 seed: gốc **{f(stablemeans['knn5'])}**, bản bổ sung **{f(stablemeans['global_average'])}**, chênh lệch **{stable['paired_delta_day_v']:+.5f}**, khoảng 95% **[{stable['conditional_recording_bootstrap_lower95']:+.5f}; {stable['conditional_recording_bootstrap_upper95']:+.5f}]**. Như vậy, mức tăng không chỉ xuất hiện ở một nhóm khởi tạo, nhưng **chưa đủ chứng cứ về ưu thế trên các ngày mới khác**.

Đã đóng gói API `Phase3AverageModel.fit/predict` và 30 mô hình đối chứng. Đã đối chiếu toàn bộ dự đoán sau xuất/đọc lại, và fit lại qua API trên cả sáu cohort. Có thể dùng như biến thể phụ trong khóa luận; chưa thay mô hình gốc bằng một tuyên bố cải tiến đã được xác nhận.

## 4. Vì sao không chốt mức 0,68451?

Phương án này tạo năm phân hoạch bằng ba đoạn + spectral và năm phân hoạch bằng Hellinger toàn clip + PAM. Với từng cặp clip, tính tỷ lệ cùng cụm trong mỗi nhóm, lấy trung bình hai ma trận đó với tỷ trọng 50/50. Gom lại bằng average linkage, K = 11. Học ridge vào mã cụm mới, dùng kernel bằng trung bình tích vô hướng của hai biểu diễn, λ = 1. Clip mới đi qua bộ ridge đã học, không phân cụm lại cùng ngày kiểm tra.

Cách kết hợp phân hoạch có tiền lệ trong [Strehl và Ghosh, JMLR 2002](https://jmlr.org/papers/v3/strehl02a.html). Đây là triển khai riêng cho hai biểu diễn QSR của khóa luận, không phải một thuật toán nền tảng mới hoặc tái lập nguyên xi bài báo. Bằng chứng về ghép nhiều biểu diễn và mở rộng spectral cho điểm mới được tham khảo từ [Kumar, Rai và Daumé, 2011](https://papers.nips.cc/paper_files/paper/2011/hash/31839b036f63806cba3f47b93af8ccb5-Abstract.html) và [Bengio và cộng sự, 2003/2004](https://proceedings.neurips.cc/paper/2003/file/cf05968255451bdefe3c5bc64d550517-Paper.pdf); các nhánh trộn đồ thị ở đây không phải bản tái lập co-regularization của Kumar.

{seedtable}

Với bộ khởi tạo đầu, chênh lệch V ngày so với ba đoạn gốc là **{ch['delta_v']:+.5f}**, khoảng điều kiện 95% **{ci(ch)}**. Ngay cả cận dưới hiệu chỉnh 58 so sánh trong họ khảo sát cũng dương ({ch['family_adjusted_lower']:+.5f}). Nhưng khoảng này **giữ nguyên mô hình đã fit**, chỉ lấy mẫu lại lượt ghi hình trong năm ngày. Nó không đo bất định do huấn luyện lại, do chọn cấu hình sau nhiều khảo sát, hay do lấy một ngày hoàn toàn mới. Kiểm tra khởi tạo đã trực tiếp cho thấy giới hạn đó.

Ở ngày 08/04, các phân hoạch toàn clip giữa các nhóm seed trùng nhau (ARI = 1); các phân hoạch ba đoạn chỉ thay đổi nhẹ (ARI trung bình so với nhóm gốc khoảng 0,993–0,996). Sau kết hợp, ARI train còn khoảng 0,979, nhưng V ngày thay đổi từ 0,69899 xuống 0,27186. Đây là bằng chứng mô hình chuyển ngày nhạy với những thay đổi nhỏ trong cụm train. Chưa cô lập được nguyên nhân duy nhất giữa các bước ghép phân hoạch, liên kết trung bình và bộ gán; không gán toàn bộ lỗi cho một bước chỉ từ quan sát này.

Trên toàn tập, mức giảm ban đầu chỉ −0,00087, nhưng khoảng 95% **{ci(cf)}**. Do đó chỉ được nói **điểm quan sát gần nhau**; chưa chứng minh tương đương hay không thua kém trong một biên định trước. So với mốc Hellinger + ba đoạn cũ 0,67326, tăng V ngày ban đầu chỉ **{cm['delta_v']:+.5f}**, khoảng 95% **{ci(cm)}**, cũng chưa xác nhận vượt mốc mạnh nhất.

## 5. Kết quả từng ngày và phép bỏ thành phần

{daytable}

Ngày 08/04 đóng góp **{share*100:.1f}%** mức tăng trung bình của đồng thuận ở nhóm khởi tạo đầu. Nếu chỉ mô tả bốn ngày còn lại, chênh lệch trung bình là **{np.mean(np.delete(gain,3)):+.5f}**. Đây là phân tích độ tập trung của kết quả, không thay metric chính hay loại ngày bất lợi. Ngày 08/04 có 31 clip và ba hành vi, nên vài thay đổi phân nhóm có thể tác động mạnh đến V. Báo cáo luôn giữ đủ năm ngày và trọng số bằng nhau.

![Từng ngày giữ lại](../research/2026-10-11_hybrid-phase3/assets/per_day.png)

Phép bỏ thành phần dưới đây giữ nguyên nhóm seed ban đầu, không phải xác nhận độc lập:

{abltable}

Trong nhóm khởi tạo này, bỏ ba đoạn khỏi bước tạo cụm làm V toàn tập giảm từ 0,71184 xuống 0,67671. Bỏ toàn clip khỏi bước tạo cụm giữ V toàn tập 0,71271 nhưng V ngày trở lại khoảng 0,604–0,605. Điều này giải thích vì sao ý tưởng kết hợp đáng khảo sát. Tuy nhiên, V ngày 0,68917 của biến thể gán chỉ bằng kernel ba đoạn là kết quả bỏ thành phần sau lựa chọn; không thay nó thành một “kỷ lục” mới và không cho rằng nó đã vượt kiểm tra khởi tạo.

## 6. Chọn cấu hình chỉ từ các ngày train có giải quyết được không?

Với mỗi ngày ngoài cùng, vòng trong huấn luyện trên ba ngày và chấm ngày thứ tư trong bốn ngày được phép dùng. Thử hai chính sách: tối đa V ngày vòng trong; hoặc tối đa V ngày với điều kiện V train không thấp hơn ba đoạn quá 0,005. Tất cả 59 cấu hình cùng tham gia. Nhãn hành vi được dùng ở vòng trong để chọn siêu tham số, nhưng không dùng để fit cụm hay để nhìn ngày ngoài cùng.

{nestedtable}

Hai chính sách đạt lần lượt **{f(s['nested_joint_day']['day']['v'])}** và **{f(s['nested_joint_preserve']['day']['v'])}**, không tái hiện mức 0,68451. Cũng không được gọi đây là kiểm chứng hoàn toàn độc lập: cả họ thuật toán đã được thiết kế sau nhiều lần xem cùng năm ngày. Kết quả cho thấy việc chọn được cấu hình phù hợp trước khi biết ngày mới vẫn chưa giải quyết xong. [Cawley và Talbot, JMLR 2010](https://www.jmlr.org/papers/v11/cawley10a.html) là tài liệu nền về thiên lệch do chọn mô hình; báo cáo này giữ riêng điểm khảo sát và điểm của thủ tục lựa chọn.

## 7. Trả lời lại “tại sao 3, không phải số khác?”

**Có căn cứ thực nghiệm cho ba đoạn trong pipeline này; không có căn cứ để khẳng định mọi hành vi có đúng ba giai đoạn.** Khảo sát có kiểm soát m = 1…8 cho V toàn tập lần lượt 0,68112; 0,68024; **0,71271**; 0,68239; 0,69706; 0,67924; 0,66669; 0,65847. Ba đoạn đứng đầu, nhưng chênh lệch với năm đoạn chưa rõ về thống kê. Khi đổi bộ phân cụm sang medoids, một đoạn lại tốt hơn trên ngày mới.

Cách mã hóa hiện tại dùng trung điểm khoảng xuất hiện graphlet. Khoảng 45,16% trung điểm tập trung trong vùng 45–55% clip; chia hai hoặc bốn phần đặt ranh giới ngay giữa vùng này. Ba là số lẻ nhỏ nhất lớn hơn một, có vùng giữa riêng và chưa chia biểu diễn quá thưa. Đây là giải thích phù hợp với phép đo, chưa là chứng minh nhân quả. [Laptev và cộng sự, CVPR 2008](https://www.cs.ucf.edu/courses/cap6412/fall2008/papers/LaptevMarszalekSchmidRozenfeld-CVPR08-HumanActions.pdf) là tiền lệ cho cách nối histogram trên các ô thời gian; không chứng minh trực tiếp rằng ba là tối ưu cho Leeds. Toàn bộ đối chứng, tráo vị trí thời gian và khoảng bất định nằm trong báo cáo 13.

## 8. Quyết định cho khóa luận và bằng chứng tái lập

Giữ **ba đoạn + spectral** làm mô hình chính của phần phân cụm toàn tập. Giữ **cách gán bằng histogram trung bình có cân bằng ngày** làm một cải tiến nhỏ có đối chứng: không đổi cụm train, mức tăng điểm ngày nhất quán hơn qua 30 seed, nhưng chưa đủ bằng chứng khẳng định vượt trội giữa các ngày. Dùng các mô hình đồng thuận để trình bày nghiên cứu và giới hạn; không lấy riêng 0,68451 hoặc 0,68917 làm kết quả cuối đã được xác nhận.

Cách diễn đạt được số liệu hỗ trợ: “Biểu diễn ba phân đoạn đạt kết quả tốt nhất trong dải phân đoạn khảo sát đối với phân cụm toàn tập. Bổ sung phép gán dựa trên histogram toàn clip cải thiện điểm trung bình trong kiểm tra tách ngày mà giữ nguyên phân hoạch huấn luyện; tuy vậy, ưu thế giữa các ngày chưa được xác nhận chắc chắn. Kết hợp phân hoạch có thể cho điểm cao ở một số khởi tạo nhưng còn nhạy, cho thấy giới hạn của dữ liệu và thủ tục chuyển cụm.”

Đã kiểm tra:

- Tái lập đúng phân hoạch mô hình gốc, ARI = 1; không dùng nhãn giả từ cả dòng ngày + hành vi.
- Phát lại **{checks[0]['models_verified']}** mô hình vòng 1, **{checks[0]['assignments_replayed']:,}** lần gán; **{checks[1]['models_verified']}** mô hình vòng 2, **{checks[1]['assignments_replayed']:,}** lần gán. Sai số V tính độc lập tối đa khoảng 6,7×10⁻¹⁶.
- Tính lại từ vựng/IDF trên train, cân bằng ngày, đồng thuận; ngày và lượt ghi hình train/test không giao nhau; dự đoán một clip khớp với dự đoán theo batch.
- 7 kiểm tra thuật toán vòng 1 và 4 kiểm tra đồng thuận; kiểm tra lại các lựa chọn vòng trong và mọi metric tổng hợp.
- 30 mô hình xuất cho biến thể gán histogram đã khớp dự đoán, sáu phép fit qua API công khai khớp mô hình đã chấm. Các mô hình đồng thuận thất bại độ bền vẫn được giữ để kiểm toán, không gắn trạng thái sẵn sàng triển khai.

Mã, lệnh tái lập và vị trí mô hình: [research/2026-10-11_hybrid-phase3/README.md](../research/2026-10-11_hybrid-phase3/README.md). Kết quả máy đọc: [tổng hợp 59 cấu hình](../research/2026-10-11_hybrid-phase3/outputs/ensemble_v2/evaluation.json), [đổi nhóm seed](../research/2026-10-11_hybrid-phase3/outputs/frozen_candidate/evaluation.json), [độ ổn định của phép gán histogram](../research/2026-10-11_hybrid-phase3/outputs/frozen_candidate/phase_transfer_stability.json). Số cụm 11 được biết trước và ranh giới clip được cung cấp; đây chưa phải kết quả nhận diện liên tục trên robot.

### Phụ lục: công bố toàn bộ điểm khảo sát

Các điểm này mô tả những cấu hình đã thử trên năm ngày đã được xem nhiều lần; không coi mỗi dòng là một kiểm định độc lập. Hai thủ tục chọn cấu hình không có cột toàn tập tương ứng và được ghi “—”.

{alltable}
'''
    target=WORK/'archive/progress-reports/14_BA_DOAN_KET_HOP_TACH_NGAY_2026_10_18.md';target.write_text(text,encoding='utf-8')
    print(target)


if __name__=='__main__':main()
