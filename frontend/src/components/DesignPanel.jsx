import { useState } from 'react'
import './DesignPanel.css'

function DesignPanel({ project, woods, doorDesigns, frameDesigns, models3D, onUpdate }) {
  const [activeTab, setActiveTab] = useState('door')

  if (!project) return null

  // Helper to check if URL is a hex color
  const isHexColor = (url) => /^#[0-9A-F]{6}$/i.test(url?.trim() || '')

  // Helper to safely format URLs
  const getSafeUrl = (url) => {
    if (!url) return '';
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
    if (url.startsWith('http')) return url;
    return `${API_URL}${url}`.replace(/ /g, '%20');
  }

  return (
    <div className="design-panel">
      <div className="panel-tabs">
        <button className={activeTab === 'door' ? 'active' : ''} onClick={() => setActiveTab('door')}>Door</button>
        <button className={activeTab === 'frame' ? 'active' : ''} onClick={() => setActiveTab('frame')}>Frame</button>
        <button className={activeTab === 'size' ? 'active' : ''} onClick={() => setActiveTab('size')}>Size</button>
      </div>

      <div className="panel-content">
        {/* DOOR TAB */}
        {activeTab === 'door' && (
          <div className="panel-section">
            <h3>Door Color</h3>
            <div className="wood-grid">
              {woods.map((wood) => (
                <div
                  key={wood.id}
                  className={`wood-item ${project.wood_id === wood.id ? 'selected' : ''}`}
                  onClick={() => onUpdate({ wood_id: wood.id, door_color_url: wood.texture_url })}
                >
                  {/* Show color swatch for hex codes, image for textures */}
                  {isHexColor(wood.texture_url) ? (
                    <div
                      style={{
                        width: '100%',
                        height: '120px',
                        backgroundColor: wood.texture_url,
                        border: '2px solid #ddd',
                        borderRadius: '4px',
                        marginBottom: '0.5rem'
                      }}
                    />
                  ) : (
                    <img src={getSafeUrl(wood.texture_url)} alt={wood.name} />
                  )}
                  <span>{wood.name}</span>
                </div>
              ))}
            </div>

            <h3>Door Design</h3>
            <div className="design-grid">
              {doorDesigns.map((design) => (
                <div 
                  key={design.id} 
                  className={`design-item ${project.door_design_id === design.id ? 'selected' : ''}`} 
                  onClick={() => onUpdate({ door_design_id: design.id })}
                >
                  {design.design_url && <img src={getSafeUrl(design.design_url)} alt={design.name} />}
                  <span>{design.name}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* FRAME TAB */}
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
                  {/* Show color swatch for hex codes, image for textures */}
                  {isHexColor(wood.texture_url) ? (
                    <div
                      style={{
                        width: '100%',
                        height: '120px',
                        backgroundColor: wood.texture_url,
                        border: '2px solid #ddd',
                        borderRadius: '4px',
                        marginBottom: '0.5rem'
                      }}
                    />
                  ) : (
                    <img src={getSafeUrl(wood.texture_url)} alt={wood.name} />
                  )}
                  <span>{wood.name}</span>
                </div>
              ))}
            </div>
            <h3>Frame Thickness</h3>
            <input type="range" min="0.05" max="0.2" step="0.01" value={project.frame_thickness} onChange={(e) => onUpdate({ frame_thickness: parseFloat(e.target.value) })} />
            <span>{project.frame_thickness}m</span>
          </div>
        )}

        {/* SIZE TAB */}
        {activeTab === 'size' && (
          <div className="panel-section">
            <h3>Door Dimensions</h3>
            <div className="input-group">
              <label>Width (m)</label>
              <input type="number" min="0.5" max="2" step="0.1" value={project.door_width} onChange={(e) => onUpdate({ door_width: parseFloat(e.target.value) })} />
            </div>
            <div className="input-group">
              <label>Height (m)</label>
              <input type="number" min="1.5" max="3" step="0.1" value={project.door_height} onChange={(e) => onUpdate({ door_height: parseFloat(e.target.value) })} />
            </div>
            <div className="input-group">
              <label>Thickness (m)</label>
              <input type="number" min="0.02" max="0.1" step="0.01" value={project.door_thickness} onChange={(e) => onUpdate({ door_thickness: parseFloat(e.target.value) })} />
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default DesignPanel