import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import api from '../api/api'
import './Login.css'

function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [unverified, setUnverified] = useState(false) // then the page offers the verification email again
  const [notice, setNotice] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const { t } = useTranslation()
  const login = useAuthStore((state) => state.login)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setNotice('')
    setUnverified(false)
    setLoading(true)

    const result = await login(email, password)
    setLoading(false)

    if (result.success) {
      navigate('/dashboard')
    } else {
      setError(result.error)
      setUnverified(result.unverified)
    }
  }

  const sendAgain = async () => {
    setError('')
    setUnverified(false)
    try {
      await api.post('/api/auth/resend-verification', { email })
      setNotice(t('login.emailSent'))
    } catch {
      setError(t('login.emailFailed'))
      setUnverified(true)
    }
  }

  return (
    <div className="login-container">
      <div className="login-card">
        <h1>{t('login.appName')}</h1>
        <h2>{t('login.title')}</h2>
        {error && <div className="error-message">{error}</div>}
        {unverified && <button type="button" className="send-again" onClick={sendAgain}>{t('login.sendEmailAgain')}</button>}
        {notice && <div className="notice-message" role="status">{notice}</div>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">{t('login.email')}</label>
            <input
              type="email"
              id="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div className="form-group">
            <label htmlFor="password">{t('login.password')}</label>
            <input
              type="password"
              id="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          {/* This is the new link we were missing! */}
        <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '1.5rem' }}>
          <Link to="/forgot-password" style={{ fontSize: '0.85rem', color: '#4f46e5', textDecoration: 'none', fontWeight: '500' }}>
            {t('login.forgotPassword')}
          </Link>
        </div>
          <button type="submit" disabled={loading}>
            {loading ? t('login.submitting') : t('login.submit')}
          </button>
        </form>
        <p className="register-link">
          {t('login.noAccount')} <Link to="/register">{t('login.register')}</Link>
        </p>
      </div>
    </div>
  )
}

export default Login
