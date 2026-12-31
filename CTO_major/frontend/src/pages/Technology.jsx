import React from "react";
import { Link } from "react-router-dom";
import PageHeader from "../components/PageHeader";
import { useWorkspace } from "../context/WorkspaceContext";

const criteriaLabels = { performance: "Performance", scalability: "Scalability", security: "Security", development_complexity: "Ease of development", cost: "Cost", integration: "Integration" };
export default function Technology() {
  const { analysis } = useWorkspace();
  const evaluation = analysis?.technology_rankings || {};
  const rankings = evaluation.rankings || [];
  if (!analysis) return <><PageHeader title="Technology advisor" description="Compare options against your project's actual requirements." /><div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center"><p className="font-bold text-slate-800">No technology report loaded</p><p className="mt-2 text-sm text-slate-500">Run a project analysis or reopen one from History.</p><Link to="/new-project" className="mt-4 inline-flex rounded-xl bg-violet-600 px-4 py-3 text-xs font-bold text-white">Start analysis →</Link></div></>;
  return <div className="space-y-5">
    <PageHeader title="Technology decision report" description="Ranked options, weighted criteria and practical trade-offs based on the submitted project requirements." />
    {evaluation.decision_summary && <section className="rounded-2xl border border-violet-100 bg-violet-50 p-5"><p className="text-[10px] font-extrabold uppercase tracking-wider text-violet-700">CTO comparison summary</p><p className="mt-2 text-sm leading-6 text-violet-950">{evaluation.decision_summary}</p></section>}
    <section className="rounded-2xl border border-slate-200 bg-white p-5"><div className="flex items-center justify-between gap-3"><div><h2 className="text-sm font-extrabold text-slate-900">Ranked technology options</h2><p className="mt-1 text-xs text-slate-500">Weighted suitability score · 0–100</p></div><span className="rounded-full bg-slate-100 px-3 py-1 text-[10px] font-bold text-slate-600">{rankings.length} candidates</span></div>
      <div className="mt-4 space-y-4">{rankings.map((item,index)=><article key={item.tech || index} className="rounded-xl border border-slate-100 p-4"><div className="flex flex-wrap items-center gap-3"><span className="grid h-9 w-9 place-items-center rounded-xl bg-violet-50 text-xs font-extrabold text-violet-700">{index+1}</span><div className="min-w-0 flex-1"><h3 className="text-sm font-extrabold text-slate-900">{item.tech || "Technology option"}</h3><p className="mt-0.5 text-[10px] text-slate-400">{index===0 ? "Highest weighted fit" : "Alternative option"}</p></div><span className="text-sm font-extrabold tabular-nums text-violet-700">{Number(item.score || 0).toFixed(1)}/100</span></div>
        <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-100"><div className="h-full rounded-full bg-violet-500" style={{width:`${Math.max(0,Math.min(100,Number(item.score)||0))}%`}} /></div>
        {item.explanation && <p className="mt-3 text-xs leading-6 text-slate-600">{item.explanation}</p>}
        {item.best_fit && <p className="mt-2 rounded-lg bg-slate-50 p-3 text-xs leading-5 text-slate-700"><strong>Best fit:</strong> {item.best_fit}</p>}
        {item.requirement_fit?.length > 0 && <p className="mt-2 text-[10px] text-slate-400">Requirement fit: {item.requirement_fit.join(", ")}</p>}
        <div className="mt-3 grid gap-3 sm:grid-cols-2"><div><p className="text-[10px] font-bold uppercase tracking-wide text-emerald-700">Strengths</p><ul className="mt-2 list-disc space-y-1 pl-4 text-xs leading-5 text-slate-600">{(item.strengths || []).map((x,i)=><li key={i}>{x}</li>)}</ul></div><div><p className="text-[10px] font-bold uppercase tracking-wide text-amber-700">Trade-offs</p><ul className="mt-2 list-disc space-y-1 pl-4 text-xs leading-5 text-slate-600">{(item.tradeoffs || []).map((x,i)=><li key={i}>{x}</li>)}</ul></div></div>
        {item.ratings && <details className="mt-3"><summary className="cursor-pointer text-[11px] font-bold text-slate-500">View criterion-by-criterion scores</summary><div className="mt-3 grid gap-2 sm:grid-cols-2">{Object.entries(item.ratings).map(([key,value])=><div key={key} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2"><span className="text-xs text-slate-600">{criteriaLabels[key] || key.replaceAll("_", " ")}</span><span className="text-xs font-extrabold text-slate-800">{value}/5</span></div>)}</div></details>}
      </article>)}{!rankings.length && <p className="text-xs text-slate-400">No ranked options were returned.</p>}</div>
    </section>
    <section className="rounded-2xl border border-slate-200 bg-white p-5"><h2 className="text-sm font-extrabold text-slate-900">How the score is calculated</h2><p className="mt-2 text-xs leading-5 text-slate-600">Each candidate is rated from 1 to 5 against the weighted criteria. The final score is normalized to 100. Ratings are AI-assisted suitability estimates, not benchmark measurements or guarantees.</p><div className="mt-3 flex flex-wrap gap-2">{(evaluation.criteria || []).map((criterion)=><span key={criterion.name} className="rounded-lg bg-slate-50 px-3 py-2 text-[10px] font-semibold text-slate-600">{criteriaLabels[criterion.name] || criterion.name}: {criterion.weight}%</span>)}</div></section>
  </div>;
}
