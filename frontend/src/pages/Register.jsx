import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Trans, useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import AuthPage from '../components/AuthPage'
import { tell } from '../messages'

function Register() {
  const [formData, setFormData] = useState({
    full_name: '',
    email: '',
    password: '',
    confirm_password: '',
    phone_number: '',
    accept_terms: false,
    accept_privacy: false,
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const { t } = useTranslation()
  const register = useAuthStore((state) => state.register)

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target
    setFormData((prev) => ({ ...prev, [name]: type === 'checkbox' ? checked : value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (formData.password !== formData.confirm_password) {
      setError(t('register.passwordsDiffer'))
      return
    }

    setLoading(true)
    const result = await register(formData)
    setLoading(false)

    if (result.success) {
      tell(t('register.done'))
      navigate('/login')
    } else {
      setError(result.error)
    }
  }

  const field = (name, options) => (
    <div className="field">
      <label htmlFor={name}>{t(`register.${name}`)}</label>
      <input id={name} name={name} value={formData[name]} onChange={handleChange} {...options} />
      {options.minLength && <small>{t('register.passwordHint')}</small>}
    </div>
  )
  const box = (name, address) => (
    <label className="check">
      <input type="checkbox" name={name} checked={formData[name]} onChange={handleChange} required />
      <span><Trans i18nKey={`register.${name}`} components={{ a: <Link className="link" to={address} target="_blank" /> }} /></span>
    </label>
  )

  return (
    <AuthPage title={t('register.title')}>
      <form onSubmit={handleSubmit}>
        {field('full_name', { type: 'text', required: true, maxLength: 255, autoComplete: 'name' })}
        {field('email', { type: 'email', required: true, autoComplete: 'email' })}
        {field('phone_number', { type: 'tel', maxLength: 20, autoComplete: 'tel' })}
        {field('password', { type: 'password', required: true, minLength: 8, autoComplete: 'new-password' })}
        {field('confirm_password', { type: 'password', required: true, autoComplete: 'new-password' })}
        {box('accept_terms', '/terms')}
        {box('accept_privacy', '/privacy')}
        {error && <div className="message wrong" role="alert" style={{ marginTop: 12 }}>{error}</div>}
        <button type="submit" className="button wide" style={{ marginTop: 12 }} disabled={loading}>
          {loading ? t('register.submitting') : t('register.submit')}
        </button>
      </form>
      <p className="auth-end">{t('register.haveAccount')} <Link className="link" to="/login">{t('register.login')}</Link></p>
    </AuthPage>
  )
}

export default Register
