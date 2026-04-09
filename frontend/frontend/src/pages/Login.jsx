import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthContext } from "../contexts/AuthContext";

export const Login = () => {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [errorMessage, setErrorMessage] = useState(null);
    const navigate = useNavigate();
    const {login, error} = useAuthContext();

    const handleSubmit = async (e) => {
        e.preventDefault();
        if(!email || !password) {
            setErrorMessage("Please fill in all fields");
            return;
        }
        if(password.length < 8) {
            setErrorMessage("Password must be at least 8 characters");
            return;
        }
        await login({ email, password });
    }

    useEffect(() => {
        if (error) {
            if(error.response?.status === 401) {
                setErrorMessage("Invalid email or password");
            } else {
                setErrorMessage(error.response?.data?.message || error.message || "Login failed");
            }
        }
        else {
            setErrorMessage(null);
        }
    }, [error]);


    return (
        <div className="flex flex-col items-center justify-center min-h-screen bg-gradient-to-r from-yellow-300 via-orange-200 to-gray-300">
            <div className="bg-white p-8 rounded shadow-md w-full max-w-md">
                <h2 className="text-2xl font-bold mb-6 text-center">Login</h2>
                {errorMessage && <div className="bg-red-100 text-red-700 p-3 rounded mb-4">{errorMessage}</div>}
                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="block text-gray-700">Email</label>
                        <input

                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            className="w-full px-3 py-2 border rounded"
                            required
                        />
                    </div>
                    <div>
                        <label className="block text-gray-700">Password</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            className="w-full px-3 py-2 border rounded"
                            required
                        />
                    </div>
                    <button type="submit" className="w-full bg-blue-500 text-white py-2 rounded hover:bg-blue-600 transition">Login</button>
                </form>
                <p className="mt-4 text-center">
                    Don't have an account? <button onClick={() => navigate("/register")} className="text-blue-500 hover:underline">Register</button>
                </p>
            </div>
        </div>
    )
};
       