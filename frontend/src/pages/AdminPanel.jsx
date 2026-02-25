import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import api from '../api/api'
import './AdminPanel.css'

function WoodCreateForm({ onSuccess }) {
  const [name, setName] = useState('')
  const [textureUrl, setTextureUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      await api.post('/api/woods/', {
        name,
        texture_url: textureUrl
      })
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
        <label htmlFor="wood-name">Wood Name:</label>
        <input
          id="wood-name"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
          placeholder="e.g., Oak, Mahogany"
          style={{ padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
        />
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        <label htmlFor="wood-texture">Texture URL:</label>
        <input
          id="wood-texture"
          type="text"
          value={textureUrl}
          onChange={(e) => setTextureUrl(e.target.value)}
          required
          placeholder="/Design/textures/oak.jpg"
          style={{ padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
        />
        <small style={{ color: '#666' }}>Path relative to Design folder (e.g., /Design/textures/oak.jpg)</small>
      </div>
      <button type="submit" disabled={loading} className="btn-primary" style={{ alignSelf: 'flex-start' }}>
        {loading ? 'Creating...' : 'Add Wood Type'}
      </button>
    </form>
  )
}

function AdminPanel() {
  const [activeTab, setActiveTab] = useState('projects')
  const [stats, setStats] = useState(null)
  const [users, setUsers] = useState([])
  const [projects, setProjects] = useState([])
  const [woods, setWoods] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const { user, logout, fetchUser } = useAuthStore()

  useEffect(() => {
    fetchUser()
    if (!user?.is_admin) {
      navigate('/dashboard')
      return
    }
    loadData()
  }, [user])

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
      setProjects(projectsRes.data)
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

  const getWoodName = (url) => {
    if (!url) return 'None'
    const wood = woods.find(w => w.texture_url === url)
    return wood ? wood.name : 'Custom Color'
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
    if (!confirm('Are you sure you want to delete this wood type?')) return
    try {
      await api.delete(`/api/woods/${woodId}`)
      loadData()
    } catch (error) {
      alert('Failed to delete wood type: ' + (error.response?.data?.detail || error.message))
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const handleCopyDetails = (project) => {
    const details = `
Project: ${project.name} (ID: #${project.id})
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
`.trim()

    navigator.clipboard.writeText(details)
      .then(() => alert('Project details copied to clipboard!'))
      .catch(() => alert('Failed to copy details.'))
  }

  if (loading) {
    return <div className="admin-loading">Loading admin panel...</div>
  }

  if (!user?.is_admin) {
    return null
  }

  return (
    <div className="admin-panel">
      <header className="admin-header">
        <h1>Admin Panel</h1>
        <div className="header-actions">
          <button onClick={() => navigate('/dashboard')} className="btn-secondary">
            Back to Dashboard
          </button>
          <button onClick={handleLogout} className="btn-secondary">
            Logout
          </button>
        </div>
      </header>

      <div className="admin-tabs">
        <button
          className={activeTab === 'projects' ? 'active' : ''}
          onClick={() => setActiveTab('projects')}
        >
          Projects
        </button>
        <button
          className={activeTab === 'stats' ? 'active' : ''}
          onClick={() => setActiveTab('stats')}
        >
          Statistics
        </button>
        <button
          className={activeTab === 'users' ? 'active' : ''}
          onClick={() => setActiveTab('users')}
        >
          Users
        </button>
        <button
          className={activeTab === 'woods' ? 'active' : ''}
          onClick={() => setActiveTab('woods')}
        >
          Wood Types
        </button>
      </div>

      <div className="admin-content">
        
        {/* ISOLATED PROJECTS TAB */}
        {activeTab === 'projects' && (
          <div style={{ overflowX: 'auto' }}>
            <table className="custom-projects-table" style={{ minWidth: '1100px' }}>
              <thead>
                <tr>
                  <th>ID / Date</th>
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
                  <tr key={project.id}>
                    <td className="cell-id">
                      <strong>#{project.id}</strong><br/>
                      <small>{new Date(project.created_at).toLocaleDateString()}</small>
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
                      <div>Size: {project.door_width}m W × {project.door_height}m H × {project.door_thickness || 0}m T</div>
                      {project.quantity && <div className="qty-highlight">Qty: {project.quantity}</div>}
                    </td>
                    <td className="cell-materials">
                      <div className="icon-row">🚪 <span>Door: {getWoodName(project.door_color_url)}</span></div>
                      <div className="icon-row">🔲 <span>Frame: {getWoodName(project.frame_color_url)}</span></div>
                    </td>
                    <td className="cell-logistics">
                      <span className={`status-badge ${project.delivery_method === 'delivery' ? 'status-delivery' : 'status-pickup'}`}>
                        {project.delivery_method === 'delivery' ? '🚚 Delivery' : '🏪 Pickup'}
                      </span>
                      {project.delivery_method === 'delivery' && project.delivery_address && (
                        <div className="address-text">
                          {project.delivery_address}
                        </div>
                      )}
                    </td>
                    <td className="cell-actions">
                      <button 
                        onClick={() => handleCopyDetails(project)} 
                        className="btn-copy"
                        title="Copy all details to clipboard"
                      >
                        📋 Copy
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* STATS TAB */}
        {activeTab === 'stats' && stats && (
          <div className="stats-grid">
            <div className="stat-card">
              <h3>Total Users</h3>
              <p className="stat-value">{stats.total_users}</p>
            </div>
            <div className="stat-card">
              <h3>Active Users</h3>
              <p className="stat-value">{stats.active_users}</p>
            </div>
            <div className="stat-card">
              <h3>Total Projects</h3>
              <p className="stat-value">{stats.total_projects}</p>
            </div>
            <div className="stat-card">
              <h3>Wood Types</h3>
              <p className="stat-value">{stats.total_woods}</p>
            </div>
          </div>
        )}

        {/* REVERTED USERS TAB */}
        {activeTab === 'users' && (
          <div className="admin-table-container">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Phone</th>
                  <th>Status</th>
                  <th>Admin</th>
                  <th>Created</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id}>
                    <td>{u.id}</td>
                    <td>{u.full_name}</td>
                    <td>{u.email}</td>
                    <td>{u.phone_number || 'N/A'}</td>
                    <td>
                      <span className={u.is_active ? 'status-active' : 'status-inactive'}>
                        {u.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td>{u.is_admin ? 'Yes' : 'No'}</td>
                    <td>{new Date(u.created_at).toLocaleDateString()}</td>
                    <td>
                      <button
                        onClick={() => handleToggleUserActive(u.id)}
                        className="btn-small"
                        disabled={u.is_admin && u.id !== user.id}
                      >
                        {u.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                      {!u.is_admin && (
                        <button
                          onClick={() => handleDeleteUser(u.id)}
                          className="btn-small btn-danger"
                          style={{ marginLeft: '8px' }}
                        >
                          Delete
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* WOODS TAB */}
        {activeTab === 'woods' && (
          <div className="woods-admin">
            <div style={{ marginBottom: '2rem', background: 'white', padding: '1.5rem', borderRadius: '8px', boxShadow: '0 2px 4px rgba(0,0,0,0.1)' }}>
              <h3 style={{ marginTop: 0 }}>Add New Wood Type</h3>
              <WoodCreateForm onSuccess={loadData} />
            </div>
            <h3>Existing Wood Types</h3>
            <div className="woods-grid">
              {woods.map((wood) => (
                <div key={wood.id} className="wood-admin-card">
                  <img
                    src={wood.texture_url?.startsWith('http') ? wood.texture_url : `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${wood.texture_url}`.replace(/ /g, '%20')}
                    alt={wood.name}
                    onError={(e) => {
                      e.target.style.display = 'none'
                    }}
                  />
                  <h4>{wood.name}</h4>
                  <button
                    onClick={() => handleDeleteWood(wood.id)}
                    className="btn-small btn-danger"
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default AdminPanel