import { useEffect, useState, useCallback } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useProgress } from '@react-three/drei'
import { useTranslation } from 'react-i18next'
import api from '../api/api'
import RoomView from '../components/RoomView'
import DesignPanel from '../components/DesignPanel'
import SaveProjectPopup from '../components/SaveProjectPopup'
import ErrorBoundary from '../components/ErrorBoundary'
import { STANDARD_SIZE } from '../doorSizes'
import './Designer.css'

// Covers the room until it is complete for the first time
function RoomLoading() {
  const { t } = useTranslation()
  const { active, progress } = useProgress()
  const [finished, setFinished] = useState(false)
  useEffect(() => { if (!active && progress === 100) setFinished(true) }, [active, progress])
  return finished ? null : <div className="room-message" role="status">{t('designer.loadingRoom')} {progress.toFixed(0)}%</div>
}

function Designer() {
  const [searchParams] = useSearchParams()
  const projectId = searchParams.get('project')

  const [project,      setProject]      = useState(null)
  const [woods,        setWoods]        = useState([])
  const [doorDesigns,  setDoorDesigns]  = useState([])
  const [loading,      setLoading]      = useState(true)
  const [showSavePopup, setShowSavePopup] = useState(false)

  const navigate = useNavigate()
  const { t } = useTranslation()

  useEffect(() => { loadData() }, [projectId]) // eslint-disable-line

  const loadData = async () => {
    try {
      setLoading(true)
      const [woodsRes, doorDesignsRes, modelsRes] = await Promise.all([
        api.get('/api/woods/'),
        api.get('/api/designs/door'),
        api.get('/api/models/'),
      ])

      setWoods(woodsRes.data)
      setDoorDesigns(doorDesignsRes.data)

      let loaded
      if (projectId) {
        const projectRes = await api.get(`/api/projects/${projectId}`)
        loaded = projectRes.data
      } else {
        loaded = {
          name:           'New Door Design',
          wood_id:        woodsRes.data[0]?.id          || null,
          door_color_url: woodsRes.data[0]?.texture_url || null,
          door_design_id: 1,
          ...STANDARD_SIZE,
          frame_design_id: null,
          frame_color_url: woodsRes.data[0]?.texture_url || null,
          model_3d_id:    modelsRes.data[0]?.id || null,
        }
      }

      setProject(loaded)
    } catch (error) {
      console.error('Failed to load data:', error)
      alert(t('designer.loadError'))
      navigate('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  const handleProjectUpdate = useCallback((updates) => {
    setProject(prev => ({ ...prev, ...updates }))
  }, [])

  const handleSaveProject = async (projectData) => {
    try {
      if (projectData.id) {
        await api.put(`/api/projects/${projectData.id}`, projectData)
        alert(t('designer.updated'))
      } else {
        await api.post('/api/projects/', projectData)
        alert(t('designer.saved'))
      }
      setShowSavePopup(false)
      navigate('/dashboard')
    } catch(e) {
      console.error('Save failed:', e)
      throw e
    }
  }

  if (loading || !project) return <div className="designer-loading">{t('designer.loading')}</div>

  return (
    <div className="designer">
      <header className="designer-header">
        <button type="button" className="back-button" onClick={() => navigate('/dashboard')}>
          <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M11 4 6 9l5 5" />
          </svg>
          <span>{t('designer.back')}</span>
        </button>
        <h1>{project.id ? project.name : t('designer.title')}</h1>
      </header>

      <div className="designer-content">
        <div className="canvas-container" title={t('designer.hint')}>
          <ErrorBoundary fallback={<div className="room-message">{t('designer.sceneError')}</div>}>
            <RoomView project={project} enabled={!showSavePopup} />
            <RoomLoading />
          </ErrorBoundary>
        </div>
        <DesignPanel
          project={project}
          woods={woods}
          doorDesigns={doorDesigns}
          onUpdate={handleProjectUpdate}
          onContinue={() => setShowSavePopup(true)}
        />
      </div>

      {showSavePopup && (
        <SaveProjectPopup
          project={project}
          onSave={handleSaveProject}
          onCancel={() => setShowSavePopup(false)}
        />
      )}
    </div>
  )
}

export default Designer
