import { create } from 'zustand'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const authStore = create((set) => ({
  user: null,
  token: localStorage.getItem('token'),
  isAuthenticated: !!localStorage.getItem('token'),

  login: async (email, password) => {
    try {
      const formData = new FormData()
      formData.append('username', email)
      formData.append('password', password)

      const response = await axios.post(`${API_URL}/api/auth/login`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      const { access_token } = response.data
      localStorage.setItem('token', access_token)
      
      // Get user info
      const userResponse = await axios.get(`${API_URL}/api/auth/me`, {
        headers: {
          Authorization: `Bearer ${access_token}`,
        },
      })

      set({ token: access_token, user: userResponse.data, isAuthenticated: true })
      return { success: true }
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Login failed' }
    }
  },

  register: async (userData) => {
    // #region agent log
    try {
      const logData = {
        email: userData.email,
        full_name: userData.full_name,
        has_phone: !!userData.phone_number,
        accept_terms: userData.accept_terms,
        accept_privacy: userData.accept_privacy,
        passwords_match: userData.password === userData.confirm_password
      }
      fetch('http://127.0.0.1:7242/ingest/c56a448a-e8e8-42d5-ae15-75e013faef49', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          location: 'authStore.js:40',
          message: 'Register request starting',
          data: logData,
          timestamp: Date.now(),
          sessionId: 'debug-session',
          runId: 'run1',
          hypothesisId: 'A'
        })
      }).catch(() => {})
    } catch (e) {}
    // #endregion agent log
    
    try {
      // #region agent log
      fetch('http://127.0.0.1:7242/ingest/c56a448a-e8e8-42d5-ae15-75e013faef49', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          location: 'authStore.js:55',
          message: 'Sending register request',
          data: { url: `${API_URL}/api/auth/register` },
          timestamp: Date.now(),
          sessionId: 'debug-session',
          runId: 'run1',
          hypothesisId: 'A'
        })
      }).catch(() => {})
      // #endregion agent log
      
      const response = await axios.post(`${API_URL}/api/auth/register`, userData)
      
      // #region agent log
      fetch('http://127.0.0.1:7242/ingest/c56a448a-e8e8-42d5-ae15-75e013faef49', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          location: 'authStore.js:67',
          message: 'Register request succeeded',
          data: { status: response.status, has_data: !!response.data },
          timestamp: Date.now(),
          sessionId: 'debug-session',
          runId: 'run1',
          hypothesisId: 'A'
        })
      }).catch(() => {})
      // #endregion agent log
      
      return { success: true, data: response.data }
    } catch (error) {
      // #region agent log
      fetch('http://127.0.0.1:7242/ingest/c56a448a-e8e8-42d5-ae15-75e013faef49', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          location: 'authStore.js:78',
          message: 'Register request failed',
          data: {
            status: error.response?.status,
            statusText: error.response?.statusText,
            detail: error.response?.data?.detail,
            message: error.message,
            has_response: !!error.response
          },
          timestamp: Date.now(),
          sessionId: 'debug-session',
          runId: 'run1',
          hypothesisId: 'F'
        })
      }).catch(() => {})
      // #endregion agent log
      
      return { success: false, error: error.response?.data?.detail || 'Registration failed' }
    }
  },

  logout: () => {
    localStorage.removeItem('token')
    set({ token: null, user: null, isAuthenticated: false })
  },

  fetchUser: async () => {
    const token = localStorage.getItem('token')
    if (!token) return

    try {
      const response = await axios.get(`${API_URL}/api/auth/me`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })
      set({ user: response.data })
    } catch (error) {
      localStorage.removeItem('token')
      set({ token: null, user: null, isAuthenticated: false })
    }
  },
}))

// Set up axios interceptor
axios.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const useAuthStore = authStore



