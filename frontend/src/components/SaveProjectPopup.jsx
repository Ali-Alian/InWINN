import { useState } from 'react'
import { createPortal } from 'react-dom'
import { FRAME_DEPTHS, HEIGHTS, inCentimeters, STANDARD_SIZE, THICKNESSES, WIDTHS } from '../doorSizes'
import './SaveProjectPopup.css'

// An older request can have a size that is not in the list any more. It stays selectable, so nothing changes by itself.
function SizeField({ label, name, sizes, value, onChange }) {
  const choices = sizes.includes(value) ? sizes : [value, ...sizes]
  return (
    <div className="form-field">
      <label htmlFor={`popup-${name}`}>{label}</label>
      <select id={`popup-${name}`} name={name} value={value} onChange={(e) => onChange(name, Number(e.target.value))}>
        {choices.map((size) => <option key={size} value={size}>{inCentimeters(size)}</option>)}
      </select>
    </div>
  )
}

function SaveProjectPopup({ project, onSave, onCancel }) {
  const [formData, setFormData] = useState({
    name: project?.name || '',
    company_name: '',
    client_full_name: '',
    client_phone: '',
    quantity: 1,
    door_width: project?.door_width || STANDARD_SIZE.door_width,
    door_height: project?.door_height || STANDARD_SIZE.door_height,
    door_thickness: project?.door_thickness || STANDARD_SIZE.door_thickness,
    frame_thickness: project?.frame_thickness || STANDARD_SIZE.frame_thickness,
    delivery_method: 'pickup',
    delivery_address: ''
  })
  
  const [errors, setErrors] = useState({})
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => {
    const { name, value, type } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: type === 'number' ? parseFloat(value) || 0 : value
    }))
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }))
    }
  }

  const setSize = (name, value) => setFormData((prev) => ({ ...prev, [name]: value }))

  const validate = () => {
    const newErrors = {}
    if (!formData.company_name.trim()) newErrors.company_name = 'Company name is required'
    if (!formData.client_full_name.trim()) newErrors.client_full_name = 'Client name is required'
    if (!formData.client_phone.trim()) newErrors.client_phone = 'Phone number is required'
    if (formData.quantity < 1 || formData.quantity > 10) newErrors.quantity = 'Quantity must be between 1 and 10'
    if (formData.delivery_method === 'delivery' && !formData.delivery_address.trim()) newErrors.delivery_address = 'Delivery address is required'
    
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    e.stopPropagation()
    
    if (!validate()) return
    
    setLoading(true)
    
    try {
      const projectData = {
        ...project,
        ...formData,
        name: formData.name.trim() || `${formData.company_name} Door Design`
      }
      
      await onSave(projectData)
    } catch (error) {
      console.error('Save failed:', error)
      alert('Failed to save project: ' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  const handleOverlayClick = (e) => {
    if (e.target.classList.contains('popup-overlay')) {
      onCancel()
    }
  }

  const popupContent = (
    <div className="popup-overlay" onClick={handleOverlayClick}>
      <div className="popup-container" onClick={(e) => e.stopPropagation()}>
        <div className="popup-header">
          <h2>Your Request</h2>
          <button 
            type="button"
            className="popup-close" 
            onClick={onCancel} 
            disabled={loading}
          >
            ×
          </button>
        </div>
        
        <form onSubmit={handleSubmit} className="popup-form">
          <div className="form-section">
            <h3>Request Name</h3>
            <div className="form-field">
              <label htmlFor="popup-name">Name (optional)</label>
              <input
                id="popup-name"
                type="text"
                name="name"
                value={formData.name}
                onChange={handleChange}
                placeholder="Leave empty to auto-generate"
                autoComplete="off"
              />
              <small>If left empty, will be: "{formData.company_name || 'Company'} Door Design"</small>
            </div>
          </div>

          <div className="form-section">
            <h3>Client Details</h3>
            <div className="form-field">
              <label htmlFor="popup-company">Company Name *</label>
              <input
                id="popup-company"
                type="text"
                name="company_name"
                value={formData.company_name}
                onChange={handleChange}
                required
                autoComplete="organization"
                className={errors.company_name ? 'error' : ''}
              />
              {errors.company_name && <span className="error-text">{errors.company_name}</span>}
            </div>

            <div className="form-field">
              <label htmlFor="popup-client">Client Full Name *</label>
              <input
                id="popup-client"
                type="text"
                name="client_full_name"
                value={formData.client_full_name}
                onChange={handleChange}
                required
                autoComplete="name"
                className={errors.client_full_name ? 'error' : ''}
              />
              {errors.client_full_name && <span className="error-text">{errors.client_full_name}</span>}
            </div>

            <div className="form-field">
              <label htmlFor="popup-phone">Phone Number *</label>
              <input
                id="popup-phone"
                type="tel"
                name="client_phone"
                value={formData.client_phone}
                onChange={handleChange}
                placeholder="+971 50 123 4567"
                required
                autoComplete="tel"
                className={errors.client_phone ? 'error' : ''}
              />
              {errors.client_phone && <span className="error-text">{errors.client_phone}</span>}
              <small>Format: +[country code] [number] (e.g., +971, +98, +968, +966, +974)</small>
            </div>

            <div className="form-field">
              <label htmlFor="popup-quantity">Quantity (Number of Doors) *</label>
              <input
                id="popup-quantity"
                type="number"
                name="quantity"
                value={formData.quantity}
                onChange={handleChange}
                min="1"
                max="10"
                required
                className={errors.quantity ? 'error' : ''}
              />
              {errors.quantity && <span className="error-text">{errors.quantity}</span>}
              <small>Maximum 10 doors per order</small>
            </div>
          </div>

          <div className="form-section">
            <h3>Door Size</h3>
            <div className="form-row">
              <SizeField label="Width" name="door_width" sizes={WIDTHS} value={formData.door_width} onChange={setSize} />
              <SizeField label="Height" name="door_height" sizes={HEIGHTS} value={formData.door_height} onChange={setSize} />
              <SizeField label="Thickness" name="door_thickness" sizes={THICKNESSES} value={formData.door_thickness} onChange={setSize} />
              <SizeField label="Frame depth" name="frame_thickness" sizes={FRAME_DEPTHS} value={formData.frame_thickness} onChange={setSize} />
            </div>
          </div>

          <div className="form-section">
            <h3>Delivery Method</h3>
            <div className="form-field">
              <label>
                <input
                  type="radio"
                  name="delivery_method"
                  value="pickup"
                  checked={formData.delivery_method === 'pickup'}
                  onChange={handleChange}
                />
                <span>Self Pickup</span>
              </label>
              
              <label>
                <input
                  type="radio"
                  name="delivery_method"
                  value="delivery"
                  checked={formData.delivery_method === 'delivery'}
                  onChange={handleChange}
                />
                <span>Delivery</span>
              </label>
            </div>

            {formData.delivery_method === 'delivery' && (
              <div className="form-field">
                <label htmlFor="popup-address">Delivery Address *</label>
                <textarea
                  id="popup-address"
                  name="delivery_address"
                  value={formData.delivery_address}
                  onChange={handleChange}
                  rows="3"
                  placeholder="Enter full delivery address"
                  required
                  className={errors.delivery_address ? 'error' : ''}
                />
                {errors.delivery_address && <span className="error-text">{errors.delivery_address}</span>}
              </div>
            )}
          </div>

          <div className="popup-actions">
            <button 
              type="button" 
              onClick={onCancel} 
              disabled={loading} 
              className="btn-secondary"
            >
              Cancel
            </button>
            <button 
              type="submit" 
              disabled={loading} 
              className="btn-primary"
            >
              {loading ? 'Sending...' : project?.id ? 'Save Changes' : 'Send Request'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )

  // This is the magic teleport function that fixes the overlapping bugs
  return createPortal(popupContent, document.body)
}

export default SaveProjectPopup