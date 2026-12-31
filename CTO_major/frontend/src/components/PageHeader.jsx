import React from "react";
export default function PageHeader({ eyebrow = "VIRTUAL CTO WORKSPACE", title, description, action }) {
  return <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
    <div><p className="text-[10px] font-bold uppercase tracking-[0.2em] text-violet-600">{eyebrow}</p>
      <h1 className="mt-2 text-2xl font-bold tracking-tight text-slate-950 sm:text-3xl">{title}</h1>
      {description && <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-500">{description}</p>}
    </div>{action}
  </div>;
}
