import { useEffect, useState, Suspense } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Canvas } from '@react-three/fiber'
import { OrbitControls, Environment, Html, useProgress } from '@react-three/drei'
import * as THREE from 'three' // Import THREE for mouse buttons
import api from '../api/api'
import RoomScene from '../components/RoomScene'
import DesignPanel from '../components/DesignPanel'
import ErrorBoundary from '../components/ErrorBoundary'
import './Designer.css'

// Loading spinner for the 3D canvas
function Loader() {
  const { progress } = useProgress()
  return <Html center><div style={{color: 'white', background: 'rgba(0,0,0,0.5)', padding: '10px'}}>Loading 3D... {progress.toFixed(0)}%</div></Html>
}

function Designer() {
  const [searchParams] = useSearchParams()
  const projectId = searchParams.get('project')
  const [project, setProject] = useState(null)
  
  const [woods, setWoods] = useState([]) 
  const [doorDesigns, setDoorDesigns] = useState([])
  const [frameDesigns, setFrameDesigns] = useState([])
  const [models3D, setModels3D] = useState([])
  
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    loadData()
  }, [projectId])

  const loadData = async () => {
    try {
      setLoading(true)
      const [woodsRes, doorDesignsRes, frameDesignsRes, modelsRes] = await Promise.all([
        api.get('/api/woods/'),
        api.get('/api/designs/door'),
        api.get('/api/designs/frame'),
        api.get('/api/models/'),
      ])

      setWoods(woodsRes.data)
      setDoorDesigns(doorDesignsRes.data)
      setFrameDesigns(frameDesignsRes.data)
      setModels3D(modelsRes.data)

      if (projectId) {
        const projectRes = await api.get(`/api/projects/${projectId}`)
        setProject(projectRes.data)
      } else {
        setProject({
          name: 'New Door Design',
          wood_id: woodsRes.data[0]?.id || null,
          door_color_url: woodsRes.data[0]?.texture_url || null,
          door_design_id: 1,
          door_width: 0.9,
          door_height: 2.1,
          door_thickness: 0.04,
          frame_design_id: null,
          frame_color_url: null,
          frame_thickness: 0.1,
          model_3d_id: modelsRes.data[0]?.id || null,
        })
      }
    } catch (error) {
      console.error('Failed to load data:', error)
      alert('Could not load design data. Returning to dashboard.')
      navigate('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  const handleProjectUpdate = (updates) => {
    setProject(prev => ({ ...prev, ...updates }))
  }

  const handleSave = async () => {
    try {
        if (project.id) {
            await api.put(`/api/projects/${project.id}`, project)
        } else {
            const res = await api.post('/api/projects/', project)
            navigate(`/designer?project=${res.data.id}`, { replace: true })
            setProject(res.data)
        }
        alert('Project Saved!')
    } catch(e) { 
        alert('Failed to save project.') 
        console.error(e)
    }
  }

  if (loading) return <div className="designer-loading" style={{padding: '50px', textAlign: 'center'}}>Loading Designer...</div>

  return (
    <div className="designer">
      <header className="designer-header">
        <button onClick={() => navigate('/dashboard')} className="btn-back">
          ← Back to Dashboard
        </button>
        <h1>{project?.name || 'Door Designer'}</h1>
        <div className="header-actions">
          <button onClick={handleSave} className="btn-save">Save Project</button>
        </div>
      </header>

      <div className="designer-content">
        <div className="canvas-container">
          <ErrorBoundary fallback={<div className="error-msg">3D Scene Error. Please Refresh.</div>}>
            <Canvas camera={{ position: [3, 2, 3], fov: 50 }}>
              <Suspense fallback={<Loader />}>
                <ambientLight intensity={0.5} />
                <directionalLight position={[5, 5, 5]} intensity={1} />
                <Environment preset="sunset" />
                
                {project && <RoomScene project={project} />}
                
                {/* --- IMPROVED CAMERA CONTROLS --- */}
                <OrbitControls 
                  makeDefault 
                  target={[0, 1.5, 0]}    /* Focus on door at eye level */
                  enableDamping={true}    /* Smooth movement */
                  dampingFactor={0.05}
                  
                  /* Prevent camera from leaving the room */
                  minDistance={2}         /* Can't zoom closer than 2 units (prevents going through walls) */
                  maxDistance={8}         /* Can't zoom further than 8 units (keeps inside the 12x12 room) */
                  
                  /* Vertical angle limits */
                  minPolarAngle={Math.PI / 6}        /* Can't look too high up */
                  maxPolarAngle={Math.PI / 2 - 0.05} /* Can't go under the floor */
                  
                  mouseButtons={{
                    LEFT: THREE.MOUSE.PAN,    /* Left Click = Move Up/Down/Left/Right */
                    MIDDLE: THREE.MOUSE.DOLLY,/* Scroll Wheel = Zoom */
                    RIGHT: THREE.MOUSE.ROTATE /* Right Click = Rotate View */
                  }}
                />
              </Suspense>
            </Canvas>
          </ErrorBoundary>
        </div>

        {project && (
          <DesignPanel
            project={project}
            woods={woods}
            doorDesigns={doorDesigns}
            frameDesigns={frameDesigns}
            models3D={models3D}
            onUpdate={handleProjectUpdate}
          />
        )}
      </div>
    </div>
  )
}

export default Designer