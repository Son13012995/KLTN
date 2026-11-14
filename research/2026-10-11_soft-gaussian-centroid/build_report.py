"""Build the evidence report and scientific figures from verified experiment outputs."""

import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
from pathlib import Path
import sys,json,csv
ROOT=Path(__file__).resolve().parent;WORK=ROOT.parents[1]
sys.path.insert(0,str(WORK/'research/2026-09-23_tssc/_plot_runtime'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def read(p):return _layout_json.loads(Path(p).read_text(encoding='utf-8'))
def f(x):return f'{x:.5f}'
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,r))+' |' for r in rows])


def main():
    ev=read(ROOT/'outputs/v1/evaluation.json');rob=read(ROOT/'outputs/robustness/evaluation.json');s=ev['summary'];r=rob['summary']
    verify=read(ROOT/'outputs/v1/verification.json');rv=read(ROOT/'outputs/robustness/verification.json');export=read(ROOT/'outputs/export/manifest.json')
    base='linear_mix_medoids__native';linear='linear_mix_medoids__feature_l2';gauss='gauss_narrow_mix_medoids__feature_l2'
    def cmp(m,ref,cohort='day'):return next(x for x in rob['comparisons'] if x['candidate']==m and x['reference']==ref and x['cohort']==cohort)
    def interval(x):return f"[{x['lower95']:+.5f}; {x['upper95']:+.5f}]"
    with (ROOT/'outputs/v1/center_diagnostics.csv').open(encoding='utf-8-sig') as file:diags=list(csv.DictReader(file))
    norms=np.array([float(z['mean_norm']) for z in diags if z['profile']=='hard_legacy_spectral' and z['view']=='global' and z['split']!='full'])
    assets=ROOT/'assets';assets.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white'})
    fig,axes=plt.subplots(1,2,figsize=(12.5,4.8),layout='constrained')
    for method,label,color,marker in [(base,'Mềm tuyến tính + medoid','#365d8d','o'),(linear,'Mềm tuyến tính + tâm L2','#248b70','s'),(gauss,'Gaussian hẹp + tâm L2','#b86120','D')]:
        values=[x['day_v'] for x in rob['seed_blocks'] if x['method']==method]
        axes[0].plot(np.arange(6),values,'-'+marker,color=color,label=label)
    axes[0].set(title='A. Sáu nhóm khởi tạo cố định',xlabel='Nhóm 5 seed',ylabel='V tách ngày',xticks=range(6),xticklabels=['501–505','601–605','701–705','801–805','901–905','1001–1005'],ylim=(.645,.71))
    axes[0].tick_params(axis='x',labelrotation=25);axes[0].legend(fontsize=8,frameon=False,loc='upper right')
    days=sorted({z['day'] for z in rob['per_day']})
    for method,label,color,marker in [(base,'Mềm tuyến tính + medoid','#365d8d','o'),(linear,'Mềm tuyến tính + tâm L2','#248b70','s'),(gauss,'Gaussian hẹp + tâm L2','#b86120','D')]:
        values=[next(z['v'] for z in rob['per_day'] if z['method']==method and z['day']==d) for d in days]
        axes[1].plot(range(5),values,'-'+marker,color=color,label=label)
    axes[1].set(title='B. Từng ngày — trung bình 30 seed',xlabel='Ngày giữ lại',ylabel='V tách ngày',xticks=range(5),xticklabels=['05/04','06/04','07/04','08/04','11/04'],ylim=(.60,.75))
    for ax in axes:ax.grid(alpha=.2)
    fig.suptitle('Chuẩn hóa tâm có ích ở nhánh Hellinger; Gaussian chưa vượt mềm tuyến tính',fontsize=12)
    fig.savefig(assets/'stability_and_days.png',dpi=180);fig.savefig(assets/'stability_and_days.svg');plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(12,3.8),layout='constrained');times=np.linspace(0,1,501);centers=np.array([1/6,.5,5/6])
    for ax,sigma,title in zip(axes,[1/12,1/6,1/3],['Hẹp: σ = 1/12','Vừa: σ = 1/6','Rộng: σ = 1/3']):
        z=-(times[:,None]-centers)**2/(2*sigma**2);w=np.exp(z-z.max(1,keepdims=True));w/=w.sum(1,keepdims=True)
        for j,color in enumerate(['#365d8d','#248b70','#b86120']):ax.plot(times,w[:,j],color=color,label=f'Đoạn {j+1}')
        ax.axvline(1/3,color='#999',ls=':',lw=.8);ax.axvline(2/3,color='#999',ls=':',lw=.8)
        ax.set(title=title,xlabel='Trung điểm / chiều dài clip',ylabel='Trọng số phân bổ',ylim=(-.02,1.02));ax.grid(alpha=.15)
    axes[0].legend(frameon=False,fontsize=8);fig.suptitle('Ba cửa sổ Gaussian — tổng trọng số của mỗi lần xuất hiện luôn bằng 1')
    fig.savefig(assets/'gaussian_windows.png',dpi=180);fig.savefig(assets/'gaussian_windows.svg');plt.close(fig)
    selected=[
      ('3 đoạn cứng + spectral, gán 5NN','hard_legacy_spectral__native'),
      ('3 đoạn cứng + spectral, tâm toàn clip chưa L2','hard_legacy_spectral__global_mean'),
      ('3 đoạn cứng + spectral, tâm toàn clip có L2','hard_legacy_spectral__global_l2'),
      ('Gaussian vừa + spectral, tâm toàn clip có L2','gauss_medium_log_spectral__global_l2'),
      ('Hellinger + mềm tuyến tính + medoid',base),
      ('Hellinger + mềm tuyến tính + tâm L2',linear),
      ('Hellinger + Gaussian hẹp + tâm L2',gauss),
      ('Hellinger + Gaussian vừa + tâm L2','gauss_medium_mix_medoids__feature_l2')]
    initialtable=table(['Phương án','V toàn tập, 5 seed đầu','V ngày, 5 seed đầu','V toàn tập, 30 seed','V ngày, 30 seed'],[[label,f(s[m]['full']['v']),f(s[m]['day']['v']),f(r[m]['full']['v']),f(r[m]['day']['v'])] for label,m in selected])
    seedtable=table(['Nhóm khởi tạo','Mềm tuyến tính + medoid','Mềm tuyến tính + tâm L2','Gaussian hẹp + tâm L2'],[[f'{start}–{start+4}']+[f(next(z['day_v'] for z in rob['seed_blocks'] if z['method']==m and z['seed_start']==start)) for m in [base,linear,gauss]] for start in [501,601,701,801,901,1001]])
    daytable=table(['Ngày giữ lại','Mềm tuyến tính + medoid','Mềm tuyến tính + tâm L2','Gaussian hẹp + tâm L2'],[[d]+[f(next(z['v'] for z in rob['per_day'] if z['method']==m and z['day']==d)) for m in [base,linear,gauss]] for d in days])
    contrasts=[('Chỉ L2 tâm của phase3_global_average','hard_legacy_spectral__global_l2','hard_legacy_spectral__global_mean'),
      ('L2 tâm trên cùng cụm mềm tuyến tính',linear,'linear_mix_medoids__feature_mean'),
      ('Tâm L2 tuyến tính so với medoid cũ',linear,base),
      ('Gaussian hẹp + L2 so với medoid cũ',gauss,base),
      ('Gaussian hẹp so với mềm tuyến tính, cùng L2',gauss,linear)]
    ctable=table(['So sánh trên 30 seed','ΔV ngày','Khoảng bootstrap 95%'],[[label,f"{cmp(m,ref)['delta_v']:+.5f}",interval(cmp(m,ref))] for label,m,ref in contrasts])
    windowtable=table(['Cửa sổ','V toàn tập','V ngày, medoid','V ngày, tâm chưa L2','V ngày, tâm L2'],[[name,f(s[p+'__native']['full']['v'])]+[f(s[p+'__'+t]['day']['v']) for t in ['native','feature_mean','feature_l2']] for name,p in [('Tuyến tính','linear_mix_medoids'),('Gaussian σ=1/12','gauss_narrow_mix_medoids'),('Gaussian σ=1/6','gauss_medium_mix_medoids'),('Gaussian σ=1/3','gauss_wide_mix_medoids')]])
    alltable=table(['Cấu hình','V toàn tập','V ngày','ARI ngày'],[[m,f(z['full']['v']) if 'full' in z else '—',f(z['day']['v']),f(z['day']['ari'])] for m,z in s.items()])
    text=f'''# Kiểm chứng đề xuất chuẩn hóa L2 tâm cụm và ba cửa sổ Gaussian — 20/10/2026

**Kết luận:** Đã thực hiện đủ hai phần và đối chứng kết hợp. Chuẩn hóa L2 tâm **không cải thiện trực tiếp** `phase3_global_average`: V ngày trên 30 seed giảm từ {f(r['hard_legacy_spectral__global_mean']['day']['v'])} xuống {f(r['hard_legacy_spectral__global_l2']['day']['v'])}. Nhưng trên nhánh Hellinger + ba đoạn mềm tuyến tính + medoids, thay phép gán bằng tâm L2 đưa V ngày từ **{f(r[base]['day']['v'])} lên {f(r[linear]['day']['v'])}**, giữ V toàn tập **{f(r[linear]['full']['v'])}**. Gaussian hẹp + L2 đạt **{f(r[gauss]['day']['v'])}**, dao động nhiều hơn và chưa tốt hơn tuyến tính + L2. Mức 0,69555 ở năm seed đầu không được dùng thay kết quả 30 seed.

Đề xuất vì vậy có một phần đáng giữ: **gán theo tâm đã chuẩn hóa trên nhánh Hellinger và ba đoạn mềm**. Chưa có căn cứ chốt Gaussian là thành phần làm tốt hơn, và chưa đạt đồng thời V toàn tập 0,71271 của spectral với V ngày của nhánh medoids. Khoảng bất định giữa các ngày vẫn chứa 0; đây là kết quả nghiên cứu hồi cứu trên cùng năm ngày, không phải xác nhận trên ngày mới độc lập.

## 1. Nhận xét về tâm cụm đúng đến đâu?

Với clip đã chuẩn hóa `||x||₂=1`, tâm trung bình có trọng số `μ_k`:

`xᵀ μ_k = ||μ_k||₂ × cos(x, μ_k)`.

Do đó, phép nhân vô hướng với tâm chưa chuẩn hóa kết hợp cả **hướng** lẫn **độ tập trung của cụm**. Chuẩn hóa `μ̂_k = μ_k / ||μ_k||₂` loại bỏ hệ số độ dài. Một cụm có vector phân tán thường có tâm ngắn; đây không phải quy luật “cụm nhỏ luôn được ưu tiên”, vì kích thước cụm không xuất hiện trực tiếp sau phép trung bình. Với trọng số đã chuẩn hóa `a_i`, có `||μ||² = Σᵢⱼ a_i a_j x_iᵀx_j`: độ dài tâm liên hệ với sự đồng hướng trong cụm.

Trong các tập train của phép tách ngày, tâm toàn clip của ba đoạn cứng có độ dài từ **{norms.min():.3f} đến {norms.max():.3f}**. Yếu tố độ dài thực sự khác nhau giữa các cụm. Sau L2, mọi tâm khác 0 có norm 1; kiểm tra đã xác nhận điều này. Nhưng bỏ yếu tố độ tập trung không bảo đảm tăng V: trong pipeline cũ nó có thể chứa tín hiệu hữu ích. Cách cũ là trung bình tương đồng cặp, cách mới là tương đồng theo hướng tâm; không gọi cách cũ là lỗi số học.

Phép `argmax xᵀμ̂_k` tương đương chọn hướng có cosine lớn nhất. Liên hệ với vMF chỉ đúng cho phép gán có cùng hệ số tập trung và cùng prior giữa các cụm. Đây **không phải** huấn luyện một hỗn hợp vMF tổng quát bằng EM; không ước lượng riêng κ cho từng cụm. Nền tảng học thuật: [Banerjee, Dhillon, Ghosh và Sra, JMLR 2005](https://www.jmlr.org/beta/papers/v6/banerjee05a.html).

## 2. Gaussian được cài đặt như thế nào?

Mốc 0,67326 trước đây dùng **nội suy tuyến tính giữa hai tâm đoạn kề nhau**, không dùng Gaussian. Nghiên cứu mới phân biệt rõ ba kiểu: cắt cứng, mềm tuyến tính, mềm Gaussian.

Với trung điểm chuẩn hóa `t=(start+end)/(2×frames)`, ba tâm cửa sổ `c=(1/6, 1/2, 5/6)`:

`w_j(t) = exp(−(t−c_j)²/(2σ²)) / Σ_l exp(−(t−c_l)²/(2σ²))`.

Đã cố định trước ba độ rộng **σ = 1/12, 1/6, 1/3**, không học từ nhãn hành vi. Mỗi lần xuất hiện được chia khối lượng vào ba phần; tổng trọng số bằng 1, nên tổng histogram ba phần khôi phục đúng histogram toàn clip. Sai số bảo toàn khối lượng lớn nhất đo được là {verify['max_occurrence_mass_error']:.2e}.

Gaussian có đuôi dương ở cả ba phần. Nếu dùng `count > 0` để tính df riêng từng phần thì ngay cả đuôi rất nhỏ cũng bị tính là hiện diện. Vì vậy Gaussian và các đối chứng cắt cứng/tuyến tính tương ứng dùng **từ vựng chung df≥6 và IDF chung, chỉ học từ train**. Bản gốc có từ vựng riêng từng phần vẫn được giữ để tái lập số liệu; không quy toàn bộ khác biệt với bản gốc cho cửa sổ Gaussian.

![Ba độ rộng Gaussian](../research/2026-10-11_soft-gaussian-centroid/assets/gaussian_windows.png)

Nhánh Hellinger phối hợp dùng `z = [√0,75 × g; √0,25 × h]`, với `g` là histogram toàn clip và `h` là histogram ba đoạn, mỗi khối chuẩn hóa theo cách cũ. Học cụm bằng PAM K=11; phép gán mới lấy tâm có trọng số ngày trong **cùng không gian z**, chuẩn hóa L2 rồi chọn cosine lớn nhất. Không đổi cụm train sau khi chuẩn hóa tâm.

## 3. Thiết kế và kết quả chính

14 cấu hình học biểu diễn/cụm × 5 cách gán = **70 cấu hình đánh giá**. Năm cách gán gồm cách gốc (5NN hoặc medoid), tâm toàn clip chưa/có L2, tâm trong không gian học cụm chưa/có L2. Chạy 16 phép chia, 5 seed: **1.120 lượt fit cụm**, 5.600 biến thể gán. Cùng một fit được dùng cho cả tâm chưa L2 và đã L2, nên phép so sánh chuẩn hóa không lẫn thay đổi phân hoạch hay khởi tạo.

Sau khi chấm, giữ cố định các ứng viên theo quy tắc đã đăng ký và chạy thêm 25 seed: **750 lượt fit cụm** bổ sung, 3.750 biến thể gán. Kết quả chính cuối cùng dùng 30 seed cho các ứng viên kiểm tra độ bền. Không chọn seed có điểm cao nhất.

{initialtable}

Lưu ý hai đối chứng khác nhau: mô hình spectral ba đoạn có V toàn tập 0,71271; nhánh Hellinger + medoids có V toàn tập 0,66903. Nói “giữ nguyên V toàn tập” của cải tiến tâm L2 trên nhánh Hellinger là so với **0,66903 của chính nhánh đó**, không phải đã giữ được 0,71271 của spectral.

Hai phương án chính được xác định trước khi chấm (`gauss_medium_log_spectral__global_l2` và `gauss_medium_mix_medoids__feature_l2`) đều thất bại điều kiện thành công. Gaussian hẹp là ứng viên thăm dò chọn sau khảo sát, không được đổi thành giả thuyết chính đăng ký trước.

## 4. Tách hiệu ứng chuẩn hóa và hiệu ứng cửa sổ

{ctable}

So với medoid cũ, tuyến tính + tâm L2 thay cả loại đại diện dùng khi gán: từ một clip medoid sang hướng trung bình của cụm. Dòng “L2 tâm trên cùng cụm” mới cô lập riêng phép chuẩn hóa. Chênh lệch tuyến tính + L2 so với medoid cũ là **{cmp(linear,base)['delta_v']:+.5f}**, khoảng 95% **{interval(cmp(linear,base))}**. Cận dưới hơi âm, nên chưa khẳng định ưu thế giữa ngày là chắc chắn.

Gaussian hẹp + L2 cao hơn mốc medoid cũ **{cmp(gauss,base)['delta_v']:+.5f}**, nhưng thấp hơn tuyến tính + L2 **{cmp(gauss,linear)['delta_v']:+.5f}** trên 30 seed. Khoảng của cả hai so sánh đều chứa 0. Do đó dữ liệu chưa ủng hộ thêm Gaussian thay cho cửa sổ tuyến tính hiện có.

Độ nhạy độ rộng ở năm seed đầu, giữ cùng backend và cách cân bằng ngày:

{windowtable}

Đây là bảng thăm dò. Không so V trung bình 30 seed của một dòng với V 5 seed của dòng khác rồi kết luận thắng.

## 5. Độ bền theo khởi tạo và theo ngày

{seedtable}

Tuyến tính + tâm L2 cao hơn medoid tương ứng ở **cả sáu nhóm khởi tạo** và cao hơn ở **4/5 ngày**, nhưng các nhóm này vẫn dùng lại cùng năm ngày. Gaussian hẹp có nhóm chỉ đạt 0,66126, cho thấy điểm ban đầu 0,69555 chưa mô tả đầy đủ độ nhạy. Một số seed làm cả đối chứng medoid và biến thể giảm; vì vậy luôn so cặp cùng seed, không lấy đối chứng cố định rồi chỉ thay seed của phương án mới.

{daytable}

![Độ ổn định theo nhóm seed và theo ngày](../research/2026-10-11_soft-gaussian-centroid/assets/stability_and_days.png)

Các khoảng bootstrap lấy mẫu theo **lượt ghi hình**, phân tầng ngày, giữ nguyên mô hình đã fit. Trung bình ngày được tính đều, không gộp mã cụm từ các mô hình khác nhau. Các khoảng trên 30 seed vẫn không bao gồm toàn bộ bất định do lựa chọn thuật toán sau khảo sát hoặc lấy thêm ngày mới.

Ở năm seed đầu, Gaussian hẹp + L2 so với mốc 0,67326 có khoảng 95% dương, nhưng cận dưới sau hiệu chỉnh 69 so sánh đã âm. Trên 30 seed, ngay cả khoảng chưa hiệu chỉnh cũng chứa 0. Không dùng kết quả ban đầu để tuyên bố đã vượt mốc một cách xác nhận.

## 6. Chọn cấu hình bằng các ngày train

Vòng ngoài giữ một ngày; vòng trong lần lượt học trên ba ngày và chấm ngày thứ tư trong bốn ngày còn lại. Hai chính sách chọn trong toàn bộ 70 cấu hình đạt V ngày **{f(s['nested_day']['day']['v'])}** và **{f(s['nested_preserve']['day']['v'])}**; chính sách thứ hai thêm điều kiện V train không giảm quá 0,005 so với ba đoạn gốc. Nhãn hành vi chỉ được dùng để chấm/chọn vòng trong, không dùng fit cụm hoặc tâm. Các lựa chọn và mức điểm thấp này được giữ nguyên trong báo cáo, không loại vì không thuận lợi.

Vòng trong không tái hiện được điểm của cấu hình chọn sau khi xem toàn bộ năm ngày. Đây là giới hạn quan trọng của tuyên bố tổng quát hóa. Các ngày đã được xem nhiều lần trong nghiên cứu trước; cả kết quả tốt lẫn lựa chọn lồng nhau đều cần được trình bày là nghiên cứu hồi cứu, chưa phải tập kiểm tra cuối độc lập.

## 7. Quyết định và mã dùng lại

Đề xuất **giữ `linear_mix_medoids__feature_l2` như biến thể cải tiến cho nhánh ưu tiên tách ngày**: vẫn dùng ba đoạn mềm, giữ phân hoạch PAM cũ và dùng hướng tâm chuẩn hóa để gán clip mới. Điểm 30 seed là **V toàn tập {f(r[linear]['full']['v'])}, V ngày {f(r[linear]['day']['v'])}, ARI ngày {f(r[linear]['day']['ari'])}**. Nêu rõ mức tăng chưa được xác nhận về thống kê giữa các ngày.

Giữ Gaussian hẹp như đối chứng đã nghiên cứu, không mặc định thay thế cửa sổ tuyến tính. Không sửa mặc định `phase3_global_average`, vì chỉ thêm L2 vào nhánh đó làm điểm giảm. Những mô hình lịch sử và báo cáo trước được giữ nguyên; báo cáo này bổ sung kết quả kiểm chứng đề xuất mới.

Mã và hướng dẫn: [research/2026-10-11_soft-gaussian-centroid/README.md](../research/2026-10-11_soft-gaussian-centroid/README.md). Đã xuất **{export['models_verified']} mô hình** của ba biến thể: Gaussian hẹp + L2, tuyến tính + L2, và L2 trực tiếp trên nhánh spectral cũ. Có **{export['public_fit_refits_verified']} phép fit lại qua API** khớp đúng dự đoán đã chấm. Các file export dùng cho tái lập/khảo sát; xuất mô hình không có nghĩa đã xác nhận triển khai robot.

Đã kiểm chứng:

- Tái lập đúng cả ba đối chứng lịch sử: ba đoạn spectral, `phase3_global_average`, và mốc Hellinger + mềm tuyến tính 0,67326; ARI giữa phân hoạch tương ứng bằng 1.
- Tạo lại toàn bộ Gaussian từ 493 file khoảng xuất hiện; bảo toàn khối lượng và tách biệt nội suy tuyến tính.
- Fit lại mask từ vựng và IDF từ train; train/test không giao ngày hoặc lượt ghi hình; tính lại mọi tâm, kiểm tra norm bằng 1 và quan hệ `tâm_raw = norm × tâm_unit`.
- Phát lại {verify['assignments_replayed']:,} lần gán vòng đầu và {rv['assignments_replayed']:,} lần gán kiểm tra khởi tạo. Sai số V tính độc lập tối đa khoảng 6,7×10⁻¹⁶. Dự đoán riêng từng clip khớp theo batch.
- Bảy kiểm tra thuật toán, mười quyết định chọn cấu hình vòng trong, mọi số tổng hợp ở vòng kiểm tra khởi tạo và các mô hình đã xuất.

Nguồn số liệu: [khảo sát ban đầu](../research/2026-10-11_soft-gaussian-centroid/outputs/v1/evaluation.json), [30 seed](../research/2026-10-11_soft-gaussian-centroid/outputs/robustness/evaluation.json), [kiểm chứng lần đầu](../research/2026-10-11_soft-gaussian-centroid/outputs/v1/verification.json), [kiểm chứng đổi khởi tạo](../research/2026-10-11_soft-gaussian-centroid/outputs/robustness/verification.json).

### Phụ lục — công bố toàn bộ 70 cấu hình, năm seed ban đầu

{alltable}
'''
    target=WORK/'archive/progress-reports/15_L2_TAM_CUM_GAUSSIAN_2026_10_20.md';target.write_text(text,encoding='utf-8');print(target)


if __name__=='__main__':main()
