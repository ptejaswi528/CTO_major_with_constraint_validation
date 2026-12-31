import React from "react";
import PageHeader from "../components/PageHeader";
import { useWorkspace } from "../context/WorkspaceContext";
export default function Planning() {
  const { analysis } = useWorkspace();
  const plan = analysis?.project_plan || {};
  const phases = plan.development_phases || [];
  const tasks = plan.project_tasks || [];
  return <><PageHeader title="Project planning" description="Review the delivery phases, tasks, estimates and implementation sequence proposed by your Virtual CTO." />
    {!analysis ? <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">Run a new-project analysis to generate your project plan.</div> : <><section className="rounded-3xl border border-slate-200 bg-white p-5"><h2 className="font-bold">Development phases</h2><div className="mt-4 grid gap-3 md:grid-cols-2">{phases.map((phase,i) => <article key={phase.phase || phase.name || i} className="rounded-2xl bg-slate-50 p-4"><p className="text-xs font-bold text-violet-700">PHASE {i+1}</p><h3 className="mt-1 text-sm font-bold text-slate-900">{phase.phase || phase.name || `Phase ${i+1}`}</h3><p className="mt-2 text-xs text-slate-500">{phase.duration_days ? `${phase.duration_days} days` : phase.duration || "Duration not specified"}</p><p className="mt-2 text-sm leading-5 text-slate-600">{phase.description || phase.objective || ""}</p></article>)}</div></section><section className="mt-4 rounded-3xl border border-slate-200 bg-white p-5"><h2 className="font-bold">Project tasks ({tasks.length})</h2><div className="mt-3 space-y-2">{tasks.map((task,i) => <article key={task.id || i} className="flex flex-wrap items-start justify-between gap-2 rounded-xl border border-slate-100 p-3"><div><p className="text-sm font-semibold text-slate-800">{task.title || task.task || task.description || `Task ${i+1}`}</p>{task.description && task.title && <p className="mt-1 text-xs text-slate-500">{task.description}</p>}</div><span className="text-xs text-slate-500">{task.duration_days ? `${task.duration_days} days` : task.estimated_days ? `${task.estimated_days} days` : task.assignee || ""}</span></article>)}</div></section></>}
  </>;
}
