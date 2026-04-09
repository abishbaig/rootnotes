import { data } from "react-router-dom";
import api from "./api";

// Auth service to handle user registration and login
const registerUser = async (userData) => {
    try {
        const response = await api.post("/auth/register", userData);
        return response.data;
    } catch (error) {
        console.error("Error registering user:", error);
        throw error;
    }
};

// Login function to authenticate user and retrieve token
const loginUser = async (credentials) => {
    try {
        const response = await api.post("/auth/login", credentials);
        return response.data;
    } catch (error) {
        console.error("Error logging in:", error);
        throw error;
    }
};

const getCurrentUser = async () => {
    const token = localStorage.getItem("token");
    if (!token) return null;
    try {
        // Make a request to the backend to get the current user info using the token
        const response = await api.get("/auth/me");
        const payload = response.data;
        return payload;
    } catch (error) {
        console.error("Error parsing token:", error);
        return null;
    }
};

// Add a request interceptor to include the token in all requests except login and register
api.interceptors.request.use(config => {
    const token = localStorage.getItem("token");

    // Don't add Authorization header for login and register endpoints
    if(!['/auth/login', '/auth/register'].some(endpoint => config.url?.includes(endpoint))) {
        if (token) {
            config.headers["Authorization"] = `Bearer ${token}`;
        }
    }

    return config;
}
, error => {
    return Promise.reject(error);
});


export { registerUser, loginUser, getCurrentUser };