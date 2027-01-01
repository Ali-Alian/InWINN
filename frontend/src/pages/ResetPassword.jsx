import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import api, { errorText } from '../api/api'
import AuthPage from '../components/AuthPage'
import { tell } from '../messages'

function ResetPassword() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token')
  const navigate = useNavigate()
  const { t } = useTranslation()

  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (newPassword !== confirmPassword) {
      setError(t('register.passwordsDiffer'))
      return
    }
    try {
      await api.post('/api/auth/reset-password', { token, new_password: newPassword, confirm_password: confirmPassword })
      tell(t('reset.done'))
      navigate('/login')
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <AuthPage title={t('reset.title')}>
      {token ? (
        <form onSubmit={handleSubmit}>
          <div className="field">
            <label htmlFor="new-password">{t('reset.newPassword')}</label>
            <input id="new-password" type="password" minLength="8" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} required autoComplete="new-password" />
            <small>{t('register.passwordHint')}</small>
          </div>
          <div className="field">
            <label htmlFor="confirm-password">{t('register.confirm_password')}</label>
            <input id="confirm-password" type="password" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} required autoComplete="new-password" />
          </div>
          {error && <div className="message wrong" role="alert">{error}</div>}
          <button type="submit" className="button wide">{t('reset.submit')}</button>
        </form>
      ) : (
        <div className="message wrong" role="alert">{t('reset.badLink')}</div>
      )}
      <p className="auth-end"><Link className="link" to="/login">{t('forgot.back')}</Link></p>
    </AuthPage>
  )
}

export default ResetPassword
