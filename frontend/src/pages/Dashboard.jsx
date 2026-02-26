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
      alert('You have reached the maximum of 10 projects. Please delete old projects to create new ones.')
      return
    }
    navigate('/designer')
  }

  const handleOpenProject = (project) => {
    if (project.status !== 'pending') {
      alert(`This project is ${project.status}. Only pending projects can be edited.`)
      return
    }
    navigate(`/designer?project=${project.id}`)
  }

  const handleDeleteProject = async (projectId, e) => {
    e.stopPropagation()
    if (!confirm('Are you sure you want to delete this project permanently?')) return
    try {
      await api.delete(`/api/projects/${projectId}`)
      loadProjects()
    } catch (error) {
      alert('Failed to delete project: ' + (error.response?.data?.detail || error.message))
    }
  }

  const handleCancelProject = async (projectId, e) => {
    e.stopPropagation()
    if (!confirm('Are you sure you want to cancel this order?')) return
    try {
      await api.patch(`/api/projects/${projectId}/cancel`)
      loadProjects()
    } catch (error) {
      alert('Failed to cancel order.')
    }
  }

  const handleDownloadPDF = async (projectId, e) => {
    e.stopPropagation()
    try {
      const response = await api.get(`/api/export/${projectId}/pdf`, {
        responseType: 'blob'
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `work_order_${projectId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.parentNode.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Failed to download PDF:', error);
      alert('Failed to download PDF. Make sure you have popup blockers disabled for this site.');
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
          <button onClick={handleNewProject} className="btn-primary">New Project ({projects.length}/10)</button>
          <button onClick={handleLogout} className="btn-secondary">Logout</button>
        </div>
      </header>
      
      <main className="dashboard-content">
        <h2>My Projects</h2>
        {loading ? (
          <div className="loading">Loading projects...</div>
        ) : projects.length === 0 ? (
          <div className="empty-state">
            <p>No projects yet. Create your first door design!</p>
            <button onClick={handleNewProject} className="btn-primary">Create Project</button>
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
                  <div className="detail-row"><strong>Size:</strong> {project.door_width}m × {project.door_height}m × {project.door_thickness}m</div>
                </div>

                {project.rejection_reason && (
                  <div className="rejection-reason">
                    <strong>Admin Comment:</strong> {project.rejection_reason}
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
                        Cancel Order
                      </button>
                    )}
                    <button onClick={(e) => handleDeleteProject(project.id, e)} className="btn-delete-small">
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