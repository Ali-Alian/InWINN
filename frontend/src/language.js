import i18n from './i18n'
import api from './api/api'

export const LANGUAGES = { en: 'English', ar: 'العربية', fa: 'فارسی' }

let picked = false // chosen in the menu, but not yet saved in the account

const save = (language) => {
  api.put('/api/auth/me/language', { language }).then(() => { picked = false }, () => {})
}

export function pickLanguage(language) {
  picked = true
  i18n.changeLanguage(language)
  if (localStorage.getItem('token')) save(language)
}

// After the login the website takes the language of the account, so it is the same on every device.
// A language that was just chosen on the login page wins. An account without a language gets the current one.
export function followAccount(user) {
  if (user.language && !picked) i18n.changeLanguage(user.language)
  else if (user.language !== i18n.language) save(i18n.language)
}
