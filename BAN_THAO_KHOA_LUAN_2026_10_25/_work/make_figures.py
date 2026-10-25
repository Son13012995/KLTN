from pathlib import Path
import sys, json
sys.path.insert(0, r'C:\Users\S\AppData\Local\Temp\kltn-docx-deps-20261025')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

ROOT = Path(__file__).parent
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)
data = json.loads((ROOT/'plot_data.json').read_text(encoding='utf-8'))
plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','DejaVu Serif'],
                     'font.size':11,'axes.labelsize':11,'xtick.labelsize':10,'ytick.labelsize':10,
                     'legend.fontsize':10,'axes.spines.top':False,'axes.spines.right':False,
                     'svg.fonttype':'none','savefig.facecolor':'white'})
BLUE, ORANGE, GRAY, PURPLE, GREEN = '#205B8E','#B96825','#626A73','#745691','#29734A'
LIGHT, BORDER = '#F3F6F9','#536779'
meta={}

def save(fig,key,caption,source):
    fig.savefig(OUT/f'{key}.png',dpi=300,bbox_inches='tight',pad_inches=.08)
    fig.savefig(OUT/f'{key}.svg',bbox_inches='tight',pad_inches=.08)
    meta[key]={'path':str(OUT/f'{key}.png'),'caption':caption,'source':source}
    plt.close(fig)

def canvas(h=4.2):
    fig,ax=plt.subplots(figsize=(6.1,h))
    ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
    fig.subplots_adjust(0.01,0.01,.99,.99)
    return fig,ax

def box(ax,x,y,w,h,text,fill=LIGHT,fontsize=11,style='solid'):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.01,rounding_size=0.012',
                               edgecolor=BORDER,facecolor=fill,linewidth=1,linestyle=style,zorder=2))
    ax.text(x,y,text,ha='center',va='center',fontsize=fontsize,linespacing=1.2,zorder=3)

def arrow(ax,x1,y1,x2,y2,style='solid',color=BORDER):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=13,
                                color=color,linewidth=1.15,linestyle=style,zorder=1))

# Scenario: the proposed analysis starts with observations supplied by the dataset.
fig,ax=canvas(3.6)
box(ax,.24,.78,.41,.27,'Dữ liệu nguồn đã có\nTọa độ tư thế, robot\nvà thông tin vật thể')
box(ax,.76,.78,.41,.27,'Clip đã hoàn tất\nCó ranh giới và\nthứ tự quan sát')
box(ax,.76,.27,.41,.27,'Phân tích bằng TriG-LDA\nPhân phối chủ đề\nvà mã nhóm')
box(ax,.24,.27,.41,.27,'Người sử dụng\nXem các clip cùng nhóm\nvà diễn giải hoạt động')
arrow(ax,.46,.78,.54,.78);arrow(ax,.76,.63,.76,.42);arrow(ax,.54,.27,.46,.27)
ax.text(.5,.02,'Kịch bản minh họa cho phân tích ngoại tuyến trên dữ liệu đã ghi nhận',
        ha='center',fontsize=10)
save(fig,'scenario','Kịch bản phân nhóm và xem lại các clip quan sát đã có',
     'Sơ đồ do khóa luận xây dựng; ranh giới nghiên cứu theo Chương 1.')

fig,ax=canvas(5.0)
box(ax,.5,.92,.59,.11,'Quan sát đã có → QSR → graphlet / occurrence')
box(ax,.25,.71,.43,.14,'Nhánh chủ đề\nCounts + hard3 → X\nMask graphword học từ train')
box(ax,.75,.71,.43,.14,'Nhánh tương đồng\nHard3 → TF-IDF\nMask và IDF học từ train')
arrow(ax,.38,.855,.25,.79);arrow(ax,.62,.855,.75,.79)
box(ax,.75,.47,.43,.15,'Đồ thị W và khởi tạo Spectral\nW → điều chuẩn\nCụm Spectral → khởi tạo Θ, Φ')
arrow(ax,.75,.63,.75,.555)
box(ax,.25,.27,.43,.15,'Học MAP bằng generalized EM\nCập nhật Θ và Φ\nTheo dõi mục tiêu và hội tụ')
arrow(ax,.25,.63,.25,.355);arrow(ax,.525,.47,.39,.355)
box(ax,.75,.27,.43,.15,'Đầu ra đã học\nΘ, Φ và nhãn argmax Θ')
arrow(ax,.47,.27,.53,.27)
box(ax,.75,.065,.43,.095,'Đánh giá với nhãn tham chiếu',fill='#FBF5EC',fontsize=10.5)
arrow(ax,.75,.185,.75,.12,style='dashed')
ax.text(.25,.07,'Nhãn hành vi không đi vào bước fit',ha='center',fontsize=10)
save(fig,'pipeline','Hai nhánh biểu diễn trong quá trình huấn luyện TriG-LDA',
     'Sơ đồ từ đặc tả Chương 3 và gt_core.py; các encoder chỉ fit trên train.')

fig,ax=plt.subplots(figsize=(6.1,3.8))
fig.subplots_adjust(left=.11,right=.98,bottom=.2,top=.88)
for i,c in enumerate(['#EEF3F8','#F5F2EA','#EFF6EF']):
    ax.axvspan(4*i,4*i+4,color=c,zorder=0)
    ax.text(4*i+2,3.16,f'Đoạn {i}',ha='center',fontsize=11)
rows=[('A',0,11,2.5),('B',2,5,1.6),('C',8,8,.7)]
for name,s,e,y in rows:
    ax.plot([s,e+1],[y,y],color=BLUE,lw=8,solid_capstyle='butt')
    mid=(s+e)/2
    ax.plot(mid,y,'o',ms=8,mec='white',mew=1.2,color=ORANGE,zorder=3)
    ax.text(e+1-.1,y+.19,f'[{s}, {e}]',ha='right',fontsize=10)
ax.set_yticks([r[3] for r in rows],[r[0] for r in rows]);ax.set_xlim(-.1,12.1)
ax.set_ylim(.3,3.4);ax.set_xticks(range(0,13,2));ax.set_xlabel('Bước quan sát trong clip dài T = 12')
ax.axvline(4,color=GRAY,ls='--',lw=.8);ax.axvline(8,color=GRAY,ls='--',lw=.8)
ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
ax.plot([],[],lw=7,color=BLUE,label='Khoảng nửa mở [s, e + 1)')
ax.plot([],[],'o',color=ORANGE,label='Trung điểm (s + e) / 2')
ax.legend(loc='upper center',bbox_to_anchor=(.5,-.23),ncol=1,frameon=False)
save(fig,'encoding','Minh họa midpoint và phân bổ theo phần giao của khoảng bao',
     'Ví dụ tự dựng A[0,11], B[2,5], C[8,8], T=12; không phải số liệu benchmark.')

fig,ax=canvas(4.5)
box(ax,.25,.86,.43,.18,'Mô hình train cố định\nMask, IDF, Φ, Θ train\nvà biểu diễn đồ thị train')
box(ax,.75,.86,.43,.18,'Clip mới đã hoàn tất\nCounts và ba đoạn\nÁp dụng encoder train')
box(ax,.75,.53,.43,.18,'Liên kết query–train\nTìm láng giềng trong train\nKhông có cạnh query–query')
arrow(ax,.75,.76,.75,.65);arrow(ax,.4,.76,.505,.59)
box(ax,.5,.22,.59,.19,'Suy ra Θ query\nGiữ nguyên Φ và Θ train\nMã nhóm = argmax Θ query')
arrow(ax,.25,.76,.36,.325);arrow(ax,.75,.43,.64,.325)
ax.text(.5,.04,'Một batch query không cập nhật lại mô hình huấn luyện',ha='center',fontsize=10)
save(fig,'query','Suy luận clip mới với các tham số huấn luyện được giữ cố định',
     'Sơ đồ từ Chương 3 và quy trình fold-in trong gt_core.py.')

names={'source_gibbs':'Gibbs nguồn','map_joint_spectral_r1':'TriG-LDA',
       'map_joint_spectral':'MAP bỏ đồ thị','map_overlap_spectral_r1':'MAP overlap',
       'map_duration_spectral_r1':'MAP duration','spectral_native':'Spectral ba đoạn','pam_l2':'PAM Hellinger + L2'}
main=data['main']
fig,ax=plt.subplots(figsize=(6.1,4.8));fig.subplots_adjust(left=.27,right=.99,bottom=.13,top=.89)
y=np.arange(len(main));h=.3
bars1=ax.barh(y-h/2,[r['full_v'] for r in main],h,color=BLUE,label='Toàn tập')
bars2=ax.barh(y+h/2,[r['macro_v'] for r in main],h,color=ORANGE,label='Trung bình đều ngày')
ax.bar_label(bars1,labels=[f"{r['full_v']:.5f}" for r in main],padding=3,fontsize=10)
ax.bar_label(bars2,labels=[f"{r['macro_v']:.5f}" for r in main],padding=3,fontsize=10)
ax.set_yticks(y,[names[r['method']] for r in main]);ax.invert_yaxis();ax.set_xlim(0,.86)
ax.set_xlabel('V-measure');ax.set_xticks([0,.2,.4,.6,.8]);ax.xaxis.grid(True,alpha=.2);ax.set_axisbelow(True)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),ncol=2,frameon=False)
save(fig,'results','Đối sánh V-measure toàn tập và trung bình đều ngày trên 5 seed',
     'plot_data.json/main trích từ fresh_20261025_124951_791989, seed501–505; V không phải accuracy.')

fig,ax=plt.subplots(figsize=(6.1,4.1));fig.subplots_adjust(left=.12,right=.97,bottom=.29,top=.96)
select=['source_gibbs','map_joint_spectral_r1','map_joint_spectral','spectral_native','pam_l2']
styles=[(GRAY,'s','--'),(BLUE,'o','-'),(ORANGE,'D','-.'),(PURPLE,'^',':'),(GREEN,'P','-')]
for key,(c,m,l) in zip(select,styles):
    row=next(r for r in main if r['method']==key)
    ax.plot(range(5),list(row['days'].values()),label=names[key],color=c,marker=m,ls=l,lw=1.5,
            markersize=6,markerfacecolor='white',markeredgewidth=1.3)
ax.set_xticks(range(5),['05/04','06/04','07/04','08/04','11/04'])
ax.set_ylim(.15,.8);ax.set_yticks(np.arange(.2,.81,.1));ax.set_ylabel('V-measure trung bình 5 seed')
ax.set_xlabel('Ngày giữ lại trong tháng 04/2016');ax.grid(alpha=.2)
ax.legend(loc='upper center',bbox_to_anchor=(.5,-.25),ncol=2,frameon=False)
save(fig,'days','V-measure theo từng ngày giữ lại của các phương pháp chính',
     'plot_data.json/main/days; trung bình seed501–505 của lượt fresh1730.')

fig,ax=plt.subplots(figsize=(6.1,3.5));fig.subplots_adjust(left=.12,right=.98,bottom=.2,top=.86)
s=data['segments'];x=[r['m'] for r in s]
ax.axvspan(2.8,3.2,color='#E6EEF5',zorder=0)
ax.plot(x,[r['full_v'] for r in s],color=BLUE,marker='o',label='Toàn tập')
ax.plot(x,[r['macro_v'] for r in s],color=ORANGE,marker='s',label='Trung bình đều ngày')
ax.set_xticks(x);ax.set_ylim(.55,.74);ax.set_yticks([.55,.6,.65,.7]);ax.grid(alpha=.2)
ax.set_xlabel('Số đoạn m trong pipeline Spectral');ax.set_ylabel('V-measure')
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),ncol=2,frameon=False)
save(fig,'segments','Ảnh hưởng số đoạn trong pipeline Spectral trên 5 seed',
     'plot_data.json/segments từ 240 fit Spectral mới; không phải quét m của TriG-LDA.')

fig,ax=plt.subplots(figsize=(6.1,3.4));fig.subplots_adjust(left=.15,right=.97,bottom=.2,top=.89)
trace=np.asarray(data['objective_trace'])
ax.plot(np.arange(len(trace)),trace/1e6,color=BLUE,lw=1.5)
ax.set_xlabel('Vòng generalized EM');ax.set_ylabel('Mục tiêu MAP J (triệu)')
ax.grid(alpha=.2);ax.set_xlim(0,len(trace)-1)
ax.text(.96,.08,'Toàn tập, seed 501\nDừng sau 580 vòng',transform=ax.transAxes,
        ha='right',va='bottom',fontsize=10)
save(fig,'convergence','Diễn biến mục tiêu MAP của TriG-LDA toàn tập với seed 501',
     'Trace 581 giá trị gồm trạng thái khởi tạo và 580 vòng từ model mới; J được chia 10^6 để đọc trục.')

classes=['printing_interface','printing_take_printout','openning_double_doors'];topics=[0,5,6]
labels=['Thao tác giao diện in','Lấy bản in','Mở cửa đôi']
mat=np.zeros((3,3),dtype=int)
for r in data['failure']['map_joint_spectral_r1']['matrix']:
    mat[classes.index(r['label']),topics.index(r['topic'])]=r['n']
fig,ax=plt.subplots(figsize=(6.1,3.5));fig.subplots_adjust(left=.30,right=.91,bottom=.2,top=.96)
im=ax.imshow(mat,cmap='Blues',vmin=0,vmax=15,aspect='auto')
for i in range(3):
    for j in range(3): ax.text(j,i,str(mat[i,j]),ha='center',va='center',color='white' if mat[i,j]>=9 else 'black',fontsize=12)
ax.set_yticks(range(3),labels);ax.set_xticks(range(3),[f'Topic {x}' for x in topics]);ax.set_xlabel('Mã chủ đề của mô hình giữ ngày 08/04')
ax.tick_params(length=0);cb=fig.colorbar(im,ax=ax,shrink=.9,pad=.04);cb.set_label('Số clip');cb.set_ticks([0,5,10,15])
save(fig,'failure','Ma trận nhãn tham chiếu và chủ đề của TriG-LDA ngày 08 tháng 04',
     'plot_data.json/failure/map_joint_spectral_r1; seed501, 31clip; chỉ các topic có nhãn trội. Tên lớp Việt hóa để hiển thị.')

fig,ax=plt.subplots(figsize=(6.1,3.1));fig.subplots_adjust(left=.12,right=.98,bottom=.22,top=.93)
days=list(data['class_by_day']);counts=[sum(data['class_by_day'][d].values()) for d in days]
b=ax.bar(range(5),counts,color=[BLUE,BLUE,BLUE,ORANGE,BLUE],width=.6)
ax.bar_label(b,padding=3,fontsize=11);ax.set_ylim(0,200)
ax.set_xticks(range(5),['05/04','06/04','07/04','08/04','11/04'])
ax.set_xlabel('Ngày ghi hình trong tháng 04/2016');ax.set_ylabel('Số clip')
ax.yaxis.grid(True,alpha=.2);ax.set_axisbelow(True)
save(fig,'dataset','Phân bố 493 clip theo năm ngày ghi hình',
     'plot_data.json/class_by_day từ metadata của giao thức mới; sốclip146,175,36,31,105.')

(OUT/'figures.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'count':len(meta),'figures':list(meta),'output':str(OUT)},ensure_ascii=False))
