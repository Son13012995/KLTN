from pathlib import Path
import json
W=Path(__file__).parent
exec(compile((W/'revise_figures.py').read_text(encoding='utf8'),str(W/'revise_figures.py'),'exec'),globals())

# Both branches share observations, but only TSSC yields the primary partition.
fig,ax=canvas(5.0)
box(ax,.5,.91,.77,.12,'Quan sát người–vật thể đã phân đoạn\nQSR và graphlet có khoảng xuất hiện',fontsize=10.5)
box(ax,.72,.69,.49,.15,'Nhánh phân cụm chính\nBa đoạn → lọc từ–đoạn → TF-IDF\nChuẩn hóa L2 và đồ thị W',fontsize=10)
box(ax,.25,.69,.37,.15,'Nhánh chủ đề\nSố đếm toàn clip + ba đoạn\nLọc graphword và tạo X',fontsize=10)
arrow(ax,.35,.84,.25,.775);arrow(ax,.65,.84,.72,.775)
box(ax,.72,.44,.49,.15,'TSSC: Laplacian chuẩn hóa\nBiểu diễn phổ → K-means\nĐầu ra chính: nhãn nhóm',fontsize=10.5)
arrow(ax,.72,.61,.72,.525)
box(ax,.30,.20,.48,.16,'TriG-LDA: học MAP\nKhởi tạo từ TSSC; phạt bằng L\nƯớc lượng Θ và Φ',fontsize=10.5)
arrow(ax,.25,.61,.25,.29);arrow(ax,.56,.43,.42,.29)
ax.text(.76,.235,'Nhãn nhóm → thống kê\nvà chọn clip đại diện',ha='center',va='center',fontsize=10.2)
arrow(ax,.83,.355,.80,.29)
ax.text(.5,.045,'Nhãn hành vi tham chiếu chỉ được sử dụng để đánh giá sau khi học.',ha='center',fontsize=10)
save(fig,'pipeline','Luồng xử lý của TSSC và nhánh mở rộng TriG-LDA','Tác giả xây dựng; phân biệt Lsym dùng ở TSSC với L dùng trong MAP.')

labels={'washing_up':'Rửa đồ','take_from_fridge':'Lấy đồ từ tủ lạnh','use_kettle':'Dùng ấm nước','throw_trash':'Bỏ rác','take_paper_towel':'Lấy khăn giấy','printing_interface':'Thao tác giao diện máy in','printing_take_printout':'Lấy bản in','take_tea_bag':'Lấy túi trà','use_water_cooler':'Dùng máy nước','microwaving_food':'Hâm thức ăn','openning_double_doors':'Mở cửa đôi'}
items=sorted(data['classes'].items(),key=lambda a:-a[1])
fig,ax=plt.subplots(figsize=(6.8,4.8));fig.subplots_adjust(left=.32,right=.96,top=.97,bottom=.13)
y=np.arange(len(items));bars=ax.barh(y,[n for _,n in items],color=BLUE,height=.65)
ax.bar_label(bars,padding=4,fontsize=10);ax.set_yticks(y,[labels[k] for k,_ in items]);ax.invert_yaxis()
ax.set_xlim(0,92);ax.set_xlabel('Số clip');ax.xaxis.grid(True,alpha=.15);ax.set_axisbelow(True)
save(fig,'dataset','Phân bố số lượng clip theo 11 lớp hành vi tham chiếu','Thống kê 493 clip; nhãn chỉ dùng để đánh giá và mô tả dữ liệu.')

fig,ax=plt.subplots(figsize=(6.3,3.6));fig.subplots_adjust(left=.15,right=.97,top=.96,bottom=.22)
m=[r['m'] for r in data['segments']];v=[r['full_v'] for r in data['segments']]
ax.plot(m,v,'o-',color=BLUE,lw=1.7);ax.axvspan(2.8,3.2,color=BLUE,alpha=.10)
ax.annotate('m = 3; V = 0,71271',xy=(3,v[2]),xytext=(3.6,.716),fontsize=10,arrowprops={'arrowstyle':'-','color':GRAY,'lw':.7})
ax.set_xticks(m);ax.set_xlabel('Số phân đoạn thời gian m');ax.set_ylabel('V-measure trên toàn tập')
ax.set_ylim(.645,.728);ax.grid(axis='y',alpha=.15)
save(fig,'segments','Chất lượng phân nhóm khi thay đổi số phân đoạn ở TSSC','Trung bình năm hạt giống 501–505 trên toàn tập, m từ1đến8.')

keys=['spectral_native','map_joint_spectral_r1','map_joint_spectral','source_gibbs','gibbs_hard_random','gibbs_hard_spectral','gibbs_joint_random','gibbs_joint_spectral']
names=['Phân cụm phổ TSSC','TriG-LDA (ρ = 1)','TriG-LDA (ρ = 0)','Gibbs LDA cơ sở','Gibbs ba đoạn, ngẫu nhiên','Gibbs ba đoạn, khởi tạo phổ','Gibbs ghép, ngẫu nhiên','Gibbs ghép, khởi tạo phổ']
lookup={r['method']:r for r in data['all_summary']};scores=[float(lookup[k]['full_v']) for k in keys]
fig,ax=plt.subplots(figsize=(7.1,4.5));fig.subplots_adjust(left=.35,right=.98,top=.97,bottom=.14)
bars=ax.barh(np.arange(len(keys)),scores,color=[BLUE,ORANGE]+[GRAY]*6,height=.62)
ax.bar_label(bars,labels=[f'{x:.5f}'.replace('.',',') for x in scores],padding=4,fontsize=10)
ax.set_yticks(np.arange(len(keys)),names);ax.invert_yaxis();ax.set_xlim(0,.82)
ax.set_xlabel('V-measure trên toàn tập');ax.xaxis.grid(True,alpha=.15);ax.set_axisbelow(True)
save(fig,'results','Đối sánh chất lượng phân nhóm trên toàn tập dữ liệu','Trung bình năm hạt giống 501–505, cùng493clip; nhánhTSSC làđầu raphâncụmchính.')

keep=['scenario','pipeline','encoding','dataset','convergence','segments','results']
meta={k:meta[k] for k in keep}
(OUT/'figures.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
print('TSSC figures',keep)
