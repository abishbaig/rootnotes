import { useContext, useState, createContext, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { loginUser, registerUser, getCurrentUser, logoutUser } from '../services/auth';

const AuthContext = createContext();

export const AuthProvider = ({children})=>{
    const[user, setUser] = useState(null);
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
            localStorage.setItem("access_token", data.access_token);
            localStorage.setItem("refresh_token", data.refresh_token);
            await fetchCurrentUser(); // Fetch and set the current user after login
            navigate("/");
        } catch (err) {
            setError(err);
        }
    };

    // Logout Function for handling user logout
    const logout = async () => {
        setError(null);

        try {
            // Call the logout API to invalidate the token on the server side
            const res = await logoutUser();
            if(res.status == True){
                console.log("Logged out successfully on the server");
            }
        } catch (err) {
            console.error("Error during logout:", err);
        }

        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        setUser(null);
        navigate("/login");
    };




    useEffect(() => {
        // Check for token and user in localStorage on component mount
        const token = localStorage.getItem("access_token");
        
        if(token){
            fetchCurrentUser();
        }

    }, []);

    const fetchCurrentUser = async () => {
         try {
            const currentUser = await getCurrentUser();
            setUser(currentUser);
        } catch (err) {
            logout(); // If token is invalid, log out the user
        }
    };

    return(
        <AuthContext.Provider value={{user, register, login, logout, error}}>
            {children}
        </AuthContext.Provider>
    )
}

export const useAuthContext = ()=> useContext(AuthContext);