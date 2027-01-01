import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import en from './locales/en.json'
import ar from './locales/ar.json'
import fa from './locales/fa.json'

// The menu for the language is components/LanguageMenu.jsx
i18n.on('languageChanged', (language) => {
  document.documentElement.lang = language
  document.documentElement.dir = i18n.dir(language) // right to left for Arabic and Persian
  localStorage.setItem('language', language)
})

const resources = { en: { translation: en }, ar: { translation: ar }, fa: { translation: fa } }
const ofBrowser = navigator.language.slice(0, 2) // for the first visit

i18n.use(initReactI18next).init({
  resources,
  lng: localStorage.getItem('language') || (resources[ofBrowser] ? ofBrowser : 'en'),
  fallbackLng: 'en',
  interpolation: { escapeValue: false }, // React already makes inserted text safe
})

// The browser explains a wrong field in its own language, so the website brings its own words
document.addEventListener('invalid', ({ target }) => {
  const { validity: wrong, type, minLength, min, max } = target
  let text = 'required'
  if (wrong.valueMissing) text = type === 'checkbox' ? 'tick' : 'required'
  else if (wrong.typeMismatch) text = 'email'
  else if (wrong.tooShort) text = 'tooShort'
  else if (type === 'number') text = 'range'
  target.setCustomValidity(i18n.t(`fields.${text}`, { number: minLength, min, max }))
}, true)
document.addEventListener('input', ({ target }) => target.setCustomValidity?.(''), true)

export default i18n
