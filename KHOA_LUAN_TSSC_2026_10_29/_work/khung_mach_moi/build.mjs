import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {FileBlob,PresentationFile} from 'file:///C:/Users/S/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const dir=path.dirname(fileURLToPath(import.meta.url));
const ref='C:/Users/S/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-operating-review/assets/reference.pptx';
const rows=JSON.parse((await fs.readFile(path.join(dir,'slides.json'),'utf8')).replace(/^\uFEFF/,''));
const deck=await PresentationFile.importPptx(await FileBlob.load(ref));
const original=deck.slides.items.slice(); 
const ink='#192D40', accent='#335E7C', subtle='#466174', medium='Helvetica Neue Medium', normal='Helvetica Neue';
function write(sh,value,size,color=ink,bold=false,frame=null){
  if(frame)sh.position={left:frame[0],top:frame[1],width:frame[2],height:frame[3]};
  sh.text=value;
  sh.text.style={fontSize:size,typeface:bold?medium:normal,color,bold,alignment:'left',verticalAlignment:'top',insets:0,wrap:'square',autoFit:'none'};
}
function field(sl,name,value,frame,size,color=ink,bold=false){
 const sh=sl.shapes.add({geometry:'textbox',name,position:{left:frame[0],top:frame[1],width:frame[2],height:frame[3]},fill:'none',line:{fill:'none',width:0}});
 write(sh,value,size,color,bold);return sh;
}
function t(sl,ids,id,text,size,color,bold,frame){const sh=sl.shapes.items[ids.indexOf(String(id))];if(!sh)throw Error(id);write(sh,text,size,color,bold,frame);}
const {milestones,cardGroups}=JSON.parse(await fs.readFile(path.join(dir,'layouts.json'),'utf8'));
const slideRefs=[];
for (const r of rows) {
 const proto = r.n===1?1:r.n===2?2:r.n===rows.length?31:milestones[r.n]?20:cardGroups[r.n]?12:([3,10,16,18,22,36,40,44,46].includes(r.n)?15:3);
 const src=original[proto-1], ids=src.shapes.items.map(x=>x.id), sl=src.duplicate();sl.moveTo(deck.slides.items.length-1);slideRefs.push(proto);
 const put=(...a)=>t(sl,ids,...a);
 const clock=Math.floor(r.seconds/60)+':'+String(r.seconds%60).padStart(2,'0');
 const source=(r.source.includes('.py')?'Đối chiếu  ·  ':'Pre_final.docx  ·  ')+r.source;
 sl.background.fill=(proto===1||proto===31)?'#E9F1F8':'#FFFFFF';
 if(proto===1){
   put(4,r.title,67,ink,false,[40,192,1180,270]);
   put(7,'Khóa luận tốt nghiệp',23,accent,false);
   put(3,'Khung báo cáo',23,accent,false);
   put(5,'Báo cáo với giảng viên hướng dẫn',23,subtle,false,[41,544,480,90]);
   put(2,'',18,subtle,false);
 }else if(proto===2){
   put(3,r.title,51,ink,false);
   put(5,'Mở đầu',24,accent,false);
   put(6,String(r.n),14,subtle,false);
   const table=sl.tables.items[0];
   const agenda=[['01','Bài toán và mục tiêu','03–10'],['02','Các nghiên cứu liên quan','11–23'],['03','Phương pháp và mã nguồn','24–35'],['04','Thực nghiệm và đánh giá','36–45'],['05','Kết luận và trao đổi','46–48']];
   // The source design has a two-column native table. One row doubles as closing pace cue.
   const items=agenda.map(([a,b,c])=>[a,b+'  ·  '+c]);
   items.push(['','']);
   for(let i=0;i<6;i++)for(let j=0;j<2;j++) table.cells.set(i,j,items[i][j]);
   field(sl,'Mục đích',r.guide,[685,215,535,365],26);
   field(sl,'Đối chiếu',source,[42,640,1120,47],17,subtle);
 }else if(proto===20 || proto===12){
   const timeline=proto===20, rows=(timeline?milestones:cardGroups)[r.n];
   put(timeline?11:8,r.title,r.title.length>62?34:r.title.length>49?39:44,ink,false,[41,36,1200,80]);
   field(sl,'Chương',r.section,[42,111,1160,40],22,subtle);
   if(timeline){
     field(sl,'Nội dung',r.guide,[41,165,1188,125],25,ink);
     const line=sl.shapes.items.find(x=>x.name.includes('2259'));if(line)line.position={left:35,top:354,width:1204,height:0};
     for (let i=0;i<3;i++){
       put([9,13,14][i],rows[i][0],24,accent,true,[41+412*i,294,377,54]);
       put([16,17,18][i],rows[i][1],26,ink,false,[41+412*i,395,355,152]);
     }
     put(8,String(r.n),14,subtle,false);
   }else{
     put(2,r.guide,25,ink,false,[42,154,1195,130]);
     for(let i=0;i<3;i++){
       const xx=41+411*i;
       const shape=sl.shapes.items[ids.indexOf(String(5+i))];
       shape.position={left:xx,top:300,width:376,height:270};shape.fill='#F0F5F8';
       put(9+i,rows[i][1],26,ink,false,[xx+28,401,320,146]);
       field(sl,'Tiêu đề '+(i+1),rows[i][0],[xx+28,331,325,56],27,accent,true);
     }
     put(12,String(r.n),14,subtle,false);
   }
   field(sl,'Nguồn và thời lượng',source+'     ·     '+clock,[41,628,1155,62],18,subtle);
 }else if(proto===31){
   put(4,r.title,66,ink,false,[40,153,1195,120]);
   put(5,'Trao đổi dựa trên slide 5, 16, 40 và 45',23,accent,false,[41,558,1150,58]);
   put(6,r.section,23,accent,false);
   field(sl,'Trao đổi',r.guide,[41,331,1135,164],31);
   field(sl,'Đối chiếu',source,[42,642,1180,45],17,subtle);
 }else {
   put(533,r.title,r.title.length>62?34:r.title.length>49?39:44,ink,false,[41,36,1197,102]);
   if(proto===3){
    put(8,'NỘI DUNG CẦN TRIỂN KHAI',17,accent,true);
    put(10,'HÌNH THỨC MINH HỌA',17,accent,true);
    put(534,r.guide,27,ink,false,[41,249,572,327]);
    put(9,r.visual.split(' Nếu cần nhắc')[0],26,ink,false,[657,249,580,327]);
    put(5,String(r.n),14,subtle,false);
    field(sl,'Chương',r.section,[42,105,1150,48],22,subtle);
   }else{
    put(6,r.section,22,subtle,false,[42,109,1185,50]);
    put(534,r.guide,27,ink,false,[41,247,572,304]);
    put(3,r.visual.split(' Nếu cần nhắc')[0],26,ink,false,[658,247,580,304]);
    put(7,String(r.n),14,subtle,false);
    field(sl,'Nội dung','NỘI DUNG CẦN TRIỂN KHAI',[41,188,575,36],17,accent,true);
    field(sl,'Minh họa','HÌNH THỨC MINH HỌA',[658,188,580,36],17,accent,true);
   }
   field(sl,'Nguồn và thời lượng',source+'     ·     '+clock,[41,628,1155,62],18,subtle);
 }
 sl.speakerNotes.text=[r.section+' · '+clock,r.guide,r.visual,'Căn cứ: Pre_final.docx · '+r.source].join('\n');
}
for(const sl of original)sl.delete();
if(deck.slides.items.length!==rows.length)throw Error('slide count');
await fs.writeFile(path.join(dir,'references.json'),JSON.stringify(slideRefs));
console.log('Exporting',deck.slides.items.length);
await (await PresentationFile.exportPptx(deck)).save(path.join(dir,'../../Trinh_chieu/Khung_bao_cao_48_slide.pptx'));
console.log('Done');
