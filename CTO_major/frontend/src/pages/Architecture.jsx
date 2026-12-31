import React from "react";
import PageHeader from "../components/PageHeader";
import DiagramDashboard from "../components/DiagramDashboard";
import DiagramViewer from "../components/DiagramViewer";
import { useWorkspace } from "../context/WorkspaceContext";

export default function Architecture() {
  const { analysis, repository } = useWorkspace();
  const repoDiagrams = repository?.diagrams;
  return <>
    <PageHeader title="Architecture & diagrams" description="Explore diagrams generated from either your SRS or the actual source code and imports in an uploaded repository. Export each diagram as PNG or JPG." />
    {repoDiagrams && <section className="mb-6 rounded-3xl border border-slate-200 bg-white p-5 sm:p-6"><div className="mb-4"><p className="text-[10px] font-bold uppercase tracking-[0.16em] text-emerald-600">Existing project</p><h2 className="mt-1 text-base font-bold text-slate-900">Diagrams from uploaded repository</h2><p className="mt-1 text-xs text-slate-500">Based on detected technologies, source modules and resolvable internal imports.</p></div><div className="space-y-5">{[{title:"Detected system architecture",chart:repoDiagrams.system_architecture},{title:"Module dependency diagram",chart:repoDiagrams.module_dependency_diagram},{title:"Technology stack map",chart:repoDiagrams.technology_stack_diagram}].map((item) => <section key={item.title}><h3 className="mb-2 text-sm font-semibold text-slate-800">{item.title}</h3>{item.chart ? <DiagramViewer chart={item.chart} title={item.title} /> : <p className="text-xs text-slate-500">Not enough repository evidence to generate this diagram.</p>}</section>)}</div></section>}
    {analysis ? <section className="space-y-3"><h2 className="text-base font-bold text-slate-900">New-project diagrams from SRS</h2><DiagramDashboard diagrams={analysis.diagrams} /></section> : !repoDiagrams && <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-8 text-center"><p className="font-semibold text-slate-700">No diagrams generated yet</p><p className="mt-2 text-sm text-slate-500">Upload an existing project ZIP or analyse an SRS to generate project-specific diagrams.</p></div>}
  </>;
}
