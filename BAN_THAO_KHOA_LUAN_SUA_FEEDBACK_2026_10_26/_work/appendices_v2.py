heading('Phụ lục A Phân bố dữ liệu và kích thước biểu diễn')
p('Bảng A.1 mô tả phân bố của 11 lớp tham chiếu theo các ngày quan sát trong bộ dữ liệu Leeds Kitchen. Những nhãn này được sử dụng để đánh giá sự phù hợp của các cụm hành vi. Tên hoạt động được chuyển sang tiếng Việt để thuận tiện trình bày.')
labels={'printing_interface':'Thao tác giao diện máy in','printing_take_printout':'Lấy bản in','use_water_cooler':'Dùng máy nước','microwaving_food':'Hâm thức ăn','take_tea_bag':'Lấy túi trà','use_kettle':'Dùng ấm nước','take_paper_towel':'Lấy khăn giấy','throw_trash':'Bỏ rác','take_from_fridge':'Lấy đồ từ tủ lạnh','washing_up':'Rửa đồ','openning_double_doors':'Mở cửa đôi'}
days=sorted(DATA['class_by_day'])
rows=[['Hoạt động']+[s[8:10]+'/04' for s in days]+['Tổng']]
for label,total in DATA['classes'].items():rows.append([labels[label]]+[DATA['class_by_day'][d].get(label,0) for d in days]+[total])
rows.append(['Tổng']+[sum(DATA['class_by_day'][d].values()) for d in days]+[sum(DATA['classes'].values())])
caption('Bảng A.1 Phân bố lớp hành vi tham chiếu theo ngày','Bảng');table(rows,[5.5]+[1.75]*6,10.5)

caption('Bảng A.2 Kích thước từ vựng và không gian biểu diễn thực nghiệm','Bảng')
rows=[['Tập dữ liệu','Số clip','Số từ gốc','Từ giữ lại (df ≥ 6)','Chiều biểu diễn ghép']]
r=DATA['vocabulary']['split'][0]
rows.append(['Toàn tập Leeds',r['train'],DATA['vocabulary']['unfiltered'],r['vocabulary'],r['joint_dimensions']])
table(rows,[4,3,3,3,3])
p('Từ vựng ban đầu có 20.647 graphword được trích xuất từ chuỗi quan hệ không gian định tính QSR. Ngưỡng tần suất tài liệu df ≥ 6 giữ lại 2.875 từ vựng đặc trưng. Biểu diễn ghép nối một khối toàn cục với ba khối thời gian tương đối (đầu, giữa, cuối) tạo thành vector 11.500 chiều cho mỗi đoạn quan sát.')

heading('Phụ lục B Kết quả thực nghiệm mở rộng')
heading('B.1 Kết quả của các cấu hình chủ đề và đối chiếu bổ sung',2)
p('Bảng B.1 trình bày điểm V-measure trung bình và độ lệch chuẩn (SD) trên năm hạt giống 501–505 của toàn bộ các cấu hình được khảo sát trên 493 clip. “Ghép” là nối số đếm toàn clip với biểu diễn ba đoạn; “phổ” là khởi tạo từ phân hoạch TSSC.')
names={
'source_gibbs':'Gibbs LDA cơ sở',
'gibbs_hard_random':'Gibbs ba đoạn, ngẫu nhiên',
'gibbs_hard_spectral':'Gibbs ba đoạn, phổ',
'gibbs_joint_random':'Gibbs ghép, ngẫu nhiên',
'gibbs_joint_spectral':'Gibbs ghép, phổ',
'map_global_random':'MAP toàn clip, ngẫu nhiên',
'map_hard_random':'MAP ba đoạn, ngẫu nhiên',
'map_hard_spectral':'MAP ba đoạn, phổ',
'map_joint_random':'MAP ghép, ngẫu nhiên, ρ = 0',
'map_joint_random_r1':'MAP ghép, ngẫu nhiên, ρ = 1',
'map_joint_spectral':'TriG-LDA, ρ = 0',
'map_joint_spectral_r0.1':'TriG-LDA, ρ = 0,1',
'map_joint_spectral_r1':'TriG-LDA, ρ = 1',
'map_joint_spectral_r10':'TriG-LDA, ρ = 10',
'map_overlap_spectral_r0':'MAP ghép phần giao, phổ, ρ = 0',
'map_overlap_spectral_r1':'MAP ghép phần giao, phổ, ρ = 1',
'map_duration_spectral_r0':'MAP ghép độ dài, phổ, ρ = 0',
'map_duration_spectral_r1':'MAP ghép độ dài, phổ, ρ = 1',
'map_sqrt_duration_spectral_r1':'MAP ghép căn độ dài, phổ, ρ = 1',
'map_overlap_shuffle_spectral_r1':'MAP phần giao hoán đổi, phổ, ρ = 1',
'map_duration_shuffle_spectral_r1':'MAP độ dài hoán đổi, phổ, ρ = 1',
'spectral_native':'TSSC (Spectral ba đoạn)'}
caption('Bảng B.1 Điểm V-measure và độ lệch chuẩn của các cấu hình trên toàn tập','Bảng')
rows=[['Cấu hình','V-measure','Độ lệch chuẩn (SD)']]
lookup={r['method']:r for r in DATA['all_summary']}
for key in names:
    r=lookup[key]
    rows.append([names[key],f"{float(r['full_v']):.5f}".replace('.',','),f"{float(r['full_sd_across_seeds']):.5f}".replace('.',',')])
table(rows,[10,3,3],10.5)
p('Biến thể phần giao phân bổ một lần xuất hiện theo tỷ lệ giao với từng đoạn. Biến thể độ dài sử dụng độ dài khoảng bao của các quan hệ cấu thành graphlet; biến thể căn độ dài giảm ảnh hưởng tương đối của những khoảng dài. Các kết quả khẳng định việc chia ba phân đoạn cố định theo trung điểm khoảng xuất hiện đem lại hiệu quả phân nhóm vững chắc và ổn định nhất.')

heading('B.2 Trạng thái dừng và kiểm tra hội tụ của TriG-LDA',2)
p('Bảng B.2 tổng kết trạng thái dừng của mô hình TriG-LDA trên toàn bộ 493 clip qua năm hạt giống ngẫu nhiên. Một lần huấn luyện được xem là đạt tiêu chí dừng định lượng khi biến thiên tương đối của mục tiêu MAP nhỏ hơn 10⁻⁷ và biến thiên lớn nhất của ma trận Θ nhỏ hơn 10⁻⁴ trong ba vòng liên tiếp.')
caption('Bảng B.2 Trạng thái hội tụ của TriG-LDA trên toàn tập dữ liệu','Bảng')
rows=[['Tập thực nghiệm','Số lần đạt tiêu chí dừng','Số vòng lặp thực hiện']]
rows.append(['Toàn tập (493 clip)','5/5','580'])
table(rows,[6,5,5],10.5)
p('Cả năm lần huấn luyện trên toàn tập 493 clip đều đạt trọn vẹn cả hai tiêu chí dừng định lượng ở vòng lặp 580 trước khi chạm ngưỡng tối đa 600 vòng, bảo đảm nghiệm số học thu được có độ ổn định và tin cậy cao.')
