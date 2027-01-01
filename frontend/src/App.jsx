import { lazy, Suspense, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import AdminPanel from './pages/AdminPanel'
import Settings from './pages/Settings'
import ForgotPassword from './pages/ForgotPassword'
import ResetPassword from './pages/ResetPassword'
import VerifyEmail from './pages/VerifyEmail'
import './App.css'

// The 3D designer is large, so it loads only when someone opens it.
const Designer = lazy(() => import('./pages/Designer'))

function PrivateRoute({ children }) {
  const { isAuthenticated } = useAuthStore()
  return isAuthenticated ? children : <Navigate to="/login" />
}

// For pages that can't start without the account. After a refresh it has to be loaded first.
function WithUser({ children }) {
  const { user } = useAuthStore()
  return user ? children : <div style={{ padding: '50px', textAlign: 'center' }}>Loading...</div>
}

function AdminRoute({ children }) {
  const { isAuthenticated, user } = useAuthStore()
  if (!isAuthenticated) return <Navigate to="/login" />
  if (user && !user.is_admin) return <Navigate to="/dashboard" />
  return children
}

function App() {
  useEffect(() => { useAuthStore.getState().fetchUser() }, [])

  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route path="/verify-email" element={<VerifyEmail />} />
        
        <Route path="/dashboard" element={<PrivateRoute><Dashboard /></PrivateRoute>} />
        <Route path="/designer" element={<PrivateRoute><Suspense fallback={<div style={{ padding: '50px', textAlign: 'center' }}>Loading Designer...</div>}><Designer /></Suspense></PrivateRoute>} />
        <Route path="/settings" element={<PrivateRoute><WithUser><Settings /></WithUser></PrivateRoute>} />
        
        <Route path="/admin" element={<AdminRoute><WithUser><AdminPanel /></WithUser></AdminRoute>} />
        <Route path="/" element={<Navigate to="/dashboard" />} />
      </Routes>
    </Router>
  )
}

export default App
