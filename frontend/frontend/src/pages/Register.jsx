import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthContext } from "../contexts/AuthContext";

export const Register = () => {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [confirm_password, setConfirmPassword] = useState("");
    const [name, setName] = useState("");
    const { register, error } = useAuthContext();
    const [errorMessage, setErrorMessage] = useState(null);
    const navigate = useNavigate();


    const handleSubmit = async (e) => {
        e.preventDefault();
        if(!email || !password || !confirm_password || !name) {
            setErrorMessage("Please fill in all fields");
            return;
        }
        if(password !== confirm_password) {
            setErrorMessage("Passwords do not match");
            return;
        }
        if(password.length < 8 || confirm_password.length < 8) {
            setErrorMessage("Password must be at least 8 characters");
            return;
        }
        if(name.length < 3) {
            setErrorMessage("Name must be at least 3 characters");
            return;
        }
        if(!/\d/.test(password)) {
            setErrorMessage("Password must contain at least one digit");
            return;
        }
        if(password.toLowerCase() === password) {
            setErrorMessage("Password must contain at least one uppercase letter");
            return;
        }
        if(password.toUpperCase() === password) {
            setErrorMessage("Password must contain at least one lowercase letter");
            return;
        }
        if(!/[!@#$%^&*(),.?":{}|<>]/.test(password)) {
            setErrorMessage("Password must contain at least one special character");
            return;
        }
        await register({ email, password, confirm_password, name });
        navigate("/login");
    }

    useEffect(() => {
        if (error) {
            setErrorMessage(error.response?.data?.message || error.message || "Registration failed");
        }
        else {
            setErrorMessage(null);
        }
    }, [error]);


    return (
        <div className="flex flex-col items-center justify-center min-h-screen bg-gradient-to-r from-yellow-300 via-orange-200 to-gray-300">
            <div className="bg-white p-8 rounded shadow-md w-full max-w-md">
                <h2 className="text-2xl font-bold mb-6 text-center">Register</h2>
                {errorMessage && <div className="bg-red-100 text-red-700 p-3 rounded mb-4">{errorMessage}</div>}
                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="block text-gray-700">Name</label>
                        <input

                            type="text"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            className="w-full px-3 py-2 border rounded"
                            required
                        />
                    </div>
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
                    <div>
                        <label className="block text-gray-700">Confirm Password</label>
                        <input
                            type="password"
                            value={confirm_password}
                            onChange={(e) => setConfirmPassword(e.target.value)}
                            className="w-full px-3 py-2 border rounded"
                            required
                        />
                    </div>
                    <button type="submit" className="w-full bg-blue-500 text-white py-2 rounded hover:bg-blue-600 transition">Register</button>
                </form>
                <p className="mt-4 text-center">
                    Already have an account? <button onClick={() => navigate("/login")} className="text-blue-500 hover:underline">Login</button>
                </p>
            </div>
        </div>
    )
};  
