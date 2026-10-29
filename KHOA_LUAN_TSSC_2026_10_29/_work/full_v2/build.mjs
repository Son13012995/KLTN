import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {FileBlob,PresentationFile} from 'file:///C:/Users/S/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import {applyPresentationChartFont,finalizePresentation} from 'file:///C:/Users/S/.codex/plugins/cache/openai-primary-runtime/presentations/26.1026.10807/skills/presentations/container_tools/artifact_tool_utils.mjs';

const dir=path.dirname(fileURLToPath(import.meta.url));
const source='C:/Users/S/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-operating-review/assets/reference.pptx';
const skill='C:/Users/S/.codex/plugins/cache/openai-primary-runtime/presentations/26.1026.10807/skills/presentations';
const python='C:/Users/S/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe';
process.env.RUNTIME_NODE_MODULES='C:/Users/S/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const outline=JSON.parse(await fs.readFile(path.join(dir,'../khung_nha_thich_nghi/slides.json'),'utf8'));
const content=(await Promise.all(['intro','methods','results'].map(async n=>JSON.parse(await fs.readFile(path.join(dir,n+'.json'),'utf8'))))).flat().sort((a,b)=>a.n-b.n);
const extra=JSON.parse(await fs.readFile(path.join(dir,'intro_extra.json'),'utf8'));
content.push(...(Array.isArray(extra)?extra:[extra]));
content.sort((a,b)=>a.n-b.n);
content.find(row=>row.n===1).title='Nghiên cứu kỹ thuật tự học không giám sát để phân tích hành vi con người';
const indexByOriginal=new Map();
for(let i=0;i<content.length;i++){
 const row=content[i];row.originalN=row.n;row.n=i+1;
 if(Number.isInteger(row.originalN))indexByOriginal.set(row.originalN,row.n);
}
if(!indexByOriginal.has(48))throw Error('Missing closing slide');
for(const row of content){
 for(const key of ['lead','notes'])if(typeof row[key]==='string')row[key]=row[key].replace(/slide\s+(\d+)/gi,(match,n)=>'slide '+(indexByOriginal.get(Number(n))||n));
}
const deck=await PresentationFile.importPptx(await FileBlob.load(source));
const originals=deck.slides.items.slice();
const C={ink:'#192D40',accent:'#335E7C',subtle:'#506579',pale:'#EDF3F8',line:'#CBD7E1',white:'#FFFFFF',teal:'#518B8A',gray:'#91A4B6'};
const FONT='Helvetica Neue',BOLD='Helvetica Neue Medium';
const chartOwners=[],tableOwners=[];
function box(sl,name,x,y,w,h,fill='none',stroke='none'){
 return sl.shapes.add({geometry:'rect',name,position:{left:x,top:y,width:w,height:h},fill,line:{fill:stroke,width:stroke==='none'?0:1}});
}
function text(sl,value,x,y,w,h,size=28,color=C.ink,bold=false,font=FONT){
 const sh=sl.shapes.add({geometry:'textbox',name:String(value).slice(0,60),position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 sh.text=String(value);sh.text.style={fontSize:size,typeface:font,color,bold,alignment:'left',verticalAlignment:'top',insets:0,wrap:'square',autoFit:'none'};return sh;
}
function line(sl,x,y,w,color=C.line){box(sl,'Đường phân cách',x,y,w,1.2,color);}
function block(sl,b,x,y,w,h,size=28){
 const headingHeight=b.heading?Math.max(38,Math.ceil(b.heading.length*15.7/w)*30)+14:0;
 if(b.heading)text(sl,b.heading,x,y,w,headingHeight,25,C.accent,true);
 text(sl,b.body||'',x,y+headingHeight,w,h-headingHeight,size);
}
function summary(sl,b,x,y,w,h){box(sl,'Nền diễn giải',x-20,y-18,w+40,h+24,C.pale);block(sl,b,x,y,w,h,26);}
function setup(row,proto=15){
 const sl=originals[proto-1].duplicate();sl.moveTo(deck.slides.items.length-1);
 for(const sh of [...sl.shapes.items])sh.delete();
 for(const [group,prefix] of [[sl.tables,'tb'],[sl.charts,'ch'],[sl.images,'im']])for(const el of [...group.items])deck.delete(prefix+'/'+el.id);
 sl.background.fill=row.originalN===1||row.originalN===48?C.pale:C.white;
 if(row.n!==1){
  text(sl,row.title,41,35,1196,85,row.title.length>58?32:row.title.length>47?36:44);
  text(sl,outline[Math.floor(row.originalN)-1].section,42,116,1160,28,20,C.subtle);
  if(row.lead)text(sl,row.lead,42,167,1194,94,row.lead.length>200?26:28);
 }
 text(sl,'Pre_final.docx · '+row.source.replace(/^Pre_final.docx[,\s·]*/,''),42,674,1120,36,14,C.subtle);
 text(sl,String(row.n).padStart(2,'0'),1201,674,40,22,15,C.subtle);
 const t=outline[Math.floor(row.originalN)-1].seconds;
 sl.speakerNotes.text=`${row.title}\nThời lượng tham khảo ${Math.floor(t/60)}:${String(t%60).padStart(2,'0')}\n\n${row.notes}\n\nCăn cứ\nPre_final.docx, ${row.source}\n`;
 return sl;
}
function columns(sl,blocks,y=291,h=324){
 if(blocks.length===4){blocks.forEach((b,i)=>block(sl,b,42+(i%2)*615,y+Math.floor(i/2)*173,575,168,25));return;}
 const gap=40,w=(1196-gap*(blocks.length-1))/blocks.length;
 blocks.forEach((b,i)=>{if(i)line(sl,42+i*(w+gap)-20,y,1,C.line);block(sl,b,42+i*(w+gap),y,w,h,blocks.length>2?27:29);});
}
function cards(sl,blocks,y=291,h=318){
 const gap=36,w=(1196-gap*(blocks.length-1))/blocks.length;
 blocks.forEach((b,i)=>{const x=42+i*(w+gap);box(sl,'Khối nội dung',x,y,w,h,C.pale);block(sl,b,x+20,y+22,w-40,h-42,24);});
}
function flow(sl,blocks,y=300){
 const count=blocks.length,gap=45,w=(1196-gap*(count-1))/count;
 blocks.forEach((b,i)=>{const x=42+i*(w+gap);text(sl,String(i+1).padStart(2,'0'),x,y-10,w,36,20,C.subtle);box(sl,b.heading||'Bước',x,y+45,w,3,C.accent);block(sl,b,x,y+74,w,245,count>3?25:27);if(i<count-1)text(sl,'→',x+w+5,y+130,35,50,32,C.subtle);});
}
function equations(sl,row){
 const eq=row.equations||[];
 if(!eq.length){columns(sl,row.blocks);return;}
 const eqStep=eq.length>2?48:60, eqH=eq.length*eqStep+26;
 box(sl,'Vùng công thức',42,275,1196,eqH,C.pale);
 eq.forEach((e,i)=>text(sl,e,64,292+i*eqStep,1150,59,e.length>75?29:32,C.ink,false));
 const y=275+eqH+25,h=642-y;
 const gap=38,w=(1196-gap*(row.blocks.length-1))/row.blocks.length;
 row.blocks.forEach((b,i)=>block(sl,b,42+i*(w+gap),y,w,h,eq.length>2?24:26));
}
function addTable(sl,row,frame){
 const values=[row.table.headers,...row.table.rows].map(a=>a.map(v=>String(v))),cols=values[0].length;
 const widths=row.table.widths||(cols===3?[1.25,1.65,1.65]:cols===4?[1.3,1,1,1]:[2.65,...Array(cols-1).fill(1)]);
 const tb=sl.tables.add({rows:values.length,columns:cols,left:frame[0],top:frame[1],width:frame[2],height:frame[3],values,columnTracks:widths.map(v=>({mode:'fr',value:v}))});
 tb.styleOptions={headerRow:true,bandedRows:false};tb.borders.assign({style:'solid',fill:C.line,width:.7});
 const size=values.length>9?22:cols>5?22:23;
 for(let r=0;r<values.length;r++){
  tb.rows[r].height=frame[3]/values.length;
  for(let c=0;c<cols;c++){
   const cell=tb.getCell(r,c);cell.fill=r===0?C.pale:r%2?'#FFFFFF':'#F7F9FB';
   cell.text.style={fontSize:size,typeface:r===0?BOLD:FONT,color:r===0?C.accent:C.ink,bold:r===0,alignment:c===0?'left':'center',verticalAlignment:'middle',insets:6,wrap:'square'};
  }
 }
 tableOwners.push(row.n);return tb;
}
function tableSlide(sl,row){
 if(row.blocks.length>1 && row.table.headers.length<=4 && row.table.rows.length<=7){
  addTable(sl,row,[42,283,790,338]);row.blocks.slice(0,2).forEach((b,i)=>block(sl,b,875,293+i*174,358,164,23));
 }else{
  const h=row.table.rows.length>7?341:330;addTable(sl,row,[42,269,1196,h]);
  if(row.blocks[0])text(sl,row.blocks.map(b=>b.body).join(' '),42,631,1196,43,20,C.subtle);
 }
}
function chartSlide(sl,row){
 const dat=row.chart, scatter=dat.xValues||dat.series.some(s=>s.xValues),horizontal=row.originalN===37;
 const series=dat.series.map((s,i)=>({...s,values:s.values.map(v=>Number(v.toFixed(row.originalN===43?4:row.originalN===37?0:8))),...(dat.xValues?{xValues:dat.xValues}:{}),fill:[C.accent,C.teal,C.gray][i%3],line:{fill:[C.accent,C.teal,C.gray][i%3],width:2.5},marker:{symbol:scatter?'none':'circle',...(scatter?{}:{size:5})},valuesFormatCode:row.originalN===37?'0':'0.000'}));
 const chart=sl.charts.add(scatter?'scatter':row.originalN===40?'line':'bar',{
  position:{left:42,top:275,width:830,height:350},categories:dat.categories,series,
  ...(scatter?{scatterOptions:{style:'line'}}:{barOptions:{direction:horizontal?'bar':'column',gapWidth:55}}),
  hasLegend:series.length>1,legend:{position:'bottom',textStyle:{fontSize:17,fill:C.subtle}},
  chartFill:C.white,plotAreaFill:C.white,chartLine:{fill:'none',width:0},
  xAxis:{title:{text:scatter?'Vòng lặp':row.originalN===40?'Số phân đoạn S':horizontal?'Lớp hành vi tham chiếu':'Phương pháp',textStyle:{fontSize:17,fill:C.subtle}},textStyle:{fontSize:horizontal?18:20,fill:C.subtle},majorGridlines:null,...(scatter?{min:0,max:600,majorUnit:100,tickLabelPosition:'low',position:'bottom'}:{})},
  yAxis:{title:{text:horizontal?'Số clip':scatter?'Mục tiêu MAP (triệu)':'V-measure',textStyle:{fontSize:17,fill:C.subtle}},textStyle:{fontSize:18,fill:C.subtle},numberFormatCode:horizontal?'0':scatter?'0.0,,':'0.00',min:horizontal?0:scatter?-2350000:0,max:horizontal?120:scatter?-2200000:1,...(scatter?{crossesAt:-2350000}:{}),majorGridlines:{fill:C.line,width:.6}},
  dataLabels:{showValue:!scatter,position:row.originalN===40?'top':'outEnd',numberFormatCode:horizontal?'0':'0.000',textStyle:{fontSize:17,fill:C.ink}}
 });
 applyPresentationChartFont(chart,{fontFamily:FONT});chartOwners.push(row.n);
 let y=282;for(const b of row.blocks.slice(0,2)){block(sl,b,919,y,315,172,23);y+=190;}
 if(row.blocks[2])text(sl,row.blocks[2].body,42,631,1196,43,20,C.subtle);
}
function codeSlide(sl,row){
 const code=Array.isArray(row.code)?row.code.join('\n'):row.code||'';
 box(sl,'Mã nguồn',42,282,770,330,C.pale);
 text(sl,code,64,305,725,292,code.split('\n').length>11?22:24,C.ink,false,'Consolas');
 let y=288;for(const b of row.blocks.slice(0,2)){block(sl,b,859,y,375,165,23);y+=177;}
 if(row.blocks[2])text(sl,row.blocks[2].heading+' · '+row.blocks[2].body,42,631,1196,43,20,C.subtle);
}
async function imageSlide(sl,row,image){
 const bytes=await fs.readFile(path.join(dir,'assets',image));
 sl.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',alt:row.title,fit:'contain',position:{left:42,top:279,width:730,height:345}});
 let y=281;for(const b of row.blocks){const step=352/row.blocks.length;block(sl,b,812,y,424,step-8,22);y+=step;}
}
function timeline(sl,row){
 const x=42,y=323,w=1196;line(sl,x,y,w,C.accent);
 ['Đầu · [0, 4)','Giữa · [4, 8)','Cuối · [8, 12)'].forEach((t,i)=>{text(sl,t,x+i*403,y-52,370,40,27,C.accent,true);block(sl,row.blocks[i]||{body:''},x+i*403,y+57,360,200,27);});
 text(sl,'Clip 12 bước · trung điểm tương đối bằng (bắt đầu + kết thúc) / (2 × 12)',42,580,1196,46,25,C.subtle);
}
function architecture(sl,row){
 const common=[['Tương tác','Chuyển động trong ngữ cảnh vật thể'],['Quan hệ','QSR → graphlet → graphword'],['Biểu diễn','Ba đoạn theo vị trí tương đối']];
 common.forEach((a,i)=>{let x=42+401*i;box(sl,'Xử lý chung',x,285,360,97,C.pale);text(sl,a[0],x+16,298,330,33,25,C.accent,true);text(sl,a[1],x+16,338,330,38,22);if(i<2)text(sl,'→',x+368,315,32,45,30,C.subtle);});
 line(sl,615,404,1,C.accent);
 for(let i=0;i<2;i++){
  const x=42+i*614;box(sl,i===0?'TSSC':'TriG-LDA',x,425,580,174,C.pale);
  text(sl,i===0?'TSSC · nhánh phân cụm chính':'TriG-LDA · mở rộng chủ đề',x+22,445,540,38,28,C.accent,true);
  text(sl,i===0?'TF-IDF từ–đoạn → đồ thị → tọa độ phổ → K-means\nĐầu ra là mã cụm cho mỗi clip.':'Số đếm toàn clip + ba đoạn → MAP có đồ thị\nĐầu ra gồm Θ và Φ, nhãn lấy theo chủ đề trội.',x+22,496,532,95,25);
 }
}
for(const row of content){
 const proto=row.originalN===1?1:row.originalN===48?31:15;
 const sl=setup(row,proto);
 if(row.n===1){
  line(sl,41,38,1196,C.subtle);text(sl,'Khóa luận tốt nghiệp',41,79,900,45,24,C.accent);text(sl,'Báo cáo chi tiết',1000,79,239,45,24,C.accent);
  text(sl,row.title,41,230,1195,260,64);text(sl,'Báo cáo với giảng viên hướng dẫn',41,566,1140,50,27,C.accent);
 }else if(row.originalN===48){
  columns(sl,row.blocks,310,305);
 }else if(row.n===2){
  const range=(a,b)=>String(indexByOriginal.get(a)).padStart(2,'0')+'–'+String(indexByOriginal.get(b)).padStart(2,'0');
  const agenda=[['01','Bài toán và mục tiêu',range(3,8)],['02','Các nghiên cứu liên quan',range(9,23)],['03','Phương pháp và mã nguồn',range(24,35)],['04','Thực nghiệm và thảo luận',range(36,45)],['05','Kết luận và trao đổi',range(46,48)]];
  agenda.forEach((a,i)=>{text(sl,a[0],42,290+i*63,70,42,25,C.subtle);text(sl,a[1],123,290+i*63,710,48,29);text(sl,a[2],969,290+i*63,267,45,28,C.accent);});
 }else if(row.originalN===24){architecture(sl,row);
 }else if(row.originalN===26){timeline(sl,row);
 }else if(row.originalN===38){cards(sl,row.blocks);
 }else if(row.kind==='code' || row.code){codeSlide(sl,row);
 }else if(row.chart){chartSlide(sl,row);
 }else if(row.table){tableSlide(sl,row);
 }else if(row.equations?.length){equations(sl,row);
 }else if(row.kind==='flow'){flow(sl,row.blocks);
 }else if(row.blocks.length===3){cards(sl,row.blocks);
 }else{columns(sl,row.blocks);}
}
for(const s of originals)s.delete();
await fs.writeFile(path.join(dir,'content.json'),JSON.stringify(content,null,2));
const draft=path.join(dir,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(draft);
console.log('Exported draft',content.length,'slides');
const output=path.join(dir,'../../Trinh_chieu/Bao_cao_KLTN_tu_hoc_nha_thong_minh_v2.pptx');
await fs.mkdir(path.dirname(output),{recursive:true});
await finalizePresentation({
 workspaceDir:path.resolve(dir,'../..'),candidatePath:draft,finalPath:output,pythonExecutable:python,
 explicitTotalSlideCount:content.length,requiredNativeTableOwnerSlides:tableOwners,requiredNativeChartOwnerSlides:chartOwners,
 materializeLiteralChartWorkbooks:true,verifyArtifactToolImport:true,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit',...tableOwners.flatMap(n=>['--require-native-table-slide',String(n)])],
 fontPolicy:{basis:'design',families:[FONT,BOLD,'Consolas']},
 receiptPath:path.join(dir,'validation-v2.json')
});
console.log('Final',output);
