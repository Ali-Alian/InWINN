import { Link, NavLink } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useAuthStore } from '../store/authStore'
import LanguageMenu from './LanguageMenu'

// The frame of every page after the login, except the designer
function Page({ narrow, children }) {
  const { t } = useTranslation()
  const { user, logout } = useAuthStore()
  return (
    <>
      <header className="top-bar">
        <Link to="/dashboard" className="brand">InWinn</Link>
        <nav>
          <NavLink to="/dashboard">{t('dashboard.title')}</NavLink>
          {user?.is_admin && <NavLink to="/admin">{t('admin.title')}</NavLink>}
          <NavLink to="/settings">{t('settings.title')}</NavLink>
        </nav>
        <LanguageMenu />
        <button type="button" className="button second small" onClick={logout}>{t('app.logout')}</button>
      </header>
      <main className={`page ${narrow ? 'narrow' : ''}`}>{children}</main>
    </>
  )
}

export default Page
