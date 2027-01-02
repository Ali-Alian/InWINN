import { useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import api, { errorText } from '../api/api'
import AuthPage from '../components/AuthPage'

function VerifyEmail() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token')
  const navigate = useNavigate()
  const { t } = useTranslation()
  const [done, setDone] = useState(false)
  const [error, setError] = useState('')
  const sent = useRef(false)

  useEffect(() => {
    // The link works only once, and the local start runs this twice (React StrictMode)
    if (!token || sent.current) return
    sent.current = true

    const verifyToken = async () => {
      try {
        await api.post('/api/auth/verify-email', { token })
        setDone(true)
        setTimeout(() => navigate('/login'), 3000)
      } catch (err) {
        setError(errorText(err))
      }
    }

    verifyToken()
  }, [token, navigate])

  const problem = token ? error : t('verify.badLink')
  return (
    <AuthPage title={t('verify.title')}>
      <div className={`message ${problem ? 'wrong' : ''}`} role={problem ? 'alert' : 'status'}>
        {problem || (done ? t('verify.done') : t('verify.working'))}
      </div>
      <Link to="/login" className="button wide">{t('verify.login')}</Link>
    </AuthPage>
  )
}

export default VerifyEmail
