import React from "react";
import { DataComponent, RichNarrative, SortableItem, SortableRegion, useDataApp } from "../../data-app-public.jsx";
import narrative from "./narrative.json";

const sectionOrder = narrative.sections.map((part) => part.id);

export function ReportContent() {
  const { snapshot, visible, appTitle, canEdit, mode, setAppTitle } = useDataApp();
  return <article className="report-content history-report" aria-label="Kết quả nghiên cứu tiếp nối V8">
    <header className="report-hero">
      <h1 data-data-app-title contentEditable={canEdit && mode === "edit"} suppressContentEditableWarning
        onBlur={canEdit && mode === "edit" ? (event) => setAppTitle(event.currentTarget.textContent.trim() || appTitle) : undefined}
        onKeyDown={canEdit && mode === "edit" ? (event) => {
          if (event.key === "Enter") { event.preventDefault(); event.currentTarget.blur(); }
        } : undefined}>{appTitle}</h1>
    </header>
    <SortableRegion id="followup:sections" label="Các phần của báo cáo" variant="stack"
      authoredOrder={sectionOrder} className="report-sortable-sections">
      {narrative.sections.map((part) => visible(part.id) && <SortableItem key={part.id}
        id={part.id} label={part.title || part.id} kind={part.kind === "text" ? "narrative" : "table"}>
        {part.kind === "text" ? <section className="report-section">
          <RichNarrative id={part.id + ":body"} value={part.text} sourcePreviews={narrative.sourcePreviews} />
        </section> : <DataComponent id={part.id} title={part.title} kind="table" queryId={part.queryId}
          sourceRows={snapshot.queries[part.queryId].rows} displayRows={snapshot.queries[part.queryId].rows}>
          <div className="history-table-scroll" tabIndex={0} aria-label={part.title}>
            <table data-reviewed-rows="true" className={part.headers[0] === "Mục tiêu" ? "target-table" : ""}>
              <thead><tr>{part.headers.map((header, index) => <th key={header} scope="col"
                className={part.numericColumns.includes(index) ? "quantitative" : ""}>{header}</th>)}</tr></thead>
              <tbody>{snapshot.queries[part.queryId].rows.map((row, rowIndex) => <tr key={rowIndex}>
                {part.headers.map((header, index) => <td key={header}
                  className={part.numericColumns.includes(index) ? "quantitative" : ""}>{row[header]}</td>)}
              </tr>)}</tbody>
            </table>
          </div>
        </DataComponent>}
      </SortableItem>)}
    </SortableRegion>
  </article>;
}
