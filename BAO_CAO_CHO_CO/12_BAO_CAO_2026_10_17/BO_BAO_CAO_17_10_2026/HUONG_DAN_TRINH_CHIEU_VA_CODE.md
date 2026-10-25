# Hướng dẫn trình chiếu và demo code

Tài liệu dành cho bộ báo cáo ngày 17/10/2026 trong D:/KLTN. Mục tiêu là mở đúng bằng chứng, chạy ví dụ ngắn và giải thích phần code tương ứng. Các lệnh demo đọc dữ liệu và mô hình đã lưu; chúng không huấn luyện lại toàn bộ thí nghiệm.

## Mở bộ trình chiếu

Mở BAO_CAO_TIEN_DO_17_10_2026.pptx bằng PowerPoint. Nhấn F5 để trình chiếu từ đầu, Shift+F5 để bắt đầu ở slide hiện tại. Esc trở về chế độ sửa. Trong Slide Show, bật Presenter View nếu có màn hình thứ hai để xem ghi chú. Mỗi slide đã chứa lời nói và căn cứ trong Notes.

Tại buổi báo cáo, giữ sẵn cửa sổ PowerPoint, PDF luận án và PowerShell. Chuyển qua bằng Alt+Tab. Khi đang trình chiếu, nhập số slide rồi Enter để nhảy nhanh tới phần cần giải thích.

## Trình tự demo gợi ý, 8-12 phút

1. Slide 16 và 37: chỉ đúng Hình 6.13a, Bảng 7.1 và phạm vi tái lập.

2. Slide 17-18 và 32: mở graphlet của vid1, đếm và chia ba phần.

3. Slide 19-21: tính ví dụ V và tính Brier từ một dự báo thật.

4. Slide 33 và 36: in bảng kết quả cùng giao thức.

5. Slide 35: dùng mô hình thích nghi đã lưu để phân đoạn vid1.

6. Slide 38-40: chốt công việc tiếp theo và tiêu chí xác nhận.

## Điều kiện chạy đã kiểm tra

Dùng Python của môi trường duckworth_reproduction đang có trên máy. Giữ nguyên thư mục D:/KLTN và các outputs/cache. Không cần cài thêm gói cho năm lệnh demo. Các lệnh này đã chạy thành công trong lần chuẩn bị báo cáo. Chạy lại mô hình đã lưu khác với tái huấn luyện toàn bộ nghiên cứu.

Các bản Markdown đi cùng PDF cho phép sao chép lệnh không bị xuống dòng khi đọc PDF. File demo_bao_cao.py nằm cạnh ba tài liệu chính.


---

# Các lệnh chạy nhanh

Mở PowerShell. Khai báo hai biến một lần. Dấu & gọi chương trình từ đường dẫn trong biến.

```
$py = 'D:/KLTN/duckworth_reproduction/.venv/Scripts/python.exe'
$demo = 'D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/demo_bao_cao.py'
```

### Bảng kết quả đã lưu

```
& $py $demo results
```

In V toàn tập và V tách ngày của bảy phương pháp. Phần sau in Brier h16/grid của các đối chứng chính. Đây là số từ evaluation.json, không phải một lần train mới.

### Graphlet và ba phần của clip thật

```
& $py $demo graphlet --clip vid1
```

Kết quả: vid1 có 316 bước quan sát, 470 lần graphlet xuất hiện. Graphword 8012149901953810548 có 12 lần, chia ba phần [2, 2, 8]. Kiểm tra cuối xác nhận tổng ba histogram bằng histogram gốc. Mã số này biểu diễn cấu trúc, chưa có tên hành vi.

### Brier từ dự báo thật

```
& $py $demo brier
```

Kết quả vid6:16, seed 101, horizon 16: Brier 0,40836942432941514. Giá trị tính lại trùng dòng lưu. Khoảng cách bình phương tới target_frequency là 0,10368192432941514 và không được dùng thay Brier.

### Ranh giới thích nghi của clip thật

```
& $py $demo segments --clip vid1
```

Dùng mô hình full/adaptive_501 đã lưu: 16 đoạn, penalty 0,1259423207419573, cụm dự đoán 8. ends_atomic tính bằng cửa sổ 4 bước: [2,12,18,20,31,33,44,46,50,56,60,63,66,74,76,79]. Mã cụm 8 chưa phải tên hành động.

### Ví dụ công thức tự dựng

```
& $py $demo metrics
```

In V=0,685714 khi h=0,8,c=0,6; Brier one-hot=1,28; support=0,5; tỷ lệ có điều kiện=2/3. Phần này có nhãn TOY EXAMPLES ONLY.


---

# Dữ liệu đầu vào và QSR của Duckworth

Slide 12-14. Đầu vào của pipeline đã là skeleton, vị trí/hướng robot và tâm vật thể. Mỗi clip có quan sát theo frame. Code đưa tay từ hệ camera sang hệ bản đồ để so quan hệ với vật thể.

File nên mở: D:/KLTN/duckworth_reproduction/src/duckworth/observations.py. Các hàm load_clip, filter_camera và camera_to_map xử lý việc đọc clip, lọc tọa độ và đổi hệ tọa độ. features.py gọi QSRLib và gom histogram.

D:/KLTN/duckworth_reproduction/src/duckworth/features.py  (dòng 41-63)

```
 41  def extract_clip(path, objects, config):
 42      started = time.monotonic()
 43      timestamps, camera, positions, yaws = load_clip(path)
 44      input_digest = hashlib.sha256()
 45      for array in [timestamps, positions, yaws, *(camera[name] for name in sorted(camera))]:
 46          input_digest.update(np.asarray(array, dtype="<f8").tobytes())
 47      camera = filter_camera(camera, config["pose_median_window"])
 48      mapped = camera_to_map(camera, positions, yaws)
 49      count = len(timestamps)
 50      for name, coordinates in objects.items():
 51          mapped[name] = np.tile(coordinates, (count, 1))
 52      mapped["robot"] = positions
 53      types = {"head": "head", "torso": "torso", "left_knee": "knee", "right_knee": "knee",
 54               "left_shoulder": "shoulder", "right_shoulder": "shoulder",
 55               "left_hand": "hand", "right_hand": "hand", "head-torso": "tpcc-plane"}
 56      types.update({name: name.rsplit("_", 1)[0] for name in objects})
 57      pairs = [(name, joint) for joint in config["map_joints"] for name in objects]
 58      map_args = {
 59          "qtcbs": {"qsrs_for": pairs, "no_collapse": True, "validate": False,
 60                    "quantisation_factor": config["qtc_quantisation_factor"]},
 61          "argd": {"qsrs_for": pairs, "qsr_relations_and_values": config["qdc_thresholds"]},
 62          "qstag": {"params": config["map_graphlet_params"], "object_types": types},
 63          "filters": {"median_filter": {"window": config["qsr_median_window"]}},
```

Đọc đoạn cấu hình từ trên xuống: tập thực thể tham gia quan hệ, các ngưỡng khoảng cách, lựa chọn QTC, cấu hình tạo graphlet. Đơn vị khoảng cách là mét ở tọa độ tương ứng. Cấu hình source đã được giữ để so tái lập. Không đọc sơ đồ luận án rồi nhận mọi chi tiết thư viện đều tương đương.

Hình nguồn trong slide 12 là Hình 6.8, trang PDF 144. Ba hình QSR ở slide 13 lấy từ trang PDF 83-85 của luận án. Hình minh họa graphlet trên slide 17 giải thích interval graph, không phải giải mã một graphword cụ thể.


---

# LSA, LDA và bảng so B1

Slide 15-16. Mở D:/KLTN/duckworth_reproduction/src/duckworth/learning.py để xem TF-IDF, SVD và chấm cụm. Gibbs LDA dùng số đếm nguyên trong file bên dưới.

D:/KLTN/duckworth_reproduction/run_lda_control.py  (dòng 22-40)

```
 22      if counts.ndim != 2 or (counts < 0).any() or not np.isfinite(counts).all():
 23          raise ValueError("Expected finite nonnegative graphlet counts")
 24      if not np.array_equal(counts, np.floor(counts)):
 25          raise ValueError("Gibbs LDA needs integer event counts")
 26      kept = np.count_nonzero(counts, axis=0) >= config["minimum_document_frequency"]
 27      matrix = np.ascontiguousarray(counts[:, kept], dtype=np.intc)
 28      if not matrix.shape[1] or np.any(matrix.sum(axis=1) == 0):
 29          raise ValueError("Empty source documents/vocabulary after filtering")
 30      logging.getLogger("lda").setLevel(logging.WARNING)
 31      model = lda.LDA(n_topics=config["n_topics"], n_iter=config["n_iter"], alpha=config["alpha"],
 32                      eta=config["eta"], random_state=seed, refresh=100)
 33      model.fit(matrix)
 34      probabilities = model.doc_topic_
 35      return {"assignments": np.argmax(probabilities, axis=1),
 36              "accepted": np.max(probabilities, axis=1) > config["class_threshold"],
 37              "document_topics": probabilities, "topic_words": model.topic_word_,
 38              "kept_words": int(kept.sum()), "log_likelihood": model.loglikelihoods_}
 39  
 40  
```

Code kiểm tra số đếm không âm và nguyên, lọc từ theo số clip chứa từ, khởi tạo Gibbs LDA bằng cấu hình rồi lấy argmax topic cho mỗi clip. Biến accepted giữ mặt nạ qua ngưỡng. Khi so số với nguồn cần dùng đúng mặt nạ này.

Cấu hình: D:/KLTN/duckworth_reproduction/configs/lda_control.json. Kết quả nguồn để so: Hình 6.13a, trang PDF 155. Tệp kiểm tra: D:/KLTN/duckworth_reproduction/outputs/lda_control/reproduction_review.json.

LSA có trung bình 433,3 clip được chấm trong chạy hiện tại, nguồn chấm 493. Vì vậy không trình bày 0,68951 như một cải tiến so 0,68 của nguồn. LDA seed 1 dùng 486 clip so 487 của nguồn, V 0,62185 so 0,63.

### Phạm vi lệnh huấn luyện gốc

Điểm vào là run_lda_control.py với tham số --workers. Nó ghi vào outputs/lda_control đã có. Không đưa lệnh train này vào demo tại buổi báo cáo. Nếu cần thực nghiệm mới, tạo thư mục kết quả phiên bản mới và kiểm tra cơ chế đăng ký trước khi chạy. Các lần train toàn bộ không được chạy lại trong bước chuẩn bị tài liệu này.


---

# Nhãn, V-measure và giao thức ngày riêng

Slide 19-20. Phần fit chỉ nhận đặc trưng. Sau khi lưu các mô hình, phần evaluate đọc nhãn thật để chấm. Dòng thứ hai trong label.txt mới là hoạt động.

D:/KLTN/classical_sequence_study/evaluate.py  (dòng 14-26)

```
 14  def read_labels(meta):
 15      labels=[]; whole=[]
 16      for row in meta:
 17          text=(c.SOURCE/'raw/text'/row['clip_id']/'label.txt').read_text(encoding='utf-8').strip()
 18          lines=text.splitlines()
 19          if len(lines)!=2 or lines[0]!=row['recording']:raise ValueError('Unexpected label format')
 20          labels.append(lines[1]);whole.append(text)
 21      if len(set(labels))!=11:raise ValueError('Expected exactly 11 original activity names')
 22      return np.asarray(labels),len(set(whole))
 23  
 24  def scores(y,p):
 25      return {name:float(fn(y,p)) for name,fn in [('v_measure',metrics.v_measure_score),('ari',metrics.adjusted_rand_score),
 26              ('homogeneity',metrics.homogeneity_score),('completeness',metrics.completeness_score)]}
```

read_labels kiểm tra định dạng hai dòng và xác nhận đúng 11 nhãn. scores gọi V, ARI, homogeneity và completeness trên nhãn thật y và cụm p. Đây là nơi giải thích V không phụ thuộc tên mã cụm.

V toàn tập chấm phân hoạch trên cả 493 clip. V tách ngày chấm riêng từng ngày rồi lấy trung bình đều năm ngày, sau đó trung bình qua năm seed. Hai cột không dùng cùng bài toán suy luận.

D:/KLTN/v7_pre2018_validation/pipeline.py  (dòng 211-222)

```
211  def predict(model,counts):
212      """Out-of-graph transfer using only training cluster assignments, never activity labels."""
213      tick=time.perf_counter();x=transform(counts,model['keep'],model['idf'])
214      valid=np.linalg.norm(x,axis=1)>0
215      result=np.full(len(x),-1,dtype=int)
216      tx=model['train_x'][model['valid']];ty=model['assignments'][model['valid']]
217      with threadpool_limits(limits=1):
218          d=pairwise_distances(x,tx)
219      ids=np.argsort(d,axis=1,kind='stable')[:,:model['config']['transfer_neighbors']]
220      for i in np.flatnonzero(valid):
221          votes=Counter(ty[ids[i]].tolist());best=max(votes.values())
222          result[i]=next(int(c) for c in ty[ids[i]] if votes[c]==best)
```

predict biến đổi đặc trưng bằng keep/idf đã fit ở train, tìm láng giềng train và bỏ phiếu bằng mã cụm train. Số láng giềng được đọc từ cấu hình; giao thức hiện tại dùng 5. Không có nhãn hoạt động trong đoạn này. Đây là adapter dùng cho LDA/V7 trong bảng chung.

Để show số: chạy demo results rồi chỉ cột heldout_day. Không nối mã cụm từ các fold độc lập thành một phân hoạch chung.


---

# V1-V6 và bộ phân nhóm V7

Slide 22-28. Mở D:/KLTN/duckworth_reproduction/RESULTS.md để xem lịch sử theo phiên bản, sau đó mở results.json của phiên bản cần đối chiếu. Tên thư mục chính xác có trong danh mục nguồn của script.

D:/KLTN/v7_pre2018_validation/pipeline.py  (dòng 147-165)

```
147  def fit_weighting(counts,minimum_df):
148      df=np.count_nonzero(counts,axis=0);keep=df>=minimum_df
149      if not keep.any():raise ValueError('Empty train vocabulary')
150      return keep,np.log(len(counts)/df[keep])
151  
152  def transform(counts,keep,idf):
153      return normalize(np.log1p(counts[:,keep])*idf)
154  
155  def graph(x,k,global_bandwidth=False):
156      d=pairwise_distances(x); np.fill_diagonal(d,np.inf)
157      order=np.argsort(d,axis=1,kind='stable')[:,:min(k,len(x)-1)]
158      sigma=np.take_along_axis(d,order[:,-1:],axis=1).ravel()
159      positive=sigma[sigma>1e-12];fallback=float(np.median(positive)) if len(positive) else 1.
160      sigma=np.where(sigma>1e-12,sigma,fallback)
161      support=np.zeros_like(d,dtype=bool);np.put_along_axis(support,order,True,axis=1);support|=support.T
162      scale=np.full_like(d,np.median(sigma)**2) if global_bandwidth else sigma[:,None]*sigma[None,:]
163      a=np.zeros_like(d);a[support]=np.exp(-d[support]**2/scale[support]);a/=a.sum()/len(a)
164      if not np.isfinite(a).all() or (a.sum(axis=1)<=0).any():raise ValueError('Invalid graph')
165      return a,int(connected_components(a,directed=False)[0])
```

fit_weighting tính df và IDF trên train. transform dùng log1p và L2. graph lấy k láng giềng, dùng hợp hai hướng để tạo support, rồi đặt trọng số theo khoảng cách và sigma hai đầu. Thừa số chuẩn hóa chung cuối hàm không đổi mẫu láng giềng.

Phần train_model ngay sau đó gọi SpectralClustering với assign_labels="kmeans" cho V7-2017. Bản V7 lịch sử dùng cluster_qr, có kết quả khác. Đồ thị V7 có nút là clip; đồ thị graphlet bên trong một clip có nút quan hệ/thực thể theo biểu diễn nguồn.

Khi nói các thất bại: V1/V2 kiểm tra trọng số tin cậy; V3 thêm nền; V4/V5 thêm bốn pha và đồng thuận; V6 ghép đồ thị word/topic. Mỗi kết luận bám tiêu chí và đối chứng của phiên bản đó. Không dùng bảng tổng hợp các seed khác nhau để xếp hạng tuyệt đối V1-V8.


---

# Brier, decoder và Online LDA trong V8

Slide 21, 29-31 và 37. Điểm vào cần show là công thức Brier và bộ lọc dữ liệu quan sát.

D:/KLTN/v8_predictive_structure/models.py  (dòng 18-19)

```
 18  def brier(p,y):return float(p@p-2*p@y+1)
 19  def visible(s):return {k:v for k,v in s.items() if k not in ('targets','counts','label','activity','full_histogram')}
```

p là phân phối dự báo, y là tần suất vùng tương lai. Công thức lấy kỳ vọng Brier one-hot. visible loại các trường chứa mục tiêu tương lai hoặc thông tin toàn clip trước khi dự báo. Việc kiểm tra không chỉ dựa vào tên hàm; luồng runner cần dự báo trước rồi mới cập nhật khi recording kết thúc.

D:/KLTN/v8_predictive_structure/models.py  (dòng 29-45)

```
 29  class Decoder:
 30      def fit(self,samples,states):
 31          self.global_=defaultdict(lambda:np.zeros(15))
 32          self.markov=defaultdict(lambda:np.zeros(15));self.states=defaultdict(lambda:np.zeros(15))
 33          for s,z in zip(samples,states):
 34              for h,y in s['targets'].items():
 35                  self.global_[h]+=y;self.markov[(s['current'],s['duration'],h)]+=y
 36                  if z>=0:self.states[(int(z),s['current'],s['duration'],h)]+=y
 37          # Plain dictionaries keep snapshots portable and pickleable.
 38          self.global_=dict(self.global_);self.markov=dict(self.markov);self.states=dict(self.states)
 39          return self
 40      def predict(self,s,z,h,kind='state'):
 41          g=self.global_.get(h,np.zeros(15))+1/15;g=g/g.sum()
 42          if kind=='global':return g
 43          a=self.markov.get((s['current'],s['duration'],h),np.zeros(15));p=(a+10*g)/(a.sum()+10)
 44          if kind=='markov' or z<0:return p
 45          a=self.states.get((int(z),s['current'],s['duration'],h),np.zeros(15))
```

Decoder gom tần suất theo chân trời, vùng hiện tại, nhóm thời lượng và trạng thái. predict làm trơn từ phân phối toàn cục tới Markov rồi trạng thái. Decoder-only vì vậy là đối chứng cần thiết để tách giá trị cập nhật thống kê khỏi đổi cấu trúc biểu diễn.

OnlineVB bắt đầu tại dòng 48 cùng file. __init__ đặt K=12, alpha=1,5, eta=0,65. partial_fit cập nhật thống kê biến phân theo minibatch. K và vocabulary cố định trong bản này. D1 nguồn cho phép phát triển chúng nên chưa phải tái lập trọn D1.

Tệp show số: D:/KLTN/v8_predictive_structure/outputs/v2/evaluation.json. File dự báo thật: outputs/v2/final/v8_101/predictions.jsonl.gz. Helper brier đọc một dòng và tự assert sai lệch dưới 1e-12.


---

# V8: ứng viên, tách và thời điểm học

Slide 29-30. Mở D:/KLTN/v8_predictive_structure/runner.py, tìm forecast, primary_loss, ContinualExperiment, update_completed_recording và gates. Mở models.py, tìm split và GammaGWR để lần theo phần cấu trúc.

Luồng cần giải thích: lấy phần nhìn thấy tại điểm cắt, dự báo vùng tương lai, lưu dự báo, hoàn tất recording, mở dữ liệu hợp lệ cho cập nhật. Ứng viên và mô hình hiện hành dự báo trên các recording tiếp theo để được so.

Sau mỗi năm recording đủ điều kiện có thể tạo ứng viên. Tách trạng thái dùng k-means hai nhóm trên ngữ cảnh đã quan sát. Cổng duyệt yêu cầu giảm Brier ít nhất 0,005 và lỗi anchor tăng không quá 0,01. 33 lần cập nhật được chấp nhận và 23 lần có tách là tổng của năm seed, không phải số lớp hoạt động mới.

Lịch h16/grid chính có 2.397 cửa sổ, 147 clip, 81 recording. Lịch sử và chân trời đều 16 bước quan sát, stride 8. Không đổi bước sang giây nếu chưa xử lý bất thường timestamp. Anchor/audit không được dùng như train.

### Chỗ đối chiếu giới hạn cuối luận án

Mở Bảng 7.1 ở trang PDF 173 của luận án Duckworth. Cột nguồn: VB LDA V 0,66 trên 493, batch LDA 0,71 trên 486, SVM 0,73. Sang models.py đọc K cố định và cấu hình OnlineVB. Kết luận cần nói là đã chạy một đối chứng Online LDA thích nghi cho bài toán V8, chưa tái lập đầy đủ D1.

### Bằng chứng âm cần giữ

Bản no_guard khớp V8 đầy đủ, chưa chứng minh guard hữu ích. Bản no_split đạt 0,35820, tốt hơn V8 0,35899 trong Brier. Các thao tác tách đã chạy được chưa đồng nghĩa cải thiện dự báo.


---

# Ba phần và bảo toàn histogram

Slide 32-33. File phase_counts dựng vector ba phần từ cache interval của từng graphlet.

D:/KLTN/adaptive_graphlet_study/adaptive_common.py  (dòng 27-42)

```
 27          if sha(path)!=manifest[m['clip_id']]['interval_cache_sha256']:
 28              raise ValueError('Graphlet interval cache changed')
 29          record=read(path)
 30          for word,start,end in record['occurrences']:
 31              phase=min(int(((start+end)/2)/(record['frames']/3)),2)
 32              result[i,phase,words[word]]+=1
 33      np.testing.assert_allclose(result.sum(axis=1),observations['counts'])
 34      return result.reshape(len(result),-1)
 35  
 36  def config():return read(ROOT/'protocol.json')
 37  
 38  def register():
 39      from datetime import datetime,timezone
 40      paths=[ROOT/n for n in ['protocol.json','adaptive_common.py','adaptive_core.py','run.py','evaluate.py']]
 41      paths += old.registered_files()
 42      manifest={'protocol':config(),'files':{str(p.relative_to(WORKSPACE)):sha(p) for p in paths},
```

Mỗi cache có frames và occurrences=(word,start,end). Lấy trung điểm để đặt vào phần 0,1,2. Cộng cả ba phần khôi phục counts ban đầu. assert_allclose là kiểm tra bảo toàn. Cuối cùng reshape nối ba histogram thành một vector.

Đây là chia offline vì cần frames toàn clip. Nó chưa dự báo ranh giới tương lai. Ranh giới một phần có thể cắt ngang một hành động ngữ nghĩa. Cách gán trung điểm làm mỗi occurrence được đếm đúng một lần.

```
& $py $demo graphlet --clip vid1
```

Chỉ vào dòng total 12 và thirds [2,2,8] của graphword nhiều nhất. Đọc “12 lần cấu trúc xuất hiện, tập trung ở phần cuối”. Chưa gán tên hoạt động cho mã băm.

### Kết quả và giới hạn

Ba phần spectral đạt V toàn tập 0,71271, tách ngày 0,59030. Các điểm này đã được tái tạo từ interval cache còn lại và chạy lại năm seed trên toàn tập cùng năm fold. So với histogram-medoids tách ngày 0,65796 để giữ đúng đối chứng mạnh.


---

# DTW và phân đoạn n đoạn

Slide 34-36. Cửa sổ graphlet trong core.py chia khối lượng occurrence theo chồng lấn. DTW sau đây so hai chuỗi vector mà vẫn giữ thứ tự.

D:/KLTN/classical_sequence_study/core.py  (dòng 111-120)

```
111  def dtw_cost(cost):
112      n, m = cost.shape
113      previous = np.full(m + 1, np.inf)
114      previous[0] = 0.
115      for i in range(n):
116          current = np.full(m + 1, np.inf)
117          for j in range(m):
118              current[j + 1] = cost[i, j] + min(previous[j], previous[j + 1], current[j])
119          previous = current
120      return previous[m] / (n + m)
```

Mỗi ô nhận chi phí cục bộ cộng min ba đường tới. Kết quả chia n+m. Code hiện tại không chuẩn hóa theo số bước của đường ghép tối ưu. So chuỗi bằng DTW và tìm ranh giới bằng DP là hai bài toán khác nhau.

D:/KLTN/adaptive_graphlet_study/adaptive_core.py  (dòng 17-30)

```
 17      if n<minimum:
 18          return np.array([n]),max(0.,norms[n]-sums[n,n]/n)
 19      costs=np.full(n+1,np.inf);previous=np.full(n+1,-1);costs[0]=-penalty
 20      for end in range(minimum,n+1):
 21          for start in range(0,end-minimum+1):
 22              if not np.isfinite(costs[start]):continue
 23              total=sums[end,end]-sums[start,end]-sums[end,start]+sums[start,start]
 24              dispersion=max(0.,norms[end]-norms[start]-total/(end-start))
 25              value=costs[start]+dispersion+penalty
 26              if value<costs[end]-1e-12:
 27                  costs[end]=value;previous[end]=start
 28      ends=[];end=n
 29      while end>0:
 30          ends.append(end);end=previous[end]
```

costs[0]=-penalty khiến tổng phạt là penalty nhân số đoạn trừ 1. dispersion dùng tổng bình phương lệch trong đoạn, tính nhanh qua Gram matrix. previous lưu điểm cắt tối ưu để truy ngược. Không có bước pruning PELT.

AdaptiveEncoder.fit tính thang nhiễu từ train. transform_clip dùng cửa sổ 4 bước, minimum=2, penalty=noise_scale×log(n). uniform_matched đổi ranh giới sang đều và giữ số đoạn. fixed3_dtw dùng ba nhóm cửa sổ. Sau đó pool, TF-IDF, DTW và k-medoids.

```
& $py $demo segments --clip vid1
```

16 đoạn của vid1 là kết quả mô hình full/adaptive_501 đã lưu. ends_atomic không phải giây hoặc tên giai đoạn. Điểm tốt/xấu phải đọc trên toàn bộ tập đánh giá, không suy ra từ một clip demo.


---

# Hai tài liệu cô gửi và phần code đã có

### LP-Mine, slide 1-3 và 6-11

PDF: D:/KLTN/part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf. Đọc trang PDF 5-7 để xem tạo stay point, địa điểm, khai phá mẫu và gán thời gian. Trang 8-9 là đánh giá.

Code tham chiếu: D:/KLTN/lp_mine_reproduction/src/lpmine/geolife.py cho điểm dừng/cụm, mining.py cho support/mẫu và predictability, temporal.py cho khoảng thời gian. Mã nguồn dự án không được nhận là chính cài đặt CLOSET+/CloSpan của tác giả. Snapshot, cohort và chi tiết coreset vẫn là giới hạn tái lập.

### Rashidi, slide 4-5 và 9-11

PDF: D:/KLTN/part2/p_rashidi_120707.pdf. Trang PDF 30-41 cho FPAM, 45-53 cho HAM, 89-96 cho AAM, 125-139 cho các kịch bản đánh giá.

Code demo khái niệm: D:/KLTN/demonstrations/pattern_concepts.py. Đọc để minh họa cách đếm và mẫu. Không giới thiệu demo như bản chạy đầy đủ FPAM/HAM/AAM. Hệ nguồn còn có phản hồi người dùng và tự động hóa.

### Demo công thức đã kiểm tra

```
& $py $demo metrics
```

Support 2/4 và tỷ lệ điều kiện 2/3 là ví dụ tự dựng. Chúng giúp giải thích mẫu số. Kết quả LP-Mine khoảng 0,73 ở min support 0,1 là predictability tác giả báo cáo cho mẫu tuần tự, không phải accuracy của dự án.

### Nhánh cập nhật cộng dồn, slide 40

Mở D:/KLTN/history_transition_study/incremental_v7.py và online_v7.py. Kết quả nằm ở outputs/incremental_v1/evaluation.json. Các bản cập nhật cộng dồn giảm khoảng 98% CPU riêng cập nhật thống kê và xác suất khớp. Đây là hướng phụ đã có code, chưa là phép đo tốc độ robot.


---

# Các tệp còn thiếu và cách báo cáo đúng

### Script audit thời gian cũ đã mất

Thư mục D:/KLTN/_audit/temporal_phases_20261014 không còn. Một số script evaluate/diagnose/verify của nhánh thích nghi vẫn tham chiếu hiện vật ở đó. Vì vậy không nhận rằng mọi lệnh full pipeline cũ đều chạy nguyên trạng.

Trong bước chuẩn bị báo cáo, ba phần spectral được tái tạo từ cache còn lại và chạy lại khớp. PCA32 toàn tập cũng khớp 0,68519. Mốc PCA32 tách ngày lịch sử 0,59581 chưa tái kiểm chứng được bằng code còn lại; thử adapter 5NN hiện tại cho 0,58012. Nguyên nhân khác biệt chưa được cô lập. Bảng slide không dùng mốc đó làm kết luận chính.

### Phạm vi đã kiểm tra cho các số báo cáo

Đã chấm lại 480 hiện vật assignments đã lưu của nhánh cổ điển/thích nghi bằng 11 nhãn đúng. Đã tính lại Brier trên 128.125 dòng dự báo lưu của các phương pháp chính được kiểm tra. Sai lệch của các phép tính này bằng 0. Kiểm tra này xác nhận phép chấm trên hiện vật, không thay thế việc tái huấn luyện tất cả mô hình.

### Tái kiểm tra riêng cho bộ báo cáo

Script phục hồi và đối chiếu nằm trong thư mục phụ _build/audit_evidence.py của bộ báo cáo. Nó ghi kết quả vào thư mục phụ này và dùng cache/mô hình nghiên cứu hiện có. Cần chạy bằng môi trường nghiên cứu, từ cấu trúc D:/KLTN đang giữ. Không cần chạy trong buổi trình bày.

```
& $py 'D:/KLTN/BAO_CAO_CHO_CO/12_BAO_CAO_2026_10_17/_build/audit_evidence.py'
```

### Khi demo không mở được cache hoặc model

Kiểm tra đường dẫn Python đúng môi trường .venv, kiểm tra nguyên thư mục outputs và tên clip vid1. Nếu máy khác thiếu dữ liệu, dùng bảng số trong PDF và báo rõ đang xem kết quả đã lưu. Không tự tạo dữ liệu thay thế rồi trình bày như một lần chạy Leeds.


---

# Bảng tra slide, code và bằng chứng

### Slide 1-11

Code dưới D:/KLTN/: lp_mine_reproduction/src/lpmine/geolife.py; mining.py; temporal.py; demonstrations/pattern_concepts.py

Bằng chứng: LP và R, trang PDF ghi dưới từng slide.

### Slide 12-16

Code dưới D:/KLTN/: duckworth_reproduction/src/duckworth/observations.py; features.py; learning.py; run_lda_control.py

Bằng chứng: outputs/lda_control/reproduction_review.json; outputs/author_2017/lsa_results.json.

### Slide 17-21

Code dưới D:/KLTN/: features.py; classical_sequence_study/evaluate.py; v8_predictive_structure/models.py

Bằng chứng: Cache occurrence; labels; predictions.jsonl.gz.

### Slide 22-26

Code dưới D:/KLTN/: duckworth_reproduction/RESULTS.md và các script phiên bản trong cùng thư mục

Bằng chứng: results.json V1-V6, đường dẫn đầy đủ trong sổ tay.

### Slide 27-28

Code dưới D:/KLTN/: v7_pre2018_validation/pipeline.py

Bằng chứng: V7 lịch sử và classical_sequence_study/outputs/v1/evaluation.json.

### Slide 29-31,37

Code dưới D:/KLTN/: v8_predictive_structure/models.py; runner.py; data.py

Bằng chứng: outputs/v2/evaluation.json; D PDF 173, Bảng 7.1.

### Slide 32-36

Code dưới D:/KLTN/: adaptive_graphlet_study/adaptive_common.py; adaptive_core.py; classical_sequence_study/core.py

Bằng chứng: adaptive_graphlet_study/outputs/v1/evaluation.json và model đã lưu.

### Slide 38-40

Code dưới D:/KLTN/: history_transition_study/incremental_v7.py; online_v7.py

Bằng chứng: Đề xuất phân đoạn/ghép mới chưa có số mới. Incremental có outputs/incremental_v1/evaluation.json.

Khi giải thích code, chỉ dòng tính toán cốt lõi, mô tả đầu vào và đầu ra, rồi nối với bảng kết quả. Không cần đọc toàn bộ file trước cô.


---

# Tra code các phiên bản V1-V7

Các đường dẫn dưới đây trỏ tới script đã có trong dự án. Mở file để xem cấu hình, worker, phép chấm và tệp kết quả mà script ghi. Đây là bảng tra phục vụ giải thích, không phải một lần huấn luyện mới.

### V1

D:/KLTN/duckworth_reproduction/run_extension.py

Trích đặc trưng và so trọng số tin cậy, cân bằng, đồng thuận trên cùng cohort.

### V2

D:/KLTN/duckworth_reproduction/run_consensus_confirmation.py

model_worker chạy các khởi tạo mới. paired_interval và stratified_bootstrap phân tích chênh lệch so đối chứng.

### V3

D:/KLTN/duckworth_reproduction/run_background.py

model_worker so cấu hình nền và đối chứng cùng engine. Nhánh này có môi trường NumPy riêng được ghi trong README, không mặc định dùng môi trường demo.

### V4

D:/KLTN/duckworth_reproduction/run_temporal.py

feature_worker lưu occurrence theo thời gian; build_features dựng biểu diễn bốn pha; model_worker chạy đối chứng.

### V5

D:/KLTN/duckworth_reproduction/run_temporal_confirmation.py

main dùng đặc trưng V4 và cấu hình xác nhận để kiểm tra lại đồng thuận trên nhóm seed mới.

### V6

D:/KLTN/duckworth_reproduction/run_manifold.py

main dựng và so nhánh word, topic và hợp nhất. Nhánh word-only là tín hiệu dẫn sang V7.

### V7 lịch sử

D:/KLTN/duckworth_reproduction/run_manifold_confirmation.py

Xác nhận lựa chọn word-only đã công khai. Không đồng nhất script này với pipeline V7-2017 dùng ở bảng tách ngày.

Tệp results.json cho từng phiên bản nằm trong danh mục nguồn của script thuyết trình. Khi đọc một kết luận, giữ cùng cấu hình, nhóm seed, mặt nạ clip và đối chứng được ghi ở phiên bản đó.
