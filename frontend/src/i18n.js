import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import en from './locales/en.json'
import ar from './locales/ar.json'
import fa from './locales/fa.json'

// To change the language anywhere in the app: i18n.changeLanguage('ar')
i18n.on('languageChanged', (language) => {
  document.documentElement.lang = language
  document.documentElement.dir = i18n.dir(language) // right to left for Arabic and Persian
  localStorage.setItem('language', language)
})

i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, ar: { translation: ar }, fa: { translation: fa } },
  lng: localStorage.getItem('language') || 'en',
  fallbackLng: 'en',
  interpolation: { escapeValue: false }, // React already makes inserted text safe
})
