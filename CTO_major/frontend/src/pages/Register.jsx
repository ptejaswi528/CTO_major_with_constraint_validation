import React,{useState} from "react";
import {useAuth} from "../context/AuthContext";
import {useNavigate,Link} from "react-router-dom";
export default function Register(){
    const[name,setName]=useState("");
    const[email,setEmail]=useState("");
    const[password,setPassword]=useState("");
    const[error,setError]=useState("");
    const navigate=useNavigate();
    //get register function from auth context
    const{register}=useAuth();
    //dashboard opening after register
    const handleSubmit=async(e)=>{
        e.preventDefault();
        try{
            await register(name,email,password);
            navigate("/dashboard");     
        }
        catch(err){
            console.error("Registration error:",err.response?.data||err.message);
            throw err;
        }
    };
    //register form
    return(
        <div className="min-h-screen flex items-center justify-center bg-gray-100">
        <form onSubmit={handleSubmit} className="bg-white p-8 rounded shadow-md w-96">
            <h2 className="text-2xl font-bold mb-6">Register</h2>
            {error && <p className="text-red-500 mb-4">{error}</p>}
            <input type="text" placeholder="Name" className="w-full p-2 border mb-4 rounded" value={name} onChange={(e)=>setName(e.target.value)} required />
            <input type="email" placeholder="Email" className="w-full p-2 border mb-4 rounded" value={email} onChange={(e)=>setEmail(e.target.value)} required />
            <input type="password" placeholder="Password" className="w-full p-2 border mb-4 rounded" value={password} onChange={(e)=>setPassword(e.target.value)} required />
            <button type="submit" className="w-full bg-blue-500 text-white p-2 rounded">Register</button>
            <p className="mt-4 text-center">Already have an account? <Link to="/login" className="text-blue-500">Login</Link></p>
        </form>
        </div>  
     );
    }