import { useTranslation } from 'react-i18next'
import { LANGUAGES, pickLanguage } from '../language'
import Icon from './Icon'

function LanguageMenu() {
  const { t, i18n } = useTranslation()
  return (
    <div className="language">
      <Icon name="globe" />
      <select aria-label={t('app.language')} value={i18n.language} onChange={(e) => pickLanguage(e.target.value)}>
        {Object.entries(LANGUAGES).map(([code, name]) => <option key={code} value={code}>{name}</option>)}
      </select>
    </div>
  )
}

export default LanguageMenu
