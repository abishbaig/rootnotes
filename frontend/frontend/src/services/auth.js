import {api, refreshClient} from "./api";

// List of endpoints that should be excluded from authentication checks (e.g., login, register, refresh)
const authExcludedEndpoints = ["/auth/login", "/auth/register", "/auth/refresh"];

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

// Logout function to invalidate the token on the server side
const logoutUser = async () => {    
    try{
        const response = await api.post("/auth/logout");
        return response.data;
    } catch (error) {
        console.error("Error logging out:", error);
        throw error;
    }
};

// Function to refresh the access token using the refresh token
const refreshAccessToken = async () => {
    const refreshToken = localStorage.getItem("refresh_token");
    
    if (!refreshToken) {
        throw new Error("No refresh token available");
    }

    try {
        const response = await refreshClient.post("/auth/refresh", { refresh_token: refreshToken });
        return response.data;
    } catch (error) {
        console.error("Error refreshing token:", error);
        throw error;
    }   
};

// Function to get the current user info using the token stored in localStorage
const getCurrentUser = async () => {
    try {
        // Make a request to the backend to get the current user info using the token
        const response = await api.get("/auth/me");
        return response.data;
    } catch (error) {
        console.error("Error parsing token:", error);
        return null;
    }
};

// Add a request interceptor to include the token in all requests except login, register, and refresh endpoints
api.interceptors.request.use(config => {
    const accessToken = localStorage.getItem("access_token");

    // Don't add Authorization header for auth endpoints that must remain anonymous.
    if (!authExcludedEndpoints.some(endpoint => config.url?.includes(endpoint))) {
        if (accessToken) {
            config.headers["Authorization"] = `Bearer ${accessToken}`;
        }
    }
    
    return config;
}
, error => {
    return Promise.reject(error);
});

// Add a response interceptor to handle token refresh logic
api.interceptors.response.use(
    // Pass through successful responses
  (res) => res,
    // Handle errors, specifically 401 Unauthorized for token refresh
  async (error) => {
      const originalRequest = error.config;
      
      // Check if the error is due to an unauthorized access and the request has not already been retried and is not an auth endpoint
    if (
    error.response?.status === 401 &&
    originalRequest &&
    !originalRequest._retry &&
    !authExcludedEndpoints.some(endpoint => originalRequest.url?.includes(endpoint))
    ) {
      originalRequest._retry = true;

      try {
        const data = await refreshAccessToken();

    localStorage.setItem("access_token", data.access_token);
    if (data.refresh_token) {
        localStorage.setItem("refresh_token", data.refresh_token);
    }
        // Update the original request with the new access token and retry it
    originalRequest.headers = originalRequest.headers || {};
    originalRequest.headers.Authorization = `Bearer ${data.access_token}`;

        return api(originalRequest); // retry request
        
    // If token refresh fails, clear tokens and redirect to login
      } catch (err) {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");

        window.location.href = "/login"; // Redirect to login page on token refresh failure
    return Promise.reject(err);
      }
    }

    return Promise.reject(error);
  }
);


export { registerUser, loginUser, getCurrentUser, logoutUser };