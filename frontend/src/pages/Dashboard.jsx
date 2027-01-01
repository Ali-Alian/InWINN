import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import api, { download } from '../api/api'
import { inCentimeters } from '../doorSizes'
import './Dashboard.css'

function Dashboard() {
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()

  useEffect(() => {
    loadProjects()
  }, [])

  const loadProjects = async () => {
    try {
      const response = await api.get('/api/projects/')
      setProjects(response.data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at)))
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
    if (projects.length >= 10) {
      alert('You have reached the maximum of 10 requests. Please delete an old request to send a new one.')
      return
    }
    navigate('/designer')
  }

  const handleOpenProject = (project) => {
    if (project.status !== 'pending') {
      alert(`This request is ${project.status}. Only pending requests can be edited.`)
      return
    }
    navigate(`/designer?project=${project.id}`)
  }

  const handleDeleteProject = async (project, e) => {
    e.stopPropagation()
    const question = {
      pending: 'Are you sure you want to delete this request? It will also be cancelled.',
      approved: 'Remove this request from your list? InWinn still makes these doors.',
    }[project.status] || 'Are you sure you want to delete this request?'
    if (!confirm(question)) return
    try {
      await api.delete(`/api/projects/${project.id}`)
      loadProjects()
    } catch (error) {
      alert('Failed to delete the request: ' + (error.response?.data?.detail || error.message))
    }
  }

  const handleCancelProject = async (projectId, e) => {
    e.stopPropagation()
    if (!confirm('Are you sure you want to cancel this request?')) return
    try {
      await api.patch(`/api/projects/${projectId}/cancel`)
      loadProjects()
    } catch (error) {
      alert('Failed to cancel the request: ' + (error.response?.data?.detail || error.message))
    }
  }

  const handleDownloadPDF = async (projectId, e) => {
    e.stopPropagation()
    try {
      await download(`/api/export/${projectId}/pdf`, `work_order_${projectId}.pdf`)
    } catch (error) {
      alert('Failed to download the PDF. Please try again.')
    }
  }

  const getStatusBadge = (status) => {
    const badges = {
      pending: { text: 'Pending Approval', className: 'status-pending' },
      approved: { text: 'Approved ✓', className: 'status-approved' },
      rejected: { text: 'Rejected ✗', className: 'status-rejected' },
      cancelled: { text: 'Cancelled', className: 'status-rejected' }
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
            <button onClick={() => navigate('/admin')} className="btn-secondary">Admin Panel</button>
          )}
          <button onClick={() => navigate('/settings')} className="btn-secondary">Settings</button>
          <button onClick={handleNewProject} className="btn-primary">New Request ({projects.length}/10)</button>
          <button onClick={handleLogout} className="btn-secondary">Logout</button>
        </div>
      </header>
      
      <main className="dashboard-content">
        <h2>My Requests</h2>
        {loading ? (
          <div className="loading">Loading requests...</div>
        ) : projects.length === 0 ? (
          <div className="empty-state">
            <p>No requests yet. Create your first door design!</p>
            <button onClick={handleNewProject} className="btn-primary">Create Request</button>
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
                  {project.company_name && <div className="detail-row"><strong>Company:</strong> {project.company_name}</div>}
                  {project.client_full_name && <div className="detail-row"><strong>Client:</strong> {project.client_full_name}</div>}
                  <div className="detail-row"><strong>Size:</strong> {[project.door_width, project.door_height, project.door_thickness].map(inCentimeters).join(' × ')}</div>
                </div>

                {project.rejection_reason && (
                  <div className="rejection-reason">
                    <strong>{project.status === 'rejected' ? 'Reason:' : 'Comment from InWinn:'}</strong> {project.rejection_reason}
                  </div>
                )}

                <div className="project-actions">
                  {project.status === 'pending' && <span className="edit-hint">Click to edit</span>}
                  
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <button onClick={(e) => handleDownloadPDF(project.id, e)} className="btn-secondary" style={{ padding: '4px 8px', fontSize: '0.8rem' }}>
                      Download PDF
                    </button>
                    {project.status === 'pending' && (
                      <button onClick={(e) => handleCancelProject(project.id, e)} className="btn-secondary" style={{ padding: '4px 8px', fontSize: '0.8rem' }}>
                        Cancel Request
                      </button>
                    )}
                    <button onClick={(e) => handleDeleteProject(project, e)} className="btn-delete-small">
                      Delete
                    </button>
                  </div>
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
