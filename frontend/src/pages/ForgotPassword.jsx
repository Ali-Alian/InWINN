import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import api, { errorText } from '../api/api'
import AuthPage from '../components/AuthPage'

function ForgotPassword() {
  const [email, setEmail] = useState('')
  const [sent, setSent] = useState(false)
  const [error, setError] = useState('')
  const { t } = useTranslation()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSent(false)
    setError('')
    try {
      await api.post('/api/auth/forgot-password', { email })
      setSent(true)
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <AuthPage title={t('forgot.title')}>
      <p>{t('forgot.text')}</p>
      <form onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="email">{t('login.email')}</label>
          <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoComplete="email" />
        </div>
        {sent && <div className="message" role="status">{t('forgot.sent')}</div>}
        {error && <div className="message wrong" role="alert">{error}</div>}
        <button type="submit" className="button wide">{t('forgot.submit')}</button>
      </form>
      <p className="auth-end"><Link className="link" to="/login">{t('forgot.back')}</Link></p>
    </AuthPage>
  )
}

export default ForgotPassword
