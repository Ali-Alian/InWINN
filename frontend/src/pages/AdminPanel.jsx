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

  // Check if input is a hex color
  const isHexColor = (str) => /^#[0-9A-F]{6}$/i.test(str.trim())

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
        <label htmlFor="wood-name">Color Name:</label>
        <input
          id="wood-name"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
          placeholder="e.g., Dark Brown, Mahogany"
          style={{ padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
        />
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        <label htmlFor="wood-texture">Color / Texture:</label>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <input
            id="wood-texture"
            type="text"
            value={textureUrl}
            onChange={(e) => setTextureUrl(e.target.value)}
            required
            placeholder="#5D4037 or /design/colors/Wood1.jpg"
            style={{ flex: 1, padding: '0.5rem', border: '1px solid #ddd', borderRadius: '4px' }}
          />
          {/* Color Preview */}
          {isHexColor(textureUrl) && (
            <div
              style={{
                width: '50px',
                height: '50px',
                backgroundColor: textureUrl,
                border: '2px solid #ddd',
                borderRadius: '4px',
                flexShrink: 0
              }}
              title={`Preview: ${textureUrl}`}
            />
          )}
        </div>
        <small style={{ color: '#666' }}>
          Enter hex color (e.g., #5D4037) or texture path (e.g., /design/colors/Wood1.jpg)
        </small>
      </div>

      <button type="submit" disabled={loading} className="btn-primary" style={{ alignSelf: 'flex-start' }}>
        {loading ? 'Creating...' : 'Add Color'}
      </button>
    </form>
  )
}

function AdminPanel() {
  const [activeTab, setActiveTab] = useState('stats')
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

  // Check if URL is a hex color
  const isHexColor = (url) => /^#[0-9A-F]{6}$/i.test(url?.trim() || '')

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
          className={activeTab === 'projects' ? 'active' : ''}
          onClick={() => setActiveTab('projects')}
        >
          Projects
        </button>
        <button
          className={activeTab === 'woods' ? 'active' : ''}
          onClick={() => setActiveTab('woods')}
        >
          Colors
        </button>
      </div>

      <div className="admin-content">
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
              <h3>Colors</h3>
              <p className="stat-value">{stats.total_woods}</p>
            </div>
            <div className="stat-card">
              <h3>Door Designs</h3>
              <p className="stat-value">{stats.total_door_designs}</p>
            </div>
            <div className="stat-card">
              <h3>Frame Designs</h3>
              <p className="stat-value">{stats.total_frame_designs}</p>
            </div>
            <div className="stat-card">
              <h3>3D Models</h3>
              <p className="stat-value">{stats.total_models}</p>
            </div>
          </div>
        )}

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
                    <td>{u.phone_number || '-'}</td>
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

        {activeTab === 'projects' && (
          <div className="admin-table-container">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>User</th>
                  <th>Size</th>
                  <th>Door Color</th>
                  <th>Frame Color</th>
                  <th>Created</th>
                </tr>
              </thead>
              <tbody>
                {projects.map((project) => (
                  <tr key={project.id}>
                    <td>{project.id}</td>
                    <td>{project.name}</td>
                    <td>
                      {project.user_name} ({project.user_email})
                    </td>
                    <td>
                      {project.door_width}m × {project.door_height}m
                    </td>
                    <td>{project.door_color_url ? 'Yes' : 'No'}</td>
                    <td>{project.frame_color_url ? 'Yes' : 'No'}</td>
                    <td>{new Date(project.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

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
                    <img
                      src={wood.texture_url?.startsWith('http') ? wood.texture_url : `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${wood.texture_url}`.replace(/ /g, '%20')}
                      alt={wood.name}
                      onError={(e) => {
                        e.target.style.display = 'none'
                      }}
                    />
                  )}
                  <h4>{wood.name}</h4>
                  <small style={{ color: '#666', display: 'block', marginBottom: '0.5rem' }}>
                    {wood.texture_url}
                  </small>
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