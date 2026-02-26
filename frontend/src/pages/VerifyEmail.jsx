import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import api from '../api/api'

function VerifyEmail() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token')
  const navigate = useNavigate()
  const [status, setStatus] = useState('Verifying your email...')
  const [isSuccess, setIsSuccess] = useState(false)

  useEffect(() => {
    if (!token) {
      setStatus('Invalid or missing verification token.')
      return
    }

    const verifyToken = async () => {
      try {
        await api.post('/api/auth/verify-email', { token })
        setStatus('Email successfully verified! You can now log in.')
        setIsSuccess(true)
        setTimeout(() => navigate('/login'), 3000)
      } catch (err) {
        setStatus(err.response?.data?.detail || 'Verification failed. The link may be expired.')
      }
    }

    verifyToken()
  }, [token, navigate])

  return (
    <div className="auth-container">
      <div className="auth-form" style={{ textAlign: 'center' }}>
        <h2>Email Verification</h2>
        <p style={{ marginTop: '1rem', color: isSuccess ? '#166534' : '#991b1b', fontWeight: 'bold' }}>
          {status}
        </p>
        <div style={{ marginTop: '2rem' }}>
          <Link to="/login" className="btn-primary" style={{ textDecoration: 'none', padding: '0.75rem 1.5rem', display: 'inline-block' }}>
            Go to Login
          </Link>
        </div>
      </div>
    </div>
  )
}
export default VerifyEmail