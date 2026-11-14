import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';

const root=path.dirname(fileURLToPath(import.meta.url));
const skill='C:/Users/sorry/.codex/plugins/cache/openai-primary-runtime/presentations/26.1009.11318/skills/presentations';
const runtimePython='C:/Users/sorry/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe';
process.env.RUNTIME_NODE_MODULES??='C:/Users/sorry/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const d=JSON.parse(await fs.readFile(path.join(root,'slide_data.json'),'utf8'));
const s=d.summary;
const output=path.resolve(root,'../archive/progress-reports/08_V7_2017');
const build=path.join(root,'private/slides');await fs.mkdir(build,{recursive:true});
const ppt=Presentation.create({slideSize:{width:1280,height:720}});
const colors={bg:'#f4f2ed',ink:'#16384c',muted:'#526a76',teal:'#08786f',pale:'#dce8e5',rule:'#c3cfce',amber:'#875218'};
const fmt=(x,n=5)=>x.toFixed(n).replace('.',',');const pct=x=>(100*x).toFixed(1).replace('.',',')+'%';
const names={v7_2017:'V7-2017',spectral_global:'Phổ toàn cục',lda:'LDA',tfidf_kmeans:'TF-IDF + k-means',pca32_kmeans:'PCA32 + k-means'};
function text(slide,value,x,y,w,h,size=26,color=colors.ink,bold=false){
 const shape=slide.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 shape.text=value;shape.text.style={typeface:'Arial',fontSize:size,color,bold,wrap:'square',autoFit:'none',verticalAlignment:'top',insets:0};return shape;
}
function slide(title,notes=''){
 const sl=ppt.slides.add();sl.background.fill=colors.bg;
 text(sl,title,62,44,1156,102,44,colors.ink,true);
 text(sl,String(ppt.slides.items.length).padStart(2,'0')+' / 10',1142,671,80,24,16,colors.muted);
 sl.speakerNotes.text=notes+'\nNguồn số liệu: D:/KLTN/research/2026-09-28_spectral-validation/outputs/v1/summary.json; tất cả kết quả đã được kiểm tra bằng verify.py.';
 return sl;
}
function table(sl,rows,widths,{top=165,height=370,fontSize=24}={}){
 const t=sl.tables.add({rows:rows.length,columns:rows[0].length,left:62,top,width:1156,height,columnWidths:widths.map(x=>x*1156),values:rows});
 for(let r=0;r<rows.length;r++){
  t.rows[r].height=height/rows.length;
  for(let c=0;c<rows[0].length;c++){
   const cell=t.getCell(r,c);cell.fill=r===0?colors.pale:colors.bg;
   cell.text.style={typeface:'Arial',fontSize,bold:r===0,color:colors.ink,verticalAlignment:'middle',insets:{left:12,right:12,top:8,bottom:8},autoFit:'none'};
  }
 }
 t.borders.assign({fill:colors.rule,width:.5,style:'solid'});return t;
}
function foot(sl,value,y=617){text(sl,value,62,y,1090,54,21,colors.muted)}

// 1: Minimal cover and bounded headline.
{
 const sl=ppt.slides.add();sl.background.fill=colors.ink;
 text(sl,'HỌC HÀNH VI CON NGƯỜI',64,64,1130,45,25,'#a8d7d0',true);
 text(sl,'V7-2017\nKết quả kiểm chứng',64,164,1110,175,64,'#ffffff',true);
 text(sl,'Học không nhãn · Cập nhật theo lô\nMô phỏng robot chọn vùng quan sát',68,379,1050,92,32,'#e0ebe9');
 text(sl,'Báo cáo giảng viên hướng dẫn · 11/10/2026',68,602,1040,40,24,'#c0d6d7');
 sl.speakerNotes.text='Tên đề tài: Nghiên cứu tự học không giám sát hành vi con người phục vụ cho môi trường robot thông minh. Đây là biến thể riêng dùng spectral + k-means. Không kế thừa điểm của V7 dùng QR. Kết quả robot là âm so với vùng hiện tại; không che giấu điều này.';
}
// 2: Deliverables and evidence, not a claim of global novelty.
{
 const sl=slide('Phạm vi đã hoàn thành',d.coverage_statement);
 table(sl,[['Thành phần','Đã thực hiện'],['Dữ liệu và học','493 clip thật; graphlet; phân cụm không có nhãn hành vi'],['Tự học','Tự học lại sau từng lô hoàn thành: 321 → 357 → 388 clip'],['Ứng dụng robot','Dùng phần đầu clip để chọn vùng ưu tiên ở phần sau'],['Bằng chứng','175 mô hình; 17.200 dự đoán; code và bảng điểm có thể kiểm tra']],[.28,.72],{height:392,fontSize:26});
 foot(sl,'Phạm vi: clip có sẵn, K = 11 và bản đồ vật thể đã biết; chưa triển khai robot vật lý.');
}
// 3: Provenance.
{
 const sl=slide('V7-2017 kế thừa kỹ thuật trước 2018',d.sources.map(r=>r.reference+' '+r.url).join('\n'));
 text(sl,'QSR graphlets → TF-IDF → đồ thị kNN → phổ + k-means',62,147,1156,55,30,colors.teal,true);
 table(sl,[['Thành phần','Nguồn'],['Biểu diễn QSR graphlet','Duckworth 2017'],['Phân cụm phổ + k-means','Ng, Jordan & Weiss, NIPS 2001'],['Bandwidth cục bộ','Zelnik-Manor & Perona, NIPS 2004'],['Suy luận clip mới','5NN bỏ phiếu mã cụm; không dùng tên hoạt động']],[.42,.58],{top:224,height:304,fontSize:25});
 foot(sl,'Đã bỏ QR. Quan hệ định tính + phổ đã có tiền lệ Sridhar 2010; không nhận là thuật toán mới.',579);
}
// 4: Chronology.
{
 const sl=slide('Dự đoán ngày tiếp theo trước khi cập nhật','Train ban đầu ngày 05 và 06/04/2016. Không trùng recording, không dùng nhãn test, df/IDF và đồ thị chỉ từ train.');
 table(sl,[['Ngày test 2016','Train cố định','Train cập nhật','Clip test'],['07/04','321','321','36'],['08/04','321','357','31'],['11/04','321','388','105']],[.28,.24,.26,.22],{height:270,fontSize:28});
 text(sl,'172 clip kiểm tra · 91 recording',62,472,1120,50,34,colors.teal,true);
 foot(sl,'Chỉ cập nhật sau khi hoàn thành ngày test. Dữ liệu đã được khảo sát trước, chưa phải xác nhận độc lập.',571);
}
// 5: Native editable evidence chart.
{
 const sl=slide('Phân cụm: cao hơn LDA, chưa vượt PCA','Full-cohort V-measure: '+JSON.stringify(s.full_cohort)+'\n5 seed 101–105; 493 clip; V-measure không phải accuracy. SD của V7 gần 0 phản ánh cùng phân hoạch trên cohort này, không phải không còn bất định.');
 const methods=['lda','spectral_global','tfidf_kmeans','v7_2017','pca32_kmeans'];
 const ch=sl.charts.add('bar',{position:{left:62,top:155,width:1120,height:390},
  categories:methods.map(m=>names[m]),series:[{name:'V-measure trung bình',values:methods.map(m=>Number(s.full_cohort[m].v_measure.mean.toFixed(5))),fill:colors.teal}],
  barOptions:{direction:'bar',grouping:'clustered',gapWidth:65},hasLegend:false,
  xAxis:{textStyle:{fontSize:24,fill:colors.ink},majorGridlines:null},
  yAxis:{min:0,max:1,majorUnit:.2,numberFormatCode:'0.0',textStyle:{fontSize:20,fill:colors.muted},majorGridlines:{fill:colors.rule,width:.5}},
  dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00000',textStyle:{fontSize:23,bold:true,fill:colors.ink}},
  chartFill:colors.bg,plotAreaFill:colors.bg});
 applyPresentationChartFont(ch,{fontFamily:'Arial'});
 text(sl,'V7-2017: '+fmt(s.full_cohort.v7_2017.v_measure.mean)+'  |  LDA: '+fmt(s.full_cohort.lda.v_measure.mean),62,566,1130,43,29,colors.ink,true);
 foot(sl,'Cùng 493 clip, 5 seed. Đây là chất lượng phân cụm toàn tập; không phải accuracy nhận dạng.',622);
}
// 6: Updating can worsen the proxy.
{
 const sl=slide('Cập nhật được, điểm phân cụm chưa tăng','Metric từng ngày rồi lấy trung bình có trọng số số clip; không gộp cluster ID giữa các mô hình.');
 table(sl,d.temporal_day_rows,[.25,.25,.25,.25],{height:265,fontSize:28});
 const tr=s.temporal_weighted;
 text(sl,'V7-2017, trung bình có trọng số',62,464,1130,44,29,colors.muted);
 text(sl,fmt(tr['v7_2017/frozen'].v_measure.mean)+' cố định   →   '+fmt(tr['v7_2017/updated'].v_measure.mean)+' cập nhật',62,516,1130,58,37,colors.ink,true);
 foot(sl,'Cơ chế là học lại toàn bộ quá khứ theo lô; không phải tối ưu tăng dần từng frame.',611);
}
// 7: Primary robot outcome.
{
 const sl=slide('Robot chưa tốt hơn việc giữ vùng hiện tại','Chọn vùng gần bàn tay trong 0,5 m. 93/172 clip có vùng chủ đạo none. Độ phủ là mean per-clip. CI chênh V7-current '+JSON.stringify(s.robot_paired_recording_bootstrap['vs_current_region/updated']));
 table(sl,[['Chính sách','Đúng vùng','Phủ frame']].concat(d.robot_keys.map(([key,label])=>[label,pct(s.robot[key].modal_region_accuracy.mean),pct(s.robot[key].suffix_frame_coverage.mean)])),[.50,.25,.25],{height:360,fontSize:25});
 text(sl,'V7 dự báo none ở 148/172 clip (seed 101).',62,555,1140,40,28,colors.amber,true);
 foot(sl,'Khoảng bootstrap chênh độ phủ so với vùng hiện tại: −22,7 đến −8,9 điểm phần trăm.',614);
}
// 8: Actual replay screenshots; editable captions preserve the metric evidence.
{
 const sl=slide('Demo có cả ca thành công và ca thất bại','Ảnh chụp trực tiếp từ DEMO_QUAN_SAT.html trên localhost, dữ liệu thật, seed 101. Quy tắc chọn: clip ID sớm nhất mỗi outcome, ưu tiên clip đổi vùng. Không dùng ảnh này thay bảng benchmark.');
 for(const [i,file] of ['success.jpg','failure.jpg'].entries()){
  sl.images.add({blob:new Uint8Array(await fs.readFile(path.join(root,'private/demo_review',file))),contentType:'image/jpeg',fit:'contain',position:{left:62+i*590,top:173,width:566,height:397},alt:i?'Clip vid13: sai vùng, phủ 5,9%':'Clip vid14: đúng vùng, phủ 86,7%'});
 }
 text(sl,'vid14: đúng vùng · phủ 86,7%',62,577,566,42,26,colors.teal,true);
 text(sl,'vid13: sai vùng · phủ 5,9%',652,577,566,42,26,colors.amber,true);
 foot(sl,'Bản HTML chứa đủ 172 clip; dự đoán chỉ xuất hiện ở mốc 50%, kết quả thật hiện sau khi phát hết.',629);
}
// 9: Real checks and bounded claims.
{
 const sl=slide('Kiểm tra rò rỉ dữ liệu và tính lại kết quả',JSON.stringify(d.verification));
 table(sl,[['Kiểm tra','Kết quả'],['Chặn đọc nhãn hành vi','Fit / predict / update trên dữ liệu thật vẫn chạy'],['Thay nửa sau clip','Đặc trưng nửa đầu không đổi; cắt trước bộ lọc'],['Tách theo ngày và recording','Không dùng tương lai; không trùng recording train/test'],['Tính lại từ dự đoán đã lưu','Điểm phân cụm, dự báo vùng và độ phủ khớp']],[.40,.60],{height:366,fontSize:25});
 foot(sl,'Giới hạn: clip phân đoạn, K biết trước, bản đồ có sẵn; chưa kiểm tra người/môi trường mới.',603);
}
// 10: Requested four-criteria closing.
{
 const sl=slide('Đề nghị chốt phạm vi, giữ rõ phần chưa đạt',d.decision+'\nKhông chốt tuyên bố V7 là giải pháp tốt nhất hoặc đã chứng minh tăng hiệu quả robot. Việc đạt khóa luận do giảng viên đánh giá.');
 table(sl,[['Tiêu chí','Kết luận đề nghị'],['Học không giám sát','Đã có bằng chứng trong pipeline'],['Tự học hành vi','Có cập nhật theo lô; chưa chứng minh lợi ích tăng điểm'],['Phục vụ robot','Có đầu ra được sử dụng; hiệu quả thua đối chứng đơn giản'],['Đóng góp thực nghiệm','Có tái lập và đối chứng; không nhận thuật toán mới']],[.34,.66],{height:372,fontSize:26});
 text(sl,'Chưa đủ căn cứ nói V7 đã hoàn chỉnh về hiệu quả robot.',62,588,1145,60,31,colors.amber,true);
}
for(const [i,sl] of ppt.slides.items.entries()){
 const png=await ppt.export({slide:sl,format:'png',scale:1.25});
 await fs.writeFile(path.join(build,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
}
const candidate=path.join(build,'candidate.pptx');await(await PresentationFile.exportPptx(ppt)).save(candidate);
const final=path.join(output,'TRINH_BAY_V7_2017.pptx');
const buildId=Date.now();
const validatedPath=path.join(root,'output',`TRINH_BAY_V7_2017_${buildId}.pptx`);
const receiptPath=path.join(build,`validation-${buildId}.json`);
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,
 finalPath:validatedPath,pythonExecutable:runtimePython,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit',...[2,3,4,6,7,9,10].flatMap(n=>['--require-native-table-slide',String(n)])],
 explicitTotalSlideCount:10,requiredNativeTableOwnerSlides:[2,3,4,6,7,9,10],requiredNativeChartOwnerSlides:[5],
 materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:['Arial']},
 verifyArtifactToolImport:true,receiptPath});
await fs.copyFile(validatedPath,final);
await fs.copyFile(receiptPath,path.join(build,'validation-latest.json'));
await fs.writeFile(path.join(build,'result.json'),JSON.stringify(result,null,2));
console.log(final);
