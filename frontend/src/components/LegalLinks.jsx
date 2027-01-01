import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'

function LegalLinks() {
  const { t } = useTranslation()
  return (
    <footer className="legal-links">
      <Link className="link" to="/terms">{t('legal.terms')}</Link>
      <Link className="link" to="/privacy">{t('legal.privacy')}</Link>
    </footer>
  )
}

export default LegalLinks
