import { Navigate } from 'react-router-dom';
import { useAuthContext } from '../contexts/AuthContext';

export const ProtectedRoute = ({ children }) => {
    const token = localStorage.getItem("token");
    const { user } = useAuthContext();
    if (!token || !user) {
        return <Navigate to="/login" />;
    }
    return children;
};