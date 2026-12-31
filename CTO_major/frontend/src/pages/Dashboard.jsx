import React, { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import axios from "axios";
import PageHeader from "../components/PageHeader";
import { useAuth } from "../context/AuthContext";
import { useWorkspace } from "../context/WorkspaceContext";
import API_BASE_URL from "../config";
const typeName = { srs_analysis: "Requirements analysis", repository_analysis: "Repository inspection", simulation: "What-if simulation", cto_chat: "CTO conversation" };
const shortcuts = [
  { title: "Start a project", detail: "Turn an SRS or written idea into validated requirements, technology choices and an implementation plan.", to: "/new-project", icon: "＋" },
  { title: "Inspect a codebase", detail: "Upload a ZIP or folder to map its stack, architecture, code quality and improvement areas.", to: "/repository", icon: "⌘" },
  { title: "Review project assessment", detail: "Check feasibility, delivery risks and estimated development and operating costs.", to: "/assessment", icon: "✓" },
];
const when = (value) => value ? new Date(value).toLocaleString() : "Recently";

export default function Dashboard() {
  const { user } = useAuth();
  const { analysis, repository, simulation } = useWorkspace();
  const [history, setHistory] = useState([]);
  const [historyError, setHistoryError] = useState("");
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    let active = true;
    axios.get(`${API_BASE_URL}/api/cto/history`).then((response) => { if (active) setHistory(response.data.items || []); })
      .catch((error) => { if (active) setHistoryError(error.response?.data?.error || "History is temporarily unavailable."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  const counts = useMemo(() => ({
    srs: history.filter((item) => item.type === "srs_analysis").length,
    repos: history.filter((item) => item.type === "repository_analysis").length,
    sims: history.filter((item) => item.type === "simulation").length,
    chats: history.filter((item) => item.type === "cto_chat").length,
  }), [history]);
  const activeProject = analysis?.requirements?.project_name || repository?.project_name || history[0]?.project_name || "No project selected";
  const topTech = analysis?.technology_rankings?.rankings?.[0];
  const validationScore = analysis?.validation_result?.quality_score;
  const repoHealth = repository?.repository_health_report?.overall_health_score;
  const taskCount = analysis?.project_plan?.project_tasks?.length;
  const recent = history.slice(0, 6);
  const totalActivities = history.length;

  return <div className="space-y-6">
    <PageHeader title={`Good to see you, ${user?.name?.split(" ")[0] || "there"}.`} description="Your Virtual CTO command center — review engineering intelligence, continue previous work and make the next project decision." />
    <section className="overflow-hidden rounded-3xl bg-slate-950 p-6 text-white shadow-sm sm:p-8"><div className="grid gap-6 lg:grid-cols-[1.35fr_0.85fr] lg:items-end"><div><p className="text-[10px] font-bold uppercase tracking-[0.2em] text-violet-300">Engineering intelligence workspace</p><h2 className="mt-3 max-w-2xl text-2xl font-extrabold leading-tight sm:text-3xl">From project idea to confident engineering decisions.</h2><p className="mt-3 max-w-xl text-sm leading-6 text-slate-300">Validate requirements, evaluate technology options, inspect existing code and test delivery scenarios. Your completed work is saved in History.</p><div className="mt-5 flex flex-wrap gap-2"><Link to="/new-project" className="rounded-xl bg-violet-500 px-4 py-3 text-xs font-bold text-white hover:bg-violet-400">Start new analysis →</Link><Link to="/history" className="rounded-xl border border-white/20 px-4 py-3 text-xs font-semibold text-slate-200 hover:bg-white/10">Browse all history</Link></div></div><div className="rounded-2xl border border-white/10 bg-white/[0.06] p-5"><p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Latest project focus</p><p className="mt-2 truncate text-lg font-extrabold">{activeProject}</p><div className="mt-4 grid grid-cols-2 gap-4"><div><p className="text-[10px] text-slate-400">Top technology</p><p className="mt-1 text-sm font-bold text-white">{topTech?.tech || "Not evaluated"}</p></div><div><p className="text-[10px] text-slate-400">Planned tasks</p><p className="mt-1 text-sm font-bold text-white">{taskCount ?? "—"}</p></div></div><div className="mt-4 border-t border-white/10 pt-3"><p className="text-[10px] text-slate-400">Current quality indicators</p><div className="mt-2 flex flex-wrap gap-2"><span className="rounded-lg bg-white/10 px-2.5 py-1.5 text-[10px] font-semibold">SRS {validationScore != null ? `${validationScore}/100` : "Not loaded"}</span><span className="rounded-lg bg-white/10 px-2.5 py-1.5 text-[10px] font-semibold">Repository {repoHealth != null ? `${repoHealth}/100` : "Not loaded"}</span></div></div></div></div></section>

    <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{[["SRS analyses", counts.srs, "Requirement reports"], ["Repository reviews", counts.repos, "Codebases inspected"], ["What-if scenarios", counts.sims, "Delivery decisions tested"], ["CTO conversations", counts.chats, "Saved chat threads"]].map(([label,value,hint])=><div key={label} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm"><div className="flex items-center justify-between"><p className="text-xs font-semibold text-slate-500">{label}</p><span className="h-2 w-2 rounded-full bg-violet-400" /></div><p className="mt-2 text-2xl font-extrabold tracking-tight text-slate-900">{loading ? "…" : value}</p><p className="mt-1 text-[10px] text-slate-400">{hint}</p></div>)}</section>

    <section><div className="mb-3"><h2 className="text-base font-extrabold text-slate-900">Choose your next action</h2><p className="mt-1 text-xs text-slate-500">Start a new workflow without losing your previous project history.</p></div><div className="grid gap-3 lg:grid-cols-3">{shortcuts.map((item)=><Link key={item.to} to={item.to} className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-violet-300 hover:shadow-md"><span className="grid h-10 w-10 place-items-center rounded-xl bg-violet-50 text-lg font-bold text-violet-700">{item.icon}</span><h3 className="mt-4 text-sm font-bold text-slate-900">{item.title}</h3><p className="mt-2 min-h-12 text-xs leading-5 text-slate-500">{item.detail}</p><p className="mt-4 text-xs font-bold text-violet-700">Open workspace <span className="transition group-hover:translate-x-1">→</span></p></Link>)}</div></section>

    <section className="grid gap-4 xl:grid-cols-[1.25fr_0.75fr]"><div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div className="flex items-center justify-between gap-3"><div><h2 className="text-sm font-extrabold text-slate-900">Recent activity</h2><p className="mt-1 text-xs text-slate-500">The latest work saved to your account.</p></div><Link to="/history" className="text-xs font-bold text-violet-700 hover:text-violet-900">View full history →</Link></div>{historyError && <p className="mt-4 text-xs text-rose-600">{historyError}</p>}{loading ? <p className="mt-6 text-xs text-slate-400">Loading saved activity…</p> : recent.length ? <div className="mt-4 divide-y divide-slate-100">{recent.map((item)=><Link key={item.id} to="/history" className="flex items-center justify-between gap-3 py-3 transition hover:bg-slate-50"><div className="min-w-0"><p className="truncate text-xs font-bold text-slate-800">{item.title || typeName[item.type]}</p><p className="mt-1 truncate text-[11px] text-slate-500">{item.project_name} · {typeName[item.type] || item.type}</p></div><div className="shrink-0 text-right"><p className="text-[10px] text-slate-400">{when(item.created_at)}</p><p className="mt-1 text-[10px] font-bold text-violet-700">Open history →</p></div></Link>)}</div> : <div className="mt-5 rounded-xl bg-slate-50 p-5 text-center"><p className="text-xs font-semibold text-slate-700">Your workspace is ready</p><p className="mt-1 text-[11px] text-slate-500">Your first completed analysis or CTO conversation will appear here.</p></div>}</div>
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div><h2 className="text-sm font-extrabold text-slate-900">Current session</h2><p className="mt-1 text-xs text-slate-500">Results currently loaded in this workspace.</p></div><div className="mt-4 space-y-3">{[["Requirements intelligence",analysis,"/requirements"],["Repository report",repository,"/repository"],["Project assessment",analysis?.project_assessment,"/assessment"], ["Latest simulation",simulation,"/simulator"]].map(([label,data,to])=><div key={label} className="flex items-center justify-between gap-2 border-b border-slate-100 pb-3 last:border-0"><div><p className="text-xs font-semibold text-slate-700">{label}</p><p className="mt-0.5 text-[10px] text-slate-400">{data ? "Ready to review" : "Not loaded in this session"}</p></div>{data ? <Link to={to} className="text-[10px] font-bold text-violet-700">Open →</Link> : <span className="rounded-full bg-slate-100 px-2.5 py-1 text-[10px] font-bold text-slate-500">—</span>}</div>)}</div><div className="mt-3 rounded-xl bg-violet-50 p-3"><p className="text-xs font-bold text-violet-900">{loading ? "Loading history…" : `${totalActivities} saved activities`}</p><p className="mt-1 text-[10px] leading-5 text-violet-800">Your previous work remains available from History even after refreshing or signing in again.</p><Link to="/history" className="mt-2 inline-flex text-[10px] font-extrabold text-violet-800">Restore previous work →</Link></div></div>
    </section>
  </div>;
}
