import React, { useRef, useState } from "react";
import axios from "axios";
import PageHeader from "../components/PageHeader";
import DiagramViewer from "../components/DiagramViewer";
import { useWorkspace } from "../context/WorkspaceContext";
import API_BASE_URL from "../config";
const severityStyles = {
  Critical: "bg-rose-100 text-rose-800",
  High: "bg-orange-100 text-orange-800",
  Medium: "bg-amber-100 text-amber-800",
  Low: "bg-sky-100 text-sky-800",
};

function Metric({ label, value, note }) {
  return <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
    <p className="text-xs font-medium text-slate-500">{label}</p>
    <p className="mt-2 text-2xl font-extrabold tracking-tight text-slate-900">{value}</p>
    {note && <p className="mt-1 text-[11px] text-slate-400">{note}</p>}
  </div>;
}

export default function Repository() {
  const inputRef = useRef(null);
  const folderInputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [folderFiles, setFolderFiles] = useState([]);
  const [folderName, setFolderName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const { repository, setRepository } = useWorkspace();

  const inspect = async () => {
    if (!file && !folderFiles.length) { setError("Choose a project ZIP or select a project folder first."); return; }
    const form = new FormData();
    if (file) form.append("file", file);
    folderFiles.forEach((item) => form.append("files", item, item.webkitRelativePath || item.name));
    setLoading(true); setError(""); setRepository(null);
    try {
      const response = await axios.post(`${API_BASE_URL}/api/project/inspect`, form, {
        headers: { "Content-Type": "multipart/form-data" },
        timeout: 300000,
      });
      setRepository(response.data.project_analysis);
    } catch (e) {
      setError(e.response?.data?.error || e.response?.data?.details || "Repository inspection failed. Check that the backend is running and try again.");
    } finally { setLoading(false); }
  };

  const tech = repository?.technology_analysis || {};
  const source = repository?.source_analysis || {};
  const health = repository?.repository_health_report || {};
  const aiReview = repository?.ai_code_analysis || {};
  const summary = health.repository_summary || {};
  const findings = health.findings || [];
  const recommendations = health.recommendations || [];
  const diagrams = repository?.diagrams || {};
  const score = health.overall_health_score;

  return <>
    <PageHeader title="Analyse an existing project" description="Upload your codebase. Your Virtual CTO will inspect its structure, identify the technologies, review sampled source code, report risks and generate diagrams from the detected modules." />

    <section className="rounded-3xl border border-violet-200 bg-gradient-to-br from-white to-violet-50/70 p-5 shadow-sm sm:p-7">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div><div className="flex items-center gap-2"><span className="grid h-9 w-9 place-items-center rounded-xl bg-violet-100 text-lg text-violet-700">↑</span><h2 className="text-base font-bold text-slate-900">Upload your project</h2></div>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">Upload a ZIP or select the project folder directly. You do not need to write an SRS first. The analysis is based on the actual files and imports detected inside the ZIP.</p>
        </div>
        <span className="rounded-full border border-violet-200 bg-white px-3 py-1.5 text-[11px] font-semibold text-violet-700">ZIP or folder · 50 MB request limit</span>
      </div>
      <input ref={inputRef} type="file" accept=".zip,application/zip" className="hidden" onChange={(e) => { setFile(e.target.files?.[0] || null); setFolderFiles([]); setFolderName(""); }} />
      <input ref={folderInputRef} type="file" webkitdirectory="" directory="" multiple className="hidden" onChange={(e) => { const chosen = Array.from(e.target.files || []); setFolderFiles(chosen); setFolderName(chosen[0]?.webkitRelativePath?.split("/")[0] || "Selected folder"); setFile(null); }} />
      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        <button type="button" onClick={() => inputRef.current?.click()} onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); const dropped = e.dataTransfer.files?.[0]; if (dropped) { setFile(dropped); setFolderFiles([]); setFolderName(""); } }} className="flex min-h-32 flex-col items-center justify-center rounded-2xl border-2 border-dashed border-violet-300 bg-white px-4 py-5 text-center transition hover:border-violet-500 hover:bg-violet-50/40">
          <span className="text-2xl">📦</span><span className="mt-2 text-sm font-bold text-slate-800">{file ? file.name : "Choose project ZIP"}</span><span className="mt-1 text-xs text-slate-500">Browse or drop a .zip file</span>
        </button>
        <button type="button" onClick={() => folderInputRef.current?.click()} className="flex min-h-32 flex-col items-center justify-center rounded-2xl border-2 border-dashed border-indigo-300 bg-white px-4 py-5 text-center transition hover:border-indigo-500 hover:bg-indigo-50/40">
          <span className="text-2xl">📁</span><span className="mt-2 text-sm font-bold text-slate-800">{folderFiles.length ? `${folderName} · ${folderFiles.length} files` : "Choose project folder"}</span><span className="mt-1 text-xs text-slate-500">Select the folder directly from your computer</span>
        </button>
      </div>
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
        <p className="max-w-xl text-[11px] leading-5 text-slate-500">Tip: Include source code and dependency files. Exclude node_modules, virtual environments, build folders and secrets such as .env.</p>
        <button onClick={inspect} disabled={loading || (!file && !folderFiles.length)} className="rounded-xl bg-violet-600 px-5 py-3 text-xs font-bold text-white shadow-sm transition hover:bg-violet-700 disabled:cursor-not-allowed disabled:opacity-50">{loading ? "Analysing project…" : "Analyse existing project →"}</button>
      </div>
      {loading && <div className="mt-4 rounded-xl bg-violet-100 p-3 text-xs text-violet-800">Scanning files, mapping dependencies and reviewing source code. Larger projects may take a little longer.</div>}
      {error && <p className="mt-3 rounded-xl bg-rose-50 p-3 text-sm text-rose-700">{error}</p>}
    </section>

    {repository && <section className="mt-6 space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-2"><div><p className="text-[11px] font-bold uppercase tracking-[0.16em] text-emerald-600">Analysis complete</p><h2 className="mt-1 text-xl font-extrabold text-slate-900">Your project report</h2><p className="mt-1 text-xs text-slate-500">A readable summary of the uploaded codebase, not just the raw API response.</p></div><button onClick={() => { setRepository(null); setFile(null); setFolderFiles([]); setFolderName(""); }} className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50">Analyse another project</button></div>

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Files detected" value={repository.total_files ?? "—"} note={`${summary.total_lines ?? source.total_lines ?? 0} source lines`} />
        <Metric label="Production files" value={summary.production_files ?? source.production_file_count ?? "—"} note={`${summary.test_files ?? source.test_file_count ?? 0} test files`} />
        <Metric label="Dependencies mapped" value={tech.dependencies?.length ?? "—"} note={`${summary.dependency_edges ?? source.module_dependencies?.length ?? 0} internal links`} />
        <Metric label="Project health" value={score != null ? `${score}/100` : "Review"} note="Preliminary heuristic score" />
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <section className="rounded-3xl border border-slate-200 bg-white p-5"><h3 className="font-bold text-slate-900">Detected technology stack</h3><div className="mt-3 flex flex-wrap gap-2">{(tech.detected_technologies || []).map((item) => <span key={item} className="rounded-full bg-violet-50 px-3 py-1.5 text-xs font-semibold text-violet-700">{item}</span>)}{!tech.detected_technologies?.length && <span className="text-xs text-slate-400">No named frameworks detected from manifests.</span>}</div><div className="mt-5"><h4 className="text-xs font-bold text-slate-700">Languages found</h4><div className="mt-2 space-y-2">{Object.entries(tech.programming_languages || {}).map(([name, count]) => <div key={name} className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2 text-xs"><span className="font-medium text-slate-700">{name}</span><span className="font-bold text-slate-900">{count} files</span></div>)}</div></div><p className="mt-4 text-[11px] text-slate-400">Dependency manifests: {(tech.dependency_manifests || []).join(", ") || "Not detected"}</p></section>
        <section className="rounded-3xl border border-slate-200 bg-white p-5"><div className="flex items-center justify-between"><h3 className="font-bold text-slate-900">Quality indicators</h3>{score != null && <span className="rounded-full bg-violet-50 px-3 py-1 text-xs font-bold text-violet-700">{score}/100</span>}</div><div className="mt-3 space-y-3">{Object.entries(health.health_scores || {}).map(([key, value]) => <div key={key}><div className="mb-1 flex justify-between text-xs"><span className="capitalize text-slate-600">{key.replaceAll("_", " ")}</span><strong className="text-slate-800">{value}/100</strong></div><div className="h-2 overflow-hidden rounded-full bg-slate-100"><div className="h-full rounded-full bg-violet-500" style={{ width: `${Math.max(0, Math.min(100, Number(value) || 0))}%` }} /></div></div>)}</div><p className="mt-4 text-[11px] leading-5 text-slate-400">Scores are preliminary indicators, not certified security results or measured test coverage.</p></section>
      </div>

      <section className="rounded-3xl border border-slate-200 bg-white p-5 sm:p-6"><div className="flex flex-wrap items-center justify-between gap-2"><div><h3 className="text-base font-bold text-slate-900">Architecture discovered in your code</h3><p className="mt-1 text-xs text-slate-500">These diagrams are generated from detected frameworks, source files and resolvable imports in this ZIP.</p></div><span className="rounded-full bg-emerald-50 px-3 py-1 text-[10px] font-bold text-emerald-700">PROJECT-SPECIFIC</span></div>
        <div className="mt-4 space-y-5">{[{title:"Detected system architecture",chart:diagrams.system_architecture},{title:"Module dependency diagram",chart:diagrams.module_dependency_diagram},{title:"Technology stack map",chart:diagrams.technology_stack_diagram}].map((item) => <div key={item.title}><h4 className="mb-2 text-sm font-semibold text-slate-800">{item.title}</h4>{item.chart ? <DiagramViewer chart={item.chart} title={item.title} /> : <p className="rounded-xl bg-slate-50 p-3 text-xs text-slate-500">Diagram could not be generated from the available repository evidence.</p>}</div>)}</div>
      </section>

      {aiReview.analysis_status === "completed" && <section className="rounded-3xl border border-slate-200 bg-white p-5 sm:p-6"><h3 className="text-base font-bold text-slate-900">AI CTO code review</h3><p className="mt-2 text-sm leading-6 text-slate-600">{aiReview.summary || "The AI review completed on a sample of the repository source files."}</p><div className="mt-4 grid gap-3 md:grid-cols-2">{[["Code quality", aiReview.code_quality?.assessment, aiReview.code_quality?.strengths], ["Security", aiReview.security?.assessment, aiReview.security?.risks], ["Performance", aiReview.performance?.assessment, aiReview.performance?.concerns], ["Testing", aiReview.testing?.assessment, aiReview.testing?.gaps]].map(([label, assessment, points]) => <article key={label} className="rounded-2xl bg-slate-50 p-4"><h4 className="text-xs font-bold text-slate-800">{label}</h4><p className="mt-2 text-xs leading-5 text-slate-600">{assessment || "No separate assessment returned."}</p>{points?.length > 0 && <ul className="mt-2 list-disc space-y-1 pl-4 text-[11px] leading-5 text-slate-500">{points.slice(0, 4).map((point, i) => <li key={i}>{point}</li>)}</ul>}</article>)}</div><p className="mt-3 text-[10px] leading-5 text-slate-400">Review scope: {aiReview.review_scope || "Selected source files were sampled for AI review; static inventory covers detected files."}</p></section>}

      <section className="rounded-3xl border border-slate-200 bg-white p-5 sm:p-6"><div className="flex items-center justify-between gap-2"><h3 className="text-base font-bold text-slate-900">Issues found</h3><span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-600">{findings.length} findings</span></div>{findings.length ? <div className="mt-4 space-y-3">{findings.map((finding, index) => <article key={`${finding.file}-${finding.issue}-${index}`} className="rounded-2xl border border-slate-100 p-4"><div className="flex flex-wrap items-center gap-2"><span className={`rounded-full px-2.5 py-1 text-[10px] font-bold ${severityStyles[finding.severity] || "bg-slate-100 text-slate-700"}`}>{finding.severity || "Review"}</span><span className="text-[10px] font-semibold text-slate-500">{finding.category}</span><span className="ml-auto text-[10px] text-slate-400">{finding.verification_status === "verified" ? "Evidence verified" : "Needs manual review"}</span></div><h4 className="mt-2 text-sm font-bold text-slate-800">{finding.issue}</h4><p className="mt-1 text-xs text-slate-500">{finding.file}</p>{finding.evidence && <p className="mt-2 text-xs leading-5 text-slate-600">Evidence: {finding.evidence}</p>}{finding.recommendation && <p className="mt-2 rounded-xl bg-violet-50 p-3 text-xs leading-5 text-violet-800"><strong>Suggested fix:</strong> {finding.recommendation}</p>}</article>)}</div> : <p className="mt-3 rounded-xl bg-emerald-50 p-4 text-xs text-emerald-800">No consolidated AI findings were returned. This does not guarantee that the code is free of defects.</p>}</section>

      <section className="rounded-3xl border border-slate-200 bg-white p-5 sm:p-6"><h3 className="text-base font-bold text-slate-900">Recommended improvements</h3>{recommendations.length ? <div className="mt-3 grid gap-3 md:grid-cols-2">{recommendations.map((item, index) => <article key={`${item.title}-${index}`} className="rounded-2xl bg-slate-50 p-4"><span className="text-[10px] font-bold uppercase tracking-wide text-violet-700">{item.priority || "Suggested"} priority</span><h4 className="mt-1 text-sm font-bold text-slate-800">{item.title}</h4><p className="mt-2 text-xs leading-5 text-slate-600">{item.description}</p>{item.affected_files?.length > 0 && <p className="mt-2 text-[10px] text-slate-400">Files: {item.affected_files.join(", ")}</p>}</article>)}</div> : <p className="mt-3 text-xs text-slate-500">No improvement recommendations were returned.</p>}</section>

      <details className="rounded-2xl border border-slate-200 bg-white p-4"><summary className="cursor-pointer text-xs font-bold text-slate-600">Advanced details · file inventory and raw inspection data</summary><div className="mt-3 grid gap-3 md:grid-cols-2"><div><h4 className="mb-2 text-xs font-bold">Production files</h4><div className="max-h-56 overflow-auto rounded-xl bg-slate-50 p-3 text-[11px] text-slate-600">{(source.production_files || []).map((name) => <p key={name}>{name}</p>)}</div></div><div><h4 className="mb-2 text-xs font-bold">Test files</h4><div className="max-h-56 overflow-auto rounded-xl bg-slate-50 p-3 text-[11px] text-slate-600">{(source.test_files || []).map((name) => <p key={name}>{name}</p>)}</div></div></div><pre className="mt-3 max-h-72 overflow-auto whitespace-pre-wrap break-words rounded-xl bg-slate-950 p-3 text-[10px] leading-5 text-slate-200">{JSON.stringify(repository, null, 2)}</pre></details>
    </section>}
  </>;
}
