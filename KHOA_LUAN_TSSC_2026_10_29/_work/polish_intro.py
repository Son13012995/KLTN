from pathlib import Path
import json,re

w=Path(__file__).parent
text=(w/'chuong1.md').read_text(encoding='utf8')
before=text
replacements={
'1.1.1':r'''### 1.1.1 Bối cảnh phân tích hành vi trong môi trường trong nhà

Nhà thông minh hướng đến các dịch vụ hỗ trợ sinh hoạt dựa trên cách con người sử dụng không gian và thiết bị. Cảm biến, thiết bị kết nối và robot dịch vụ cung cấp dữ liệu quan sát cho mục đích này. Tuy nhiên, dữ liệu cảm biến chưa trực tiếp cho biết những mẫu hoạt động nào đang diễn ra. Để xây dựng dịch vụ dựa trên thói quen, hệ thống cần tổ chức các quan sát thành những kiểu tương tác có thể xem xét và diễn giải.

Một cách xây dựng dịch vụ là yêu cầu người thiết kế định nghĩa trước các tình huống cùng luật xử lý tương ứng. Cách này phù hợp khi các tình huống cần hỗ trợ đã được biết rõ. Trong không gian sinh hoạt, người sử dụng, tốc độ thao tác và cách bố trí vật thể có thể thay đổi. Việc liệt kê trước mọi cách thực hiện hoặc gán nhãn lại các quan sát vì thế làm tăng công sức chuẩn bị và duy trì hệ thống. Nhu cầu đặt ra là khai thác các mẫu hành vi lặp lại từ dữ liệu, giảm sự phụ thuộc vào việc người dùng mô tả thủ công từng kịch bản. Đây là động cơ ứng dụng của hướng tự học không giám sát trong khóa luận.

Khóa luận xét hạ tầng quan sát bằng cảm biến ảnh màu và độ sâu (RGB-D) trên robot di động. Tư thế người, vị trí robot và thông tin vật thể cho phép biểu diễn các tương tác như đưa tay về phía thiết bị hoặc rời khỏi một khu vực. Nghiên cứu của Duckworth sử dụng quan hệ định tính và mô hình chủ đề để học cấu trúc hoạt động từ loại quan sát này [@duckworth2017]. Các nghiên cứu về học hoạt động trong nhà thông minh cũng xem xét việc xử lý những mẫu xuất hiện theo thời gian [@chua2022]. Trên nền tảng đó, khóa luận tập trung vào thành phần học nhóm hành vi từ các đoạn quan sát đã được chuẩn bị, làm cơ sở cho dịch vụ tổng hợp hoạt động trong nhà.

''',
'1.1.2':r'''### 1.1.2 Kịch bản dịch vụ trong không gian sinh hoạt chung

Xét dịch vụ tổng hợp thói quen sử dụng một khu bếp và không gian sinh hoạt chung. Robot trợ lý quan sát người lấy đồ trong tủ lạnh, rửa dụng cụ, dùng thiết bị hoặc di chuyển qua cửa. Người quản lý muốn biết những kiểu tương tác nào thường xuất hiện và xem các đoạn tiêu biểu, thay vì duyệt toàn bộ bản ghi. Kịch bản này đặt ra nhu cầu học các nhóm tương tác từ quan sát mà không yêu cầu người dùng đặt tên và định nghĩa trước mọi cách thực hiện.

Trong luồng xử lý dự kiến, thành phần cảm nhận cung cấp tư thế người và ngữ cảnh vật thể. Thành phần phân tích mã hóa quan hệ người–vật thể, gom các đoạn có cấu trúc tương tác gần nhau và cung cấp các mẫu đại diện để xem xét. Người sử dụng có thể dựa vào những mẫu này để diễn giải ý nghĩa của nhóm và xây dựng hồ sơ hoạt động cho không gian chung. Việc phân nhóm là bước trung gian hỗ trợ dịch vụ; tên hành vi và quyết định tác động đến thiết bị cần thêm thông tin từ ứng dụng.

[FIG:scenario]

Hình 1.1 Kịch bản dịch vụ phân tích hành vi trong không gian bếp và sinh hoạt chung

Hình 1.1 minh họa vai trò của thành phần phân tích giữa cảm nhận và dịch vụ. Phần được hiện thực và đánh giá trong khóa luận nhận các đoạn quan sát đã có ranh giới, tư thế và thông tin vật thể, rồi học cấu trúc nhóm hành vi. Dịch vụ tổng hợp thói quen là kịch bản định hướng ứng dụng; khóa luận chưa triển khai một hệ thống nhà thông minh vận hành trực tuyến.

''',
'1.1.4':r'''### 1.1.4 Học có giám sát và học không giám sát trong môi trường biến đổi

Học có giám sát sử dụng quan sát kèm nhãn để học ánh xạ đến các lớp hành vi đã được định nghĩa. Đầu ra gắn trực tiếp với tên hoạt động, và hàm mục tiêu có thể tối ưu theo nhiệm vụ nhận dạng. Hiệu quả phụ thuộc vào mức đại diện của dữ liệu gán nhãn đối với người sử dụng và điều kiện quan sát. Khi thói quen, cách thao tác hoặc bố trí môi trường thay đổi, có thể cần bổ sung dữ liệu, kiểm tra nhãn và huấn luyện lại.

Học không giám sát tìm cấu trúc từ độ tương đồng giữa các quan sát mà không cần nhãn hành vi cho bước học. Hướng này phù hợp với nhu cầu khám phá mẫu tương tác khi chưa có danh mục hành vi được chú giải đầy đủ. Đổi lại, các nhóm học được không tự mang tên hoạt động và có thể gộp hoặc chia khác với cách con người phân lớp. Giảm yêu cầu gán nhãn vì thế đi cùng yêu cầu kiểm tra mức phù hợp và khả năng diễn giải của kết quả.

Bảng 1.1 So sánh học có giám sát và học không giám sát trong môi trường trong nhà

| Khía cạnh | Học có giám sát | Học không giám sát |
|---|---|---|
| Thông tin dùng để học | Quan sát và nhãn hành vi | Quan sát và cấu trúc tương đồng |
| Đầu ra | Nhãn hoặc xác suất của các lớp đã định nghĩa | Cụm hoặc phân phối chủ đề ẩn |
| Khi thói quen thay đổi | Có thể cần bổ sung nhãn và huấn luyện lại | Có thể học lại nhóm từ quan sát, không cần nhãn hành vi cho bước học |
| Mức phù hợp với tên hành vi | Được định hướng bởi nhãn trong mục tiêu học | Cần đối chiếu sau khi học, có thể khác cách phân lớp tham chiếu |
| Vai trò trong dịch vụ | Nhận dạng hoạt động đã xác định | Khám phá và tổng hợp các mẫu tương tác |

Sự đánh đổi ở đây nằm giữa thông tin giám sát và công sức chú giải. Mô hình không giám sát thiếu tín hiệu nhãn để định hướng ranh giới giữa các lớp, nên việc khớp các nhóm với tên hành vi là một thách thức cần đánh giá. Khóa luận không thực hiện đối sánh với bộ phân loại có giám sát, vì vậy không đặt chất lượng của hướng đó thành một ngưỡng chặn trên đã được kiểm chứng.

Trong khóa luận, tính biến đổi của môi trường là lý do lựa chọn cách học ít phụ thuộc vào nhãn hành vi. Phương pháp được học và đánh giá ngoại tuyến trên tập clip đã chuẩn bị. Việc tự phát hiện thay đổi, cập nhật liên tục hoặc duy trì chất lượng khi chuyển sang một không gian khác chưa được kiểm chứng trong thực nghiệm này.

''',
'1.1.5':r'''### 1.1.5 Động cơ nghiên cứu và hướng tiếp cận

Hướng tiếp cận của Duckworth chuyển tương tác người–vật thể thành quan hệ không gian định tính (QSR), mã hóa các mẫu quan hệ thành đồ thị con, gọi là graphlet, rồi học mô hình chủ đề LDA [@duckworth2017]. Cách biểu diễn này gắn chuyển động với ngữ cảnh vật thể. Tuy nhiên, khi số lần xuất hiện graphlet được cộng trên toàn clip, vị trí tương đối của mỗi lần xuất hiện bị lược bỏ. Thông tin thời gian cục bộ bên trong graphlet vẫn còn, nhưng mô hình không phân biệt được mẫu đó tập trung ở đầu, giữa hay cuối clip chỉ từ biểu đồ tần suất chung.

Câu hỏi kỹ thuật của khóa luận là liệu bổ sung vị trí thời gian tương đối vào biểu diễn graphlet có cải thiện việc phân nhóm các đoạn tương tác hay không. Việc chia nhiều đoạn có thể giữ thêm chi tiết, đồng thời làm tăng số chiều và độ thưa. Do đó, số đoạn cần được khảo sát thay vì coi chia càng nhỏ là càng tốt. Cấu trúc tương đồng giữa các clip cũng cần được xét cùng biểu diễn, vì những hoạt động dùng chung vật thể có thể tạo ra các mẫu quan hệ gần nhau.

Phương pháp chính là phân cụm phổ ba phân đoạn thời gian, TSSC (Temporal-Segment Spectral Clustering). Mỗi lần xuất hiện graphlet được gán vào phần đầu, giữa hoặc cuối clip theo trung điểm khoảng xuất hiện. Số đếm theo đoạn được biến đổi bằng TF-IDF, sau đó dùng để dựng đồ thị lân cận thích nghi cục bộ và tìm phân hoạch bằng phân cụm phổ. Thiết kế này đưa vị trí thời gian vào đầu vào của bước học nhóm.

TriG-LDA được giữ như nhánh mô hình chủ đề bổ sung. Nhánh này ghép số đếm toàn clip với ba đoạn và dùng điều chuẩn đồ thị khi học các phân phối chủ đề. Vai trò của LDA là mô tả mức tham gia của clip vào các chủ đề và các graphword đặc trưng của từng chủ đề. TSSC cung cấp đầu ra phân nhóm chính; TriG-LDA cung cấp thêm cấu trúc xác suất để phân tích các nhóm quan sát. Khảo sát số đoạn và đối chứng với Gibbs LDA kiểm tra câu hỏi về biểu diễn thời gian; phân tích thành phần của TriG-LDA làm rõ vai trò của khởi tạo và điều chuẩn trong nhánh bổ sung.

''',
'1.2.1':r'''### 1.2.1 Đầu vào, đầu ra và mục tiêu

Bài toán được xét là phân nhóm các đoạn tương tác người–vật thể trong nhà từ dữ liệu quan sát, không sử dụng nhãn hành vi để học phân hoạch. Các nhóm thu được phục vụ việc tổ chức và xem xét những mẫu hoạt động lặp lại trong kịch bản ở Mục 1.1.2.

**Đầu vào** là tập các đoạn quan sát, gọi là clip, có ranh giới và thứ tự thời gian xác định. Mỗi clip chứa thông tin tư thế người, vị trí robot và ngữ cảnh vật thể. Các quan hệ được mã hóa thành graphword cùng số lần và khoảng xuất hiện trong clip. Số cụm $K$ là tham số được cung cấp trước.

**Đầu ra chính** là nhãn phân cụm $z_d\in\{1,\ldots,K\}$ cho mỗi clip $d$. Nhánh bổ sung trả ma trận $\Theta$ mô tả phân phối clip–chủ đề và ma trận $\Phi$ mô tả phân phối chủ đề–từ. Mã cụm hoặc chủ đề là định danh do mô hình học được; ý nghĩa hành vi cần được xem xét từ các clip và graphword đại diện.

**Mục tiêu học** của TSSC là tìm các nhóm có liên kết mạnh bên trong và liên kết yếu giữa các nhóm trên đồ thị tương đồng. Phương pháp sử dụng phép nới lỏng phổ của bài toán cắt chuẩn hóa rồi phân cụm trong không gian nhúng. TriG-LDA tối ưu mục tiêu hậu nghiệm cực đại có điều chuẩn để ước lượng các phân phối chủ đề. Hai nhánh không dùng V-measure làm hàm mất mát trong quá trình ước lượng tham số.

**Mục tiêu đánh giá** là xác định mức phù hợp giữa các nhóm học được và các lớp hành vi tham chiếu. V-measure là thước đo chính, kết hợp tính đồng nhất $h$ (Homogeneity), tính đầy đủ $c$ (Completeness), chỉ số Rand hiệu chỉnh (ARI) và thông tin tương hỗ hiệu chỉnh (AMI). Việc học nhóm và việc đối chiếu nhãn để đánh giá được phân biệt trong giao thức thực nghiệm.

''',
'1.2.2':r'''### 1.2.2 Các giả định

Dữ liệu tư thế, vị trí robot và thông tin vật thể được giả định đã có trong một hệ quy chiếu phù hợp. Ranh giới và chiều dài mỗi clip được cung cấp trước để xác định vị trí thời gian tương đối. Khóa luận kế thừa đầu ra cảm nhận này, không học lại bộ ước lượng tư thế hoặc bộ phát hiện vật thể từ ảnh thô.

Quy tắc mã hóa quan hệ, ngưỡng lọc từ và số cụm hoặc chủ đề $K$ được thiết lập cho từng cấu hình. Trong thực nghiệm, $K$ được đặt theo số lớp tham chiếu; phương pháp không tự suy ra số loại hành vi. Từ vựng, trọng số IDF, đồ thị và tham số mô hình được xác định từ tập clip đưa vào học, không dùng nhãn hành vi của từng clip trong các phép tính này.

Nhãn tham chiếu được dùng để tính thước đo và đối chiếu các cấu hình đã khảo sát. Cách chọn cấu hình dựa trên kết quả của cùng tập quan sát là một điều kiện của nghiên cứu này, cần được phân biệt với kiểm chứng độc lập. Tính không giám sát vì thế được xác định ở bước học biểu diễn và học nhóm, với các điều kiện đầu vào và cấu hình nêu trên.

Ngữ cảnh vật thể trong thực nghiệm được kế thừa từ các tâm cụm học tự động của dữ liệu nguồn. Bộ vị trí vật thể SOMa chú giải thủ công không được sử dụng. Nguồn dữ liệu và cấu hình vật thể cụ thể được trình bày ở Chương 4.

''',
'1.2.3':r'''### 1.2.3 Phạm vi nghiên cứu

Khóa luận tập trung vào thành phần phân tích hành vi trên dữ liệu quan sát RGB-D và vị trí robot đã được xử lý. Công việc gồm mã hóa quan hệ người–vật thể, bổ sung vị trí thời gian của graphlet, học phân hoạch bằng TSSC và học phân phối chủ đề bằng TriG-LDA. Đây là thiết kế phù hợp với hạ tầng dữ liệu đang có; thực nghiệm hiện thực và đánh giá các phương pháp trên CPU, không đòi hỏi xây dựng thêm một hệ thống học sâu từ ảnh.

Phạm vi kiểm chứng là phân nhóm ngoại tuyến các clip đã xác định ranh giới trong cùng một không gian sinh hoạt. Đánh giá trên toàn tập và đối sánh trong cùng điều kiện cho phép kiểm tra ảnh hưởng của biểu diễn, số đoạn và các thành phần mô hình. Kết quả chưa xác lập khả năng khái quát sang người sử dụng, bố trí phòng hoặc môi trường quan sát khác. Dữ liệu và điều kiện đối sánh được mô tả cụ thể ở Chương 4.

Việc thu nhận ảnh trực tiếp, phát hiện người và vật thể từ ảnh thô, tự phân đoạn hành vi trên luồng liên tục và tự ước lượng số cụm $K$ nằm ngoài phần được thực nghiệm. Khóa luận cũng chưa đánh giá cơ chế tự thích nghi trực tuyến, gán tên ngữ nghĩa tự động cho cụm hay điều khiển robot và thiết bị. Những chức năng đó thuộc các thành phần tiếp theo khi phát triển dịch vụ từ kết quả phân nhóm.

''',
'1.2.4':r'''### 1.2.4 Mục tiêu và đóng góp của khóa luận

Mục tiêu nghiên cứu là kiểm tra giá trị của vị trí thời gian tương đối đối với phân nhóm tương tác người–vật thể trên nền biểu diễn quan hệ đã có. Khóa luận có ba đóng góp chính:

- **Phát triển TSSC**: Kết hợp biểu diễn graphlet ba đoạn, TF-IDF và đồ thị lân cận thích nghi cục bộ để tạo đầu ra phân nhóm clip.
- **Xây dựng TriG-LDA**: Học các phân phối $\Theta,\Phi$ từ số đếm ghép và điều chuẩn Laplacian, cung cấp nhánh phân tích chủ đề bổ sung cho phân hoạch TSSC.
- **Đánh giá thực nghiệm**: Khảo sát số đoạn, khởi tạo và hệ số điều chuẩn $\rho$; đối sánh với Gibbs LDA trên cùng tập quan sát để xác định mức cải thiện và giới hạn của từng nhánh.

'''
}
for key,value in replacements.items():
    pattern=rf'^### {re.escape(key)} .*?(?=^### |^## |\Z)'
    text,n=re.subn(pattern,lambda _:value,text,count=1,flags=re.M|re.S)
    assert n==1,key
(w/'chuong1.md').write_text(text,encoding='utf8')
fm=json.loads((w/'front_matter.json').read_text(encoding='utf8'))
old_abstract=fm['abstract']
fm['abstract']='''Các dịch vụ nhà thông minh cần khai thác thói quen sinh hoạt mà không buộc người dùng định nghĩa trước từng kịch bản. Khi người sử dụng và cách thực hiện thay đổi, yêu cầu gán nhãn hành vi làm tăng công sức chuẩn bị và cập nhật dữ liệu. Khóa luận nghiên cứu phân nhóm các đoạn tương tác người–vật thể bằng học không giám sát để hỗ trợ tổng hợp hoạt động trong nhà. Đầu vào là các clip đã phân đoạn, có tư thế người và ngữ cảnh vật thể; số cụm được cho trước. Trên biểu diễn quan hệ không gian định tính, việc cộng graphlet trên toàn clip lược bỏ vị trí xuất hiện, hạn chế phân biệt các mẫu có tần suất gần nhau. Khóa luận phát triển phương pháp phân cụm phổ ba phân đoạn thời gian (TSSC): mã hóa graphlet theo phần đầu, giữa, cuối, biến đổi số đếm bằng TF-IDF và phân cụm trên đồ thị tương đồng. Nhánh bổ sung TriG-LDA học phân phối chủ đề có điều chuẩn đồ thị để phân tích các nhóm quan sát. Thực nghiệm dùng tâm vật thể học tự động, không dùng SOMa chú giải thủ công. Trên 493 clip thuộc 11 lớp tham chiếu, TSSC đạt V-measure 0,71271 và ARI 0,51038; V tăng 0,09780 so với Gibbs LDA tái lập cùng điều kiện. TriG-LDA đạt V 0,70806. Đánh giá ngoại tuyến cho thấy giá trị của vị trí thời gian đối với việc học nhóm không dùng nhãn hành vi. Khả năng tự thích nghi trực tuyến khi môi trường thay đổi chưa được kiểm chứng.'''
fm['keywords']='Nhà thông minh; phân tích hành vi; học không giám sát; TSSC; biểu diễn thời gian.'
(w/'front_matter.json').write_text(json.dumps(fm,ensure_ascii=False,indent=2),encoding='utf8')
assert 250<=len(fm['abstract'].split())<=300,len(fm['abstract'].split())
figs=json.loads((w/'figures/figures.json').read_text(encoding='utf8'))
for fig in figs.values():fig['path']=str(w/'figures'/Path(fig['path']).name)
(w/'figures/figures.json').write_text(json.dumps(figs,ensure_ascii=False,indent=2),encoding='utf8')
builder=(w/'build_docx.py').read_text(encoding='utf8').replace("OUT=ROOT/'KHOA_LUAN_TSSC_BAN_SUA.docx'","OUT=ROOT/'KHOA_LUAN_TSSC_SUA_MO_DAU.docx'")
(w/'build_docx.py').write_text(builder,encoding='utf8')
record={'sections_changed':list(replacements),'abstract_words_before':len(old_abstract.split()),'abstract_words_after':len(fm['abstract'].split()),'chapter1_words_before':len(before.split()),'chapter1_words_after':len(text.split()),'unchanged_sections':['1.1.3','1.3'],'changes_outside_chapter1':'Abstract and keywords; output path and copied figure paths only. Chapters 2–5 and experiments unchanged.'}
(w/'POLISH_RECORD.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(record,ensure_ascii=False,indent=2))
