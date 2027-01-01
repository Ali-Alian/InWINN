import { create } from 'zustand'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const authStore = create((set) => ({
  user: null, // not known yet after a refresh, see App.jsx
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
      const unverified = error.response?.status === 403
      return { success: false, unverified, error: error.response?.data?.detail || 'Login failed' }
    }
  },

  register: async (userData) => {
    try {
      const response = await axios.post(`${API_URL}/api/auth/register`, userData)
      
      return { success: true, data: response.data }
    } catch (error) {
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
      // Only an answer of the server ends the login, not a lost connection
      if (error.response?.status >= 400 && error.response.status < 500) {
        localStorage.removeItem('token')
        set({ token: null, user: null, isAuthenticated: false })
      }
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
