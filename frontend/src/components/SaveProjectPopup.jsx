import { useState } from 'react'
import './SaveProjectPopup.css'

function SaveProjectPopup({ project, onSave, onCancel }) {
  const [formData, setFormData] = useState({
    name: project?.name || '',
    company_name: '',
    client_full_name: '',
    client_phone: '',
    quantity: 1,
    door_width: project?.door_width || 1.5,
    door_height: project?.door_height || 2.2,
    door_thickness: project?.door_thickness || 0.05,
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
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }))
    }
  }

  const validate = () => {
    const newErrors = {}
    
    if (!formData.company_name.trim()) {
      newErrors.company_name = 'Company name is required'
    }
    
    if (!formData.client_full_name.trim()) {
      newErrors.client_full_name = 'Client name is required'
    }
    
    if (!formData.client_phone.trim()) {
      newErrors.client_phone = 'Phone number is required'
    }
    
    if (formData.quantity < 1 || formData.quantity > 10) {
      newErrors.quantity = 'Quantity must be between 1 and 10'
    }
    
    if (formData.door_width <= 0 || formData.door_width > 5) {
      newErrors.door_width = 'Width must be between 0 and 5 meters'
    }
    
    if (formData.door_height <= 0 || formData.door_height > 5) {
      newErrors.door_height = 'Height must be between 0 and 5 meters'
    }
    
    if (formData.door_thickness <= 0 || formData.door_thickness > 0.5) {
      newErrors.door_thickness = 'Thickness must be between 0 and 0.5 meters'
    }
    
    if (formData.delivery_method === 'delivery' && !formData.delivery_address.trim()) {
      newErrors.delivery_address = 'Delivery address is required'
    }
    
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    e.stopPropagation()
    
    console.log('Form submit clicked')
    
    if (!validate()) {
      console.log('Validation failed:', errors)
      return
    }
    
    setLoading(true)
    
    try {
      // Auto-generate name if empty
      const projectData = {
        ...project,
        ...formData,
        name: formData.name.trim() || `${formData.company_name} - Door Design`
      }
      
      console.log('Saving project:', projectData)
      await onSave(projectData)
    } catch (error) {
      console.error('Save failed:', error)
      alert('Failed to save project: ' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  const handleOverlayClick = (e) => {
    // Only close if clicking the dark overlay, not the popup itself
    if (e.target.classList.contains('popup-overlay')) {
      onCancel()
    }
  }

  return (
    <div className="popup-overlay" onClick={handleOverlayClick}>
      <div className="popup-container" onClick={(e) => e.stopPropagation()}>
        <div className="popup-header">
          <h2>Save Project</h2>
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
            <h3>Project Information</h3>
            
            <div className="form-field">
              <label htmlFor="popup-name">Project Name (optional)</label>
              <input
                id="popup-name"
                type="text"
                name="name"
                value={formData.name}
                onChange={handleChange}
                placeholder="Leave empty to auto-generate"
                autoComplete="off"
              />
              <small>If left empty, will be: "{formData.company_name || 'Company'} - Door Design"</small>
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
            <h3>Door Dimensions</h3>
            
            <div className="form-row">
              <div className="form-field">
                <label htmlFor="popup-width">Width (m) *</label>
                <input
                  id="popup-width"
                  type="number"
                  name="door_width"
                  value={formData.door_width}
                  onChange={handleChange}
                  step="0.01"
                  min="0.1"
                  max="5"
                  required
                  className={errors.door_width ? 'error' : ''}
                />
                {errors.door_width && <span className="error-text">{errors.door_width}</span>}
              </div>

              <div className="form-field">
                <label htmlFor="popup-height">Height (m) *</label>
                <input
                  id="popup-height"
                  type="number"
                  name="door_height"
                  value={formData.door_height}
                  onChange={handleChange}
                  step="0.01"
                  min="0.1"
                  max="5"
                  required
                  className={errors.door_height ? 'error' : ''}
                />
                {errors.door_height && <span className="error-text">{errors.door_height}</span>}
              </div>

              <div className="form-field">
                <label htmlFor="popup-thickness">Thickness (m) *</label>
                <input
                  id="popup-thickness"
                  type="number"
                  name="door_thickness"
                  value={formData.door_thickness}
                  onChange={handleChange}
                  step="0.001"
                  min="0.01"
                  max="0.5"
                  required
                  className={errors.door_thickness ? 'error' : ''}
                />
                {errors.door_thickness && <span className="error-text">{errors.door_thickness}</span>}
              </div>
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
              {loading ? 'Saving...' : 'Save Project'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default SaveProjectPopup