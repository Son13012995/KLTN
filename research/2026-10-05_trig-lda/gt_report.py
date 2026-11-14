"""Generate tables, a scientific figure, and documentation from saved evidence."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from pathlib import Path
import sys,json,csv
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1];OUT=ROOT/'outputs/v1'
sys.path.insert(0,str(WORK/'research/2026-09-23_tssc/_plot_runtime'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def read(path):return _layout_json.loads(Path(path).read_text(encoding='utf-8'))
def f(value):return f'{value:.5f}'
def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+
                     ['| '+' | '.join(map(str,row))+' |' for row in rows])


def main():
    initial=read(OUT/'initial_evaluation.json');final=read(OUT/'confirmation_evaluation.json')
    iv=read(OUT/'initial_verification.json');ver=read(OUT/'confirmation_verification.json')
    prep=read(OUT/'preparation_verification.json');raw=read(OUT/'preparation.json')
    cfg=read(OUT/'registration.json')['protocol'];plan=read(OUT/'robustness_plan.json')
    export=read(ROOT/'outputs/export/manifest.json');conv=read(ROOT/'outputs/convergence/evaluation.json')
    diagnostic=read(OUT/'diagnostics.json')['summary']
    first=initial['summary'];last=final['summary'];bestfull=plan['best_map_full'];bestday=plan['best_map_day']
    models=[p['name'] for p in cfg['profiles']]
    source='source_gibbs';spectral='spectral_native';pam='pam_l2'
    selected=list(dict.fromkeys([source,spectral,'spectral_global_mean',pam,'gibbs_joint_random','gibbs_joint_spectral',
        'map_joint_spectral','map_joint_spectral_r1','map_overlap_spectral_r1','map_duration_spectral_r1',bestfull,bestday]))
    selectedtable=table(['Mã mô hình','V toàn tập, 5 seed','V ngày, 5 seed','V toàn tập, 10 seed','V ngày, 10 seed'],[
        [f'`{m}`',f(first[m]['full']['v']),f(first[m]['day']['v']),
         f(last[m]['full']['v']) if last[m]['full']['seed_count']==10 else '—',
         f(last[m]['day']['v']) if last[m]['day']['seed_count']==10 else '—'] for m in selected])
    with (OUT/'confirmation_runs.csv').open(encoding='utf-8-sig',newline='') as stream:
        score_rows=list(csv.DictReader(stream))
    seedrows=[]
    for method in selected:
        rr=[r for r in score_rows if r['method']==method];seeds=sorted({int(r['seed']) for r in rr})
        full_values=[float(r['v']) for r in rr if r['split']=='full']
        day_values=[np.mean([float(r['v']) for r in rr if int(r['seed'])==seed and r['split']!='full']) for seed in seeds]
        extra=[float(r['v']) for r in rr if int(r['block'])==601 and r['split']!='full']
        seedrows.append([f'`{method}`',len(seeds),f(float(np.std(full_values,ddof=1))),
            f(float(np.std(day_values,ddof=1))),f(float(np.mean(extra))) if extra else '—'])
    seedtable=table(['Mô hình','Số seed','SD V toàn tập','SD V ngày theo seed','V ngày riêng seed601–605'],seedrows)
    alltable=table(['Cấu hình (5 seed đầu)','V toàn tập','V tách ngày','ARI ngày','AMI ngày'],[
        [f'`{m}`',f(first[m]['full']['v']),f(first[m]['day']['v']),f(first[m]['day']['ari']),f(first[m]['day']['ami'])]
        for m in sorted(models,key=lambda m:-first[m]['day']['v'])])
    def cmptable(ev):
        return table(['Ứng viên − đối chứng','Tiêu chí','ΔV','Khoảng 95%','Khoảng 98,33%'],[
            [f"`{r['candidate']}` − `{r['reference']}`",r['cohort'],f"{r['delta_v']:+.5f}",
             f"[{r['lower95']:+.5f}; {r['upper95']:+.5f}]",f"[{r['lower98_33']:+.5f}; {r['upper98_33']:+.5f}]"]
            for r in ev['comparisons']])
    effects=[]
    for label,candidate,reference in [
        ('Warm-start Gibbs trên joint','gibbs_joint_spectral','gibbs_joint_random'),
        ('Thêm graph vào MAP warm','map_joint_spectral_r1','map_joint_spectral'),
        ('Đổi midpoint thành overlap','map_overlap_spectral_r1','map_joint_spectral_r1'),
        ('Thêm trọng số duration so với overlap','map_duration_spectral_r1','map_overlap_spectral_r1')]:
        pair=[next(r for r in final['comparisons'] if r['candidate']==candidate and r['reference']==reference and r['cohort']==cohort)
              for cohort in ['full','day']]
        full,day=pair
        covers=day['lower95']<=0<=day['upper95']
        effects.append(f"- **{label}:** ΔV toàn tập {full['delta_v']:+.5f}; ΔV ngày {day['delta_v']:+.5f}, khoảng 95% [{day['lower95']:+.5f}; {day['upper95']:+.5f}]. Khoảng V ngày {'chứa' if covers else 'không chứa'} 0.")
    effecttext='\n'.join(effects)
    contrastdoc='# Các so sánh ghép cặp\n\nKhoảng bootstrap theo bản ghi, có điều kiện trên mô hình đã học. Các khoảng không bao gồm bất định chọn cấu hình hoặc ngày mới.\n\n## 5 seed đầu\n\n'+cmptable(initial)+'\n\n## 10 seed\n\n'+cmptable(final)+'\n'
    (ROOT/'COMPARISONS.md').write_text(contrastdoc,encoding='utf-8')
    days=sorted({r['day'] for r in final['per_day']})
    daymethods=list(dict.fromkeys([spectral,pam,'gibbs_joint_spectral','map_joint_spectral_r1','map_duration_spectral_r1',bestday]))
    daytable=table(['Ngày']+[f'`{m}`' for m in daymethods],[
        [d]+[f(next(r['v'] for r in final['per_day'] if r['day']==d and r['method']==m)) for m in daymethods] for d in days])
    nested=read(OUT/'nested_selection.json')['decisions']
    nestedtable=table(['Ngày outer','Cấu hình chọn bằng inner','V inner','V outer (5 seed)'],[
        [r['day'],f"`{r['chosen']}`",f(r['inner_means'][r['chosen']]),
         f(next(t['v'] for t in initial['per_day'] if t['day']==r['day'] and t['method']=='nested_map'))] for r in nested])
    convtable=table(['Mô hình, toàn tập seed501','Vòng ban đầu → cuối','V ban đầu → cuối','Clip đổi cụm'],[
        [f"`{r['profile']}`",f"{r['initial_iterations']} → {r['final_iterations']}",
         f"{f(r['initial_v'])} → {f(r['final_v'])}",r['changed_assignments']] for r in conv['rows']])
    diag=initial['fit_diagnostics'];actual=[r for r in diag if r['actual_optimization']]
    maps=[r for r in actual if r['engine']=='map'];unconverged=sum(not r['converged'] for r in maps)
    infer_total=0;infer_unconverged=0
    for name in read(OUT/'training_complete.json')['fit_hashes']:
        fit=read(OUT/name)
        for info in fit['inference']:
            if 'converged' in info:infer_total+=1;infer_unconverged+=not info['converged']
    evidence=dict(best_map_full=bestfull,best_map_day=bestday,initial_actual_optimizations=len(actual),
        initial_map_actual_optimizations=len(maps),initial_map_not_converged=unconverged,
        initial_map_query_seed_batches=infer_total,initial_map_query_batches_not_converged=int(infer_unconverged),
        final_models=ver['seed_models'],final_actual_optimizations=ver['actual_optimizations'])
    (OUT/'report_facts.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
    # Matched five-seed overview; ten-seed selected candidates shown by day.
    assets=ROOT/'assets';assets.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,2,figsize=(13.5,5.6),layout='constrained')
    ax=axes[0]
    for engine,marker,color in [('gibbs','s','#b46b25'),('map','o','#728b9f')]:
        names=[p['name'] for p in cfg['profiles'] if p['engine']==engine]
        ax.scatter([first[m]['full']['v'] for m in names],[first[m]['day']['v'] for m in names],
            marker=marker,color=color,s=45,label='Gibbs' if engine=='gibbs' else 'MAP',alpha=.85)
    annotations=[(spectral,'Spectral 3 đoạn',(-90,13),'#7654a3'),(pam,'PAM + L2',(-50,13),'#19785d'),
                 (bestday,'MAP tốt nhất V ngày',(-15,-27),'#c63845')]
    for name,label,offset,color in annotations:
        ax.scatter(first[name]['full']['v'],first[name]['day']['v'],marker='*',s=135,color=color,zorder=4)
        ax.annotate(label,(first[name]['full']['v'],first[name]['day']['v']),xytext=offset,textcoords='offset points',
                    fontsize=9,arrowprops=dict(arrowstyle='-',color=color))
    ax.axvline(first[spectral]['full']['v'],ls='--',color='#7654a3',lw=1,alpha=.6)
    ax.set(xlabel='V toàn tập',ylabel='V tách ngày (trung bình đều)',title='A. Toàn bộ 20 cấu hình — cùng 5 seed')
    ax.margins(x=.2,y=.18);ax.grid(alpha=.18);ax.legend(frameon=False,loc='lower left')
    ax=axes[1]
    curves=list(dict.fromkeys([spectral,pam,'gibbs_joint_spectral','map_joint_spectral_r1','map_duration_spectral_r1',bestday]))
    short={spectral:'Spectral',pam:'PAM + L2','gibbs_joint_spectral':'Gibbs warm',
           'map_joint_spectral_r1':'MAP hard3 + graph','map_duration_spectral_r1':'MAP duration + graph'}
    for index,m in enumerate(curves):
        vals=[next(r['v'] for r in final['per_day'] if r['day']==d and r['method']==m) for d in days]
        ax.plot(range(5),vals,marker=['o','s','D','^','v','P'][index],lw=1.5,ms=4,
                label=short.get(m,'MAP tốt nhất V ngày'))
    ax.set(xticks=range(5),xticklabels=[d[-2:]+'/04' for d in days],xlabel='Ngày giữ lại',ylabel='V ngày',
           title='B. Các ứng viên cố định — 10 seed',ylim=(0,1.01))
    ax.grid(alpha=.18);ax.legend(frameon=False,fontsize=8,loc='lower left')
    fig.suptitle('T-LDA: khởi tạo Spectral, điều chuẩn đồ thị và trọng số độ dài khoảng',fontsize=13)
    for ext in ['png','svg']:fig.savefig(assets/f'topic_results.{ext}',dpi=180,facecolor='white')
    plt.close(fig)
    mainmethods=list(dict.fromkeys(cfg['primary']+[bestfull,bestday]))
    best_tlda=max(mainmethods,key=lambda m:last[m]['day']['v'])
    best_tlda_full=max(mainmethods,key=lambda m:last[m]['full']['v'])
    exceeds=last[best_tlda_full]['full']['v']>last[spectral]['full']['v']
    verdict=('Có ứng viên vượt' if exceeds else 'Chưa có ứng viên T-LDA được kiểm tra bổ sung vượt')+' mốc Spectral toàn tập 0.71271.'
    def contrast(candidate,reference,cohort):
        return next(r for r in final['comparisons'] if (r['candidate'],r['reference'],r['cohort'])==(candidate,reference,cohort))
    gap=contrast(best_tlda_full,spectral,'full');daygap=contrast(best_tlda,pam,'day')
    duration=contrast('map_duration_spectral_r1','map_overlap_spectral_r1','day')
    interpretation=f'''**Đề xuất chốt để viết khóa luận:** giữ hai cấu hình MAP với hai vai trò rõ ràng. `map_joint_spectral_r1` là kết quả chính nếu cần mô hình chủ đề có đồ thị và V toàn tập cao; `map_joint_spectral` là đối chứng bỏ phạt đồ thị và là ứng viên MAP đang có V tách ngày cao nhất trong nhóm kiểm tra bổ sung. Không ghép hai điểm tốt nhất thành kết quả của một cấu hình.

- **Đã nối được ba đoạn với mô hình chủ đề thực.** MAP có đồ thị đạt {f(last[best_tlda_full]['full']['v'])}, thấp hơn Spectral {abs(gap['delta_v']):.5f}; khoảng 95% của chênh lệch là [{gap['lower95']:+.5f}; {gap['upper95']:+.5f}]. Khoảng chứa 0 không chứng minh tương đương hay không thua kém. Đóng góp có thể bảo vệ là mô hình, cách suy luận và kết quả đối chứng; chưa thể tuyên bố vượt 0,71271.
- **Chưa nâng được kỷ lục tách ngày.** MAP tốt nhất có {f(last[best_tlda]['day']['v'])}, trong khi PAM + Hellinger + L2 cùng 10 seed có {f(last[pam]['day']['v'])}; chênh lệch {daygap['delta_v']:+.5f}. Quy trình chọn MAP lồng chỉ đạt {f(first['nested_map']['day']['v'])}, thấp hơn điểm chọn cấu hình tốt nhất sau khi đã xem kết quả outer. Vì vậy chưa có bằng chứng vững rằng việc chọn MAP này sẽ tốt trên ngày chưa thấy.
- **Không chọn warm-start Gibbs làm cải tiến chính.** Trên cùng biểu diễn joint, V ngày giảm {abs(contrast('gibbs_joint_spectral','gibbs_joint_random','day')['delta_v']):.5f} so với Gibbs random. Khởi tạo theo cụm có V cao không bảo đảm lấy mẫu tiếp sẽ tăng V.
- **Duration nên để ở phần thí nghiệm loại trừ/giới hạn.** Nó tăng V ngày {duration['delta_v']:+.5f} so với overlap, nhưng khoảng 95% [{duration['lower95']:+.5f}; {duration['upper95']:+.5f}] vẫn chứa 0; điểm còn dưới hard3 + graph. Không đủ căn cứ đưa duration thành thành phần mặc định tốt hơn.

Với ưu tiên tách ngày, PAM + L2 vẫn là đối chứng mạnh cần giữ trong khóa luận và phải gọi đúng là phương pháp phân cụm, không gọi thành LDA. Nên dừng mở thêm cấu hình trên năm ngày đã khảo sát nhiều lần và chuyển sang trình bày mô hình, ablation, điểm thất bại và giới hạn tổng quát hóa.'''
    diagnostic_table=table(['Cấu hình (10 seed)','V ngày 08/04','V riêng hai hành vi in','Seed có cùng topic chiếm đa số (train/test)'],[
        [f'`{m}`',f(diagnostic[m]['april8_v']),f(diagnostic[m]['april8_printing_v']),
         f"{diagnostic[m]['april8_train_printing_same_majority_seeds']}/10; {diagnostic[m]['april8_test_printing_same_majority_seeds']}/10"]
        for m in plan['profiles']])
    report=f'''# 17. Kiểm chứng T-LDA khởi tạo Spectral, điều chuẩn đồ thị và duration

Ngày hoàn tất: 21/10/2026. Tiếp nối hai hướng đề xuất; dữ liệu và kết quả lịch sử được giữ nguyên.

## Kết quả chính

Đã triển khai hai bộ học có phân phối Θ/Φ thực: Gibbs T-LDA với khởi tạo token hợp lệ và MAP T-LDA với prior Dirichlet cùng phạt Laplacian. Kết quả cuối là argmax Θ đã học. {verdict}

Trong các cấu hình được kiểm tra thêm tới 10 seed, V ngày cao nhất là **{f(last[best_tlda]['day']['v'])}** của `{best_tlda}`, với V toàn tập **{f(last[best_tlda]['full']['v'])}**. V toàn tập cao nhất trong nhóm này là **{f(last[best_tlda_full]['full']['v'])}** của `{best_tlda_full}`. Đây là so sánh các ứng viên đã định trước/thăm dò rồi đóng băng; không phải ước lượng không thiên lệch cho cấu hình tốt nhất trên ngày mới.

{selectedtable}

Gibbs nguồn chỉ có năm seed đầu. Dấu “—” nghĩa là không chạy thêm, không phải điểm bằng 0. Spectral, PAM và các ứng viên bổ sung được so cùng seed501–505,601–605. V ngày là trung bình đều của năm ngày; V không phải accuracy. `hard` chỉ dùng hard3; `joint` ghép counts với hard3; các biến thể overlap/duration đều ghép counts với ba kênh thời gian.

![Kết quả toàn tập và tách ngày](../research/2026-10-05_trig-lda/assets/topic_results.png)

### Tác dụng của từng thay đổi trên cùng 10 seed

{effecttext}

Các chênh lệch trên là ứng viên trừ đúng đối chứng cùng bộ học/biểu diễn phù hợp; khoảng 95% ở đây mang tính thăm dò. Các khoảng điều chỉnh và V toàn tập nằm trong bảng so sánh đầy đủ phía dưới.

### Ý nghĩa thực tế và lựa chọn cho khóa luận

{interpretation}

## Triển khai đúng hai giả thuyết

1. **Gibbs warm-start:** từ ma trận đếm nguyên hard3 hoặc [counts, hard3], gán 90% token theo cụm Spectral và 10% ngẫu nhiên, dựng lại hai bảng đếm với tổng biên đúng, chạy cùng bộ lấy mẫu nguồn 1.000 sweep. Đối chứng mới dùng khởi tạo token ngẫu nhiên; nguồn cũ dùng khởi tạo tuần hoàn nên được chấm riêng.
2. **MAP có đồ thị:** likelihood hỗn hợp đa thức, prior Dirichlet α=1,5 và β=1+0,03/số kênh, phạt `λ tr(ΘᵀLΘ)`. Giải Θ trên simplex bằng generalized EM; Φ vẫn được học từ dữ liệu. Đây là MAP, không phải Gibbs hoặc VB. Đồ thị và IDF chỉ học từ train; ngày mới chỉ nối tới train, không nối test với test.
3. **Overlap và duration:** đầu mút inclusive được đổi thành [start,end+1). Overlap chia tổng trọng số 1 theo ba đoạn. Duration dùng độ dài khoảng làm trọng số; căn bậc hai duration là đối chứng giảm sức chi phối của khoảng dài. Sau lọc từ vựng train, chuẩn hóa tổng phần thời gian về N để mọi phương án joint có tổng 2N. Số đếm thực dùng weighted likelihood ở MAP; không đưa số thực vào Gibbs như token nguyên.

Phân hoạch Spectral chỉ là khởi tạo. Không lấy V của nhãn Spectral rồi gọi đó là V của LDA. Mỗi fit lưu Θ, Φ, nhãn đầu/cuối, trace mục tiêu và cờ hội tụ. Thuật toán, công thức cập nhật và nguồn học thuật ở [METHODS](../research/2026-10-05_trig-lda/METHODS.md).

## Mọi cấu hình đợt đầu

{alltable}

Các so sánh đúng để quy tác dụng: Gibbs warm so với Gibbs random cùng biểu diễn; MAP warm so với MAP random; MAP có graph so với MAP không graph; duration so với overlap cùng graph/priors; biểu diễn thật so với hoán vị khoảng trong clip. Không quy toàn bộ khác biệt Gibbs → MAP hoặc global → joint cho riêng thời gian.

Đối chứng hoán vị chỉ đổi các khoảng trong phần likelihood, vẫn giữ khởi tạo/đồ thị từ hard3 thật. Vì thế nó kiểm tra thông tin bổ sung của overlap/duration, không phải loại bỏ mọi thông tin thời gian khỏi mô hình.

Toàn bộ ΔV và các khoảng bootstrap 95%/98,33% được lưu trong [bảng so sánh](../research/2026-10-05_trig-lda/COMPARISONS.md), [CSV 5 seed](../research/2026-10-05_trig-lda/outputs/v1/initial_comparisons.csv) và [CSV 10 seed](../research/2026-10-05_trig-lda/outputs/v1/confirmation_comparisons.csv). Khoảng theo bản ghi có điều kiện trên mô hình đã fit, không bao gồm chọn cấu hình hoặc ngày mới. 98,33% chỉ điều chỉnh được một họ ba giả thuyết trên một tiêu chí/đối chứng định trước, không phải mọi phép thử ở đây.

## V tách ngày và lựa chọn cấu hình lồng

{daytable}

Để không chọn cấu hình bằng chính ngày kiểm tra, với mỗi ngày outer, dùng bốn ngày còn lại cho bốn lượt inner: học ba ngày và chấm ngày thứ tư. Chọn trong 16 cấu hình MAP cố định bằng trung bình V inner. Gibbs chưa nằm trong lựa chọn lồng này.

{nestedtable}

V ngày của quy trình chọn MAP lồng là **{f(first['nested_map']['day']['v'])}**, năm seed đầu. Giá trị này khác “lấy cấu hình có điểm outer cao nhất rồi báo điểm đó”. Việc chọn siêu tham số dùng nhãn validation, dù bản thân bộ học chủ đề không dùng nhãn hành vi khi fit. Vẫn chỉ có năm ngày cũ đã được nghiên cứu nhiều lần; đây là bằng chứng hồi cứu.

### Vì sao tách ngày vẫn yếu ở ngày 08/04?

{diagnostic_table}

Ngày này có 31 clip, trong đó 25 clip thuộc `printing_interface` và `printing_take_printout`. Với MAP hard3 + graph, overlap + graph và duration + graph, cả 25 clip in vẫn chung một topic trong cả 10 seed; hai hành vi in của train cũng chung một topic. Bỏ graph nâng V cả ngày lên {f(diagnostic['map_joint_spectral']['april8_v'])}, nhưng V riêng hai hành vi in chỉ {f(diagnostic['map_joint_spectral']['april8_printing_v'])}: phần tăng không có nghĩa là đã phân biệt tốt hai hành vi in. PAM + L2 đạt {f(next(r['v'] for r in final['per_day'] if r['method']==pam and r['day']=='2016-04-08'))} trên cùng ngày và seed.

Đây là chẩn đoán sau thí nghiệm, không dùng để chọn thêm tham số. Quan sát phù hợp với giả thuyết rằng đồ thị giữ lại sự nhập nhằng sẵn có của biểu diễn/khởi tạo và có thể kéo các phân phối chủ đề gần nhau; chưa phải chứng minh đây là nguyên nhân duy nhất. Đổi khởi tạo hoặc trọng số khoảng chưa tạo được dấu hiệu đủ mạnh để tách hai hành vi này. [Chi tiết phân bố theo topic và seed](../research/2026-10-05_trig-lda/outputs/v1/diagnostics.json).

Ở toàn tập, các mô hình bổ sung vẫn dùng đủ 11 topic làm nhãn trội. ARI giữa phân hoạch Spectral ban đầu và kết quả MAP hard3 + graph chỉ {diagnostic['map_joint_spectral_r1']['full_spectral_final_ari']:.5f}; đầu ra đã thay đổi qua học, không phải sao chép nhãn Spectral.

## Ngữ nghĩa khoảng và kiểm tra số học

Đã dựng lại độc lập bằng công thức vô hướng cả {prep['representations']} biểu diễn trên {prep['clips']} clip và {prep['events']:,} occurrence. Sai khác phần tử lớn nhất là {max(prep['max_entry_errors'].values()):.3g}; overlap cộng lại đúng count toàn clip. Overlap đơn vị tái hiện `overlap3` đã có ở báo cáo 13, nên không coi đây là kỹ thuật mới lần đầu xuất hiện.

Cache start/end là khoảng bao các episode QSR được chọn, không chứng minh graphlet đồng thời tồn tại liên tục trong cả khoảng đó. Có {raw['full_clip_hulls']:,} khoảng bao trọn clip; trung vị độ dài tương đối là {raw['duration_fraction_quantiles'][2]:.3f}. Vì thế tên đúng là “trọng số độ dài khoảng bao”; không khẳng định “khôi phục thời lượng vật lý chính xác 100%”. Luận án Duckworth §4.3.1 giữ đầu mút interval; mất thông tin xảy ra ở phép trừu tượng hóa/đếm histogram phía sau.

## Hội tụ, độ bền và kiểm chứng

{seedtable}

SD V ngày được tính trên trung bình năm ngày của từng seed, không coi 50 điểm ngày–seed là 50 ngày độc lập. Đây là độ dao động khởi tạo mô tả; các nghiệm MAP trùng nhau không phải những mẫu dữ liệu độc lập.

Đợt đầu có 280 nhóm, 1.400 mô hình theo seed nhưng chỉ {len(actual)} lần tối ưu thực. Trong {len(maps)} lần tối ưu MAP thực, {unconverged} chưa đạt tiêu chí dừng trước ngân sách 600 vòng. Có {infer_unconverged}/{infer_total} lượt suy luận query theo seed chưa đạt ngưỡng thay đổi Θ ở 500 vòng. Đây là giới hạn phải công bố; không gọi tất cả kết quả là nghiệm đã hội tụ hoàn toàn.

Kiểm tra bổ sung cố định trước khi chấm nhãn, tối đa 2.000 vòng, chỉ áp dụng bốn MAP toàn tập seed501 (năm seed ban đầu có cùng nghiệm khởi tạo). Cả bốn đạt tiêu chí dừng; kết quả này được báo riêng:

{convtable}

Mục tiêu likelihood/posterior tăng không bảo đảm V tăng. Gibbs 1.000 sweep cũng không phải chứng minh chuỗi đã trộn hoàn toàn. Thêm seed kiểm tra tính ổn định khởi tạo, không tạo ra ngày dữ liệu mới. MAP warm có cùng phân hoạch Spectral sẽ cho cùng phép tối ưu xác định; không coi các bản sao đó là bằng chứng độc lập.

Tổng hai đợt: **{ver['groups']} nhóm, {ver['seed_models']} mô hình theo seed, {ver['actual_optimizations']} lần tối ưu thực**. Đã phát lại {ver['replayed_assignments']:,} nhãn dự đoán; kiểm tra Θ/Φ dương, tổng hàng bằng 1; kiểm tra bảng đếm Gibbs và mục tiêu MAP bằng công thức độc lập; xác minh train/test tách ngày/bản ghi, mask/IDF chỉ fit trên train, query đơn lẻ khớp batch. Sai số V độc lập lớn nhất {ver['max_independent_v_error']:.3g}; sai số mục tiêu lớn nhất {ver['max_independent_objective_error']:.3g}. Kiểm tra thêm {ver['baseline_score_rows_checked']} dòng điểm đối chứng và năm quyết định nested.

Công thức Φ Gibbs tính độc lập có sai khác tối đa {ver['max_gibbs_phi_formula_error']:.3g} do thứ tự cộng số thực sau khi thêm prior, so với cộng số nguyên trước rồi thêm tổng prior. Bộ kiểm tra dùng rtol=1e−11, atol=1e−14 cho phép so này; bảng đếm và tổng biên nguyên vẫn yêu cầu khớp tuyệt đối.

Phần chạy tiếp dùng [gt_resume.py](../research/2026-10-05_trig-lda/gt_resume.py) để chỉ suy luận query một lần khi Θ/Φ và tham số MAP giống từng bit, rồi dùng lại cho các seed trùng nghiệm. Ba nhóm đối chứng kiểm tra khớp từng bit trước khi áp dụng; bước kiểm chứng cuối phát lại bằng hàm lõi gốc. Mã lõi, điều kiện dừng, cấu hình và kết quả đã hoàn tất không bị sửa. Đây là tiết kiệm tính toán, không tăng số phép học độc lập.

Đã xuất {len(export['models'])} mô hình seed501 có thể nạp lại và kiểm tra {len(export['public_refits'])} lượt fit mới qua giao diện công khai. Seed501 cố định, không chọn seed đẹp nhất. [Bằng chứng kiểm chứng](../research/2026-10-05_trig-lda/outputs/v1/confirmation_verification.json), [manifest mô hình](../research/2026-10-05_trig-lda/outputs/export/manifest.json), [hướng dẫn tái lập](../research/2026-10-05_trig-lda/README.md).

## Vì sao vẫn dùng ba đoạn?

Ba đoạn là lựa chọn thực nghiệm đang tốt nhất cho nhánh Spectral toàn tập trong phép so 1–8 đoạn ở [báo cáo 13](13_KET_LUAN_CAI_TIEN_CUOI_2026_10_18.md), không có định lý nói hành vi nào cũng gồm đúng ba pha. Đợt này cố định ba đoạn để kiểm tra bộ học chủ đề và trọng số khoảng; nó không chứng minh ba là tối ưu cho mọi T-LDA hoặc mọi bộ dữ liệu. Không chuyển bảo đảm của các thuật toán spectral moments cho LDA sang khởi tạo bằng Spectral Clustering.

Trong phép so lịch sử đó, V toàn tập của 1/2/3/4/5 đoạn lần lượt là 0,68112 / 0,68024 / 0,71271 / 0,68239 / 0,69706. Ba đoạn có bằng chứng tốt hơn một đoạn trong khoảng kiểm tra đã báo; so với năm đoạn thì khoảng chênh lệch còn chứa 0. Lập luận về cân bằng độ phân giải thời gian và độ thưa chỉ là cách giải thích hợp lý, chưa chứng minh ba pha đầu–giữa–cuối là cấu trúc ngữ nghĩa phổ quát.

Cơ chế được báo cáo 13 đo trực tiếp: tính trung bình đều theo clip, 45,16% trung điểm graphlet nằm trong vùng 45–55% chiều dài clip. Chia hai hoặc bốn đoạn đặt một ranh giới đúng tại tâm, dễ làm các khoảng gần nhau rơi sang hai phía. Ba là số lẻ nhỏ nhất lớn hơn một, giữ một vùng giữa riêng mà chưa chia nhỏ quá nhiều. Tỷ lệ trung điểm sát ranh giới trong một bước quan sát là 35,54% ở hai đoạn và 4,64% ở ba đoạn; dịch trung điểm một bước làm 15,80% đổi đoạn ở m=2 nhưng chỉ 2,37% ở m=3. Tuy nhiên, đây là đặc tính của mã hóa trung điểm trên dữ liệu này. Trên tách ngày, ba so với một chỉ tăng 0,00360, khoảng 95% [−0,01898; +0,02405]; chưa có bằng chứng ba là tối ưu cho mục tiêu ưu tiên này.
'''
    reportpath=WORK/'archive/progress-reports/17_TLDA_DO_THI_DURATION_2026_10_21.md'
    reportpath.write_text(report,encoding='utf-8')
    readme=f'''# T-LDA: khởi tạo Spectral, đồ thị và duration

Đã hoàn thành kiểm chứng ngày 21/10/2026. {verdict} Nhánh được kiểm tra thêm có V ngày cao nhất: `{best_tlda}`, V ngày {f(last[best_tlda]['day']['v'])}, V toàn tập {f(last[best_tlda]['full']['v'])}, trung bình 10 seed.

[Báo cáo đầy đủ](../archive/progress-reports/17_TLDA_DO_THI_DURATION_2026_10_21.md) · [Mô hình và công thức](METHODS.md) · [ΔV và khoảng bootstrap](COMPARISONS.md)

{selectedtable}

Đợt đầu 20 cấu hình trên 5 seed; nhóm bổ sung dùng tổng 10 seed. Mô hình MAP warm có cùng phân hoạch khởi tạo được dùng lại phép tối ưu xác định, có ghi rõ số lần tối ưu thực. Toàn tập chấm `labels_ = argmax(theta_)` sau fit; `predict(train)` là phép fold-in khác và không được thay vào điểm toàn tập.

Ưu tiên V tách ngày: MAP tốt nhất vẫn dưới PAM + L2 ({f(last[pam]['day']['v'])}, cùng 10 seed); lựa chọn MAP lồng đạt {f(first['nested_map']['day']['v'])}. Warm-start Gibbs làm V ngày giảm so với random, còn hiệu quả duration chưa chắc chắn. Hai hướng đã được triển khai và kiểm chứng; chưa vượt đối chứng tốt nhất. Xem phần diễn giải và chẩn đoán ngày 08/04 trong báo cáo trước khi chọn kết quả để viết khóa luận.

## Mã và dữ liệu

- [gt_core.py](gt_core.py): bộ học MAP, Gibbs có khởi tạo hợp lệ và lớp `GraphTemporalLDA`.
- [gt_prepare.py](gt_prepare.py): overlap/duration từ interval inclusive; [gt_integrity.py](gt_integrity.py): dựng lại độc lập và chấm audit hội tụ.
- [gt_run.py](gt_run.py): chạy/resume cấu hình đã đóng băng; [gt_evaluate.py](gt_evaluate.py): tách bước đọc nhãn và chấm điểm.
- [gt_resume.py](gt_resume.py): thực thi tương đương, dùng lại suy luận query khi tham số MAP giống từng bit; [bằng chứng tương đương](outputs/v1/execution_equivalence.json).
- [gt_verify.py](gt_verify.py): kiểm tra số học, phát lại dự đoán và lựa chọn lồng; [gt_export.py](gt_export.py): xuất và nạp lại mô hình.
- [gt_test.py](gt_test.py): chín kiểm thử lõi, gồm nghiệm simplex so SLSQP và tổng biên Gibbs.
- [registration.json](outputs/v1/registration.json), [robustness_plan.json](outputs/v1/robustness_plan.json), [xác minh cuối](outputs/v1/confirmation_verification.json), [manifest xuất](outputs/export/manifest.json).

Dữ liệu chuẩn bị có `counts`, `hard3`, `overlap`, `duration`, `sqrt_duration`, hai đối chứng shuffle, `words`, `metadata`; mọi cột theo cùng từ điển gốc. Đầu vào API là các ma trận này với chỉ số clip. Từ vựng dùng df>=6 trên train. Nhánh Gibbs chỉ nhận số đếm nguyên; các trọng số thực nằm trong MAP weighted likelihood. Chưa phải API nhận video thô hoặc suy luận online.

## Chạy lại từ thư mục D:/KLTN

```powershell
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_test.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_run.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_evaluate.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_run.py --extra
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_evaluate.py --extra
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_verify.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_verify.py --extra
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_integrity.py preparation
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_convergence.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_integrity.py convergence
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_export.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_diagnostics.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_report.py
& D:/KLTN/research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe research/2026-10-05_trig-lda/gt_delivery.py
```

Các script huấn luyện kiểm tra hash và dùng lại artifact hoàn tất. Muốn đổi thuật toán/cấu hình phải tạo phiên bản thí nghiệm mới, không sửa file đã đóng băng rồi ghi đè kết quả. Runtime số học được nạp giống các nghiên cứu trước; script biểu đồ chạy ở process riêng.

## Nạp mô hình hoặc fit mới

```python
import sys
sys.path.insert(0, 'D:/KLTN/research/2026-10-05_trig-lda')
import gt_common as c
from gt_core import GraphTemporalLDA
import joblib

data = c.data()
split = c.read(c.OUT / 'splits.json')[1]  # giữ lại ngày 05/04
model = joblib.load(c.ROOT / 'outputs/export/map_joint_spectral_r1/2016-04-05/model_501.joblib')
theta_new = model.transform(data, split['test'])
clusters_new = theta_new.argmax(axis=1)
# Θ_train và Φ là tham số xác suất đã học, không phải nhãn Spectral sao chép.
theta_train, phi = model.theta_, model.phi_
# Tùy chọn fit mới với cùng cấu hình:
# fresh = GraphTemporalLDA('map_joint_spectral_r1', seed=501).fit(data, split['train'])
```

Seed mới không thay thế ngày kiểm tra mới. Năm ngày này đã được khảo sát nhiều lần; kết luận nên giữ ở mức bằng chứng thực nghiệm hồi cứu. MAP dùng prior khác Gibbs; đọc [METHODS](METHODS.md) trước khi mô tả thuật toán trong khóa luận.
'''
    (ROOT/'README.md').write_text(readme,encoding='utf-8')
    print('report',reportpath,flush=True);print(evidence,flush=True)


if __name__=='__main__':main()
