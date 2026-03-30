import { useState, useEffect } from 'react';
import { loginUser, registerUser } from '../services/auth';
import { useNavigate } from 'react-router-dom';

export const useAuth = () => {
    const [user, setUser] = useState(() => {
        // Load user from localStorage on initial mount
        const savedUser = localStorage.getItem("user");
        return savedUser ? JSON.parse(savedUser) : null;
    });
    const [error, setError] = useState(null);
    const navigate = useNavigate();



    const register = async (userData) => {
        setError(null);
        try {
            await registerUser(userData);
            navigate("/login");
        } catch (err) {
            setError(err);
        }
    };

    const login = async (credentials) => {
        setError(null);
        try {
            const data = await loginUser(credentials);
            setUser(data.user);
            localStorage.setItem("token", data.access_token);
            localStorage.setItem("user", JSON.stringify(data.user));
            navigate("/");
        } catch (err) {
            setError(err);
        }
    };

    const logout = () => {
        localStorage.removeItem("token");
        localStorage.removeItem("user"); 
        setUser(null);
        navigate("/login");
    };

    return { user, error, register, login, logout, setError };
}
