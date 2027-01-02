import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import api, { errorText } from '../api/api'
import Modal from '../components/Modal'
import LegalLinks from '../components/LegalLinks'
import Page from '../components/Page'
import { tell } from '../messages'

// Apple and Google ask for this in every app with accounts
function DeleteAccount() {
  const [open, setOpen] = useState(false)
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const logout = useAuthStore((state) => state.logout)
  const { t } = useTranslation()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/api/auth/delete-account', { password })
      logout() // goes to the login page
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <section style={{ marginTop: 40 }}>
      <h2>{t('settings.deleteTitle')}</h2>
      <p style={{ margin: '6px 0 16px', color: 'var(--quiet)' }}>{t('settings.deleteText')}</p>
      <button type="button" className="button second danger" onClick={() => setOpen(true)}>{t('settings.deleteTitle')}</button>
      {open && (
        <Modal title={t('settings.deleteTitle')} onClose={() => setOpen(false)}>
          <p>{t('settings.deleteText')}</p>
          <form onSubmit={handleSubmit}>
            <div className="field">
              <label htmlFor="delete-password">{t('settings.yourPassword')}</label>
              <input id="delete-password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required autoComplete="current-password" />
            </div>
            {error && <div className="message wrong" role="alert">{error}</div>}
            <div className="modal-actions">
              <button type="button" className="button second" onClick={() => setOpen(false)}>{t('settings.keep')}</button>
              <button type="submit" className="button danger">{t('settings.deleteForGood')}</button>
            </div>
          </form>
        </Modal>
      )}
    </section>
  )
}

function Settings() {
  const { user, fetchUser } = useAuthStore()
  const { t } = useTranslation()
  const [formData, setFormData] = useState({
    full_name: user.full_name || '',
    phone_number: user.phone_number || '',
    company_name: user.company_name || '',
    default_delivery_address: user.default_delivery_address || '',
  })
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.put('/api/auth/me', formData)
      await fetchUser() // Update global state
      tell(t('settings.saved'))
    } catch (err) {
      setError(errorText(err))
    }
  }

  const field = (name, options) => {
    const Field = options.rows ? 'textarea' : 'input'
    return (
      <div className="field">
        <label htmlFor={name}>{t(`settings.${name}`)}</label>
        <Field id={name} value={formData[name]} onChange={(e) => setFormData({ ...formData, [name]: e.target.value })} {...options} />
      </div>
    )
  }

  return (
    <Page narrow>
      <div className="page-title">
        <div>
          <h1>{t('settings.title')}</h1>
          <p>{t('settings.text')}</p>
        </div>
      </div>
      <form className="card" style={{ padding: 24 }} onSubmit={handleSubmit}>
        {field('full_name', { type: 'text', required: true, maxLength: 255, autoComplete: 'name' })}
        {field('phone_number', { type: 'tel', maxLength: 20, autoComplete: 'tel' })}
        {field('company_name', { type: 'text', maxLength: 255, autoComplete: 'organization' })}
        {field('default_delivery_address', { rows: 3, maxLength: 2000, autoComplete: 'street-address' })}
        {error && <div className="message wrong" role="alert">{error}</div>}
        <button type="submit" className="button">{t('settings.save')}</button>
      </form>
      {!user.is_admin && <DeleteAccount />}
      <LegalLinks />
    </Page>
  )
}

export default Settings
