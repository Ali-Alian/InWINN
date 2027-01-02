// How names, sizes and dates are written in the current language
import i18n from './i18n'

// The name of a design or color. English if there is no other name.
export const nameOf = (item) => item?.[`name_${i18n.language}`] || item?.name

export const inCentimeters = (meters) => i18n.t('units.cm', { size: Math.round(meters * 1000) / 10 })

// Width, height and thickness. The invisible marks keep this order in Arabic and Persian.
export const sizeOf = (request) => {
  const sizes = [request.door_width, request.door_height, request.door_thickness].map((size) => Math.round(size * 1000) / 10)
  return i18n.t('units.cm', { size: `\u2066${sizes.join(' × ')}\u2069` })
}

// Persian dates use the calendar of Iran. The digits are the same everywhere, as in sizes and phone numbers.
export const dateOf = (time) => new Date(time).toLocaleDateString(`${i18n.language}-u-nu-latn`, { dateStyle: 'medium' })
