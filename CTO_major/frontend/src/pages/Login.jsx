import React,{useState} from "react";
import {useNavigate,Link} from "react-router-dom";
import {useAuth} from "../context/AuthContext";
export default function Login(){

    const[email,setEmail]=useState("");
    const[password,setPassword]=useState("");
    const[error,setError]=useState("");
    const navigate=useNavigate();
    //get login function from auth context
    const{login}=useAuth();
    //dashboard opening after login
    const handleSubmit=async(e)=>{
        e.preventDefault();
        try{
            await login(email,password);
            navigate("/dashboard");

        }catch(err){
            setError(err.response?.data?.msg||"Something went wrong");

        }
    };
    //login form
    return(
        <div className="min-h-screen flex items-center justify-center bg-gray-100">
        <form onSubmit={handleSubmit} className="bg-white p-8 rounded shadow-md w-96"> 
            <h2 className="text-2x1 font-bold mb-6">Login</h2>
            {error && <p className="text-red-500 mb-4">{error}</p>}
            <input type="email" placeholder="Email" className="w-full p-2 border mb-4 rounded" value={email} onChange={(e)=>setEmail(e.target.value)} required />
            <input type="password" placeholder="Password" className="w-full p-2 border mb-4 rounded" value={password} onChange={(e)=>setPassword(e.target.value)} required />    
            <button type="submit" className="w-full bg-blue-500 text-white p-2 rounded">Login</button>
            <p className="mt-4 text-center">Don't have an account? <Link to="/register" className="text-blue-500">Register</Link></p>
        </form>
        </div>
    );
}