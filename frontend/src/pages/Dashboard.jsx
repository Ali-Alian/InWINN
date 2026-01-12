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
    navigate('/designer')
  }

  const handleOpenProject = (projectId) => {
    navigate(`/designer?project=${projectId}`)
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
            New Project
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
                className="project-card"
                onClick={() => handleOpenProject(project.id)}
              >
                <h3>{project.name}</h3>
                <p>Created: {new Date(project.created_at).toLocaleDateString()}</p>
                <div className="project-specs">
                  <span>Size: {project.door_width}m × {project.door_height}m</span>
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



