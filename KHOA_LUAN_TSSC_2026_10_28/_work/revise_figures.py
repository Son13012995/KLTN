from pathlib import Path
import sys, json
sys.path.insert(0, r'C:\Users\S\AppData\Local\Temp\kltn-docx-deps-20261025')

# Regenerate the unchanged scientific plots in the revision directory, with
# terminology matching the revised academic narrative.
base = (Path(__file__).parent/'make_figures.py').read_text(encoding='utf8')
for old,new in {
    'Gibbs nguồn':'Gibbs LDA cơ sở',
    'MAP bỏ đồ thị':'TriG-LDA (ρ = 0)',
    'Counts + hard3 → X':'Số đếm toàn clip + ba đoạn → X',
    'Mask graphword học từ train':'Bộ lọc từ học từ tập huấn luyện',
    'Hard3 → TF-IDF':'Ba đoạn → TF-IDF',
    'Mask và IDF học từ train':'Bộ lọc từ và IDF học từ tập huấn luyện',
    'Nhãn hành vi không đi vào bước fit':'Huấn luyện không dùng nhãn hành vi',
    'Mô hình train cố định':'Mô hình huấn luyện cố định',
    'Mask, IDF, Φ, Θ train':'Bộ lọc từ, IDF, Φ, Θ huấn luyện',
    'và biểu diễn đồ thị train':'và biểu diễn đồ thị đã học',
    'Counts và ba đoạn':'Số đếm toàn clip và ba đoạn',
    'Áp dụng encoder train':'Áp dụng bộ mã hóa đã học',
    'Liên kết query–train':'Liên kết clip mới–tập huấn luyện',
    'Tìm láng giềng trong train':'Tìm láng giềng trong tập đã học',
    'Không có cạnh query–query':'Các clip mới suy luận độc lập',
    'Suy ra Θ query':'Suy ra phân phối chủ đề của clip mới',
    'Giữ nguyên Φ và Θ train':'Giữ nguyên Φ và Θ của tập huấn luyện',
    'Mã nhóm = argmax Θ query':'Mã nhóm = chủ đề có xác suất lớn nhất',
    'Một batch query không cập nhật lại mô hình huấn luyện':'Tham số huấn luyện được giữ cố định khi suy luận',
    'Số đoạn m trong pipeline Spectral':'Số đoạn m ở nhánh Spectral',
    'Topic {x}':'Chủ đề {x}',
}.items(): base=base.replace(old,new)
exec(compile(base,str(Path(__file__).parent/'make_figures.py'),'exec'),globals())

from matplotlib.patches import Circle, Rectangle, Polygon, Ellipse

# Figure 1.1: a concrete indoor service scenario, drawn as a schematic.
fig,ax=plt.subplots(figsize=(7.1,5.0))
fig.subplots_adjust(0,0,1,1)
ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
ax.text(.33,.975,'Không gian bếp và sinh hoạt chung',ha='center',va='top',fontsize=12,fontweight='bold')
ax.add_patch(Rectangle((.025,.36),.61,.56,facecolor='#FAFAF8',edgecolor=BORDER,lw=1.3))
# Room objects: fridge, sink/counter and printer.
ax.add_patch(Rectangle((.055,.70),.105,.18,facecolor='#E7EEF4',edgecolor=BORDER,lw=1.1))
ax.plot([.055,.16],[.79,.79],color=BORDER,lw=1)
ax.plot([.145,.145],[.81,.85],color=BORDER,lw=1.4)
ax.plot([.145,.145],[.73,.77],color=BORDER,lw=1.4)
ax.text(.108,.67,'Tủ lạnh',ha='center',fontsize=10)
ax.add_patch(Rectangle((.24,.81),.18,.07,facecolor='#E6E9E9',edgecolor=BORDER,lw=1.1))
ax.add_patch(Ellipse((.33,.846),.10,.035,facecolor='white',edgecolor=BORDER,lw=1))
ax.plot([.36,.36,.345],[.87,.90,.90],color=BORDER,lw=1.4)
ax.text(.33,.785,'Bồn rửa',ha='center',fontsize=10)
ax.add_patch(Rectangle((.50,.72),.10,.09,facecolor='#E7E7E7',edgecolor=BORDER,lw=1.1))
ax.add_patch(Rectangle((.52,.79),.062,.065,facecolor='white',edgecolor=BORDER,lw=1))
ax.plot([.525,.58],[.76,.76],color=BORDER,lw=1.4)
ax.text(.55,.685,'Máy in',ha='center',fontsize=10)
# A depth camera frustum links the robot to the person/object region.
ax.add_patch(Polygon([[.18,.48],[.29,.79],[.56,.62]],closed=True,facecolor='#DAEBF5',edgecolor=BLUE,alpha=.5,lw=.7))
ax.add_patch(Ellipse((.17,.46),.12,.065,facecolor='#CDDDE9',edgecolor=BLUE,lw=1.3))
ax.add_patch(Rectangle((.105,.435),.02,.025,facecolor=GRAY,edgecolor=GRAY))
ax.add_patch(Rectangle((.215,.435),.02,.025,facecolor=GRAY,edgecolor=GRAY))
ax.plot([.17,.17],[.49,.56],color=BLUE,lw=2.4)
ax.add_patch(Rectangle((.137,.55),.066,.03,facecolor='white',edgecolor=BLUE,lw=1.2))
for cx in [.15,.185]:ax.add_patch(Circle((cx,.565),.006,facecolor=BLUE))
ax.text(.17,.405,'Robot RGB-D',ha='center',fontsize=10)
# Person interacting with printer: stick skeleton is appropriate for the data.
ax.add_patch(Circle((.41,.735),.022,facecolor='#EED7BC',edgecolor=ORANGE,lw=1.1))
ax.plot([.41,.41],[.708,.615],color=ORANGE,lw=3,solid_capstyle='round')
ax.plot([.41,.365],[.615,.545],color=ORANGE,lw=3,solid_capstyle='round')
ax.plot([.41,.455],[.615,.545],color=ORANGE,lw=3,solid_capstyle='round')
ax.plot([.41,.46,.505],[.685,.68,.75],color=ORANGE,lw=2.4,solid_capstyle='round')
ax.plot([.41,.36,.35],[.685,.64,.60],color=ORANGE,lw=2.4,solid_capstyle='round')
ax.text(.445,.51,'Tư thế người',ha='center',fontsize=10)
ax.annotate('Vùng quan sát\nchiều sâu',xy=(.29,.615),xytext=(.055,.60),fontsize=9.5,
            arrowprops={'arrowstyle':'-','color':BLUE,'lw':.8},color=BLUE,ha='left')

# The service consumes learned groups and produces interpretable summaries.
ax.text(.82,.975,'Thông tin cho người sử dụng',ha='center',va='top',fontsize=12,fontweight='bold')
ax.add_patch(Rectangle((.69,.36),.285,.56,facecolor='white',edgecolor=BORDER,lw=1.3))
ax.text(.833,.875,'Nhóm tương tác lặp lại',ha='center',fontsize=10.5)
groups=[(.75,.80,BLUE),(.865,.80,ORANGE),(.81,.695,GREEN)]
for x,y,col in groups:
    for dx,dy in [(-.018,0),(.012,.016),(.025,-.016),(-.008,-.024)]:
        ax.add_patch(Circle((x+dx,y+dy),.008,facecolor=col,edgecolor='white',lw=.5))
ax.text(.833,.64,'Quan sát đại diện',ha='center',fontsize=10.5)
ax.text(.833,.595,'Thống kê tần suất',ha='center',fontsize=10.5)
for i,(width,col) in enumerate([(.17,BLUE),(.115,ORANGE),(.07,GREEN)]):
    ax.add_patch(Rectangle((.735,.535-.052*i),width,.025,facecolor=col,edgecolor='none'))
arrow(ax,.64,.64,.68,.64)
# A concise technical pipeline lies below the physical scene.
bottom=[(.12,'Quan sát\nngười–vật thể'),(.37,'QSR và graphlet\ntheo thời gian'),(.63,'TSSC và TriG-LDA\nPhân cụm và chủ đề'),(.88,'Tổng hợp và\ndiễn giải nhóm')]
for x,t in bottom:box(ax,x,.22,.215,.115,t,fontsize=10.5)
for x1,x2 in [(.23,.26),(.48,.52),(.74,.77)]:arrow(ax,x1,.22,x2,.22)
arrow(ax,.33,.35,.12,.285)
arrow(ax,.88,.285,.83,.345)
ax.text(.5,.085,'Kịch bản ứng dụng minh họa; nghiên cứu tập trung vào biểu diễn và phân nhóm hành vi.',
        ha='center',fontsize=9.8)
save(fig,'scenario','Kịch bản dịch vụ phân tích hành vi trong không gian bếp và sinh hoạt chung',
     'Sơ đồ do khóa luận xây dựng, minh họa kịch bản ứng dụng ở Chương 1; không mô tả một triển khai thực địa.')

# Figure 3.2: one occurrence contributes to a global count and one midpoint bin.
fig=plt.figure(figsize=(6.6,4.7))
ax=fig.add_axes([.09,.41,.88,.50])
for i,(c,lab) in enumerate(zip(['#EEF3F8','#F5F2EA','#EFF6EF'],['Đầu','Giữa','Cuối'])):
    ax.axvspan(4*i,4*i+4,color=c,zorder=0)
    ax.text(4*i+2,3.12,lab,ha='center',fontsize=11)
rows=[('A',0,11,2.5),('B',2,5,1.6),('C',8,8,.7)]
for name,s,e,y in rows:
    if s<e:ax.plot([s,e],[y,y],color=BLUE,lw=6,solid_capstyle='butt')
    else:ax.plot(s,y,'o',ms=10,color=BLUE,zorder=2)
    ax.plot((s+e)/2,y,'o',ms=8,mec='white',mew=1.2,color=ORANGE,zorder=3)
    ax.text(e,y+.20,f'[{s}, {e}]',ha='center' if s==e else 'right',fontsize=10)
ax.set_yticks([r[3] for r in rows],[r[0] for r in rows]);ax.set_xlim(-.1,12.1)
ax.set_ylim(.3,3.4);ax.set_xticks(range(0,13,2));ax.set_xlabel('Bước quan sát trong clip dài T = 12')
for b in [4,8]:ax.axvline(b,color=GRAY,ls='--',lw=.8)
ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
ax.plot([],[],'o',color=ORANGE,label='Trung điểm (s + e) / 2')
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.12),frameon=False)
bx=fig.add_axes([.015,.015,.97,.29]);bx.axis('off')
bx.text(.5,.92,'Số đếm theo thứ tự từ A, B, C',ha='center',fontsize=11)
values=[('Toàn clip','(1, 1, 1)',BLUE),('Đầu','(0, 1, 0)',BLUE),('Giữa','(1, 0, 0)',ORANGE),('Cuối','(0, 0, 1)',GREEN)]
for i,(lab,val,col) in enumerate(values):
    x=.13+i*.245
    bx.add_patch(Rectangle((x-.105,.28),.21,.46,facecolor='#F6F7F8',edgecolor='#B2BBC3',lw=.8))
    bx.text(x,.61,lab,ha='center',fontsize=10.8,color=col)
    bx.text(x,.40,val,ha='center',fontsize=12)
bx.text(.5,.06,'Biểu diễn ghép X = [C, H⁽⁰⁾, H⁽¹⁾, H⁽²⁾]',ha='center',fontsize=11)
save(fig,'encoding','Minh họa số đếm toàn clip và ba đoạn thời gian theo trung điểm',
     'Ví dụ tự dựng A[0,11], B[2,5], C[8,8], T=12; mỗi occurrence đóng góp một lần vào toàn clip và một đoạn.')

# Figure 4.4: focus on the baseline, Gibbs temporal variants and proposed MAP.
keys=['source_gibbs','gibbs_hard_random','gibbs_hard_spectral','gibbs_joint_random',
      'gibbs_joint_spectral','spectral_native','map_joint_spectral_r1','map_joint_spectral']
labels=['Gibbs LDA cơ sở','Gibbs ba đoạn\nngẫu nhiên','Gibbs ba đoạn\nkhởi tạo phổ',
        'Gibbs ghép\nngẫu nhiên','Gibbs ghép\nkhởi tạo phổ','Spectral ba đoạn\n(bước khởi tạo)',
        'TriG-LDA (ρ = 1)','TriG-LDA (ρ = 0)']
by={r['method']:r for r in data['all_summary']}
fv=[float(by[k]['full_v']) for k in keys];dv=[float(by[k]['heldout_day_macro_v']) for k in keys]
fig,ax=plt.subplots(figsize=(6.8,5.4));fig.subplots_adjust(left=.28,right=.98,bottom=.10,top=.91)
y=np.arange(len(keys));h=.31
b1=ax.barh(y-h/2,fv,h,color=BLUE,label='Toàn tập')
b2=ax.barh(y+h/2,dv,h,color=ORANGE,label='Trung bình đều ngày')
ax.bar_label(b1,labels=[f'{x:.5f}'.replace('.',',') for x in fv],padding=3,fontsize=10)
ax.bar_label(b2,labels=[f'{x:.5f}'.replace('.',',') for x in dv],padding=3,fontsize=10)
ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,.84)
ax.set_xlabel('V-measure');ax.set_xticks([0,.2,.4,.6,.8]);ax.xaxis.grid(True,alpha=.2);ax.set_axisbelow(True)
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.01),ncol=2,frameon=False)
save(fig,'results','Đối sánh V toàn tập và V trung bình tách ngày',
     'Trung bình năm hạt giống 501–505 từ all_summary của lượt huấn luyện mới; gồm mô hình cơ sở, biến thể Gibbs và TriG-LDA.')

# Numeric convergence annotation distinguishes a visually flat curve from the
# actual stopping criterion; the latter is met at iteration 580.
fig,ax=plt.subplots(figsize=(6.3,3.5));fig.subplots_adjust(left=.15,right=.98,bottom=.20,top=.94)
trace=np.asarray(data['objective_trace'])
ax.plot(np.arange(len(trace)),trace/1e6,color=BLUE,lw=1.7)
ax.scatter([50,200,580],trace[[50,200,580]]/1e6,s=23,color=[ORANGE,GREEN,BLUE],zorder=3)
ax.annotate('50 vòng: 96,09% mức tăng J',xy=(50,trace[50]/1e6),xytext=(70,-2.268),fontsize=10,
            arrowprops={'arrowstyle':'-','color':ORANGE,'lw':.8},color=ORANGE)
ax.annotate('200 vòng: 98,07% mức tăng J',xy=(200,trace[200]/1e6),xytext=(310,-2.291),fontsize=10,
            arrowprops={'arrowstyle':'-','color':GREEN,'lw':.8},color=GREEN)
ax.set_xlabel('Vòng generalized EM');ax.set_ylabel('Mục tiêu MAP J (triệu)')
ax.grid(alpha=.2);ax.set_xlim(0,600);ax.set_ylim(-2.34,-2.215)
ax.text(.96,.09,'Toàn tập, hạt giống 501\nĐạt tiêu chí dừng ở vòng 580',transform=ax.transAxes,
        ha='right',va='bottom',fontsize=10)
save(fig,'convergence','Diễn biến mục tiêu MAP của TriG-LDA trên toàn tập',
     '581 giá trị gồm khởi tạo và 580 vòng. Phần trăm mức tăng so với tổng tăng J của lần huấn luyện; không phải phần trăm hội tụ.')

# Ensure all retained plots also resolve to the revised bundle.
for key,item in meta.items(): item['path']=str(OUT/f'{key}.png')
meta['pipeline']['source']='Tác giả xây dựng từ phương pháp ở Chương 3; mọi tham số tiền xử lý chỉ được ước lượng trên tập huấn luyện.'
meta['query']['source']='Tác giả xây dựng từ quy trình suy luận phân phối chủ đề cho clip mới ở Chương 3.'
meta['encoding']['source']='Ví dụ tự dựng A[0,11], B[2,5], C[8,8], T=12; mỗi lần xuất hiện đóng góp một lần vào toàn clip và một đoạn.'
meta['results']['source']='Kết quả huấn luyện mới, trung bình năm hạt giống 501–505; gồm mô hình cơ sở, biến thể Gibbs và TriG-LDA.'
meta['days']['source']='Kết quả đánh giá trên từng ngày giữ lại, trung bình năm hạt giống 501–505 của lượt huấn luyện mới.'
meta['segments']['caption']='Ảnh hưởng của số đoạn thời gian ở nhánh Spectral trên năm hạt giống'
meta['segments']['source']='Kết quả 240 lượt huấn luyện Spectral mới; phạm vi khảo sát là số đoạn ở nhánh khởi tạo phổ.'
meta['failure']['source']='Kết quả TriG-LDA trên 31 clip của ngày 08/04/2016, hạt giống 501; hiển thị ba chủ đề được gán cho các clip. Tên lớp được Việt hóa.'
meta['dataset']['source']='Thống kê tập dữ liệu thực nghiệm: lần lượt 146, 175, 36, 31 và 105 clip theo năm ngày ghi hình.'
(OUT/'figures.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
print('Revised figures:', ', '.join(meta))
