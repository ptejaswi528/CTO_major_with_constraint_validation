import React from "react";
import DiagramViewer from "./DiagramViewer";
export default function DiagramDashboard({ diagrams }) {
  if (!diagrams) return <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-6 text-sm text-slate-500">Run project analysis to generate diagrams.</div>;
  const architecture = diagrams.architecture || diagrams;
  const er = diagrams.er_diagram || {};
  const diagramList = [
    { title: "System Architecture", chart: architecture.system_architecture },
    { title: "Component Diagram", chart: architecture.component_diagram },
    { title: "Data Flow Diagram", chart: architecture.data_flow_diagram },
    { title: "Database ER Diagram", chart: er.er_diagram },
  ];
  return <div className="space-y-5">
    <div className="rounded-2xl bg-violet-50 p-4 text-xs leading-5 text-violet-800">These diagrams are generated from the current SRS analysis. Use the PNG or JPG controls on each diagram to export it separately.</div>
    <div className="grid gap-5">{diagramList.map((item) => <section key={item.title} className="rounded-3xl border border-slate-200 bg-white p-4 sm:p-5"><h2 className="mb-3 text-sm font-bold text-slate-900">{item.title}</h2>{item.chart ? <DiagramViewer chart={item.chart} title={item.title} /> : <p className="rounded-xl bg-slate-50 p-4 text-xs text-slate-500">This diagram was not returned by the current analysis.</p>}</section>)}</div>
  </div>;
}
