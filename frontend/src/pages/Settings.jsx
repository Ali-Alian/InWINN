import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import api from '../api/api'

function Settings() {
  const { user, fetchUser } = useAuthStore()
  const navigate = useNavigate()
  
  const [formData, setFormData] = useState({
    full_name: '',
    phone_number: '',
    company_name: '',
    default_delivery_address: ''
  })
  const [message, setMessage] = useState('')

  useEffect(() => {
    if (user) {
      setFormData({
        full_name: user.full_name || '',
        phone_number: user.phone_number || '',
        company_name: user.company_name || '',
        default_delivery_address: user.default_delivery_address || ''
      })
    }
  }, [user])

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await api.put('/api/auth/me', formData)
      await fetchUser() // Update global state
      setMessage('Profile updated successfully!')
      setTimeout(() => navigate('/dashboard'), 2000)
    } catch (err) {
      setMessage('Failed to update profile.')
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
          <input type="tel" value={formData.phone_number} onChange={(e) => setFormData({...formData, phone_number: e.target.value})} />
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
    </div>
  )
}
export default Settings