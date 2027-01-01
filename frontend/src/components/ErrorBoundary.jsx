import React from 'react'
import i18n from '../i18n'

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  componentDidCatch(error, errorInfo) {
    console.error('ErrorBoundary caught an error:', error, errorInfo)
    this.props.onError?.()
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback || (
        <div className="empty" role="alert">
          <p>{i18n.t('app.broken')}</p>
          <button type="button" className="button" onClick={() => window.location.reload()}>{i18n.t('app.reload')}</button>
        </div>
      )
    }

    return this.props.children
  }
}

export default ErrorBoundary
