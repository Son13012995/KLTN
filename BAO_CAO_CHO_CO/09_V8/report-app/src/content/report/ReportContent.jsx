import React from "react";
import { DataComponent, ReportSection, RichNarrative, useDataApp } from "../../data-app-public.jsx";
import narrative from "./narrative.json";

const labels={current_region:"Giữ vùng hiện tại",global_prior:"Phân phối vùng phổ biến",markov_duration:"Markov + thời gian lưu",v7_frozen:"V7 cố định",v7_refit:"V7 học lại",pca_kmeans:"PCA + k-means",online_lda:"Online LDA",gamma_gwr:"Gamma-GWR",v8_frozen:"V8 cố định",decoder_only:"Chỉ cập nhật bộ giải mã",v8_no_split:"V8 không tách",v8_no_guard:"V8 bỏ kiểm tra bảo toàn",v8_shuffle:"V8 xáo thứ tự",v8:"V8 đầy đủ"};
const f=(v,n=5)=>v==null?"Chưa có":Number(v).toFixed(n);
export function ReportContent(){
  const {snapshot,visible,appTitle,canEdit,mode,setAppTitle}=useDataApp();
  const done=Boolean(snapshot.queries.results);
  const query=done?"results":"development",rows=snapshot.queries[query].rows;
  return <article className="report-content v8-report" aria-label="Báo cáo nghiên cứu V8">
    <header className="report-hero"><h1 data-data-app-title contentEditable={canEdit&&mode==="edit"} suppressContentEditableWarning
      onBlur={canEdit&&mode==="edit"?e=>setAppTitle(e.currentTarget.textContent.trim()||appTitle):undefined}>{appTitle}</h1></header>
    {visible("report-summary")&&<ReportSection id="report-summary" title="Kết luận thực nghiệm" queryId={query} sourceRows={rows} showHeading={false}>
      <RichNarrative id="report-summary:body" value={narrative.summary}/>
    </ReportSection>}
    {visible("results-table")&&<DataComponent id="results-table" title={done?"Dự báo 16 bước: kết quả trên các ngày 07, 08 và 11/04":"Lựa chọn đối chứng trên ngày 06/04"} kind="table" queryId={query} sourceRows={rows} displayRows={rows}>
      <div className="v8-table-wrap"><table data-reviewed-rows="true"><thead><tr><th>Phương pháp</th><th>Brier ↓</th>{done&&<><th>Khoảng 95%</th><th>Quên ↓</th><th>Tách được duyệt¹</th></>}</tr></thead><tbody>
        {rows.map(r=><tr key={r.method} className={r.method==="v8"?"v8-highlight":""}><td>{labels[r.method]||r.method}</td><td>{f(r.brier)}</td>{done&&<><td>{r.brier_ci95.map(x=>f(x,4)).join("–")}</td><td>{f(r.forgetting)}</td><td>{r.accepted_splits_per_seed.join(" / ")}</td></>}</tr>)}
      </tbody></table></div>
    </DataComponent>}
    <RichNarrative id="results:definition" value={done?"Brier càng thấp càng tốt. Khoảng 95% lấy mẫu lại theo lượt ghi hình, sau khi trung bình năm seed trong từng lượt. Quên = lỗi trên tập kiểm tra cũ sau học trừ trước học. ¹ Số lần theo seed 101 / 102 / 103 / 104 / 105.":"Đây là điểm phát triển dùng chọn đối chứng; chưa phải kết quả đánh giá cuối. V7 học lại được chọn trước khi đánh giá các ngày tiếp theo."}/>
    {done&&visible("day-table")&&<DataComponent id="day-table" title="Kết quả từng ngày" kind="table" queryId="days" sourceRows={snapshot.queries.days.rows} displayRows={snapshot.queries.days.rows}>
      <div className="v8-table-wrap"><table data-reviewed-rows="true"><thead><tr><th>Phương pháp</th><th>Ngày</th><th>Brier ↓</th><th>Lượt ghi hình</th></tr></thead><tbody>{snapshot.queries.days.rows.map(r=><tr key={r.method+r.day}><td>{labels[r.method]}</td><td>{r.day}</td><td>{f(r.brier)}</td><td>{r.recordings}</td></tr>)}</tbody></table></div>
    </DataComponent>}
    {narrative.sections.map(section=>visible(section.id)&&<section key={section.id} className="report-section">{section.parts.map((part,index)=>part.kind==="text"?
      <RichNarrative key={index} id={section.id+":text:"+index} value={part.text} sourcePreviews={narrative.sourcePreviews}/>:
      <DataComponent key={part.id} id={part.id} title={part.title} kind="table" queryId={part.queryId} sourceRows={snapshot.queries[part.queryId].rows} displayRows={snapshot.queries[part.queryId].rows}>
        <div className="v8-table-wrap"><table data-reviewed-rows="true"><thead><tr>{part.headers.map((h,i)=><th key={i}>{h}</th>)}</tr></thead><tbody>{snapshot.queries[part.queryId].rows.map((r,j)=><tr key={j}>{part.headers.map((h,i)=><td key={i}>{r[String(i)]}</td>)}</tr>)}</tbody></table></div>
      </DataComponent>)}</section>)}
  </article>;
}
