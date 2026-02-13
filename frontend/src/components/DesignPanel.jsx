import { useState } from 'react'
import './DesignPanel.css'

const TOTAL_DESIGNS = 16

function DesignPanel({ project, woods, doorDesigns, frameDesigns, models3D, onUpdate }) {
  const [activeTab, setActiveTab] = useState('door')

  if (!project) return null

  const isHexColor = (url) => /^#[0-9A-F]{6}$/i.test(url?.trim() || '')

  const getSafeUrl = (url) => {
    if (!url) return ''
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
    if (url.startsWith('http')) return url
    return `${API_URL}${url}`.replace(/ /g, '%20')
  }

  const selectedId = project.door_design_id || 1

  const handlePrev = () => {
    const next = ((selectedId - 2 + TOTAL_DESIGNS) % TOTAL_DESIGNS) + 1
    onUpdate({ door_design_id: next })
  }

  const handleNext = () => {
    const next = (selectedId % TOTAL_DESIGNS) + 1
    onUpdate({ door_design_id: next })
  }

  return (
    <div className="design-panel">
      <div className="panel-tabs">
        <button className={activeTab === 'door'  ? 'active' : ''} onClick={() => setActiveTab('door')}>Door</button>
        <button className={activeTab === 'frame' ? 'active' : ''} onClick={() => setActiveTab('frame')}>Frame</button>
        <button className={activeTab === 'size'  ? 'active' : ''} onClick={() => setActiveTab('size')}>Size</button>
      </div>

      <div className="panel-content">

        {/* ── DOOR TAB ─────────────────────────────────────────────── */}
        {activeTab === 'door' && (
          <div className="panel-section">

            {/* ── Door Design selector ─────────────────────────────── */}
            <h3>Door Design</h3>

            {/* Arrow navigation row */}
            <div className="design-nav">
              <button className="design-nav-btn" onClick={handlePrev}>‹</button>
              <span className="design-nav-counter">Design {selectedId} / {TOTAL_DESIGNS}</span>
              <button className="design-nav-btn" onClick={handleNext}>›</button>
            </div>

            {/* Scrollable grid of all 16 designs */}
            <div className="design-grid-scroll">
              <div className="design-grid">
                {Array.from({ length: TOTAL_DESIGNS }, (_, i) => {
                  const id       = i + 1
                  const match    = doorDesigns.find(d => d.id === id)
                  const isActive = selectedId === id
                  return (
                    <div
                      key={id}
                      className={`design-item ${isActive ? 'selected' : ''}`}
                      onClick={() => onUpdate({ door_design_id: id })}
                      title={match?.name || `Design ${id}`}
                    >
                      {match?.design_url ? (
                        <img src={getSafeUrl(match.design_url)} alt={match.name} />
                      ) : (
                        <div className="design-placeholder">{id}</div>
                      )}
                      <span>{match?.name || `Design ${id}`}</span>
                    </div>
                  )
                })}
              </div>
            </div>

            {/* ── Door color ────────────────────────────────────────── */}
            <h3 style={{ marginTop: '1.5rem' }}>Door Color</h3>
            <div className="wood-grid">
              {woods.map((wood) => (
                <div
                  key={wood.id}
                  className={`wood-item ${project.wood_id === wood.id ? 'selected' : ''}`}
                  onClick={() => onUpdate({ wood_id: wood.id, door_color_url: wood.texture_url })}
                >
                  {isHexColor(wood.texture_url) ? (
                    <div style={{
                      width: '100%', height: '80px',
                      backgroundColor: wood.texture_url,
                      border: '2px solid #ddd', borderRadius: '4px',
                      marginBottom: '0.5rem',
                    }} />
                  ) : (
                    <img src={getSafeUrl(wood.texture_url)} alt={wood.name} />
                  )}
                  <span>{wood.name}</span>
                </div>
              ))}
            </div>

          </div>
        )}

        {/* ── FRAME TAB ────────────────────────────────────────────── */}
        {activeTab === 'frame' && (
          <div className="panel-section">
            <h3>Frame Color</h3>
            <div className="wood-grid">
              {woods.map((wood) => (
                <div
                  key={wood.id}
                  className={`wood-item ${project.frame_color_url === wood.texture_url ? 'selected' : ''}`}
                  onClick={() => onUpdate({ frame_color_url: wood.texture_url })}
                >
                  {isHexColor(wood.texture_url) ? (
                    <div style={{
                      width: '100%', height: '80px',
                      backgroundColor: wood.texture_url,
                      border: '2px solid #ddd', borderRadius: '4px',
                      marginBottom: '0.5rem',
                    }} />
                  ) : (
                    <img src={getSafeUrl(wood.texture_url)} alt={wood.name} />
                  )}
                  <span>{wood.name}</span>
                </div>
              ))}
            </div>
            <h3>Frame Thickness</h3>
            <input
              type="range" min="0.05" max="0.2" step="0.01"
              value={project.frame_thickness}
              onChange={(e) => onUpdate({ frame_thickness: parseFloat(e.target.value) })}
            />
            <span>{project.frame_thickness}m</span>
          </div>
        )}

        {/* ── SIZE TAB ─────────────────────────────────────────────── */}
        {activeTab === 'size' && (
          <div className="panel-section">
            <h3>Door Dimensions</h3>
            <div className="input-group">
              <label>Width (m)</label>
              <input type="number" min="0.5" max="2" step="0.1"
                value={project.door_width}
                onChange={(e) => onUpdate({ door_width: parseFloat(e.target.value) })} />
            </div>
            <div className="input-group">
              <label>Height (m)</label>
              <input type="number" min="1.5" max="3" step="0.1"
                value={project.door_height}
                onChange={(e) => onUpdate({ door_height: parseFloat(e.target.value) })} />
            </div>
            <div className="input-group">
              <label>Thickness (m)</label>
              <input type="number" min="0.02" max="0.1" step="0.01"
                value={project.door_thickness}
                onChange={(e) => onUpdate({ door_thickness: parseFloat(e.target.value) })} />
            </div>
          </div>
        )}

      </div>
    </div>
  )
}

export default DesignPanel