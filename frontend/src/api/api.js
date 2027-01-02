import axios from 'axios';
import i18n from '../i18n';
import { useAuthStore } from '../store/authStore';

// 1. DYNAMIC BASE URL
// If we are on the live server, VITE_API_URL will provide the link.
// If we are on your computer, it falls back to localhost.
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 2. REQUEST INTERCEPTOR (Attaches the token, and the language for the answers of the backend)
api.interceptors.request.use(
  (config) => {
    config.headers['Accept-Language'] = i18n.language;
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 3. THE LOGIN HAS ENDED: back to the login page
api.interceptors.response.use(undefined, (error) => {
  if (error.response?.status === 401) useAuthStore.getState().logout();
  return Promise.reject(error);
});

// What the backend says about an error, or a general sentence when there is no answer
export const errorText = (error) => error.response?.data?.detail || i18n.t('app.failed');

// Opens a file of the API as a download
export async function download(path, filename) {
  const response = await api.get(path, { responseType: 'blob' });
  const url = URL.createObjectURL(response.data);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

export default api;
