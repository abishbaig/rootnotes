import { useContext, useState, createContext, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { loginUser, registerUser, getCurrentUser } from '../services/auth';

const AuthContext = createContext();

export const AuthProvider = ({children})=>{
    const[user, setUser] = useState(() => {
        // Load user from localStorage on initial mount
        const savedUser = localStorage.getItem("user");
        return savedUser ? JSON.parse(savedUser) : null;
    });
    const[error, setError] = useState(null);
    const navigate = useNavigate();

    // Register Function for handling user registration
    const register = async (userData) => {
        setError(null);
        try {
            await registerUser(userData);
            navigate("/login");
        } catch (err) {
            setError(err);
        }
    };

    // Login Function for handling user login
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

    // Logout Function for handling user logout
    const logout = () => {
        localStorage.removeItem("token");
        localStorage.removeItem("user"); 
        setUser(null);
        navigate("/login");
    };

    useEffect(() => {
        // Check for token and user in localStorage on component mount
        const token = localStorage.getItem("token");
        const savedUser = localStorage.getItem("user");

        const fetchCurrentUser = async () => {
            try {
                const currentUser = await getCurrentUser();
                if (currentUser) {
                    console.log("Current User:", currentUser);
                    // setUser(currentUser);
                } else {
                    console.log("Current User:", currentUser);
                    // setUser(null);
                }
            } catch (err) {
                console.error("Error fetching current user:", err);
                // setUser(null);
            }
        };
        fetchCurrentUser();

        if (token && savedUser) {
            setUser(JSON.parse(savedUser));
        } else {
            setUser(null);
        }
    }, []);

    return(
        <AuthContext.Provider value={{user, register, login, logout, error}}>
            {children}
        </AuthContext.Provider>
    )
}

export const useAuthContext = ()=> useContext(AuthContext);