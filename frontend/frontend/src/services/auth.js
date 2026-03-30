import api from "./api";

const registerUser = async (userData) => {
    try {
        const response = await api.post("/auth/register", userData);
        return response.data;
    } catch (error) {
        console.error("Error registering user:", error);
        throw error;
    }
};

const loginUser = async (credentials) => {
    try {
        const response = await api.post("/auth/login", credentials);
        return response.data;
    } catch (error) {
        console.error("Error logging in:", error);
        throw error;
    }
};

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


export { registerUser, loginUser };