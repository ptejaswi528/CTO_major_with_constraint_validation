import React, { useRef, useState } from "react";
import axios from "axios";
import PageHeader from "../components/PageHeader";
import { useWorkspace } from "../context/WorkspaceContext";
import API_BASE_URL from "../config";
export default function NewProject() {
  const [text, setText] = useState("");
  const [file, setFile] = useState(null);
  const [budget, setBudget] = useState("");
  const [currency, setCurrency] = useState("INR");
  const [deadlineDays, setDeadlineDays] = useState("");
  const [teamSize, setTeamSize] = useState("2");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [conflicts, setConflicts] = useState([]);
  const [success, setSuccess] = useState("");
  const inputRef = useRef(null);
  const { setAnalysis } = useWorkspace();
  const analyze = async () => {
    if (!text.trim() && !file) { setError("Paste your requirements or select a PDF/DOCX SRS file."); return; }
    setLoading(true); setError(""); setConflicts([]); setSuccess("");
    try {
      let response;
      if (file) {
        const form = new FormData();
        form.append("file", file);
        form.append("budget", budget);
        form.append("currency", currency);
        form.append("deadline_days", deadlineDays);
        form.append("team_size", teamSize);
        response = await axios.post(`${API_BASE_URL}/api/cto/analyze-upload`, form);
      } else response = await axios.post(`${API_BASE_URL}/api/cto/analyze`, {
        srs_text: text, budget, currency, deadline_days: deadlineDays, team_size: teamSize
      });
      if (response.data.execution_status !== "planning_completed") throw new Error("The CTO workflow did not complete successfully.");
      setAnalysis(response.data); setSuccess("Analysis completed. Open Assessment to review feasibility, risks and estimated costs.");
    } catch (e) {
      const data = e.response?.data;
      setError(data?.error || data?.details || e.message || "Analysis failed.");
      setConflicts(data?.constraint_conflicts || []);
    }
    finally { setLoading(false); }
  };
  return <>
    <PageHeader title="New project analysis" description="Provide a software requirements specification. Your Virtual CTO will validate it and generate technology, architecture and delivery recommendations." />
    <section className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
      <h2 className="text-base font-bold text-slate-900">1. Upload an SRS document</h2>
      <p className="mt-1 text-sm text-slate-500">Supported formats: PDF and DOCX.</p>
      <input ref={inputRef} type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" className="hidden" onChange={(e) => { setFile(e.target.files?.[0] || null); setError(""); }} />
      <div className="mt-4 flex flex-wrap items-center gap-3 rounded-2xl border border-dashed border-violet-300 bg-violet-50/50 p-4">
        <button onClick={() => inputRef.current?.click()} className="rounded-xl border border-violet-200 bg-white px-4 py-2.5 text-xs font-bold text-violet-700 hover:bg-violet-50">Choose PDF / DOCX</button>
        <span className="min-w-0 truncate text-xs text-slate-500">{file ? file.name : "No document selected"}</span>
        {file && <button onClick={() => { setFile(null); if (inputRef.current) inputRef.current.value = ""; }} className="text-xs font-semibold text-rose-600">Remove</button>}
      </div>
      <div className="my-6 flex items-center gap-3 text-[10px] font-bold uppercase tracking-widest text-slate-400"><span className="h-px flex-1 bg-slate-200" /> OR PASTE REQUIREMENTS <span className="h-px flex-1 bg-slate-200" /></div>
      <h2 className="text-base font-bold text-slate-900">2. Enter project requirements</h2>
      <textarea value={text} onChange={(e) => { setText(e.target.value); if (e.target.value) setFile(null); }} rows={11} placeholder="Describe your project, users, functional requirements, non-functional requirements, constraints and expected outcomes..." className="mt-3 w-full resize-y rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm leading-6 outline-none focus:border-violet-400 focus:bg-white focus:ring-4 focus:ring-violet-100" />
      <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50 p-4">
        <h2 className="text-sm font-bold text-slate-900">3. Optional project constraints</h2>
        <p className="mt-1 text-xs text-slate-500">These details improve feasibility and cost estimates. Leave budget or deadline blank if not decided.</p>
        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <label className="text-xs font-semibold text-slate-600">Budget amount<input type="number" min="0" value={budget} onChange={(e) => setBudget(e.target.value)} placeholder="e.g. 200000" className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm outline-none focus:border-violet-400" /></label>
          <label className="text-xs font-semibold text-slate-600">Currency<select value={currency} onChange={(e) => setCurrency(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm"><option value="INR">INR (₹)</option><option value="USD">USD ($)</option><option value="EUR">EUR (€)</option><option value="GBP">GBP (£)</option></select></label>
          <label className="text-xs font-semibold text-slate-600">Deadline (days)<input type="number" min="1" value={deadlineDays} onChange={(e) => setDeadlineDays(e.target.value)} placeholder="e.g. 90" className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm outline-none focus:border-violet-400" /></label>
          <label className="text-xs font-semibold text-slate-600">Team size<input type="number" min="1" max="100" value={teamSize} onChange={(e) => setTeamSize(e.target.value)} className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm outline-none focus:border-violet-400" /></label>
        </div>
      </div>
      {error && <div className="mt-3 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">
        <p className="font-bold">{error}</p>
        {conflicts.length > 0 && <ul className="mt-2 list-disc space-y-1 pl-5">
          {conflicts.map((item, index) => <li key={`${item.field}-${index}`}>
            <strong>{item.label}:</strong> {item.message}
          </li>)}
        </ul>}
        {conflicts.length > 0 && <p className="mt-2 text-xs">Update either the requirement text or the Optional project constraints so both contain the same value, then analyze again.</p>}
      </div>}
      {success && <p className="mt-3 rounded-xl bg-emerald-50 p-3 text-sm text-emerald-700">{success}</p>}
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3"><p className="text-xs text-slate-400">The analysis uses your submitted content; it doesn't use a fixed demo SRS.</p><button onClick={analyze} disabled={loading} className="rounded-xl bg-violet-600 px-5 py-3 text-sm font-bold text-white hover:bg-violet-700 disabled:opacity-50">{loading ? "Analyzing..." : "Analyze with Virtual CTO →"}</button></div>
    </section>
  </>;
}
