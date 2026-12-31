import React, { useEffect, useId, useRef, useState } from "react";
import mermaid from "mermaid";

mermaid.initialize({ startOnLoad: false, theme: "default", securityLevel: "strict" });

export default function DiagramViewer({ chart, title = "diagram" }) {
  const containerRef = useRef(null);
  const reactId = useId();
  const [renderError, setRenderError] = useState("");
  const [zoom, setZoom] = useState(1);

  useEffect(() => {
    if (!chart || !containerRef.current) return undefined;
    let cancelled = false;
    const id = `mermaid-${reactId.replace(/[^a-zA-Z0-9_-]/g, "")}`;
    setRenderError("");
    containerRef.current.innerHTML = "";
    async function renderDiagram() {
      try {
        const { svg } = await mermaid.render(id, chart);
        if (!cancelled && containerRef.current) containerRef.current.innerHTML = svg;
      } catch (error) {
        if (!cancelled) setRenderError("Unable to render this diagram. The generated Mermaid syntax may be invalid.");
        console.error("Mermaid rendering error:", error);
      }
    }
    renderDiagram();
    return () => { cancelled = true; };
  }, [chart, reactId]);

  const download = async (format) => {
    const svgElement = containerRef.current?.querySelector("svg");
    if (!svgElement) { setRenderError("The diagram is not ready to export yet."); return; }
    try {
      const clone = svgElement.cloneNode(true);
      const bbox = svgElement.getBBox();
      const width = Math.max(800, Math.ceil(bbox.width || svgElement.clientWidth || 800));
      const height = Math.max(500, Math.ceil(bbox.height || svgElement.clientHeight || 500));
      clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
      clone.setAttribute("width", String(width));
      clone.setAttribute("height", String(height));
      if (!clone.getAttribute("viewBox")) clone.setAttribute("viewBox", `0 0 ${width} ${height}`);
      const svgText = new XMLSerializer().serializeToString(clone);
      const svgBlob = new Blob([svgText], { type: "image/svg+xml;charset=utf-8" });
      const url = URL.createObjectURL(svgBlob);
      const image = new Image();
      image.onload = () => {
        const scale = 2;
        const canvas = document.createElement("canvas");
        canvas.width = width * scale;
        canvas.height = height * scale;
        const ctx = canvas.getContext("2d");
        if (format === "jpg") { ctx.fillStyle = "#ffffff"; ctx.fillRect(0, 0, canvas.width, canvas.height); }
        ctx.scale(scale, scale);
        ctx.drawImage(image, 0, 0, width, height);
        canvas.toBlob((blob) => {
          URL.revokeObjectURL(url);
          if (!blob) { setRenderError("Could not export the diagram."); return; }
          const downloadUrl = URL.createObjectURL(blob);
          const anchor = document.createElement("a");
          anchor.href = downloadUrl;
          anchor.download = `${title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "")}.${format}`;
          document.body.appendChild(anchor); anchor.click(); anchor.remove();
          URL.revokeObjectURL(downloadUrl);
        }, format === "jpg" ? "image/jpeg" : "image/png", 0.95);
      };
      image.onerror = () => { URL.revokeObjectURL(url); setRenderError("Could not convert this diagram to an image."); };
      image.src = url;
    } catch (error) {
      console.error("Diagram export failed:", error);
      setRenderError("Diagram export failed. Please try again.");
    }
  };

  return <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
    <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 px-3 py-2">
      <p className="text-[11px] font-semibold text-slate-500">Diagram preview</p>
      <div className="flex flex-wrap items-center gap-1.5">
        <button onClick={() => setZoom((z) => Math.max(0.5, +(z - 0.1).toFixed(1)))} className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-bold text-slate-600">−</button>
        <span className="min-w-10 text-center text-[10px] text-slate-500">{Math.round(zoom * 100)}%</span>
        <button onClick={() => setZoom((z) => Math.min(2, +(z + 0.1).toFixed(1)))} className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-bold text-slate-600">+</button>
        <button onClick={() => setZoom(1)} className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-[10px] font-semibold text-slate-600">Reset</button>
        <button onClick={() => download("png")} className="rounded-lg bg-violet-600 px-3 py-1.5 text-[10px] font-bold text-white hover:bg-violet-700">PNG ↓</button>
        <button onClick={() => download("jpg")} className="rounded-lg bg-slate-800 px-3 py-1.5 text-[10px] font-bold text-white hover:bg-slate-700">JPG ↓</button>
      </div>
    </div>
    {renderError && <p className="px-4 pt-3 text-xs text-rose-600">{renderError}</p>}
    <div className="max-h-[620px] overflow-auto p-4">
      <div style={{ transform: `scale(${zoom})`, transformOrigin: "top center", minWidth: "min-content" }}>
        <div ref={containerRef} className="flex min-h-40 justify-center [&_svg]:max-w-none" />
      </div>
    </div>
  </div>;
}
