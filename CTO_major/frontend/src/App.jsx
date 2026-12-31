import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import NewProject from "./pages/NewProject";
import Repository from "./pages/Repository";
import Requirements from "./pages/Requirements";
import Technology from "./pages/Technology";
import Architecture from "./pages/Architecture";
import Planning from "./pages/Planning";
import Assessment from "./pages/Assessment";
import Simulator from "./pages/Simulator";
import History from "./pages/History";
import ProtectedRoute from "./components/ProtectedRoute";
import AppLayout from "./components/AppLayout";
import { WorkspaceProvider } from "./context/WorkspaceContext";

function WorkspaceRoutes() {
  return <WorkspaceProvider><Routes>
    <Route path="/login" element={<Login />} />
    <Route path="/register" element={<Register />} />
    <Route element={<ProtectedRoute><AppLayout /></ProtectedRoute>}>
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="/new-project" element={<NewProject />} />
      <Route path="/repository" element={<Repository />} />
      <Route path="/requirements" element={<Requirements />} />
      <Route path="/technology" element={<Technology />} />
      <Route path="/architecture" element={<Architecture />} />
      <Route path="/planning" element={<Planning />} />
      <Route path="/assessment" element={<Assessment />} />
      <Route path="/simulator" element={<Simulator />} />
      <Route path="/history" element={<History />} />
    </Route>
    <Route path="/" element={<Navigate to="/dashboard" replace />} />
    <Route path="*" element={<Navigate to="/dashboard" replace />} />
  </Routes></WorkspaceProvider>;
}
export default WorkspaceRoutes;
