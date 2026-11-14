"""Build the report and scientific figure only from completed, verified outputs."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1]
sys.path.insert(0,str(WORK/'research/2026-09-23_tssc/_plot_runtime'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def read(path):return _layout_json.loads(Path(path).read_text(encoding='utf-8'))
def f(value):return f'{value:.5f}'
def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,row))+' |' for row in rows])


def main():
    out=ROOT/'outputs/v1';ev=read(out/'evaluation.json');v=read(out/'verification.json');diag=read(out/'april8_diagnostic.json')
    initial=ev['initial'];rob=ev['robust'];base='preserve__mix0_g0';primary='preserve__mix25_g100';damped='preserve__mix25_g50'
    def cmp(m,ref=base):return next(r for r in ev['comparisons'] if r['candidate']==m and r['reference']==ref and r['cohort']=='day')
    def interval(row):return f"[{row['lower95']:+.5f}; {row['upper95']:+.5f}]"
    selected=[('Spectral cũ, gán 5NN','preserve__native'),('Spectral cũ, tâm toàn clip chưa chuẩn hóa',base),
        ('Spectral cũ, ghép mềm 25%, tâm thô','preserve__mix25_g0'),('Spectral cũ, ghép mềm 25%, L2 đầy đủ',primary),
        ('Spectral cũ, ghép mềm 25%, γ=0,5',damped),('Spectral cũ, chỉ toàn clip, γ=0,5','preserve__mix0_g50'),
        ('TF mềm 25%, df6, ghép 25%, γ=0,5','blend25_df6__mix25_g50'),
        ('TF mềm 50%, df6, ghép 25%, L2','blend50_df6__mix25_g100'),
        ('Đối chứng PAM + Hellinger mềm + L2','pam_l2')]
    selectedtable=table(['Phương án','V toàn tập, 30 seed','V ngày, 5 seed đầu','V ngày, 30 seed'],
        [[label,f(rob[m]['full']['v']),f(initial[m]['day']['v']),f(rob[m]['day']['v'])] for label,m in selected])
    days=sorted({r['day'] for r in ev['per_day']})
    daymethods=[base,primary,damped,'pam_l2']
    daytable=table(['Ngày giữ lại','Tâm toàn clip cũ','Ghép mềm + L2','Ghép mềm + γ=0,5','PAM + L2'],
        [[d]+[f(next(r['v'] for r in ev['per_day'] if r['method']==m and r['day']==d)) for m in daymethods] for d in days])
    heat=np.array([[rob[f'preserve__mix{lam}_g{gamma}']['day']['v'] for gamma in [0,50,100]] for lam in [0,25,50,100]])
    assets=ROOT/'assets';assets.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
    fig,axes=plt.subplots(1,2,figsize=(12.6,5.2),layout='constrained',gridspec_kw={'width_ratios':[1,1.35]})
    im=axes[0].imshow(heat,cmap='YlGnBu',vmin=.60,vmax=.617,aspect='auto')
    for i in range(4):
        for j in range(3):axes[0].text(j,i,f(heat[i,j]),ha='center',va='center',color='white' if heat[i,j]>.610 else '#182b39',fontsize=11)
    axes[0].set(xticks=range(3),xticklabels=['0 (tâm thô)','0,5','1 (L2)'],yticks=range(4),
        yticklabels=['0 (toàn clip)','0,25','0,5','1 (chỉ mềm)'],xlabel='Số mũ chuẩn hóa γ',ylabel='Tỷ trọng thời gian λ',
        title='A. Giữ nguyên cụm Spectral — V ngày')
    fig.colorbar(im,ax=axes[0],shrink=.8,label='V trung bình 30 seed')
    for method,label,color,marker in [(base,'Tâm toàn clip cũ','#7a8790','o'),(primary,'Ghép mềm + L2','#c27b34','D'),(damped,'Ghép mềm + γ=0,5','#15705e','s'),('pam_l2','PAM + L2 (cụm khác)','#365d8d','^')]:
        values=[next(r['v'] for r in ev['per_day'] if r['method']==method and r['day']==d) for d in days]
        axes[1].plot(range(5),values,'-'+marker,color=color,label=label,lw=1.6)
    axes[1].set(xticks=range(5),xticklabels=['05/04','06/04','07/04','08/04','11/04'],ylim=(.22,.84),
        title='B. Điểm nghẽn ở ngày 08/04',xlabel='Ngày giữ lại',ylabel='V ngày — trung bình 30 seed')
    axes[1].grid(alpha=.2);axes[1].legend(frameon=False,fontsize=8,loc='lower left')
    axes[1].annotate('Hai hành vi in bị gộp cùng cụm train',xy=(3,.27186),xytext=(.15,.39),fontsize=9,
        arrowprops=dict(arrowstyle='->',color='#555'))
    fig.suptitle('Giữ V toàn tập 0,71271; thay không gian gán chưa giải quyết được tách ngày',fontsize=12)
    for ext in ['png','svg']:fig.savefig(assets/f'transfer_results.{ext}',dpi=180)
    plt.close(fig)
    contrasttable=table(['Thay đổi so với tâm toàn clip cũ','ΔV ngày, 30 seed','Khoảng bootstrap 95%'],
        [[label,f"{cmp(m)['delta_v']:+.5f}",interval(cmp(m))] for label,m in [('Ghép mềm 25% + L2',primary),('Ghép mềm 25% + γ=0,5',damped),('Làm mềm TF 25% + γ=0,5','blend25_df6__mix25_g50')]])
    smoothrows=[]
    for label,p in [('Cứng, df6','preserve'),('Cứng, df5','hard_df5'),('TF mềm 25%, df6','blend25_df6'),('TF mềm 50%, df6','blend50_df6'),('TF mềm 25%, df5','blend25_df5'),('TF mềm 50%, df5','blend50_df5'),('Gaussian vừa, mask/IDF cứng df6','gauss_medium_hardidf')]:
        m=p+'__native';smoothrows.append([label,f(initial[m]['full']['v']),f(initial[m]['full']['v']-initial['preserve__native']['full']['v']),
            f(initial[p+'__mix25_g50']['day']['v']),f(initial[p+'__mix25_g100']['day']['v'])])
    smoothtable=table(['Cách học cụm','V toàn tập, 5 seed','ΔV toàn tập','V ngày, γ=0,5','V ngày, γ=1'],smoothrows)
    seedtable=table(['Nhóm 5 seed','Tâm toàn clip cũ','Ghép mềm + L2','Ghép mềm + γ=0,5'],
        [[f'{start}–{start+4}']+[f(next(r['day_v'] for r in ev['blocks'] if r['method']==m and r['block']==start)) for m in [base,primary,damped]] for start in [501,601,701,801,901,1001]])
    ntable=table(['Chính sách chọn vòng trong','V ngày, 5 seed'],
        [[name,f(initial[key]['day']['v'])] for name,key in [('Chỉ giữ phân hoạch Spectral cũ','nested_preserve'),('Cho phép cả TF mềm/df5/Gaussian','nested_all'),('Có ràng buộc V train giảm tối đa 0,005','nested_train_guard')]])
    appendix=table(['Cấu hình','V toàn tập 5 seed','V ngày 5 seed','V ngày 30 seed'],
        [[m,f(s['full']['v']) if 'full' in s else '—',f(s['day']['v']),f(rob[m]['day']['v']) if m in rob else '—'] for m,s in initial.items()])
    fidelity=read(out/'train_centroid_fidelity.json')['rows']
    fid=[r for r in fidelity if r['profile']=='preserve' and r['mode']=='mix25_g100']
    text=f'''# Kiểm chứng ghép cụm Spectral với tâm Hellinger mềm — 20/10/2026

**Kết luận:** Đã triển khai đúng phép ghép trong kế hoạch, cả chuẩn hóa giảm chấn và nhánh làm mềm TF giữ IDF riêng từng đoạn. Phép ghép chính **giữ nguyên V toàn tập 0.71271 nhưng chỉ đạt V ngày {f(rob[primary]['day']['v'])}**, gần như bằng tâm toàn clip cũ {f(rob[base]['day']['v'])}. Biến thể giảm chấn **γ=0,5 đạt {f(rob[damped]['day']['v'])}**, là mức tăng nhỏ đáng ghi nhận, chưa được xác nhận về thống kê. Không đạt kỳ vọng V ngày 0,66–0,68.

Nguyên nhân thực nghiệm rõ nhất nằm ở **phân hoạch cụm train**. Khi giữ lại ngày 08/04, Spectral gộp toàn bộ hai hành vi in của tập train vào cùng một cụm; cách gán mới tiếp tục gộp chúng. Cùng biểu diễn và công thức tâm L2, PAM dùng một phân hoạch khác nên đạt V ngày cao hơn. Không thể ghép hai điểm số tốt của hai mô hình bằng cách ghép hai bước rồi mặc định giữ cả hai lợi ích.

## 1. Những gì đã thực hiện

- Giữ đúng `hard_legacy_spectral`: `hard3`, df≥6 và IDF riêng từng vị trí graphlet–đoạn, `log1p` float32, L2, đồ thị Spectral và K=11 cũ.
- Dùng nguyên phân hoạch cũ ở nhánh `preserve`: **{v['preserved_partitions_exact']} phân hoạch trùng từng nhãn cụm**, nên ARI=1. Kiểm tra fit mới qua API cũng khớp, không chỉ chép điểm số.
- Fit encoder gán riêng chỉ bằng train: Hellinger toàn clip `g` và Hellinger mềm tuyến tính `h`, cùng mask/IDF toàn clip ở nhánh gán. `z=[√(1−λ)g; √λh]`, L2 sau ghép. Với λ=0,25, biểu diễn khớp chính xác encoder của `linear_mix_medoids`; **nhãn cụm vẫn lấy từ Spectral**.
- Tính tâm có trọng số cân bằng ngày train, chuẩn hóa trọng số bên trong mỗi cụm; gán bằng `argmax zᵀμ_k / ||μ_k||^γ`. Kiểm tra γ∈{{0; 0,5; 1}}. λ=0,25 là chính; λ∈{{0; 0,5; 1}} là độ nhạy.
- Nhánh đổi cách học cụm dùng `TF=(1−α)hard3+α soft3` trước `log1p`, α=0,25/0,5; mask và IDF vẫn fit từ `hard3` train. Thử df6 và df5, kèm cứng df5 để tách ảnh hưởng ngưỡng. Có đối chứng Gaussian σ=1/6 dùng mask/IDF cứng, không đếm đuôi Gaussian để fit df.

Tổng cộng **43 cấu hình học/gán**: 13 cách gán trên cụm giữ nguyên và 6 cấu hình học thay đổi × 5 cách gán. Đã chạy **{ev['counts']['new_spectral_fits']} fit Spectral mới**, dùng lại **{ev['counts']['reused_spectral_fits']} fit lịch sử**, tạo {ev['counts']['assignment_variants']:,} biến thể gán theo split/seed. Không cộng các cách gán chung cụm thành những lần fit độc lập. Hai đối chứng PAM được lấy từ báo cáo 15, không huấn luyện lại.

Vòng đầu dùng 16 split × 5 seed: toàn tập, 5 ngày giữ lại, 10 cặp ngày loại khỏi train để chọn vòng trong. Nhánh giữ cụm, TF mềm 25% df6 và TF mềm 50% df6 được cố định trước khi chấm để kiểm tra thêm 25 seed ở toàn tập và 5 ngày. Các cấu hình df5 và Gaussian chỉ có 5 seed, được ghi riêng. Dữ liệu vẫn là 493 clip, 210 lượt ghi hình, 5 ngày; các ngày có trọng số bằng nhau khi tính V ngày.

## 2. Kết quả chính

{selectedtable}

V toàn tập là V của **phân hoạch tạo bởi fit trên toàn bộ 493 clip**. V ngày là V của **predict trên ngày bị giữ lại**, với mask/IDF/cụm/tâm chỉ học từ ngày train. Một phương pháp có hai phép đo khác nhau; không lấy `predict(train)` thay cho phân hoạch toàn tập.

![Độ nhạy tham số và điểm theo ngày](../research/2026-10-11_spectral-soft-transfer/assets/transfer_results.png)

Chuẩn hóa giảm chấn có ý nghĩa toán học:

`zᵀ μ_k / ||μ_k||^γ = ||μ_k||^(1−γ) × cos(z, μ_k)` khi `||z||=1`.

γ=0 giữ toàn bộ hệ số độ tập trung của cụm, γ=1 bỏ hệ số này, γ=0,5 giữ căn bậc hai của nó. Tâm thô không phải lỗi số học, và L2 đầy đủ không có bảo đảm làm V tăng.

Đối chứng chỉ toàn clip với γ=0,5 đã đạt **{f(rob['preserve__mix0_g50']['day']['v'])}**, rất gần {f(rob[damped]['day']['v'])} của ghép mềm. Chênh lệch ghép thêm thời gian trong cặp này chỉ **{rob[damped]['day']['v']-rob['preserve__mix0_g50']['day']['v']:+.5f}**; không nên quy toàn bộ mức tăng cho ba đoạn mềm.

## 3. Điểm nghẽn ngày 08/04: vì sao không thừa hưởng 0,68687 của PAM?

{daytable}

Ngày 08/04 chỉ có 31 clip: 15 `printing_interface`, 10 `printing_take_printout`, 6 `openning_double_doors`. Đây là ngày kiểm tra nhỏ nhưng vẫn có cùng trọng số với bốn ngày khác theo giao thức đã cố định.

Trong **cả {diag['summary']['spectral']['printing_train_merged_seeds']}/30 seed**, toàn bộ 20 clip `printing_interface` và 14 clip `printing_take_printout` ở train bị Spectral gộp vào cùng một cụm. Với seed 501:

| Hành vi | Cụm train Spectral | Cụm test, ghép mềm γ=0,5 |
|---|---|---|
| printing_interface | 20/20 vào cụm 0 | 15/15 vào cụm 0 |
| printing_take_printout | 14/14 vào cụm 0 | 10/10 vào cụm 0 |
| openning_double_doors | 4 vào cụm 0, 1 vào cụm 8 | 3 vào cụm 0, 3 vào cụm 1 |

PAM ở cùng seed chia `printing_interface` train thành 13 clip ở cụm 6 và 7 ở cụm 4; `printing_take_printout` thành 5 clip ở cụm 6 và 9 ở cụm 4. Khi gán test bằng tâm L2, 14/15 clip giao diện in vào cụm 6, còn 10/10 clip lấy bản in vào cụm 4. Số hiệu cụm chỉ có nghĩa trong từng mô hình, không so sánh trực tiếp số 0 với số 4.

Đây là bằng chứng về **khác biệt cấu trúc cụm**, không chỉ là chọn không gian gán. Mỗi cụm Spectral bị gộp chỉ có một tâm chung; đổi chuẩn hóa tâm không tạo thêm hai tâm để đại diện riêng hai hành vi đó. Với γ=0,5, V ngày 08/04 vẫn {f(next(r['v'] for r in ev['per_day'] if r['day']=='2016-04-08' and r['method']==damped))}, so với {f(next(r['v'] for r in ev['per_day'] if r['day']=='2016-04-08' and r['method']=='pam_l2'))} của PAM. Đây là chẩn đoán sau chấm, không dùng nhãn ngày này để sửa mô hình hay chọn lại tham số.

Chỉ để định vị vấn đề: trung bình bốn ngày còn lại là {f(diag['other_four_days_mean_for_diagnosis_only'][damped])} với Spectral giảm chấn và {f(diag['other_four_days_mean_for_diagnosis_only']['pam_l2'])} với PAM. **Điểm chính vẫn giữ đủ năm ngày**. Không xem 30 seed là 30 ngày mới.

Cũng không thể khẳng định đơn giản rằng tâm Hellinger không mô tả được cụm Spectral: trên toàn tập, gán lại bằng tâm L2 khớp {100*np.mean([r['match_rate'] for r in fid]):.2f}% nhãn cụm, ARI={np.mean([r['cluster_ari'] for r in fid]):.5f}. Đây là kiểm tra khả năng tái hiện train, không phải bằng chứng tổng quát hóa. Kết quả ngày mới mới là phép đo cần ưu tiên.

## 4. Giữ IDF cứng rồi làm mềm TF có cứu V toàn tập không?

{smoothtable}

**Không cấu hình TF mềm nào trong phạm vi đã thử vượt 0.71271.** Với df6, TF mềm 25% và 50% đạt toàn tập lần lượt {f(initial['blend25_df6__native']['full']['v'])} và {f(initial['blend50_df6__native']['full']['v'])}; kết quả 30 seed cũng không đảo ngược nhận định này. Gaussian với IDF cứng đạt {f(initial['gauss_medium_hardidf__native']['full']['v'])}, chưa khôi phục mốc cứng gốc. Không có căn cứ hứa mốc 0,72–0,73 từ thay đổi này.

Kế hoạch đúng khi yêu cầu tách vai trò biểu diễn ở fit và predict, cũng như thử giữ mask/IDF riêng từng đoạn. Nhưng một số khẳng định ban đầu cần sửa:

1. Chênh lệch `hard_legacy` → `hard_shared` ở báo cáo 15 là tác động kết hợp của **mask, IDF và nhánh tính số**, chưa phải thí nghiệm cô lập riêng IDF. Vì vậy không thể kết luận toàn bộ 0,02274 bị mất là do gộp IDF, hoặc chắc chắn lấy lại được bằng giữ IDF.
2. df toàn clip là số clip trong **hợp** các lần xuất hiện qua đoạn; ví dụ 150 và 6 không mặc nhiên thành 156 vì có thể trùng clip.
3. `soft3` hiện tại nội suy giữa các tâm 1/6, 1/2, 5/6. Việc chia khối lượng diễn ra trên khoảng giữa tâm, không chỉ trong một dải hẹp sát biên 1/3 và 2/3. Nhánh mới dùng đúng `soft3` theo công thức kế hoạch, không gọi nó là cửa sổ chỉ làm mềm một vùng biên rất nhỏ.
4. Ghép bộ gán vẫn đưa vào lựa chọn λ và γ cùng giả thiết mỗi cụm đại diện được bằng tâm. Điểm tốt trên cụm PAM không bảo đảm điểm tốt trên cụm Spectral. Dữ liệu lần này trực tiếp bác bỏ kỳ vọng tự động thừa hưởng V ngày 0,68687.

## 5. Độ bền và bất định

{seedtable}

{contrasttable}

Khoảng trên dùng 5.000 bootstrap ghép cặp theo lượt ghi hình, phân tầng theo ngày, trung bình 30 seed. Đây là **khoảng có điều kiện trên các mô hình đã fit**, không bao gồm fit lại, lựa chọn tham số hoặc bất định của một quần thể ngày mới. Các ứng viên tốt nhất sau khi xem kết quả được ghi rõ là thăm dò.

Phép thử chính λ=0,25/γ=1 chỉ tốt hơn mốc tâm toàn clip ở 1/5 ngày, ΔV≈0.00003. Phương án γ=0,5 tốt hơn ở 2/5 ngày, bằng ở 2 ngày, kém ở 1 ngày; ΔV={cmp(damped)['delta_v']:+.5f}, khoảng 95% {interval(cmp(damped))} vẫn chứa 0. Cả hai không đạt quy tắc cố định: tăng ít nhất 0,01, thắng ≥4/5 ngày và cận dưới khoảng 97,5% dương.

Lựa chọn cấu hình bằng các ngày ở vòng trong, không dùng nhãn ngày ngoài:

{ntable}

Vòng trong có dùng nhãn để chọn siêu tham số, nên toàn bộ quy trình lựa chọn không hoàn toàn không giám sát; riêng fit và predict không nhận nhãn hành vi. Tách ngày lồng nhau ở lần nghiên cứu hồi cứu này cũng không xóa được việc cùng năm ngày đã được thăm dò qua nhiều đợt.

## 6. Kết luận để đưa vào khóa luận

Nếu giữ tuyệt đối phân hoạch ba đoạn Spectral, **γ=0,5 với ghép mềm 25% là biến thể thăm dò hợp lý nhất trong lưới đã thử**, đạt toàn tập 0.71271 và ngày {f(rob[damped]['day']['v'])}. Hãy báo cáo song song đối chứng 5NN {f(rob['preserve__native']['day']['v'])} và tâm toàn clip {f(rob[base]['day']['v'])}; chưa gọi mức tăng nhỏ là cải thiện được xác nhận.

Nếu ưu tiên tách ngày, **PAM + Hellinger toàn clip/ba đoạn mềm + tâm L2 của báo cáo 15 vẫn tốt hơn về điểm quan sát**, ngày {f(rob['pam_l2']['day']['v'])}, toàn tập {f(rob['pam_l2']['full']['v'])}. Đó là một phân hoạch khác; không trình bày như đã đạt đồng thời 0.71271 và 0.68687 trong cùng mô hình.

Đợt này đủ để chốt phạm vi của đề xuất: đổi không gian gán và giữ IDF khi làm mềm TF **chưa giải quyết được điểm yếu tách ngày của phân hoạch Spectral**. Kết quả âm có chẩn đoán cụ thể này nên trở thành phần thảo luận giới hạn. Số ba vẫn là lựa chọn được hỗ trợ bằng khảo sát thực nghiệm đã báo cáo ở [báo cáo 13](13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md), không phải quy luật rằng hành vi có đúng ba giai đoạn.

## 7. Bằng chứng triển khai và kiểm chứng

- Sáu kiểm tra thuật toán ban đầu đã qua, gồm tái hiện encoder cũ ở α=0, giữ mask/IDF khi làm mềm, TF trộn trước log, khớp encoder Hellinger cũ, công thức γ và train-only.
- Kiểm tra lại **{v['groups']} nhóm mô hình**, **{v['replayed_assignments']:,} lần gán**, mọi mask/IDF và tâm bằng tính lại độc lập. Sai số V so với công thức entropy độc lập tối đa {v['max_independent_v_error']:.2e}.
- {v['preserved_partitions_exact']} phân hoạch giữ nguyên khớp chính xác; ba đối chứng gán cũ tái hiện đúng. Train/test không trùng ngày/lượt ghi hình; dự đoán riêng từng clip khớp theo batch.
- {v['nested_decisions']} quyết định vòng trong được kiểm tra lại; {v['public_refits']} fit mới qua API tái hiện kết quả; {v['exports']} mô hình seed 501 được xuất và nạp lại kiểm chứng.
- Mã và dữ liệu huấn luyện có hash đóng băng. Các nghiên cứu cũ không bị chỉnh sửa. Không có `README_2.md` trong workspace khi tìm kiếm; đã đối chiếu mã thực và [README của báo cáo 15](../research/2026-10-11_soft-gaussian-centroid/README.md).

Xem [mã và cách dùng](../research/2026-10-11_spectral-soft-transfer/README.md), [kết quả đầy đủ](../research/2026-10-11_spectral-soft-transfer/outputs/v1/evaluation.json), [kiểm chứng số học](../research/2026-10-11_spectral-soft-transfer/outputs/v1/verification.json), [chẩn đoán ngày 08/04](../research/2026-10-11_spectral-soft-transfer/outputs/v1/april8_diagnostic.json), [danh mục mô hình xuất](../research/2026-10-11_spectral-soft-transfer/outputs/export/manifest.json).

### Phụ lục — toàn bộ cấu hình và đối chứng

Dấu “—” ở cột 30 seed nghĩa là không chạy 30 seed cho cấu hình đó. Ba chính sách vòng trong không có một mô hình full duy nhất nên không gán điểm full.

{appendix}
'''
    path=WORK/'archive/progress-reports/16_GHEP_SPECTRAL_TAM_MEM_2026_10_20.md'
    path.write_text(text,encoding='utf-8')
    print(path)


if __name__=='__main__':main()
