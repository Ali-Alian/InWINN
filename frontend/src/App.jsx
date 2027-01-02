import { lazy, Suspense, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from './store/authStore'
import Messages from './components/Messages'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import AdminPanel from './pages/AdminPanel'
import Settings from './pages/Settings'
import ForgotPassword from './pages/ForgotPassword'
import ResetPassword from './pages/ResetPassword'
import VerifyEmail from './pages/VerifyEmail'

// The 3D designer and the long texts load only when someone opens them.
const Designer = lazy(() => import('./pages/Designer'))
const Legal = lazy(() => import('./pages/Legal'))

function Loading() {
  const { t } = useTranslation()
  return <p className="empty" role="status">{t('app.loading')}</p>
}

function PrivateRoute({ children }) {
  const { isAuthenticated } = useAuthStore()
  return isAuthenticated ? children : <Navigate to="/login" />
}

// For pages that can't start without the account. After a refresh it has to be loaded first.
function WithUser({ children }) {
  const { user } = useAuthStore()
  return user ? children : <Loading />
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
        <Route path="/terms" element={<Suspense fallback={<Loading />}><Legal name="terms" /></Suspense>} />
        <Route path="/privacy" element={<Suspense fallback={<Loading />}><Legal name="privacy" /></Suspense>} />

        <Route path="/dashboard" element={<PrivateRoute><Dashboard /></PrivateRoute>} />
        <Route path="/designer" element={<PrivateRoute><Suspense fallback={<Loading />}><Designer /></Suspense></PrivateRoute>} />
        <Route path="/settings" element={<PrivateRoute><WithUser><Settings /></WithUser></PrivateRoute>} />

        <Route path="/admin" element={<AdminRoute><WithUser><AdminPanel /></WithUser></AdminRoute>} />
        <Route path="*" element={<Navigate to="/dashboard" />} />
      </Routes>
      <Messages />
    </Router>
  )
}

export default App
