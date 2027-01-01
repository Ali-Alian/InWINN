import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import api from '../api/api'

function ResetPassword() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token')
  const navigate = useNavigate()
  
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [message, setMessage] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (newPassword !== confirmPassword) {
      setMessage("Passwords do not match.")
      return
    }
    try {
      await api.post('/api/auth/reset-password', {
        token: token,
        new_password: newPassword,
        confirm_password: confirmPassword
      })
      setMessage('Password successfully reset! Redirecting to login...')
      setTimeout(() => navigate('/login'), 2500)
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Failed to reset password.')
    }
  }

  if (!token) return <div className="auth-container"><p>Invalid or missing reset token.</p></div>

  return (
    <div className="auth-container">
      <form onSubmit={handleSubmit} className="auth-form">
        <h2>Enter New Password</h2>
        <p style={{ marginBottom: '1rem' }}>At least 8 characters</p>
        <div className="form-group">
          <input type="password" placeholder="New Password" minLength="8" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} required />
        </div>
        <div className="form-group">
          <input type="password" placeholder="Confirm Password" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} required />
        </div>
        <button type="submit" className="btn-primary" style={{ width: '100%' }}>Reset Password</button>
        {message && <p style={{ marginTop: '1rem', textAlign: 'center', color: '#4f46e5' }}>{message}</p>}
      </form>
    </div>
  )
}
export default ResetPassword
