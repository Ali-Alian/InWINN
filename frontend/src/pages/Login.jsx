import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import api from '../api/api'
import AuthPage from '../components/AuthPage'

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
    <AuthPage title={t('login.title')}>
      {error && <div className="message wrong" role="alert">{error}</div>}
      {unverified && <button type="button" className="button second wide" style={{ marginBottom: 18 }} onClick={sendAgain}>{t('login.sendEmailAgain')}</button>}
      {notice && <div className="message" role="status">{notice}</div>}
      <form onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="email">{t('login.email')}</label>
          <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoComplete="email" />
        </div>
        <div className="field">
          <label htmlFor="password">{t('login.password')}</label>
          <input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required autoComplete="current-password" />
        </div>
        <div className="field-link"><Link className="link" to="/forgot-password">{t('login.forgotPassword')}</Link></div>
        <button type="submit" className="button wide" disabled={loading}>{loading ? t('login.submitting') : t('login.submit')}</button>
      </form>
      <p className="auth-end">{t('login.noAccount')} <Link className="link" to="/register">{t('login.register')}</Link></p>
    </AuthPage>
  )
}

export default Login
