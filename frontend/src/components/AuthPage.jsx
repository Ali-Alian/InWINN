import { useTranslation } from 'react-i18next'
import hallway from '../pictures/hallway.webp'
import LanguageMenu from './LanguageMenu'
import LegalLinks from './LegalLinks'
import './AuthPage.css'

// The frame of every page before the login
function AuthPage({ title, children }) {
  const { t } = useTranslation()
  return (
    <div className="auth-page">
      <img className="auth-picture" src={hallway} alt="" />
      <div className="auth-side">
        <header>
          <div className="brand">InWinn<span>{t('app.name')}</span></div>
          <LanguageMenu />
        </header>
        <main>
          <h1>{title}</h1>
          {children}
        </main>
        <LegalLinks />
      </div>
    </div>
  )
}

export default AuthPage
