import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import api from '../api/api'
import './Dashboard.css'

function Dashboard() {
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const { user, logout, fetchUser } = useAuthStore()

  useEffect(() => {
    fetchUser()
    loadProjects()
  }, [])

  const loadProjects = async () => {
    try {
      const response = await api.get('/api/projects/')
      setProjects(response.data)
    } catch (error) {
      console.error('Failed to load projects:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const handleNewProject = () => {
    // Check project limit
    if (projects.length >= 10) {
      alert('You have reached the maximum of 10 projects. Please delete old projects to create new ones.')
      return
    }
    navigate('/designer')
  }

  const handleOpenProject = (project) => {
    // Only allow editing pending projects
    if (project.status !== 'pending') {
      alert(`This project is ${project.status}. Only pending projects can be edited.`)
      return
    }
    navigate(`/designer?project=${project.id}`)
  }

  const handleDeleteProject = async (projectId, e) => {
    e.stopPropagation()
    if (!confirm('Are you sure you want to delete this project?')) return
    
    try {
      await api.delete(`/api/projects/${projectId}`)
      loadProjects()
    } catch (error) {
      alert('Failed to delete project: ' + (error.response?.data?.detail || error.message))
    }
  }

  const getStatusBadge = (status) => {
    const badges = {
      pending: { text: 'Pending Approval', className: 'status-pending' },
      approved: { text: 'Approved ✓', className: 'status-approved' },
      rejected: { text: 'Rejected ✗', className: 'status-rejected' }
    }
    const badge = badges[status] || badges.pending
    return <span className={`status-badge ${badge.className}`}>{badge.text}</span>
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Door Designer</h1>
        <div className="header-actions">
          <span>Welcome, {user?.full_name || user?.email}</span>
          {user?.is_admin && (
            <button onClick={() => navigate('/admin')} className="btn-secondary">
              Admin Panel
            </button>
          )}
          <button onClick={handleNewProject} className="btn-primary">
            New Project ({projects.length}/10)
          </button>
          <button onClick={handleLogout} className="btn-secondary">
            Logout
          </button>
        </div>
      </header>
      <main className="dashboard-content">
        <h2>My Projects</h2>
        {loading ? (
          <div className="loading">Loading projects...</div>
        ) : projects.length === 0 ? (
          <div className="empty-state">
            <p>No projects yet. Create your first door design!</p>
            <button onClick={handleNewProject} className="btn-primary">
              Create Project
            </button>
          </div>
        ) : (
          <div className="projects-grid">
            {projects.map((project) => (
              <div
                key={project.id}
                className={`project-card ${project.status !== 'pending' ? 'locked' : ''}`}
                onClick={() => handleOpenProject(project)}
              >
                <div className="project-card-header">
                  <h3>{project.name}</h3>
                  {getStatusBadge(project.status)}
                </div>
                
                <p className="project-date">Created: {new Date(project.created_at).toLocaleDateString()}</p>
                
                <div className="project-details">
                  {project.company_name && (
                    <div className="detail-row">
                      <strong>Company:</strong> {project.company_name}
                    </div>
                  )}
                  {project.client_full_name && (
                    <div className="detail-row">
                      <strong>Client:</strong> {project.client_full_name}
                    </div>
                  )}
                  {project.quantity && (
                    <div className="detail-row">
                      <strong>Quantity:</strong> {project.quantity} door{project.quantity > 1 ? 's' : ''}
                    </div>
                  )}
                  <div className="detail-row">
                    <strong>Size:</strong> {project.door_width}m × {project.door_height}m × {project.door_thickness}m
                  </div>
                  {project.delivery_method && (
                    <div className="detail-row">
                      <strong>Delivery:</strong> {project.delivery_method === 'delivery' ? '🚚 Delivery' : '🏪 Pickup'}
                    </div>
                  )}
                </div>

                {project.status === 'rejected' && project.rejection_reason && (
                  <div className="rejection-reason">
                    <strong>Rejection Reason:</strong> {project.rejection_reason}
                  </div>
                )}

                {project.status === 'approved' && project.approved_at && (
                  <div className="approval-date">
                    Approved on {new Date(project.approved_at).toLocaleDateString()}
                  </div>
                )}

                <div className="project-actions">
                  {project.status === 'pending' && (
                    <span className="edit-hint">Click to edit</span>
                  )}
                  <button
                    onClick={(e) => handleDeleteProject(project.id, e)}
                    className="btn-delete-small"
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}

export default Dashboard