from pathlib import Path
import json
W=Path(__file__).parent
p=W/'chuong4.md';s=p.read_text(encoding='utf8')
a=s.index('**Quá trình hội tụ');b=s.index('**Ảnh hưởng của số lượng');c=s.index('**Vai trò của biểu diễn')
s=s[:a]+s[b:c]+s[a:b]+s[c:]
s=s.replace('Hình 4.2','Hình 4.TEMP').replace('Hình 4.3','Hình 4.2').replace('Hình 4.TEMP','Hình 4.3')
s=s.replace('Đánh giá quá trình huấn luyện và ảnh hưởng của các thành phần','Ảnh hưởng của số đoạn và các thành phần mô hình')
p.write_text(s,encoding='utf8')
p=W/'revise_figures.py';s=p.read_text(encoding='utf8').replace('nghiên cứu tập trung vào biểu diễn và học chủ đề.','nghiên cứu tập trung vào biểu diễn và phân nhóm hành vi.');p.write_text(s,encoding='utf8')
ledger={
 'TSSC':'Temporal-Segment Spectral Clustering; phân cụm phổ ba phân đoạn thời gian; đầu ra phân cụm chính',
 'TriG-LDA':'Three-Segment Graph-Regularized Latent Dirichlet Allocation; mở rộng xác suất cung cấp Theta và Phi',
 'tự học không giám sát':'không dùng nhãn hành vi khi học; ranh giới clip, K và cấu hình QSR có trước',
 'ngữ cảnh vật thể':'14 tâm cụm học tự động từ nguồn; không dùng bộ12SOMa thủcông',
 'đối chứng cùng giao thức':'Gibbs LDA tái lập trên493clip, V=.61491; TSSC=.71271; chênh=.09780',
 'mốc tài liệu chính':'.63 ởDuckworth487clipposterior>.3; khácquytắcchấm,khôngdùnghiệusốđểtuyênbốcảitiếncùnggiaothức',
 'đánh giá':'chỉtoàntập493clip; khôngbáocáoVngàymới trongbảnkhóaluậnnày',
 'Lsym':'Laplacian đối xứng chuẩn hóa, dùngtrongSpectral',
 'L':'Laplacian chưachuẩnhóa, dùngtrongphạtMAP'
}
(W/'TERMINOLOGY_LEDGER.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf8')
