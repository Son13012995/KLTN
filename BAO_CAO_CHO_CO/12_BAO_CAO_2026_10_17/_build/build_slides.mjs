import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {fileURLToPath,pathToFileURL} from 'node:url';
const BUILD=path.dirname(fileURLToPath(import.meta.url)),OUT=path.dirname(BUILD),ROOT='D:/KLTN';
const R='C:/Users/sorry/.cache/codex-runtimes/codex-primary-runtime/dependencies';
const SKILL='C:/Users/sorry/.codex/plugins/cache/openai-primary-runtime/presentations/26.1013.11914/skills/presentations';
process.env.RUNTIME_NODE_MODULES=path.join(R,'node/node_modules');
const require=createRequire(path.join(R,'node/package.json'));
const {Presentation,PresentationFile}=await import(pathToFileURL(require.resolve('@oai/artifact-tool')).href);
const {resolvePresentationFont,applyPresentationChartFont,finalizePresentation}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
const FONT=resolvePresentationFont({fontFamily:'Arial'});
const data=JSON.parse(await fs.readFile(path.join(BUILD,'slides.json'),'utf8'));
const sources=JSON.parse(await fs.readFile(path.join(BUILD,'sources.json'),'utf8'));
const pres=Presentation.create({slideSize:{width:1280,height:720}});
const C={ink:'#173440',teal:'#107C83',blue:'#3976A8',amber:'#C18122',muted:'#5B6D75',line:'#D5E0E3',light:'#EEF5F5',white:'#FFFFFF'};
const tables=[],charts=[];
function shape(s,type,x,y,w,h,fill,line='none',lw=0){return s.shapes.add({geometry:type,position:{left:x,top:y,width:w,height:h},fill,line:{fill:line,width:lw}});}
function text(s,t,x,y,w,h,size=28,color=C.ink,bold=false,align='left'){
 const a=shape(s,'textbox',x,y,w,h,'none');a.text=t;a.text.insets=0;
 a.text.style={typeface:FONT,fontSize:size,color,bold,autoFit:'none',verticalAlignment:'middle',alignment:align};return a;
}
function line(s,x,y,w,h,color=C.line){shape(s,'rect',x,y,w,h,color);}
function link(s,x1,y1,x2,y2){s.shapes.add({geometry:'line',position:{left:Math.min(x1,x2),top:Math.min(y1,y2),width:Math.abs(x1-x2)||1,height:Math.abs(y1-y2)||1,verticalFlip:(x2-x1)*(y2-y1)<0},fill:'none',line:{fill:C.line,width:2}});}
async function img(s,file,x,y,w,h,alt){s.images.add({blob:new Uint8Array(await fs.readFile(file)),contentType:'image/png',fit:'contain',position:{left:x,top:y,width:w,height:h},alt});}
async function eq(s,item,key,y,h=105){if(item[key])await img(s,path.join(BUILD,'assets',`formula_${item.number}_${key}.png`),80,y,1120,h,item[key]);}
function table(s,item){
 const rows=item.table,cols=rows[0].length,top=191;
 const widths=cols===2?[790,362]:(item.number===16?[480,300,372]:[600,276,276]);
 if(item.number===6){widths[0]=235;widths[1]=520;widths[2]=397;}
 if(item.number===11){widths[0]=230;widths[1]=430;widths[2]=492;}
 if(item.number===22){widths[0]=250;widths[1]=505;widths[2]=397;}
 if(item.number===28){widths[0]=460;widths[1]=392;widths[2]=300;}
 const h=Math.min(350,rows.length*76);
 const t=s.tables.add({rows:rows.length,columns:cols,left:64,top,width:1152,height:h,columnWidths:widths,values:rows});
 t.borders.assign({fill:C.line,width:.7,style:'solid'});
 rows.forEach((r,i)=>{t.rows[i].height=h/rows.length;r.forEach((v,j)=>{let c=t.getCell(i,j);c.fill=i===0?C.ink:(i%2?C.white:C.light);c.text.style={typeface:FONT,fontSize:25,color:i===0?C.white:C.ink,bold:i===0,autoFit:'none'};});});
 if(item.small)text(s,item.small,70,top+h+16,1120,45,20,C.muted);
 tables.push(item.number);
}
function steps(s,body){
 const w=258,gap=40;
 body.forEach((b,i)=>{const x=64+i*(w+gap);shape(s,'ellipse',x,220,55,55,C.teal);text(s,String(i+1),x,220,55,55,28,C.white,true,'center');
  text(s,b,x,302,w,116,29,C.ink,true);if(i<body.length-1)shape(s,'rightArrow',x+83,236,160,20,C.line);});
}
function bodyRows(s,body,x=64,y=209,w=1135,size=31,gap=99){body.forEach((b,i)=>{text(s,b,x,y+i*gap,w,84,size);});}
for(const item of data){
 const s=pres.slides.add();s.background.fill=C.white;
 text(s,item.section,64,24,1110,31,17,C.teal,true);
 text(s,item.title,64,66,1152,108,42,C.ink,true);
 switch(item.kind){
 case 'opening':
   text(s,item.subtitle,64,189,1100,60,31,C.muted);
   item.body.forEach((b,i)=>{line(s,64+i*610,288,92,6,i?C.blue:C.teal);text(s,b,64+i*610,318,540,150,36,C.ink,true);});
   text(s,'Báo cáo từ paper đến thực nghiệm Leeds Kitchen',64,509,1120,56,27,C.muted);break;
 case 'process':steps(s,item.body);if(item.detail)text(s,item.detail,64,481,1120,64,31,C.teal,true);break;
 case 'compare':
   line(s,625,205,2,345);
   item.body.forEach((b,i)=>{const lines=b.split('\n');text(s,lines[0],64+i*610,210,525,75,34,i?C.blue:C.teal,true);text(s,lines.slice(1).join('\n'),64+i*610,304,525,233,29);});
   if(item.detail)text(s,item.detail,64,548,1120,50,27,C.teal);break;
 case 'table':table(s,item);break;
 case 'formula':await eq(s,item,'formula',215,142);bodyRows(s,item.body,90,397,1100,30,84);break;
 case 'formula2':text(s,item.body[0],64,196,1150,60,29,C.teal,true);await eq(s,item,'formula',270,90);text(s,item.body[1],64,391,1150,60,29,C.blue,true);await eq(s,item,'formula2',466,90);break;
 case 'time_terms':
   bodyRows(s,item.body,64,202,490,30,106);
   line(s,650,325,500,4,C.ink);
   [650,785,1120].forEach(x=>line(s,x,304,3,44,C.ink));
   line(s,653,281,132,18,C.teal);line(s,1123,281,47,18,C.blue);
   text(s,'07:00',613,354,120,42,25);text(s,'07:10',755,354,120,42,25);text(s,'Ngày sau\n07:00',1050,354,180,86,25);
   text(s,'10 phút',650,224,180,40,24,C.teal,true);text(s,'24 giờ giữa hai lần bắt đầu',655,472,500,74,26,C.blue);break;
 case 'dataset':
   await img(s,path.join(ROOT,'BAO_CAO_CHO_CO/assets/leeds.png'),64,196,660,395,'Hình 6.8 từ luận án Duckworth, PDF 144');
   item.body.forEach((b,i)=>text(s,b,775,210+i*88,427,70,i===0?42:30,i===0?C.teal:C.ink,i===0));break;
 case 'relations':
   for(let i=0;i<3;i++){await img(s,path.join(ROOT,'BAO_CAO_CHO_CO/assets',['qdc.png','qtc.png','tpcc.png'][i]),64+i*392,193,357,246,item.body[i]);text(s,item.body[i],64+i*392,463,357,108,28,C.ink,true);}break;
 case 'graph':
   line(s,275,302,365,4,C.teal);shape(s,'rightArrow',610,292,36,23,C.teal);
   shape(s,'ellipse',95,235,185,142,C.light,C.teal,2);shape(s,'ellipse',646,235,185,142,C.light,C.teal,2);
   text(s,'near',95,260,185,60,34,C.teal,true,'center');text(s,'touch',646,260,185,60,34,C.teal,true,'center');
   text(s,'meets',385,246,160,45,28,C.ink,true,'center');text(s,'Tay phải và vật thể A',110,416,710,56,29,C.muted);
   text(s,item.body.join('\n\n'),877,210,337,320,25);break;
 case 'histogram':
   {const chart=s.charts.add('bar',{position:{left:55,top:195,width:590,height:300},categories:['g₁','g₂','g₃'],series:[{name:'Số lần',values:[3,1,2],fill:C.teal}],hasLegend:false,barOptions:{direction:'column',gapWidth:100},dataLabels:{showValue:true,position:'outEnd',textStyle:{fontSize:26,fill:C.ink}},xAxis:{textStyle:{fontSize:25,fill:C.ink}},yAxis:{min:0,max:4,majorUnit:1,textStyle:{fontSize:20,fill:C.muted}},chartFill:C.white,plotAreaFill:C.white});applyPresentationChartFont(chart,{fontFamily:FONT,fontSize:24});charts.push(item.number);}
   bodyRows(s,item.body,690,205,520,27,93);await eq(s,item,'formula',510,84);break;
 case 'vmeasure':await eq(s,item,'formula',198,158);item.body.forEach((b,i)=>{text(s,b,64+i*392,407,352,130,31,i===2?C.teal:C.ink,i===2);});break;
 case 'day_split':
   text(s,item.body[0],64,191,1140,50,29,C.ink,true);
   for(let i=0;i<5;i++){shape(s,'rect',85+i*225,277,192,69,i===4?C.amber:C.teal);text(s,i===4?'Chấm ngày 5':`Học ngày ${i+1}`,85+i*225,277,192,69,25,C.white,true,'center');}
   text(s,item.body[1],64,376,1150,48,29);await eq(s,item,'formula',435,99);text(s,item.body[2],64,551,1140,42,25,C.muted);break;
 case 'brier':text(s,item.body[0],64,184,1140,52,29,C.teal,true);await eq(s,item,'formula',260,117);await eq(s,item,'formula2',407,96);text(s,item.body.slice(1).join('     '),64,536,1140,51,27);break;
 case 'spectral':
   item.body.forEach((b,i)=>text(s,b,64,200+i*109,545,85,30));
   [[820,260],[1010,220],[1120,350],[980,435],[790,430]].forEach(([x,y],i,arr)=>{for(let j=i+1;j<arr.length;j++){if((i+j)%3){let [xx,yy]=arr[j];link(s,x,y,xx,yy);}}});
   [[820,260],[1010,220],[1120,350],[980,435],[790,430]].forEach(([x,y],i)=>{shape(s,'ellipse',x-22,y-22,44,44,i<3?C.teal:C.amber);text(s,String(i+1),x-22,y-22,44,44,22,C.white,true,'center');});
   text(s,'Mạng clip minh họa',790,468,410,35,19,C.muted);await eq(s,item,'formula',510,83);break;
 case 'forecast':
   shape(s,'rect',64,237,500,102,C.teal);shape(s,'rect',622,237,500,102,C.blue);
   text(s,item.body[0],79,245,470,86,32,C.white,true,'center');text(s,item.body[1],637,245,470,86,31,C.white,true,'center');
   line(s,589,218,3,160,C.ink);text(s,'Điểm cắt',525,387,150,45,25,C.ink,true,'center');text(s,item.body[2],64,478,1150,80,31);break;
 case 'chart':
   {const q=item.chart;const chart=s.charts.add('bar',{position:{left:65,top:211,width:1140,height:368},categories:q.categories,series:q.series.map(v=>({...v,values:v.values.map(n=>Number(n.toFixed(5))),fill:C.teal,valuesFormatCode:'0.00000'})),hasLegend:false,barOptions:{direction:'column',gapWidth:90},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00000',textStyle:{fontSize:24,fill:C.ink}},xAxis:{textStyle:{fontSize:23,fill:C.ink}},yAxis:{min:0,max:q.max,majorUnit:.1,numberFormatCode:'0.0',textStyle:{fontSize:20,fill:C.muted}},chartFill:C.white,plotAreaFill:C.white});applyPresentationChartFont(chart,{fontFamily:FONT,fontSize:24});charts.push(item.number);text(s,q.unit,78,173,1130,34,20,C.muted);}break;
 case 'thirds':
   ['Đầu','Giữa','Cuối'].forEach((t,i)=>{shape(s,'rect',64+i*384,232,374,95,[C.teal,C.blue,C.amber][i]);text(s,t,64+i*384,232,374,95,34,C.white,true,'center');});
   text(s,'0',64,339,100,40,24,C.muted);text(s,'T/3',414,339,100,40,24,C.muted);text(s,'2T/3',792,339,100,40,24,C.muted);text(s,'T',1174,339,60,40,24,C.muted);
   text(s,item.body[1],64,410,1150,56,29);await eq(s,item,'formula',480,105);break;
 case 'dtw':
   {const rows=[['','A','A','B','C','C'],['A','0','0','1','1','1'],['B','1','1','0','1','1'],['C','1','1','1','0','0']];
    const t=s.tables.add({rows:4,columns:6,left:64,top:215,width:560,height:260,values:rows});t.borders.assign({fill:C.line,width:1});for(let r=0;r<4;r++)for(let c=0;c<6;c++){let v=t.getCell(r,c);const onPath=(r===1&&(c===1||c===2))||(r===2&&c===3)||(r===3&&(c===4||c===5));v.fill=r===0||c===0?C.ink:onPath?C.teal:C.white;v.text.style={typeface:FONT,fontSize:27,bold:r===0||c===0,color:(r===0||c===0||onPath)?C.white:C.ink};}tables.push(item.number);}
   text(s,'Ví dụ đường căn chỉnh',64,479,560,30,18,C.muted);bodyRows(s,item.body,680,209,530,28,89);await eq(s,item,'formula',505,86);break;
 case 'adaptive':
   text(s,'Minh họa ranh giới có độ dài khác nhau',64,180,1150,30,18,C.muted);[100,220,75,170,110,280,157].reduce((x,w,i)=>{shape(s,'rect',x,215,w-6,46,i%2?C.blue:C.teal);return x+w;},64);
   bodyRows(s,item.body,64,285,1150,29,70);await eq(s,item,'formula',504,90);break;
 case 'proposal':
   item.body.forEach((b,i)=>{text(s,String(i+1).padStart(2,'0'),64,208+i*112,80,78,44,C.teal,true);text(s,b,172,209+i*112,1032,84,32);});break;
 case 'closing':
   line(s,64,213,7,317,C.teal);bodyRows(s,item.body,102,211,1090,33,109);break;
 default:bodyRows(s,item.body);
 }
 text(s,item.footer,64,610,1152,44,22,C.teal,true);
 line(s,64,667,1152,1);
 text(s,'Nguồn: '+item.refs.join('; '),64,676,1098,26,13,C.muted);
 text(s,String(item.number).padStart(2,'0'),1175,674,42,30,18,C.muted,false,'right');
 const fullRefs=item.refs.map(ref=>{const k=ref.split(' ')[0];return ref+' — '+(sources[k]?.title??'')+' — '+path.join(ROOT,sources[k]?.path??'');});
 s.speakerNotes.text=item.notes+'\n\nCăn cứ kiểm tra\n'+fullRefs.join('\n');
}
const candidate=path.join(BUILD,'candidate.pptx');await(await PresentationFile.exportPptx(pres)).save(candidate);
await fs.mkdir(path.join(BUILD,'previews'),{recursive:true});
for(let i=0;i<pres.slides.items.length;i++){const png=await pres.export({slide:pres.slides.items[i],format:'png',scale:1});await fs.writeFile(path.join(BUILD,'previews',`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));console.log('Rendered slide',i+1);}
const finalPath=path.join(OUT,process.env.DECK_NAME??'BAO_CAO_TIEN_DO_17_10_2026.pptx');
const result=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath,pythonExecutable:path.join(R,'python/python.exe'),integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],explicitTotalSlideCount:40,requiredNativeTableOwnerSlides:tables,requiredNativeChartOwnerSlides:charts,materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[FONT]},verifyArtifactToolImport:true,receiptPath:path.join(ROOT,'.report_validation_20261017','validation.json')});
console.log(JSON.stringify({finalPath,slides:40,result}));
