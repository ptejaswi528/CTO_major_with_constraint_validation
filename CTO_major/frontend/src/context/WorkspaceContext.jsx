import React, { createContext, useContext, useMemo, useState } from "react";

const WorkspaceContext = createContext(null);

export function WorkspaceProvider({ children }) {
  const [analysis, setAnalysis] = useState(null);
  const [repository, setRepository] = useState(null);
  const [simulation, setSimulation] = useState(null);
  const [chatRestore, setChatRestore] = useState(null);
  const [projectName, setProjectName] = useState("");
  const value = useMemo(() => ({
    analysis, setAnalysis,
    repository, setRepository,
    simulation, setSimulation,
    chatRestore, setChatRestore,
    projectName, setProjectName,
  }), [analysis, repository, simulation, chatRestore, projectName]);
  return <WorkspaceContext.Provider value={value}>{children}</WorkspaceContext.Provider>;
}

export function useWorkspace() {
  const value = useContext(WorkspaceContext);
  if (!value) throw new Error("useWorkspace must be used inside WorkspaceProvider");
  return value;
}
