"""Build thesis-ready static figures and a Vietnamese evidence report from saved results."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from pathlib import Path
import json,csv,sys
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'outputs/v1';WORK=ROOT.parents[1]
sys.path.insert(0,str(ROOT/'_plot_runtime'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def read(p):return _layout_json.loads(Path(p).read_text(encoding='utf-8'))
def csv_rows(name):return list(csv.DictReader((OUT/name).open(encoding='utf-8-sig')))
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,row))+' |' for row in rows])
def f(x):return f'{x:.5f}'

def main():
    evaluation=read(OUT/'evaluation.json');s=evaluation['summary'];geometry=read(OUT/'geometry_diagnosis.json');verified=read(OUT/'verification.json')
    supplement=read(OUT/'supplement.json');selection=read(OUT/'nested_selection.json')['decisions'];diagnostics=csv_rows('diagnostics.csv');dayrows=csv_rows('per_day.csv')
    assets=ROOT/'assets';assets.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
    ms=np.arange(1,9);fig,axes=plt.subplots(1,3,figsize=(15,4.5),layout='constrained')
    axes[0].plot(ms,[s[f'phase{m}_spectral']['full']['v'] for m in ms],'-o',color='#225fa8',label='Toàn tập')
    axes[0].plot(ms,[s[f'phase{m}_spectral']['day']['v'] for m in ms],'-s',color='#bd5e18',label='Ngày chưa học')
    axes[0].scatter([3],[s['phase3_spectral']['full']['v']],s=140,facecolors='none',edgecolors='#225fa8',linewidths=2)
    axes[0].set(title='A. Số đoạn và V-measure',xlabel='Số đoạn m (số cụm K = 11)',ylabel='V-measure',xticks=ms,ylim=(.54,.74));axes[0].legend(frameon=False)
    lost=[np.mean([float(r['mean_discarded_mass']) for r in diagnostics if r['method']==f'phase{m}_spectral' and r['split']!='full'])*100 for m in ms]
    axes[1].plot(ms,lost,'-o',color='#8a4f96');axes[1].set(title='B. Đặc trưng bị lọc ở ngày mới',xlabel='Số đoạn m',ylabel='% khối lượng graphlet bị lọc',xticks=ms,ylim=(0,40))
    boundary=[r['fraction_within_one_observation_boundary']*100 for r in geometry['by_bins']]
    axes[2].bar(ms,boundary,color=['#225fa8' if m==3 else '#b9c5d5' for m in ms]);axes[2].set(title='C. Nhạy với ranh giới chia đoạn',xlabel='Số đoạn m',ylabel='% trung điểm cách mép chia ≤ 1 quan sát',xticks=ms,ylim=(0,55))
    for ax in axes:ax.grid(axis='y',alpha=.2)
    fig.suptitle('Vì sao 3 đoạn phù hợp trên Leeds? — Bằng chứng thực nghiệm, không phải định luật',fontsize=14)
    fig.savefig(assets/'why_three.png',dpi=180);fig.savefig(assets/'why_three.svg');plt.close(fig)
    names=['phase3_spectral','histogram_medoids','sqrt_global_medoids','sqrt_mix25_medoids'];labels=['3 đoạn + spectral','Histogram + medoids','Hellinger toàn clip + medoids','Hellinger 75% toàn clip + 25% ba đoạn']
    days=[r['day'] for r in supplement['composition'] if r['day']!='full']
    matrix=np.array([[float(next(r['v'] for r in dayrows if r['method']==m and r['day']==day)) for day in days] for m in names])
    fig,ax=plt.subplots(figsize=(10,4.3),layout='constrained');im=ax.imshow(matrix,cmap='Blues',vmin=.2,vmax=.8,aspect='auto')
    sizes={r['day']:r['clips'] for r in supplement['composition']}
    ax.set_xticks(range(5),[d[5:]+f'\n{sizes[d]} clip' for d in days]);ax.set_yticks(range(4),labels)
    ax.set_title('V-measure trên từng ngày giữ lại — trung bình 5 seed',pad=15)
    for i in range(4):
        for j in range(5):ax.text(j,i,f'{matrix[i,j]:.4f}',ha='center',va='center',color='white' if matrix[i,j]>.59 else '#142942')
    fig.colorbar(im,ax=ax,label='V-measure',shrink=.8);fig.savefig(assets/'cross_day.png',dpi=180);fig.savefig(assets/'cross_day.svg');plt.close(fig)
    bin_table=table(['Số đoạn m','V toàn tập, spectral','V tách ngày, spectral','V tách ngày, medoids'],[[m,f(s[f'phase{m}_spectral']['full']['v']),f(s[f'phase{m}_spectral']['day']['v']),f(s[f'phase{m}_medoids']['day']['v'])] for m in range(1,9)])
    chosen=[('3 đoạn cũ + spectral','phase3_spectral'),('Histogram cũ + medoids','histogram_medoids'),('3 đoạn, chung từ vựng + spectral','shared_hard3_spectral'),('3 đoạn mềm, chung từ vựng + spectral','shared_soft3_spectral'),('3 đoạn, chung từ vựng + medoids','shared_hard3_medoids'),('Phương án chính đăng ký trước: 75% toàn clip + 25% ba đoạn mềm, medoids','mix25_medoids'),('Hellinger toàn clip + medoids','sqrt_global_medoids'),('Hellinger 75% toàn clip + 25% ba đoạn mềm, medoids','sqrt_mix25_medoids')]
    result_table=table(['Phương pháp','V toàn tập','V tách ngày','ARI tách ngày'],[[label,f(s[m]['full']['v']),f(s[m]['day']['v']),f(s[m]['day']['ari'])] for label,m in chosen])
    day_table=table(['Ngày','Clip','Hành vi có mặt','3 đoạn cũ','Histogram cũ','Hellinger toàn clip','Hellinger + ba đoạn'],[[day,sizes[day],len(next(r['activities'] for r in supplement['composition'] if r['day']==day))]+[f(matrix[i,j]) for i in range(4)] for j,day in enumerate(days)])
    select_table=table(['Ngày giữ lại','Số đoạn được chọn ở vòng trong','Cấu hình được chọn ở vòng trong'],[[day,next(r['chosen'] for r in selection if r['outer_day']==day and r['policy']=='nested_bins'),next(r['chosen'] for r in selection if r['outer_day']==day and r['policy']=='nested_family')] for day in days])
    comparisons=evaluation['comparisons']
    def comp(candidate,reference,cohort,family=None):return next(r for r in comparisons if r['candidate']==candidate and r['reference']==reference and r['cohort']==cohort and (family is None or r['family']==family))
    def interval(r):return f"[{r['lower95']:+.5f}; {r['upper95']:+.5f}]"
    c31=comp('phase3_spectral','phase1_spectral','full','bins');c35=comp('phase3_spectral','phase5_spectral','full','bins');shuffle=comp('phase3_spectral','phase3_shuffle','full');cg=comp('sqrt_global_medoids','histogram_medoids','day');cm=comp('sqrt_mix25_medoids','histogram_medoids','day')
    loss3=np.mean([float(r['mean_discarded_mass']) for r in diagnostics if r['method']=='phase3_spectral' and r['split']!='full'])*100
    sharedloss=np.mean([float(r['mean_discarded_mass']) for r in diagnostics if r['method']=='shared_hard3_spectral' and r['split']!='full'])*100
    complete_table=table(['Mã cấu hình','V toàn tập','V tách ngày','SD giữa seed của V tách ngày','ARI tách ngày'],[[m,f(v.get('full',{}).get('v',float('nan'))) if 'full' in v else '—',f(v['day']['v']),f(v['day']['v_seed_sd']),f(v['day']['ari'])] for m,v in s.items()])
    text=f'''# Kết luận đợt cải tiến cuối — 18/10/2026

**Kết luận:** Giữ mô hình 3 đoạn + spectral làm kết quả chính cho bài toán phân cụm toàn tập: V = {f(s['phase3_spectral']['full']['v'])}. Có cơ sở thực nghiệm để chọn 3 trong dải 1–8, nhưng chưa đủ cơ sở nói 3 là số giai đoạn bản chất của hành vi hoặc tối ưu duy nhất. Ở bài toán ngày chưa học, Hellinger + medoids là cải tiến điểm số đáng ghi nhận; chưa xác nhận được một cải tiến bền vững so với đối chứng mạnh nhất.

Đợt này hoàn thành **37 cấu hình cố định, 5 seed, 2.110 lượt fit**: 1.110 lượt cho toàn tập và 5 phép tách ngày, 1.000 lượt cho vòng trong chọn cấu hình. Hai thủ tục chọn cấu hình lồng nhau dùng lại các mô hình đó, không phải hai cấu hình học cố định bổ sung. Dữ liệu: 493 clip, 210 lượt ghi hình, 5 ngày; K = 11 cụm. Các nhánh cũ được giữ nguyên.

## 1. Trả lời thẳng: tại sao 3 mà không phải con số khác?

### Căn cứ thực nghiệm

Giữ nguyên cách đưa mỗi graphlet vào đoạn theo trung điểm khoảng xuất hiện, ngưỡng xuất hiện 6 clip, TF–IDF, đồ thị spectral, số cụm và ngân sách khởi tạo; chỉ đổi số đoạn m. Mỗi điểm là trung bình 5 seed. Cột tách ngày là trung bình **đều 5 ngày**, không phải cộng chung các nhãn cụm của những mô hình khác nhau.

{bin_table}

3 đoạn đứng đầu trong tám số đoạn đã khảo sát ở cùng pipeline spectral. So với 1 đoạn, V toàn tập tăng **{c31['delta_v']:+.5f}**, khoảng bootstrap 95% {interval(c31)}; cận dưới sau hiệu chỉnh 7 so sánh vẫn dương ({c31['family_adjusted_lower']:+.5f}). Tuy nhiên, so với 5 đoạn, chênh lệch **{c35['delta_v']:+.5f}** có khoảng 95% {interval(c35)}: chưa loại trừ khả năng khác biệt là do mẫu. Không được gọi 3 là tối ưu duy nhất hoặc tối ưu với mọi số nguyên chưa thử.

Trên ngày mới, 3 đoạn chỉ hơn 1 đoạn **+0,00360 V**, khoảng 95% [-0,01898; +0,02405]. Cả bảy so sánh số đoạn đều có khoảng hiệu chỉnh chứa 0. Hơn nữa, khi dùng medoids, 1 đoạn lại tốt nhất trong dải khảo sát. **Lựa chọn 3 phụ thuộc cả biểu diễn, bộ phân cụm và mục tiêu đánh giá.**

![Số đoạn, mất đặc trưng và ranh giới](../research/2026-09-23_tssc/assets/why_three.png)

### Căn cứ về cơ chế — đã đo được điều gì?

Histogram toàn clip chỉ giữ số lần xuất hiện. Nối histogram của các phần thời gian giữ thêm thông tin một graphlet thường ở vùng đầu, giữa hay cuối. Ví dụ minh họa: hai chuỗi A→B→C và C→B→A có cùng histogram tổng nhưng biểu diễn theo các phần có thể khác. Mô hình vẫn bỏ qua thứ tự chi tiết bên trong từng phần; đây chưa phải mô hình đầy đủ của chuỗi hành vi.

Đối chứng đã tráo vị trí thời gian giữa các lần xuất hiện **trong từng clip**, bảo toàn số lượng của mỗi graphlet và tổng khối lượng mỗi phần; từ vựng/IDF vẫn được fit lại trên train như pipeline chính. V toàn tập giảm từ **0,71271 xuống 0,69037**; chênh lệch {shuffle['delta_v']:+.5f}, khoảng 95% {interval(shuffle)}. Kết quả ủng hộ giá trị của liên hệ giữa nội dung graphlet và vị trí thời gian trong pipeline này. Đây không phải kiểm định hoán vị đầy đủ và không cô lập tác động của IDF khỏi tác động của vị trí. Trên ngày mới, đối chứng xáo đạt 0,59436 so với 0,59030 của ba đoạn thật, nên chưa chứng minh lợi ích vị trí chuyển được sang ngày khác.

Phân tích 198.230 lần xuất hiện cho thấy, **tính trung bình đều theo clip**:

- {geometry['clip_macro_central_10_percent']*100:.2f}% graphlet có trung điểm trong khoảng 45–55% chiều dài clip.
- {geometry['clip_macro_span_over_half']*100:.2f}% có khoảng bao thời gian dài ít nhất nửa clip; {geometry['clip_macro_whole_clip_interval']*100:.2f}% phủ toàn clip. Trung điểm của một khoảng dài không nhất thiết là thời điểm một động tác ngắn xảy ra.
- Với 2 đoạn, {boundary[1]:.2f}% trung điểm nằm cách ranh giới không quá một bước quan sát; với 3 đoạn chỉ {boundary[2]:.2f}%; 4 đoạn là {boundary[3]:.2f}%; 5 đoạn là {boundary[4]:.2f}%.
- Dịch riêng tọa độ trung điểm thêm một bước quan sát làm {geometry['by_bins'][1]['fraction_changed_shift_plus_one']*100:.2f}% graphlet đổi phần ở m=2, nhưng chỉ {geometry['by_bins'][2]['fraction_changed_shift_plus_one']*100:.2f}% ở m=3. Đây là thử độ nhạy của phép gán vị trí, không phải perturbation hoàn chỉnh của video hay mốc bắt đầu/kết thúc hành vi.

Vì vậy, một lời giải thích **phù hợp với phép đo nhưng chưa phải chứng minh nhân quả** là: 3 là số lẻ nhỏ nhất lớn hơn 1, giữ được một vùng giữa riêng, tránh đặt mép cắt ngay tâm clip như các số chẵn, đồng thời chưa chia quá nhỏ. Khi tăng m, đặc trưng theo cặp (graphlet, vị trí) thưa hơn; tỷ lệ khối lượng bị lọc ở ngày mới tăng từ khoảng {lost[0]:.1f}% ở m=1, {lost[2]:.1f}% ở m=3 lên {lost[7]:.1f}% ở m=8. Đây là đặc tính của **cách mã hóa trung điểm và dữ liệu Leeds đang dùng**, chưa phải quy luật về hành vi người.

### Căn cứ học thuật

[Laptev, Marszałek, Schmid và Rozenfeld, CVPR 2008](https://www.cs.ucf.edu/courses/cap6412/fall2008/papers/LaptevMarszalekSchmidRozenfeld-CVPR08-HumanActions.pdf), mục 3.2 và 4.1, đã dùng 1, 2, 3 ô thời gian rồi nối histogram. Kết quả của họ cũng phụ thuộc dữ liệu và phối hợp đặc trưng. [Trang chính tác giả](https://www.di.ens.fr/~laptev/actions/) giải thích lưới ba ô được chọn thường xuyên hơn trên KTH có cấu trúc thời gian rõ, còn biểu diễn toàn clip phổ biến trên video phim. Đây là tiền lệ cho **cách biểu diễn**, không phải bằng chứng ba giai đoạn ngữ nghĩa, và không chứng minh trực tiếp kết quả Leeds của khóa luận.

## 2. Đã thử cải tiến gì và đạt được gì?

Các thay đổi có đối chứng: 1–8 đoạn; ngưỡng df=3; dùng chung từ vựng/IDF giữa ba đoạn; chia mềm giữa hai tâm đoạn lân cận; phân khối lượng theo phần giao của khoảng thời gian; IDF cân bằng ngày train; kết hợp toàn clip với ba đoạn ở tỷ trọng thời gian 25/50/75%; chuẩn hóa căn bậc hai; spectral và medoids. Giữ nguyên dữ liệu QSR nguồn, không thêm mạng nơ-ron hay nhãn vào bước fit.

{result_table}

Phương án chính đăng ký trước là **mix25_medoids**. Nó thất bại: V tách ngày chỉ 0,57611, thấp hơn histogram cũ 0,08186. Không thay phương án chính bằng cấu hình có điểm đẹp sau khi chấm. Toàn bộ điều kiện thành công ban đầu nằm ở `protocol.json`; kết quả `primary_success = false`.

Dùng chung từ vựng đúng là giảm mất đặc trưng ngày mới từ **{loss3:.1f}% xuống {sharedloss:.1f}%**, và cải thiện ba đoạn + medoids từ 0,55583 lên 0,64988. Nhưng mức này vẫn dưới đối chứng histogram 0,65796. Khắc phục được một nhược điểm đo được chưa đồng nghĩa giải quyết hoàn toàn chuyển ngày.

Hai phương án căn bậc hai đáng giữ lại trong khóa luận:

- **Hellinger toàn clip + medoids:** V tách ngày {f(s['sqrt_global_medoids']['day']['v'])}, tăng {cg['delta_v']:+.5f}; tốt hơn histogram cũ ở 4/5 ngày; khoảng 95% {interval(cg)}.
- **Hellinger 75% toàn clip + 25% ba đoạn mềm + medoids:** V tách ngày {f(s['sqrt_mix25_medoids']['day']['v'])}, cao nhất trong 37 cấu hình; tăng {cm['delta_v']:+.5f}; tốt hơn ở 3/5 ngày; khoảng 95% {interval(cm)}.

Cả hai khoảng vẫn chứa 0, kể cả trước khi hiệu chỉnh thử nhiều cấu hình. Không đủ căn cứ khẳng định đã vượt đối chứng mạnh nhất một cách chắc chắn. Chênh lệch riêng giữa thêm ba đoạn và Hellinger toàn clip chỉ **+0,00314**, khoảng 95% [-0,00257; +0,01032] trong phân tích bổ sung sau chấm. Phần cải thiện đáng chú ý có vẻ chủ yếu liên quan cách chuẩn hóa histogram; chưa chứng minh ba đoạn là nguyên nhân.

Hellinger ở đây: lấy histogram nhân IDF học từ train, chuẩn hóa L1 rồi lấy căn bậc hai từng phần tử. Sau đó dùng cosine và medoids. Với bản phối hợp, chuẩn hóa riêng hai vector rồi nối `sqrt(0.75) × vector_toàn_clip` và `sqrt(0.25) × vector_ba_đoạn`; khi hai khối khác 0, tích vô hướng bằng 0,75 lần độ giống toàn clip cộng 0,25 lần độ giống ba đoạn. Đây là sửa cách đo độ giống, không thay nhãn hay dữ liệu. Căn bậc hai/Hellinger có tiền lệ, ví dụ [Arandjelović và Zisserman, CVPR 2012](https://www.robots.ox.ac.uk/~vgg/publications/2012/Arandjelovic12/arandjelovic12.pdf); nghiên cứu này áp dụng phép biến đổi cho histogram graphlet, không tái lập toàn bộ RootSIFT.

## 3. Tách ngày cho thấy vấn đề nằm ở đâu?

{day_table}

![Kết quả từng ngày](../research/2026-09-23_tssc/assets/cross_day.png)

Ngày 08/04 có 31 clip thuộc ba hành vi: `printing_interface` (15), `printing_take_printout` (10), `openning_double_doors` (6). Ba đoạn + spectral đạt 0,26001, histogram cũ đạt 0,66625. Phần chênh lệch lớn này ảnh hưởng mạnh đến trung bình đều năm ngày. Nó không chỉ là vấn đề số đoạn: bản spectral 1 đoạn cũng chỉ đạt 0,25204. Không bỏ ngày này, không đổi sang trọng số có lợi cho phương án đề xuất; vẫn báo cáo đủ từng ngày. Chỉ có năm ngày nên độ bền sang một ngày hoàn toàn khác còn bất định lớn.

Không diễn giải V=0,67326 thành độ chính xác 67,326%. V-measure là thước đo phân cụm, còn ARI là đối chứng bổ sung; chúng không thay thế kiểm thử trên robot hoặc nhận diện hành vi liên tục.

## 4. Kiểm tra chọn cấu hình mà không nhìn ngày kiểm tra

Với mỗi ngày ngoài cùng được giữ lại, mô hình vòng trong chỉ fit trên ba ngày trong bốn ngày còn lại; lần lượt chấm ngày thứ tư. Chọn theo trung bình bốn ngày và năm seed, sau đó dùng mô hình đã fit trên đủ bốn ngày để chấm ngày ngoài cùng. Các từ vựng, IDF, cụm và đại diện đều chỉ học từ train. Nhãn hành vi **có được dùng ở vòng trong để chọn siêu tham số**; không gọi toàn bộ quy trình chọn này là hoàn toàn không dùng nhãn.

{select_table}

- Chỉ chọn m trong 1–8: V ngày ngoài cùng = **{f(s['nested_bins']['day']['v'])}**. Không fold nào chọn 3 bằng tiêu chí ngày mới.
- Chọn trong 20 ứng viên đã khóa: V ngày ngoài cùng = **{f(s['nested_family']['day']['v'])}**. Đây là chất lượng của thủ tục chọn; không được thay bằng điểm tốt nhất của một cấu hình sau khi xem tất cả ngày.

Hai kết quả này củng cố việc **không tuyên bố đã tìm được cải tiến tổng quát hóa đáng tin cậy**. Khác biệt thứ hạng giữa train ba ngày và train bốn ngày cho thấy lựa chọn khá không ổn định. Toàn bộ Leeds đã được khảo sát ở các nghiên cứu trước; nested validation giảm một dạng chọn theo test trong đợt này nhưng không biến dữ liệu cũ thành kiểm chứng độc lập. Lý do tách bước chọn và bước chấm được trình bày trong [Cawley và Talbot, JMLR 2010](https://www.jmlr.org/papers/v11/cawley10a.html).

## 5. Chốt phạm vi để bắt đầu viết khóa luận

1. **Kết quả chính về phân cụm toàn tập:** giữ ba đoạn + spectral, V=0,71271. Đóng góp là biểu diễn graphlet theo vị trí thời gian và kiểm chứng có đối chứng trong phạm vi dữ liệu này; không tự nhận phát minh temporal binning hay chứng minh hành vi có ba giai đoạn.
2. **Kết quả chuyển ngày:** giữ histogram + medoids làm đối chứng mạnh. Trình bày Hellinger toàn clip (0,67012) như phương án đơn giản có mức tăng điểm ở 4/5 ngày, và Hellinger kết hợp ba đoạn (0,67326) như điểm cao nhất thăm dò. Báo cáo rõ các khoảng bất định, kết quả nested và thất bại của phương án chính đã đăng ký.
3. **Dừng quét thêm cấu hình trên cùng Leeds để lấy số đẹp.** Muốn xác nhận cải tiến chắc chắn, bước tiếp theo cần dữ liệu chưa từng dùng để chọn hướng hoặc thêm ngày ghi hình độc lập. Viết khóa luận với cả kết quả dương và âm hiện có là kết luận được dữ liệu hỗ trợ.

Đoạn có thể dùng sau khi điều chỉnh giọng văn khóa luận:

> Nghiên cứu biểu diễn mỗi clip bằng histogram graphlet theo các phần thời gian tương đối. Trong phạm vi khảo sát từ một đến tám phần với cùng cấu hình phân cụm phổ, ba phần cho V-measure toàn tập cao nhất (0,71271). Đối chứng tráo liên hệ giữa graphlet và vị trí thời gian làm giảm điểm xuống 0,69037. Phân tích dữ liệu cho thấy nhiều trung điểm graphlet tập trung quanh tâm clip, trong khi ba phần tránh đặt ranh giới ngay tâm và giữ độ phân giải tương đối thô. Tuy nhiên, chưa xác nhận khác biệt với năm phần, chưa có nhãn giai đoạn ngữ nghĩa, và lợi ích trên ngày chưa học không rõ. Vì vậy, ba phần được xem là lựa chọn thực nghiệm cho dữ liệu và pipeline này, không phải một giả định phổ quát về cấu trúc hành vi.

## 6. Bằng chứng và giới hạn kiểm chứng

- Tái lập đúng mọi phân hoạch của hai mốc cũ (ba đoạn + spectral và histogram + medoids), cho đủ 6 tập × 5 seed; ARI giữa phân hoạch cũ và mới = 1.
- 9 kiểm thử đã qua: bảo toàn khối lượng ở mọi m, miền interval hợp lệ, tính liên tục của chia mềm, đối chứng xáo bảo toàn hai biên, train-only vocabulary/IDF, IDF cân bằng ngày, bất biến khi đảo thứ tự các khối đồng loạt/lặp vector, trọng số phối hợp, dự đoán độc lập theo test batch.
- Nạp lại **{verified['models_replayed']:,} mô hình**, phát lại **{verified['test_assignments_replayed']:,} phép gán**; tính lại từ vựng/IDF bằng train; kiểm tra clip, ngày và lượt ghi hình không giao giữa train/test; kiểm tra hash mọi mô hình và dự đoán.
- V được tính độc lập từ bảng đếm đồng xuất hiện, sai số tối đa {verified['max_independent_v_error']:.2e}. Kiểm tra lại đủ 10 quyết định chọn cấu hình ở vòng trong.
- Tất cả dự đoán vòng ngoài và vòng trong được lưu trước bước đọc nhãn để chấm của đợt này. Đây không phải tuyên bố nhãn Leeds chưa từng được nhìn trong các nghiên cứu trước.
- Bootstrap 5.000 lần, lấy lại mẫu theo lượt ghi hình trong từng ngày; dùng cùng mẫu cho hai phương pháp và trung bình mọi seed. Khoảng điều kiện theo mô hình đã học, không bao gồm bất định học lại hoặc toàn bộ lịch sử thử nghiệm. Bảng dữ liệu có khoảng hiệu chỉnh Bonferroni cho các họ so sánh. Với năm ngày, kiểm tra đổi dấu hai phía có độ phân giải rất thô; các fold còn dùng chung nhiều dữ liệu train nên không coi đó là năm nghiên cứu độc lập.
- Số cụm K=11 được biết trước; clip đã phân đoạn, bản đồ vật thể đã biết. Chưa chứng minh nhận dạng giai đoạn, phát hiện hành vi trực tuyến, chuyển người, chuyển bếp hoặc chạy robot thật.

Các tệp để kiểm tra và tái lập:

- [Thiết kế khóa trước fit](../research/2026-09-23_tssc/protocol.json).
- [Hướng dẫn chạy và cấu trúc mô hình](../research/2026-09-23_tssc/README.md).
- [Toàn bộ điểm mỗi lượt](../research/2026-09-23_tssc/outputs/v1/runs.csv), [điểm từng ngày](../research/2026-09-23_tssc/outputs/v1/per_day.csv), [vòng trong](../research/2026-09-23_tssc/outputs/v1/inner_runs.csv).
- [So sánh và khoảng bất định](../research/2026-09-23_tssc/outputs/v1/comparisons.csv), [kết quả tổng hợp](../research/2026-09-23_tssc/outputs/v1/evaluation.json).
- [Bằng chứng kiểm chứng](../research/2026-09-23_tssc/outputs/v1/verification.json), [chẩn đoán trung điểm](../research/2026-09-23_tssc/outputs/v1/geometry_diagnosis.json).
- [Hình số đoạn PNG](../research/2026-09-23_tssc/assets/why_three.png), [SVG](../research/2026-09-23_tssc/assets/why_three.svg), [hình từng ngày PNG](../research/2026-09-23_tssc/assets/cross_day.png), [SVG](../research/2026-09-23_tssc/assets/cross_day.svg).

## Phụ lục: toàn bộ kết quả, không bỏ phương án kém

`mix25` nghĩa là **25% thông tin thời gian**, 75% toàn clip. `shared` là từ vựng/IDF dùng chung theo graphlet, được fit trên clip train. `sqrt` là chuẩn hóa Hellinger mô tả ở trên. `phase1_medoids` và `histogram_medoids` là hai tên đối chứng cho cùng biểu diễn, được giữ để xác nhận tương đương.

{complete_table}

SD giữa seed đo độ nhạy khởi tạo, không phải sai số tổng quát hóa. Toàn tập và tách ngày là hai giao thức khác nhau; không trừ trực tiếp chúng để quy toàn bộ chênh lệch cho ảnh hưởng đổi ngày.
'''
    report=WORK/'archive/progress-reports/13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md';report.write_text(text,encoding='utf-8')
    (OUT/'plot_environment.json').write_text(json.dumps({'matplotlib':matplotlib.__version__,'numpy':np.__version__},indent=2)+'\n',encoding='utf-8')
    print(report)

if __name__=='__main__':main()
