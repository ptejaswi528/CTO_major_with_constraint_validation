
import { createContext, useState, useEffect, useContext } from "react";
import axios from "axios";
import API_BASE_URL from "../config";

const Authc = createContext();

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(localStorage.getItem("token") || null);
    const [loading, setLoading] = useState(true);

    // Load logged-in user
    useEffect(() => {
        const loadUser = async () => {
            if (!token) {
                setLoading(false);
                return;
            }

            try {
                axios.defaults.headers.common["Authorization"] = `Bearer ${token}`;

                const res = await axios.get(
                    `${API_BASE_URL}/api/auth/me`
                );

                setUser(res.data.user);
            } catch (error) {
                localStorage.removeItem("token");
                delete axios.defaults.headers.common["Authorization"];
                setToken(null);
                setUser(null);
            } finally {
                setLoading(false);
            }
        };

        loadUser();
    }, [token]);

    // Login
    const login = async (email, password) => {
        const res = await axios.post(
            `${API_BASE_URL}/api/auth/login`,
            {
                email,
                password
            }
        );

        const { access_token, user } = res.data;

        localStorage.setItem("token", access_token);
        setToken(access_token);
        setUser(user);

        axios.defaults.headers.common["Authorization"] =
            `Bearer ${access_token}`;

        return user;
    };

    // Register
    const register = async (name, email, password) => {
        await axios.post(
            `${API_BASE_URL}/api/auth/register`,
            {
                name,
                email,
                password
            }
        );

        return login(email, password);
    };

    // Logout
    const logout = () => {
        localStorage.removeItem("token");
        setToken(null);
        setUser(null);

        delete axios.defaults.headers.common["Authorization"];
    };

    return (
        <Authc.Provider
            value={{ user, token, loading, login, register, logout }}
        >
            {children}
        </Authc.Provider>
    );
};

// Custom hook
export const useAuth = () => useContext(Authc);
