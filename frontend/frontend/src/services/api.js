import axios from "axios";
import { VITE_API_BASE_URL } from "import.meta.env";

const api = axios.create({
  baseURL: VITE_API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export default api;