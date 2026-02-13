import { useEffect, useState, useRef, Suspense, useCallback } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Canvas } from '@react-three/fiber'
import { OrbitControls, Environment, Html, useProgress } from '@react-three/drei'
import * as THREE from 'three'
import api from '../api/api'
import RoomScene from '../components/RoomScene'
import DesignPanel from '../components/DesignPanel'
import ErrorBoundary from '../components/ErrorBoundary'
import './Designer.css'

// ─── Loading overlay ──────────────────────────────────────────────────────────
function Loader() {
  const { progress } = useProgress()
  return (
    <Html center>
      <div style={{ color: 'white', background: 'rgba(0,0,0,0.5)', padding: '10px' }}>
        Loading 3D... {progress.toFixed(0)}%
      </div>
    </Html>
  )
}

// ─── Stable scene proxy ───────────────────────────────────────────────────────
// This component lives permanently inside <Canvas>.
// It reads project data from a ref (not state) so changes to `project` never
// cause React to re-render the Canvas subtree — which was destroying and
// recreating OrbitControls on every color / design selection.
function SceneProxy({ projectRef, onUpdateRef }) {
  // We still need RoomScene to re-render when project changes, so we poll
  // the ref on a short interval and force a local re-render only inside this
  // small component — the Canvas wrapper itself stays untouched.
  const [, forceUpdate] = useState(0)

  useEffect(() => {
    const id = setInterval(() => forceUpdate(n => n + 1), 80)
    return () => clearInterval(id)
  }, [])

  const project = projectRef.current
  if (!project) return null

  return <RoomScene project={project} onUpdate={onUpdateRef.current} />
}

// ─── Static scene shell (mounts once, never re-renders) ───────────────────────
function SceneShell({ projectRef, onUpdateRef }) {
  return (
    <Suspense fallback={<Loader />}>
      <ambientLight intensity={0.5} />
      <directionalLight position={[5, 5, 5]} intensity={1} />
      <Environment preset="sunset" />

      <SceneProxy projectRef={projectRef} onUpdateRef={onUpdateRef} />

      {/* ── Original camera controls — every prop identical to original ── */}
      <OrbitControls
        makeDefault
        target={[0, 1.5, 0]}
        enableDamping={true}
        dampingFactor={0.05}
        minDistance={2}
        maxDistance={8}
        minPolarAngle={Math.PI / 6}
        maxPolarAngle={Math.PI / 2 - 0.05}
        mouseButtons={{
          LEFT:   THREE.MOUSE.PAN,    // Left drag  = pan
          MIDDLE: THREE.MOUSE.DOLLY,  // Scroll     = zoom
          RIGHT:  THREE.MOUSE.ROTATE, // Right drag = rotate
        }}
      />
    </Suspense>
  )
}

// ─── Designer page ────────────────────────────────────────────────────────────
function Designer() {
  const [searchParams] = useSearchParams()
  const projectId = searchParams.get('project')

  const [project,      setProject]      = useState(null)
  const [woods,        setWoods]        = useState([])
  const [doorDesigns,  setDoorDesigns]  = useState([])
  const [frameDesigns, setFrameDesigns] = useState([])
  const [models3D,     setModels3D]     = useState([])
  const [loading,      setLoading]      = useState(true)

  const navigate = useNavigate()

  // Refs let SceneShell always read the latest values without re-rendering
  const projectRef  = useRef(null)
  const onUpdateRef = useRef(null)

  useEffect(() => { loadData() }, [projectId]) // eslint-disable-line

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
          door_width:     0.9,
          door_height:    2.1,
          door_thickness: 0.04,
          frame_design_id: null,
          frame_color_url: null,
          frame_thickness: 0.1,
          model_3d_id:    modelsRes.data[0]?.id || null,
        }
      }

      projectRef.current = loaded
      setProject(loaded)
    } catch (error) {
      console.error('Failed to load data:', error)
      alert('Could not load design data. Returning to dashboard.')
      navigate('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  // Keep ref in sync with state
  useEffect(() => { projectRef.current = project }, [project])

  const handleProjectUpdate = useCallback((updates) => {
    setProject(prev => {
      const next = { ...prev, ...updates }
      projectRef.current = next
      return next
    })
  }, [])

  // Always point to latest handler without re-rendering SceneShell
  onUpdateRef.current = handleProjectUpdate

  const handleSave = async () => {
    try {
      if (project.id) {
        await api.put(`/api/projects/${project.id}`, project)
      } else {
        const res = await api.post('/api/projects/', project)
        navigate(`/designer?project=${res.data.id}`, { replace: true })
        const saved = res.data
        projectRef.current = saved
        setProject(saved)
      }
      alert('Project Saved!')
    } catch(e) {
      alert('Failed to save project.')
      console.error(e)
    }
  }

  if (loading) return (
    <div className="designer-loading" style={{ padding: '50px', textAlign: 'center' }}>
      Loading Designer...
    </div>
  )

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
            {/*
              Canvas is declared exactly once. SceneShell never re-mounts.
              OrbitControls therefore persists — no more camera reset on color change.
              camera position [3,2,3] and fov 50 are identical to the original.
            */}
            <Canvas camera={{ position: [3, 2, 3], fov: 50 }}>
              <SceneShell projectRef={projectRef} onUpdateRef={onUpdateRef} />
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