import React, { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import PageHeader from "../components/PageHeader";
import { useWorkspace } from "../context/WorkspaceContext";
import API_BASE_URL from "../config";
const labels = {
  srs_analysis: "Requirements analysis",
  repository_analysis: "Repository analysis",
  simulation: "What-if simulation",
  cto_chat: "CTO conversation",
};
const dateLabel = (value) => value ? new Date(value).toLocaleString() : "Date unavailable";

export default function History() {
  const [items, setItems] = useState([]);
  const [filter, setFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [opening, setOpening] = useState("");
  const [chatPreview, setChatPreview] = useState(null);
  const { setAnalysis, setRepository, setSimulation, setChatRestore } = useWorkspace();
  const navigate = useNavigate();

  const load = async () => {
    setLoading(true); setError("");
    try {
      const response = await axios.get(`${API_BASE_URL}/api/cto/history`);
      setItems(response.data.items || []);
    } catch (e) {
      setError(e.response?.data?.error || "Could not load history. Check your backend and MongoDB connection.");
    } finally { setLoading(false); }
  };
  useEffect(() => { load(); }, []);

  const visible = useMemo(() => filter === "all" ? items : items.filter((item) => item.type === filter), [items, filter]);

  const openItem = async (item) => {
    setOpening(item.id); setError("");
    try {
      const response = await axios.get(`${API_BASE_URL}/api/cto/history/${item.id}`);
      const payload = response.data.payload || {};
      if (item.type === "srs_analysis") { setAnalysis(payload); navigate("/requirements"); }
      else if (item.type === "repository_analysis") { setRepository(payload); navigate("/repository"); }
      else if (item.type === "simulation") { setSimulation(payload); navigate("/simulator"); }
      else setChatPreview({ messages: payload.messages || [], conversation_id: payload.conversation_id });
    } catch (e) { setError(e.response?.data?.error || "Unable to open this history item."); }
    finally { setOpening(""); }
  };

  const removeItem = async (item) => {
    if (!window.confirm(`Delete “${item.title}” from history?`)) return;
    try {
      await axios.delete(`${API_BASE_URL}/api/cto/history/${item.id}`);
      setItems((current) => current.filter((entry) => entry.id !== item.id));
    } catch (e) { setError(e.response?.data?.error || "Could not delete this item."); }
  };

  return <div className="space-y-5">
    <PageHeader title="Activity history" description="Every saved analysis, repository inspection, simulation and CTO conversation — stored in your account so you can return to it later." />
    <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-4">
      <div><p className="text-sm font-bold text-slate-900">Your workspace activity</p><p className="mt-1 text-xs text-slate-500">{items.length} saved {items.length === 1 ? "activity" : "activities"}</p></div>
      <div className="flex flex-wrap gap-2">
        <select value={filter} onChange={(e) => setFilter(e.target.value)} className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700">
          <option value="all">All activity</option><option value="srs_analysis">Requirements</option><option value="repository_analysis">Repositories</option><option value="simulation">Simulations</option><option value="cto_chat">CTO chats</option>
        </select>
        <button onClick={load} className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50">Refresh</button>
      </div>
    </div>
    {error && <p className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">{error}</p>}
    {loading ? <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">Loading your history…</div> : visible.length === 0 ? <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-12 text-center"><p className="text-base font-bold text-slate-800">No activity here yet</p><p className="mt-2 text-sm text-slate-500">Completed analyses, simulations and CTO chats will appear here automatically.</p></div> : <div className="space-y-3">
      {visible.map((item) => <article key={item.id} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
        <div className="flex flex-wrap items-start justify-between gap-3"><div className="min-w-0"><div className="flex flex-wrap items-center gap-2"><span className="rounded-full bg-violet-50 px-2.5 py-1 text-[10px] font-bold text-violet-700">{labels[item.type] || item.type}</span><span className="text-[10px] text-slate-400">{dateLabel(item.created_at)}</span></div><h3 className="mt-2 truncate text-sm font-bold text-slate-900">{item.title}</h3><p className="mt-1 text-xs font-medium text-slate-500">{item.project_name}</p><p className="mt-2 text-xs leading-5 text-slate-600">{item.summary || "Saved workspace activity."}</p></div>
          <div className="flex shrink-0 gap-2"><button disabled={opening === item.id} onClick={() => openItem(item)} className="rounded-xl bg-violet-600 px-3 py-2 text-xs font-bold text-white hover:bg-violet-700 disabled:opacity-50">{opening === item.id ? "Opening…" : item.type === "cto_chat" ? "View chat" : "Reopen"}</button><button onClick={() => removeItem(item)} className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-500 hover:bg-rose-50 hover:text-rose-700">Delete</button></div>
        </div>
      </article>)}
    </div>}
    {chatPreview && <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4" onClick={() => setChatPreview(null)}><section className="max-h-[85vh] w-full max-w-2xl overflow-hidden rounded-3xl bg-white shadow-2xl" onClick={(e) => e.stopPropagation()}><div className="flex items-center justify-between border-b border-slate-100 p-4"><div><h2 className="font-bold text-slate-900">Saved CTO conversation</h2><p className="text-xs text-slate-500">Previous messages and responses</p></div><button onClick={() => setChatPreview(null)} className="rounded-lg border px-3 py-1.5 text-xs">Close</button></div><div className="max-h-[65vh] space-y-3 overflow-y-auto p-4">{chatPreview.messages.map((message, index) => <div key={index} className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}><p className={`max-w-[90%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-xs leading-5 ${message.role === "user" ? "bg-violet-600 text-white" : "border border-slate-200 bg-slate-50 text-slate-700"}`}>{message.content}</p></div>)}</div><div className="flex justify-end border-t border-slate-100 p-4"><button onClick={() => { setChatRestore(chatPreview); setChatPreview(null); navigate("/dashboard"); }} className="rounded-xl bg-violet-600 px-4 py-2.5 text-xs font-bold text-white">Continue this conversation</button></div></section></div>}
  </div>;
}
