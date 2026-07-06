import axios from 'axios';

// In development, Vite proxy handles /api -> backend
// In production, set VITE_API_BASE to the actual backend URL
const API_BASE = import.meta.env.VITE_API_BASE || '';

const apiClient = axios.create({
  baseURL: `${API_BASE}/api/v1`,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

export default apiClient;
