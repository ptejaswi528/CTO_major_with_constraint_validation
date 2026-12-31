import React, { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useWorkspace } from "../context/WorkspaceContext";
import CTOChatbot from "./CTOChatbot";

const nav = [
  ["Overview", "/dashboard"],
  ["New Project", "/new-project"],
  ["Repository Analysis", "/repository"],
  ["Requirements", "/requirements"],
  ["Technology", "/technology"],
  ["Architecture", "/architecture"],
  ["Planning", "/planning"],
  ["Assessment", "/assessment"],
  ["What-if", "/simulator"],
  ["History", "/history"],
];

export default function AppLayout() {
  const { user, logout } = useAuth();
  const { analysis, repository } = useWorkspace();
  const [mobileChatOpen, setMobileChatOpen] = useState(false);
  const navigate = useNavigate();
  const projectContext = { srs_analysis: analysis || {}, repository_analysis: repository || {} };

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-[#f5f5fa] text-slate-800">
      <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-[1800px] flex-wrap items-center justify-between gap-3 px-4 py-3 lg:px-7">
          <button onClick={() => navigate("/dashboard")} className="flex shrink-0 items-center gap-2.5">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-slate-950 text-lg font-bold text-white">V</span>
            <span className="text-sm font-extrabold tracking-tight text-slate-900">VIRTUAL<span className="text-violet-600"> CTO</span></span>
          </button>
          <nav className="order-3 flex w-full items-center gap-1 overflow-x-auto pb-1 lg:order-2 lg:w-auto lg:pb-0">
            {nav.map(([label, to]) => (
              <NavLink key={to} to={to} end={to === "/dashboard"}
                className={({ isActive }) => `whitespace-nowrap rounded-xl px-3 py-2 text-xs font-semibold transition ${isActive ? "bg-violet-100 text-violet-700" : "text-slate-500 hover:bg-slate-100 hover:text-slate-900"}`}>
                {label}
              </NavLink>
            ))}
          </nav>
          <div className="order-2 flex items-center gap-2 lg:order-3">
            <span className="hidden max-w-32 truncate text-xs text-slate-500 sm:inline">{user?.name || user?.email || "Workspace"}</span>
            <button onClick={() => setMobileChatOpen((v) => !v)} className="rounded-xl bg-violet-600 px-3 py-2 text-xs font-bold text-white lg:hidden">{mobileChatOpen ? "Close CTO" : "Ask CTO"}</button>
            <button onClick={handleLogout} className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50">Log out</button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-[1800px] grid-cols-1 items-start gap-5 px-4 py-6 lg:grid-cols-[minmax(0,1fr)_360px] lg:px-7">
        <main className="min-w-0"><Outlet /></main>
        <aside className={`${mobileChatOpen ? "block" : "hidden"} min-w-0 lg:sticky lg:top-20 lg:block lg:max-h-[calc(100vh-6rem)]`}>
          <CTOChatbot projectContext={projectContext} />
        </aside>
      </div>
      <footer className="mx-auto max-w-[1800px] border-t border-slate-200 px-5 py-5 text-center text-[11px] text-slate-400">Virtual CTO · Intelligent engineering decision workspace</footer>
    </div>
  );
}
