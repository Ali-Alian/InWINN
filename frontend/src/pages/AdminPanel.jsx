import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import api from '../api/api'
import './AdminPanel.css'

// --- Status Modal Component ---
function StatusModal({ isOpen, onClose, onSubmit, actionType, project }) {
  const [comment, setComment] = useState('')

  if (!isOpen || !project) return null

  const handleSubmit = () => {
    onSubmit(project.id, actionType, comment)
    setComment('')
  }

  const isApprove = actionType === 'approved'

  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <h3>{isApprove ? '✅ Approve Project' : '❌ Reject Project'}</h3>
        <p>
          Are you sure you want to <strong>{isApprove ? 'approve' : 'reject'}</strong> project #{project.id}?
        </p>
        <div style={{ marginTop: '1rem' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 500 }}>
            Add optional comment/reason for user:
          </label>
          <textarea
            className="modal-textarea"
            rows="4"
            placeholder={isApprove ? "e.g., Looks good, proceeding with production." : "e.g., Missing dimensions, please update."}
            value={comment}
            onChange={(e) => setComment(e.target.value)}
          />
        </div>
        <div className="modal-actions">
          <button onClick={onClose} className="btn-secondary">Cancel</button>
          <button 
            onClick={handleSubmit} 
            className={`btn-primary ${!isApprove ? 'btn-danger' : ''}`}
          >
            Confirm {isApprove ? 'Approval' : 'Rejection'}
          </button>
        </div>
      </div>
    </div>
  )
}

// --- Existing Wood Form Component (Unchanged) ---
function WoodCreateForm({ onSuccess }) {
  const [name, setName] = useState('')
  const [textureUrl, setTextureUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const isHexColor = (str) => /^#[0-9A-F]{6}$/i.test(str.trim())

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await api.post('/api/woods/', { name, texture_url: textureUrl })
      setName('')
      setTextureUrl('')
      onSuccess()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create wood type')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      {error && <div style={{ color: 'red', padding: '0.5rem', background: '#ffe0e0', borderRadius: '4px' }}>{error}</div>}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        <label htmlFor="wood-name">Color Name:</label>
        <input id="wood-name" type="text" value={name} onChange={(e) => setName(e.target.value)} required placeholder="e.g., Dark Brown, Mahogany" style={{ padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }} />
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        <label htmlFor="wood-texture">Color / Texture:</label>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <input id="wood-texture" type="text" value={textureUrl} onChange={(e) => setTextureUrl(e.target.value)} required placeholder="#5D4037 or /design/colors/Wood1.jpg" style={{ flex: 1, padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }} />
          {isHexColor(textureUrl) && (
            <div style={{ width: '50px', height: '50px', backgroundColor: textureUrl, border: '2px solid #ddd', borderRadius: '4px', flexShrink: 0 }} title={`Preview: ${textureUrl}`} />
          )}
        </div>
        <small style={{ color: '#666' }}>Enter hex color (e.g., #5D4037) or texture path (e.g., /design/colors/Wood1.jpg)</small>
      </div>
      <button type="submit" disabled={loading} className="btn-primary" style={{ alignSelf: 'flex-start' }}>{loading ? 'Creating...' : 'Add Color'}</button>
    </form>
  )
}

// --- Main Admin Panel Component ---
function AdminPanel() {
  const [activeTab, setActiveTab] = useState('projects') // Default to projects tab
  const [stats, setStats] = useState(null)
  const [users, setUsers] = useState([])
  const [projects, setProjects] = useState([])
  const [woods, setWoods] = useState([])
  const [loading, setLoading] = useState(true)
  
  // Modal State
  const [modalOpen, setModalOpen] = useState(false)
  const [selectedProject, setSelectedProject] = useState(null)
  const [actionType, setActionType] = useState('') // 'approved' or 'rejected'

  const navigate = useNavigate()
  const { user, logout, fetchUser } = useAuthStore()

  useEffect(() => {
    const initData = async () => {
      await fetchUser()
      loadData()
    }
    initData()
  }, [])

  const loadData = async () => {
    try {
      const [statsRes, usersRes, projectsRes, woodsRes] = await Promise.all([
        api.get('/api/admin/stats'),
        api.get('/api/admin/users'),
        api.get('/api/admin/projects'),
        api.get('/api/woods/')
      ])
      setStats(statsRes.data)
      setUsers(usersRes.data)
      // Sort projects by newest first
      setProjects(projectsRes.data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at)))
      setWoods(woodsRes.data)
    } catch (error) {
      console.error('Failed to load admin data:', error)
      if (error.response?.status === 403) {
        navigate('/dashboard')
      }
    } finally {
      setLoading(false)
    }
  }

  // --- Action Handlers ---

  const openActionModal = (project, type) => {
    setSelectedProject(project)
    setActionType(type)
    setModalOpen(true)
  }

  const closeModal = () => {
    setModalOpen(false)
    setSelectedProject(null)
    setActionType('')
  }

  const handleStatusUpdate = async (projectId, status, comment) => {
    try {
      await api.patch(`/api/admin/projects/${projectId}/status`, {
        status: status,
        comment: comment || null
      })
      // Reload data to reflect changes
      loadData()
      closeModal()
    } catch (error) {
      alert('Failed to update project status.')
      console.error(error)
    }
  }

  const handleCopyDetails = (project) => {
    const details = `
Project: ${project.name} (ID: #${project.id})
Status: ${project.status.toUpperCase()}
Date: ${new Date(project.created_at).toLocaleDateString()}
Account: ${project.user_name} (${project.user_email})

[ Client Details ]
Company: ${project.company_name || 'N/A'}
Name: ${project.client_full_name || 'N/A'}
Phone: ${project.client_phone || 'N/A'}

[ Order Specs ]
Quantity: ${project.quantity || 1}
Size: ${project.door_width}m W x ${project.door_height}m H x ${project.door_thickness || 'N/A'}m T

[ Materials ]
Door: ${getWoodName(project.door_color_url)}
Frame: ${getWoodName(project.frame_color_url)}

[ Logistics ]
Method: ${project.delivery_method === 'delivery' ? 'Delivery' : 'Pickup'}
Address: ${project.delivery_address || 'N/A'}

[ Admin Comment ]
${project.rejection_reason || 'None'}
`.trim()
    navigator.clipboard.writeText(details)
      .then(() => alert('Project details copied to clipboard!'))
      .catch(() => alert('Failed to copy details.'))
  }

  const handleToggleUserActive = async (userId) => {
    try {
      await api.patch(`/api/admin/users/${userId}/toggle-active`)
      loadData()
    } catch (error) {
      alert('Failed to toggle user status: ' + (error.response?.data?.detail || error.message))
    }
  }

  const handleDeleteUser = async (userId) => {
    if (!confirm('Are you sure you want to delete this user?')) return
    try {
      await api.delete(`/api/admin/users/${userId}`)
      loadData()
    } catch (error) {
      alert('Failed to delete user: ' + (error.response?.data?.detail || error.message))
    }
  }

  const handleDeleteWood = async (woodId) => {
    if (!confirm('Are you sure you want to delete this color?')) return
    try {
      await api.delete(`/api/woods/${woodId}`)
      loadData()
    } catch (error) {
      alert('Failed to delete color: ' + (error.response?.data?.detail || error.message))
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  // Helpers
  const isHexColor = (url) => /^#[0-9A-F]{6}$/i.test(url?.trim() || '')
  const getWoodName = (url) => {
    if (!url) return 'None'
    const wood = woods.find(w => w.texture_url === url)
    return wood ? wood.name : 'Custom Color'
  }

  if (loading) return <div className="admin-loading">Loading admin panel...</div>
  if (user && !user.is_admin) return null

  return (
    <div className="admin-panel">
      <header className="admin-header">
        <h1>Admin Panel</h1>
        <div className="header-actions">
          <button onClick={() => navigate('/dashboard')} className="btn-secondary">Back to Dashboard</button>
          <button onClick={handleLogout} className="btn-secondary">Logout</button>
        </div>
      </header>

      <div className="admin-tabs">
        <button className={activeTab === 'projects' ? 'active' : ''} onClick={() => setActiveTab('projects')}>Projects</button>
        <button className={activeTab === 'stats' ? 'active' : ''} onClick={() => setActiveTab('stats')}>Statistics</button>
        <button className={activeTab === 'users' ? 'active' : ''} onClick={() => setActiveTab('users')}>Users</button>
        <button className={activeTab === 'woods' ? 'active' : ''} onClick={() => setActiveTab('woods')}>Colors</button>
      </div>

      <div className="admin-content">
        {/* --- PROJECTS TAB --- */}
        {activeTab === 'projects' && (
          <div style={{ overflowX: 'auto' }}>
            <table className="custom-projects-table" style={{ minWidth: '1200px' }}>
              <thead>
                <tr>
                  <th>ID / Status</th>
                  <th>Project Info</th>
                  <th>Client Details</th>
                  <th>Order Specs</th>
                  <th>Materials</th>
                  <th>Logistics</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {projects.map((project) => (
                  <tr key={project.id} className={`row-${project.status}`}>
                    <td className="cell-id">
                      <strong>#{project.id}</strong><br/>
                      <span className={`status-badge status-${project.status}`}>
                        {project.status === 'approved' ? '✅ Approved' : project.status === 'rejected' ? '❌ Rejected' : '⏳ Pending'}
                      </span>
                      <small style={{marginTop: '4px'}}>{new Date(project.created_at).toLocaleDateString()}</small>
                    </td>
                    <td className="cell-info">
                      <strong>{project.name}</strong><br/>
                      <small>User: {project.user_email}</small>
                    </td>
                    <td className="cell-client">
                      {project.company_name && <div className="icon-row">🏢 <span>{project.company_name}</span></div>}
                      {project.client_full_name && <div className="icon-row">👤 <span>{project.client_full_name}</span></div>}
                      {project.client_phone && <div className="icon-row">📞 <span>{project.client_phone}</span></div>}
                    </td>
                    <td className="cell-specs">
                      <div>Size: {project.door_width}m W x {project.door_height}m H x {project.door_thickness || 0}m T</div>
                      {project.quantity && <div className="qty-highlight">Qty: {project.quantity}</div>}
                    </td>
                    <td className="cell-materials">
                      <div className="icon-row">🚪 <span>Door: {getWoodName(project.door_color_url)}</span></div>
                      <div className="icon-row">🔲 <span>Frame: {getWoodName(project.frame_color_url)}</span></div>
                    </td>
                    <td className="cell-logistics">
                      <div style={{marginBottom: '4px'}}>
                        <span className={`delivery-badge ${project.delivery_method === 'delivery' ? 'badge-delivery' : 'badge-pickup'}`}>
                          {project.delivery_method === 'delivery' ? '🚚 Delivery' : '🏪 Pickup'}
                        </span>
                      </div>
                      {project.delivery_method === 'delivery' && project.delivery_address && (
                        <div className="address-text">{project.delivery_address}</div>
                      )}
                    </td>
                    <td className="cell-actions">
                      <div className="action-buttons-grid">
                         {/* Approve Button */}
                        {project.status === 'pending' && (
                        <button 
                          onClick={() => openActionModal(project, 'approved')}
                          className="btn-icon btn-approve"
                          title="Approve Project"
                        >
                          ✅
                        </button>
                         )}
                        {/* Reject Button */}
                        {project.status === 'pending' && (
                        <button 
                          onClick={() => openActionModal(project, 'rejected')}
                          className="btn-icon btn-reject"
                          title="Reject Project"
                        >
                          ❌
                        </button>
                        )}
                        {/* Copy Button */}
                        <button 
                          onClick={() => handleCopyDetails(project)} 
                          className="btn-icon btn-copy-icon"
                          title="Copy details"
                        >
                          📋
                        </button>
                      </div>
                       {/* Show comment if it exists */}
                      {project.rejection_reason && (
                        <div className="admin-comment-preview" title={project.rejection_reason}>
                          <small>💬 {project.rejection_reason.length > 30 ? project.rejection_reason.substring(0, 30) + '...' : project.rejection_reason}</small>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* --- STATS TAB --- */}
        {activeTab === 'stats' && stats && (
          <div className="stats-grid">
            {/* ... (Stats content unchanged) ... */}
            <div className="stat-card"><h3>Total Users</h3><p className="stat-value">{stats.total_users}</p></div>
            <div className="stat-card"><h3>Active Users</h3><p className="stat-value">{stats.active_users}</p></div>
            <div className="stat-card"><h3>Total Projects</h3><p className="stat-value">{stats.total_projects}</p></div>
            <div className="stat-card"><h3>Colors</h3><p className="stat-value">{stats.total_woods}</p></div>
            <div className="stat-card"><h3>Door Designs</h3><p className="stat-value">{stats.total_door_designs}</p></div>
            <div className="stat-card"><h3>Frame Designs</h3><p className="stat-value">{stats.total_frame_designs}</p></div>
            <div className="stat-card"><h3>3D Models</h3><p className="stat-value">{stats.total_models}</p></div>
          </div>
        )}

        {/* --- USERS TAB --- */}
        {activeTab === 'users' && (
          <div className="admin-table-container">
            <table className="admin-table">
              <thead>
                <tr><th>ID</th><th>Name</th><th>Email</th><th>Phone</th><th>Status</th><th>Admin</th><th>Created</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id}>
                    <td>{u.id}</td><td>{u.full_name}</td><td>{u.email}</td><td>{u.phone_number || '-'}</td>
                    <td><span className={u.is_active ? 'status-active' : 'status-inactive'}>{u.is_active ? 'Active' : 'Inactive'}</span></td>
                    <td>{u.is_admin ? 'Yes' : 'No'}</td><td>{new Date(u.created_at).toLocaleDateString()}</td>
                    <td>
                      <button onClick={() => handleToggleUserActive(u.id)} className="btn-small" disabled={u.is_admin && u.id !== user.id}>{u.is_active ? 'Deactivate' : 'Activate'}</button>
                      {!u.is_admin && <button onClick={() => handleDeleteUser(u.id)} className="btn-small btn-danger">Delete</button>}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* --- COLORS TAB --- */}
        {activeTab === 'woods' && (
          <div className="woods-admin">
            <div style={{ marginBottom: '2rem', background: 'white', padding: '1.5rem', borderRadius: '8px', boxShadow: '0 2px 4px rgba(0,0,0,0.1)' }}>
              <h3 style={{ marginTop: 0 }}>Add New Color</h3>
              <WoodCreateForm onSuccess={loadData} />
            </div>
            <h3>Existing Colors</h3>
            <div className="woods-grid">
              {woods.map((wood) => (
                <div key={wood.id} className="wood-admin-card">
                  {isHexColor(wood.texture_url) ? (
                    <div style={{ width: '100%', height: '120px', backgroundColor: wood.texture_url, border: '2px solid #ddd', borderRadius: '4px', marginBottom: '0.5rem' }} />
                  ) : (
                    <img src={wood.texture_url?.startsWith('http') ? wood.texture_url : `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${wood.texture_url}`.replace(/ /g, '%20')} alt={wood.name} onError={(e) => { e.target.style.display = 'none' }} />
                  )}
                  <h4>{wood.name}</h4>
                  <small style={{ color: '#666', display: 'block', marginBottom: '0.5rem' }}>{wood.texture_url}</small>
                  <button onClick={() => handleDeleteWood(wood.id)} className="btn-small btn-danger">Delete</button>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
      {/* Modal render */}
      <StatusModal isOpen={modalOpen} onClose={closeModal} onSubmit={handleStatusUpdate} actionType={actionType} project={selectedProject} />
    </div>
  )
}

export default AdminPanel