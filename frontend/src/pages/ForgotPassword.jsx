import { useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/api'

function ForgotPassword() {
  const [email, setEmail] = useState('')
  const [message, setMessage] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await api.post('/api/auth/forgot-password', { email })
      setMessage('If an account exists, a reset link has been sent to your email.')
    } catch (err) {
      setMessage('Failed to process request.')
    }
  }

  return (
    <div className="forget-password-container">
        
      <form onSubmit={handleSubmit} className="auth-form">
        <h2>Reset Password</h2>

        <p style={{ marginBottom: '1rem', color: '#060606' }}>Enter your email address and we will send you a link to reset your password.</p>
        <div className="form-group">
         <input className="form-input" type="email" placeholder="Email Address" value={email} onChange={(e) => setEmail(e.target.value)}required/>
        </div>
        <button type="submit" className="btn-primary" style={{ width: '100%' }}>Send Reset Link</button>
        {message && <p style={{ marginTop: '1rem', color: '#4f46e5', fontWeight: 'bold', textAlign: 'center' }}>{message}</p>}
        <div className="auth-links" style={{ marginTop: '1rem', textAlign: 'center' }}>
          <Link to="/login">Back to Login</Link>
        </div>
      </form>
    </div>
    
  )
}
export default ForgotPassword

