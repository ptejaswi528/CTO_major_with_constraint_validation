import {Navigate} from "react-router-dom";
import {useAuth} from "../context/AuthContext";
import React from "react";
export default function ProtectedRoute({children}){
    const{token,loading}=useAuth();
    if(loading) return <div>It takes time....Please wait</div>;
    if(!token) return <Navigate to="/login" replace/>;
    return children;

}