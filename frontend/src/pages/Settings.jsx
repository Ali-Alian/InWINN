import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import api from '../api/api'

// Apple and Google ask for this in every app with accounts
function DeleteAccount() {
  const [open, setOpen] = useState(false)
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const logout = useAuthStore((state) => state.logout)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/api/auth/delete-account', { password })
      logout() // goes to the login page
    } catch (err) {
      setError(err.response?.data?.detail || 'The account could not be deleted. Please try again.')
    }
  }

  if (!open) return <button type="button" className="btn-secondary" onClick={() => setOpen(true)} style={{ width: '100%', marginTop: '2rem' }}>Delete my account</button>
  return (
    <form onSubmit={handleSubmit} className="auth-form" style={{ maxWidth: '500px', marginTop: '2rem' }}>
      <h2>Delete my account</h2>
      <p style={{ marginBottom: '1rem' }}>
        This deletes your account and your requests for good. InWinn keeps only approved requests, because these doors are being made.
      </p>
      <div className="form-group">
        <label htmlFor="delete-password">Your password</label>
        <input id="delete-password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required autoComplete="current-password" />
      </div>
      {error && <div className="error-message" role="alert">{error}</div>}
      <button type="submit" style={{ width: '100%', background: '#b91c1c' }}>Delete my account for good</button>
      <button type="button" className="btn-secondary" onClick={() => setOpen(false)} style={{ width: '100%', marginTop: '0.5rem' }}>Keep my account</button>
    </form>
  )
}

function Settings() {
  const { user, fetchUser } = useAuthStore()
  const navigate = useNavigate()
  
  const [formData, setFormData] = useState({
    full_name: user.full_name || '',
    phone_number: user.phone_number || '',
    company_name: user.company_name || '',
    default_delivery_address: user.default_delivery_address || ''
  })
  const [message, setMessage] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await api.put('/api/auth/me', formData)
      await fetchUser() // Update global state
      setMessage('Profile updated successfully!')
      setTimeout(() => navigate('/dashboard'), 2000)
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Failed to update profile.')
    }
  }

  return (
    <div className="auth-container">
      <form onSubmit={handleSubmit} className="auth-form" style={{ maxWidth: '500px' }}>
        <h2>Profile Settings</h2>
        
        <div className="form-group">
          <label>Full Name</label>
          <input type="text" value={formData.full_name} onChange={(e) => setFormData({...formData, full_name: e.target.value})} required />
        </div>
        
        <div className="form-group">
          <label>Phone Number</label>
          <input type="tel" maxLength="20" value={formData.phone_number} onChange={(e) => setFormData({...formData, phone_number: e.target.value})} />
        </div>

        <div className="form-group">
          <label>Default Company Name</label>
          <input type="text" value={formData.company_name} onChange={(e) => setFormData({...formData, company_name: e.target.value})} />
        </div>

        <div className="form-group">
          <label>Default Delivery Address</label>
          <textarea rows="3" value={formData.default_delivery_address} onChange={(e) => setFormData({...formData, default_delivery_address: e.target.value})} />
        </div>

        <button type="submit" className="btn-primary" style={{ width: '100%', marginTop: '1rem' }}>Save Settings</button>
        <button type="button" className="btn-secondary" onClick={() => navigate('/dashboard')} style={{ width: '100%', marginTop: '0.5rem' }}>Cancel</button>
        
        {message && <p style={{ marginTop: '1rem', textAlign: 'center', color: '#4f46e5', fontWeight: 'bold' }}>{message}</p>}
      </form>
      {!user.is_admin && <DeleteAccount />}
    </div>
  )
}
export default Settings
