import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { errorText } from '../api/api'
import { useAuthStore } from '../store/authStore'
import { FRAME_DEPTHS, HEIGHTS, STANDARD_SIZE, THICKNESSES, WIDTHS } from '../doorSizes'
import { inCentimeters } from '../format'
import Modal from './Modal'
import './RequestForm.css'

const SIZES = { door_width: WIDTHS, door_height: HEIGHTS, door_thickness: THICKNESSES, frame_thickness: FRAME_DEPTHS }

// A request that was already sent shows its saved values, a new one the details from the customer's profile
function startValues(project, user) {
  const contact = project.id ? project : {
    company_name: user?.company_name, client_full_name: user?.full_name, client_phone: user?.phone_number,
    delivery_address: user?.default_delivery_address,
  }
  return {
    name: project.name || '',
    company_name: contact.company_name || '',
    client_full_name: contact.client_full_name || '',
    client_phone: contact.client_phone || '',
    quantity: project.quantity || 1,
    door_width: project.door_width || STANDARD_SIZE.door_width,
    door_height: project.door_height || STANDARD_SIZE.door_height,
    door_thickness: project.door_thickness || STANDARD_SIZE.door_thickness,
    frame_thickness: project.frame_thickness || STANDARD_SIZE.frame_thickness,
    delivery_method: project.delivery_method || 'pickup',
    delivery_address: contact.delivery_address || '',
  }
}

function RequestForm({ project, onSave, onCancel }) {
  const user = useAuthStore((state) => state.user)
  const { t } = useTranslation()
  const [formData, setFormData] = useState(() => startValues(project, user))
  const [empty, setEmpty] = useState([]) // needed fields that hold only spaces
  const [failure, setFailure] = useState('')
  const [loading, setLoading] = useState(false)
  const autoName = formData.company_name.trim() && t('form.autoName', { company: formData.company_name.trim() }).slice(0, 255)

  const set = (name, value) => {
    setFormData((before) => ({ ...before, [name]: value }))
    setEmpty((before) => before.filter((field) => field !== name))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    const needed = ['company_name', 'client_full_name', 'client_phone']
    if (formData.delivery_method === 'delivery') needed.push('delivery_address')
    const missing = needed.filter((name) => !formData[name].trim())
    setEmpty(missing)
    if (missing.length) return

    setLoading(true)
    setFailure('')
    try {
      await onSave({ ...project, ...formData, name: formData.name.trim() || autoName, quantity: Number(formData.quantity) })
    } catch (error) {
      setFailure(errorText(error))
      setLoading(false)
    }
  }

  const field = (name, { label = t(`form.${name}`), hint, ...options }) => {
    const Field = options.rows ? 'textarea' : 'input'
    const wrong = empty.includes(name)
    return (
      <div className="field">
        <label htmlFor={`request-${name}`}>{label}</label>
        <Field
          id={`request-${name}`} name={name} value={formData[name]} onChange={(e) => set(name, e.target.value)}
          aria-invalid={wrong} aria-describedby={wrong || hint ? `request-${name}-hint` : undefined} {...options}
        />
        {(wrong || hint) && <small id={`request-${name}-hint`} className={wrong ? 'wrong' : ''}>{wrong ? t('fields.required') : hint}</small>}
      </div>
    )
  }

  // An older request can have a size that is not in the list any more. It stays selectable, so nothing changes by itself.
  const size = (name) => {
    const sizes = SIZES[name].includes(formData[name]) ? SIZES[name] : [formData[name], ...SIZES[name]]
    return (
      <div className="field" key={name}>
        <label htmlFor={`request-${name}`}>{t(`form.${name}`)}</label>
        <select id={`request-${name}`} name={name} value={formData[name]} onChange={(e) => set(name, Number(e.target.value))}>
          {sizes.map((value) => <option key={value} value={value}>{inCentimeters(value)}</option>)}
        </select>
      </div>
    )
  }

  const delivery = (value, text) => (
    <label className="check">
      <input type="radio" name="delivery_method" value={value} checked={formData.delivery_method === value} onChange={() => set('delivery_method', value)} />
      <span>{text}</span>
    </label>
  )

  return (
    <Modal title={t('form.title')} onClose={onCancel}>
      <form className="request-form" onSubmit={handleSubmit}>
        {field('name', { type: 'text', hint: autoName && t('form.nameHint', { name: autoName }), maxLength: 255, autoComplete: 'off' })}

        <fieldset>
          <legend>{t('form.client')}</legend>
          {field('company_name', { type: 'text', required: true, maxLength: 255, autoComplete: 'organization' })}
          {field('client_full_name', { type: 'text', required: true, maxLength: 255, autoComplete: 'name' })}
          {field('client_phone', { type: 'tel', hint: t('form.phoneHint'), required: true, maxLength: 50, autoComplete: 'tel' })}
        </fieldset>

        <fieldset>
          <legend>{t('form.door')}</legend>
          {field('quantity', { type: 'number', hint: t('form.quantityHint'), required: true, min: 1, max: 10 })}
          <div className="request-sizes">{Object.keys(SIZES).map(size)}</div>
        </fieldset>

        <fieldset>
          <legend>{t('form.delivery')}</legend>
          {delivery('pickup', t('form.pickup'))}
          {delivery('delivery', t('form.deliver'))}
          {formData.delivery_method === 'delivery' && field('delivery_address', { rows: 3, required: true, maxLength: 2000, autoComplete: 'street-address' })}
        </fieldset>

        {failure && <div className="message wrong" role="alert">{failure}</div>}
        <div className="modal-actions">
          <button type="button" className="button second" onClick={onCancel} disabled={loading}>{t('app.cancel')}</button>
          <button type="submit" className="button" disabled={loading}>
            {t(loading ? 'form.sending' : project.id ? 'form.save' : 'form.send')}
          </button>
        </div>
      </form>
    </Modal>
  )
}

export default RequestForm
