import React from 'react'

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  componentDidCatch(error, errorInfo) {
    // Only log to console, no "fetch" calls to port 7242
    console.error('ErrorBoundary caught an error:', error, errorInfo)
    this.props.onError?.()
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback || (
        <div style={{ padding: '20px', color: 'red', textAlign: 'center' }}>
            <h3>Something went wrong.</h3>
            <p>{this.state.error?.message}</p>
            <button onClick={() => window.location.reload()} style={{marginTop: '10px', padding: '8px 16px', cursor: 'pointer'}}>
                Reload Page
            </button>
        </div>
      )
    }

    return this.props.children
  }
}

export default ErrorBoundary