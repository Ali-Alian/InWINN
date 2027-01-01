import { create } from 'zustand'
import api, { errorText } from '../api/api'
import { followAccount } from '../language'

export const useAuthStore = create((set, get) => ({
  user: null, // not known yet after a refresh, see App.jsx
  isAuthenticated: !!localStorage.getItem('token'),

  login: async (email, password) => {
    try {
      const form = new FormData()
      form.append('username', email)
      form.append('password', password)
      const { data } = await api.post('/api/auth/login', form, { headers: { 'Content-Type': 'multipart/form-data' } })
      localStorage.setItem('token', data.access_token)
      const { data: user } = await api.get('/api/auth/me')
      followAccount(user)
      set({ user, isAuthenticated: true })
      return { success: true }
    } catch (error) {
      get().logout()
      return { success: false, unverified: error.response?.status === 403, error: errorText(error) }
    }
  },

  register: async (userData) => {
    try {
      await api.post('/api/auth/register', userData)
      return { success: true }
    } catch (error) {
      return { success: false, error: errorText(error) }
    }
  },

  logout: () => {
    localStorage.removeItem('token')
    set({ user: null, isAuthenticated: false })
  },

  fetchUser: async () => {
    if (!localStorage.getItem('token')) return
    try {
      const { data: user } = await api.get('/api/auth/me')
      followAccount(user)
      set({ user })
    } catch (error) {
      // Only an answer of the server ends the login, not a lost connection
      if (error.response?.status >= 400 && error.response.status < 500) get().logout()
    }
  },
}))
