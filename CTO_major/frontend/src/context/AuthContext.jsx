import {createContext, useState,useEffect,useContext}
from "react";
import React from "react";
import axios from "axios";
const Authc=createContext();
const API="http://127.0.0.1:5000/api";
export const AuthProvider=({children})=>{
    const[user,setUser]=useState(null);
    const[token,setToken]=useState(localStorage.getItem("token")||null);
    const[loading,setLoading]=useState(true);
    useEffect(()=>{
        const loadUser=async()=>{
            if(!token){
                setLoading(false);
                return;
            }
            try{
                axios.defaults.headers.common["Authorization"]=`Bearer ${token}`;
                const res=await axios.get(`${API}/auth/me`);
                setUser(res.data.user);
            }
            catch(error){
                localStorage.removeItem("token");
                delete axios.defaults.headers.common["Authorization"];
                setToken(null);
                setUser(null);
            }
            finally{
                setLoading(false);
            }
        };
        loadUser();
    },[token]);
   
//login function
const login=async(email,password)=>{
    const res=await axios.post("http://localhost:5000/api/auth/login",{
        email,
        password,

    });
    const {access_token, user}=res.data;
    localStorage.setItem("token",access_token);
    setToken(access_token);
    setUser(user);
    axios.defaults.headers.common["Authorization"] = `Bearer ${access_token}`;
    return user;

};
//register function
const register=async(name,email,password)=>{
    await axios.post("http://localhost:5000/api/auth/register",{
        name,
        email,
        password,
    });
    return login(email,password);
};
//logout function
const logout=()=>{
    localStorage.removeItem("token");
    setToken(null);
    setUser(null);
    delete axios.defaults.headers.common["Authorization"];

};
return(
    <Authc.Provider value={{user,token,loading,login,register,logout}}>
        {children}
    </Authc.Provider>
);
};
//custom hook to use auth context
export const useAuth=()=>useContext(Authc);
