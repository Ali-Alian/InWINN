import { useMemo, useRef } from 'react'
import { Text3D, Center, Html, SpotLight, useTexture } from '@react-three/drei'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import ShowroomDoor from './ShowroomDoor'

// Door Positions
const TOTAL_DESIGNS = 16
const ARC_VISIBLE   = 5
const ARC_RADIUS    = 5.5
const ARC_SPREAD    = Math.PI * 0.5

// ─── Textures ─────────────────────────────────────────

function createWallTexture(color) {
  const canvas = document.createElement('canvas')
  canvas.width = 512; canvas.height = 512
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = color
  ctx.fillRect(0, 0, 512, 512)
  for (let i = 0; i < 6000; i++) {
    ctx.fillStyle = `rgba(0,0,0,${Math.random() * 0.012})`
    ctx.fillRect(Math.random() * 512, Math.random() * 512, Math.random() * 3 + 1, Math.random() * 3 + 1)
  }
  const texture = new THREE.CanvasTexture(canvas)
  texture.wrapS = THREE.RepeatWrapping
  texture.wrapT = THREE.RepeatWrapping
  texture.repeat.set(2, 2)
  return texture
}

// ─── Room parts ───────────────────────────────────────

function Floor() {
  // Loading the real image files from your public folder
  const [colorMap, normalMap, roughnessMap] = useTexture([
    '/Wood049_2K-JPG_Color.jpg',
    '/Wood049_2K-JPG_NormalGL.jpg',
    '/Wood049_2K-JPG_Roughness.jpg'
  ])

  // Make the texture repeat across the floor
  colorMap.wrapS = colorMap.wrapT = THREE.RepeatWrapping
  normalMap.wrapS = normalMap.wrapT = THREE.RepeatWrapping
  roughnessMap.wrapS = roughnessMap.wrapT = THREE.RepeatWrapping
  
  // Controls the size of the wood planks
  colorMap.repeat.set(6, 6)
  normalMap.repeat.set(6, 6)
  roughnessMap.repeat.set(6, 6)

  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
      <planeGeometry args={[18, 18]} />
      <meshStandardMaterial 
        map={colorMap} 
        normalMap={normalMap} 
        roughnessMap={roughnessMap} 
      />
    </mesh>
  )
}

function Ceiling() {
  return (
    <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 5, 0]}>
      <planeGeometry args={[18, 18]} />
      <meshStandardMaterial color="#F8F7F4" roughness={0.95} />
    </mesh>
  )
}

function Walls() {
  const wallTex = useMemo(() => createWallTexture('#E8E3D8'), [])
  const sideTex = useMemo(() => createWallTexture('#EAE6DC'), [])
  return (
    <group>
      <mesh position={[0, 2.5, -9]} receiveShadow>
        <planeGeometry args={[18, 18]} />
        <meshStandardMaterial map={wallTex} roughness={0.9} metalness={0.04} />
      </mesh>
      <mesh rotation={[0, Math.PI / 2, 0]} position={[-9, 2.5, 0]} receiveShadow>
        <planeGeometry args={[18, 18]} />
        <meshStandardMaterial map={sideTex} roughness={0.9} metalness={0.04} />
      </mesh>
      <mesh rotation={[0, -Math.PI / 2, 0]} position={[9, 2.5, 0]} receiveShadow>
        <planeGeometry args={[18, 5]} />
        <meshStandardMaterial map={sideTex} roughness={0.9} metalness={0.04} />
      </mesh>
    </group>
  )
}

function Trim() {
  const white = <meshStandardMaterial color="#FFFFFF" roughness={0.45} />
  const cream = <meshStandardMaterial color="#F2F0EB" roughness={0.4} />
  return (
    <group>
      <mesh position={[0, 0.08, -8.96]}><boxGeometry args={[18, 0.16, 0.07]} />{white}</mesh>
      <mesh position={[-8.96, 0.08, 0]} rotation={[0, Math.PI / 2, 0]}><boxGeometry args={[18, 0.16, 0.07]} />{white}</mesh>
      <mesh position={[8.96, 0.08, 0]} rotation={[0, -Math.PI / 2, 0]}><boxGeometry args={[18, 0.16, 0.07]} />{white}</mesh>
      <mesh position={[0, 4.93, -8.97]}><boxGeometry args={[18, 0.12, 0.12]} />{cream}</mesh>
      <mesh position={[-8.97, 4.93, 0]} rotation={[0, Math.PI / 2, 0]}><boxGeometry args={[18, 0.12, 0.12]} />{cream}</mesh>
      <mesh position={[8.97, 4.93, 0]} rotation={[0, -Math.PI / 2, 0]}><boxGeometry args={[18, 0.12, 0.12]} />{cream}</mesh>
    </group>
  )
}

function Window({ position }) {
  return (
    <group position={position} rotation={[0, -Math.PI / 2, 0]}>
      <mesh castShadow>
        <boxGeometry args={[2.2, 3.8, .12]} />
        <meshStandardMaterial color="#dedede" roughness={0.4} metalness={0.15} />
      </mesh>
      <mesh position={[0, 0, 0.07]}><boxGeometry args={[0.05, 2.8, 0.04]} /><meshStandardMaterial color="#000000" /></mesh>
      <mesh position={[0, 0, 0.07]}><boxGeometry args={[2.2, 0.05, 0.04]} /><meshStandardMaterial color="#000000" /></mesh>
      {[[-0.55, 0.65], [0.55, 0.65], [-0.55, -0.65], [0.55, -0.65]].map(([x, y], i) => (
        <mesh key={i} position={[x, y, 0.07]}>
          <planeGeometry args={[1.0, 1.2]} />
          <meshPhysicalMaterial color="#000000" transparent opacity={0.22} roughness={0.05} transmission={0.9} />
        </mesh>
      ))}
      <mesh position={[0, -1.48, 0.12]} castShadow>
        <boxGeometry args={[2.4, 0.1, 0.22]} />
        <meshStandardMaterial color="#000000" roughness={0.5} />
      </mesh>
    </group>
  )
}

function Desk({ position }) {
  return (
    <group position={position}>
      <mesh position={[0, 0.75, 0]} castShadow receiveShadow>
        <boxGeometry args={[2.4, 0.07, 1.1]} />
        <meshStandardMaterial color="#4A3020" roughness={0.45} metalness={0.15} />
      </mesh>
      {[[-1.1, 0.375, -0.45], [1.1, 0.375, -0.45], [-1.1, 0.375, 0.45], [1.1, 0.375, 0.45]].map((p, i) => (
        <mesh key={i} position={p} castShadow>
          <boxGeometry args={[0.07, 0.75, 0.07]} />
          <meshStandardMaterial color="#333" roughness={0.6} />
        </mesh>
      ))}
    </group>
  )
}

function Chair({ position, rotation }) {
  return (
    <group position={position} rotation={rotation}>
      <mesh position={[0, 0.48, 0]} castShadow>
        <boxGeometry args={[0.48, 0.07, 0.46]} />
        <meshStandardMaterial color="#1A1A1A" roughness={0.75} />
      </mesh>
      <mesh position={[0, 0.88, -0.2]} castShadow>
        <boxGeometry args={[0.48, 0.72, 0.06]} />
        <meshStandardMaterial color="#1A1A1A" roughness={0.75} />
      </mesh>
      <mesh position={[0, 0.14, 0]}>
        <cylinderGeometry args={[0.04, 0.04, 0.28, 12]} />
        <meshStandardMaterial color="#444" roughness={0.4} metalness={0.6} />
      </mesh>
      {[0, 72, 144, 216, 288].map((a, i) => {
        const r = (a * Math.PI) / 180
        return (
          <mesh key={i} position={[Math.cos(r) * 0.22, 0.04, Math.sin(r) * 0.22]}>
            <cylinderGeometry args={[0.025, 0.025, 0.08, 8]} />
            <meshStandardMaterial color="#555" metalness={0.5} />
          </mesh>
        )
      })}
    </group>
  )
}

function CeilingLightFixture({ position }) {
  return (
    <group position={position}>
      <mesh>
        <cylinderGeometry args={[0.18, 0.22, 0.08, 16]} />
        <meshStandardMaterial color="#E0E0E0" roughness={0.3} metalness={0.7} />
      </mesh>
      <mesh position={[0, -0.14, 0]}>
        <sphereGeometry args={[0.16, 16, 16]} />
        <meshPhysicalMaterial color="#FFFBEE" transparent opacity={0.55} roughness={0.05}
          emissive="#FFE88A" emissiveIntensity={0.4} />
      </mesh>
    </group>
  )
}

function WallShelf({ position, rotation }) {
  return (
    <group position={position} rotation={rotation}>
      <mesh castShadow receiveShadow>
        <boxGeometry args={[1.2, 0.04, 0.22]} />
        <meshStandardMaterial color="#6B4423" roughness={0.6} />
      </mesh>
      <mesh position={[-0.5, -0.1, -0.08]}>
        <boxGeometry args={[0.04, 0.2, 0.04]} />
        <meshStandardMaterial color="#555" metalness={0.6} />
      </mesh>
      <mesh position={[0.5, -0.1, -0.08]}>
        <boxGeometry args={[0.04, 0.2, 0.04]} />
        <meshStandardMaterial color="#555" metalness={0.6} />
      </mesh>
      <mesh position={[-0.35, 0.1, 0]} castShadow>
        <cylinderGeometry args={[0.05, 0.05, 0.18, 14]} />
        <meshStandardMaterial color="#B8860B" roughness={0.3} metalness={0.7} />
      </mesh>
      <mesh position={[0, 0.09, 0]} castShadow>
        <boxGeometry args={[0.1, 0.16, 0.1]} />
        <meshStandardMaterial color="#7B3F00" roughness={0.8} />
      </mesh>
      <mesh position={[0.35, 0.1, 0]} castShadow>
        <sphereGeometry args={[0.07, 12, 12]} />
        <meshStandardMaterial color="#2E6B4F" roughness={0.5} />
      </mesh>
    </group>
  )
}

// ─── Modern decor ──────────────────────────────
function FloorLamp({ position }) {
  return (
    <group position={position}>
      <mesh position={[0, 0.04, 0]} receiveShadow>
        <cylinderGeometry args={[0.18, 0.22, 0.08, 32]} />
        <meshStandardMaterial color="#1A1A1A" roughness={0.3} metalness={0.85} />
      </mesh>
      <mesh position={[0, 0.88, 0]} castShadow>
        <cylinderGeometry args={[0.025, 0.025, 1.6, 16]} />
        <meshStandardMaterial color="#C0C0C0" roughness={0.15} metalness={0.95} />
      </mesh>
      <mesh position={[0, 1.78, 0]} castShadow>
        <cylinderGeometry args={[0.28, 0.08, 0.32, 24]} />
        <meshStandardMaterial color="#F0EDE6" roughness={0.6} metalness={0.0} />
      </mesh>
      <mesh position={[0, 1.72, 0]}>
        <sphereGeometry args={[0.06, 12, 12]} />
        <meshPhysicalMaterial color="#FFF5CC" emissive="#FFD97A" emissiveIntensity={1.2}
          transparent opacity={0.9} roughness={0.0} />
      </mesh>
      <pointLight position={[0, 1.72, 0]} intensity={0.4} distance={5} decay={2} color="#FFE4A0" />
    </group>
  )
}

function GeoSculpture({ position }) {
  return (
    <group position={position}>
      <mesh position={[0, 0.5, 0]} castShadow receiveShadow>
        <boxGeometry args={[0.28, 1.0, 0.28]} />
        <meshStandardMaterial color="#666666" roughness={0.3} metalness={0.05} />
      </mesh>
      <mesh position={[0, 1.01, 0]}>
        <boxGeometry args={[0.32, 0.02, 0.32]} />
        <meshStandardMaterial color="#5c400f" roughness={0.2} metalness={0.1} />
      </mesh>
      <mesh position={[0, 1.25, 0]} castShadow>
        <sphereGeometry args={[0.18, 32, 32]} />
        <meshStandardMaterial color="#242020" roughness={0.05} metalness={0.9} />
      </mesh>
    </group>
  )
}

// ─── Branding ─────────────────────────────────────────

function WallBranding({ position, rotation }) {
  const gradientTexture = useMemo(() => {
    const canvas = document.createElement('canvas')
    canvas.width = 256; canvas.height = 256
    const ctx = canvas.getContext('2d')
    const gradient = ctx.createLinearGradient(0, 0, 0, 256)
    gradient.addColorStop(0,   '#FFD700')
    gradient.addColorStop(0.5, '#FF4500')
    gradient.addColorStop(1,   '#8B0000')
    ctx.fillStyle = gradient
    ctx.fillRect(0, 0, 256, 256)
    return new THREE.CanvasTexture(canvas)
  }, [])

  return (
    <group position={position} rotation={rotation}>
      <Center>
        <group>
          <Text3D
            font="https://raw.githubusercontent.com/mrdoob/three.js/master/examples/fonts/helvetiker_bold.typeface.json"
            size={0.55} height={0.12} curveSegments={12}
            bevelEnabled bevelThickness={0.02} bevelSize={0.02} bevelSegments={5}
          >
            INWINN
            <meshStandardMaterial map={gradientTexture} metalness={0.85} roughness={0.15} />
          </Text3D>
          <Text3D
            font="https://raw.githubusercontent.com/mrdoob/three.js/master/examples/fonts/helvetiker_regular.typeface.json"
            size={0.2} height={0.06} position={[0, -0.75, 0]}
          >
            UPVC, DOOR, WINDOW
            <meshStandardMaterial color="#520505" metalness={0.6} roughness={0.3} />
          </Text3D>
        </group>
      </Center>
    </group>
  )
}

// ─── Stage ────────────────────────────────────────────────────────────────────
const STAGE_Z     = -3.5   
const STAGE_W     = 10     
const STAGE_H     = 0.30   
const STAGE_D     = 1.0    

function createMarbleTexture() {
  const canvas = document.createElement('canvas')
  canvas.width = 512; canvas.height = 256
  const ctx    = canvas.getContext('2d')
  ctx.fillStyle = '#7f7c7a'
  ctx.fillRect(0, 0, 512, 256)
  for (let i = 0; i < 22; i++) {
    const alpha = 0.08 + Math.random() * 0.18
    ctx.strokeStyle = `rgba(160,152,140,${alpha})`
    ctx.lineWidth   = Math.random() * 3 + 0.5
    ctx.beginPath()
    const sx = Math.random() * 512
    ctx.moveTo(sx, 0)
    for (let y = 0; y < 256; y += 24) {
      ctx.lineTo(sx + (Math.random() - 0.5) * 38, y)
    }
    ctx.stroke()
  }
  const t = new THREE.CanvasTexture(canvas)
  t.wrapS = THREE.RepeatWrapping
  t.wrapT = THREE.RepeatWrapping
  t.repeat.set(5, 1)
  return t
}

function Stage() {
  const marbleTex = useMemo(() => createMarbleTexture(), [])
  return (
    <group position={[0, 0, STAGE_Z]}>
      <mesh position={[0, STAGE_H / 2, 0]} receiveShadow castShadow>
        <cylinderGeometry args={[5, 5, STAGE_H, 70]} />
        <meshStandardMaterial map={marbleTex} roughness={0.22} metalness={0.06} />
      </mesh>
      <mesh position={[0, STAGE_H + 0.02, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[5, 0.03, 15, 100]} />
        <meshStandardMaterial color="#e57a0e" roughness={0.12} metalness={0.5} />
      </mesh>
      <pointLight position={[0, 0.06, STAGE_D / 2 + 0.1]} intensity={0.35} distance={8} decay={2} color="#E8D8B0" />
    </group>
  )
}

// ─── Arc Gallery ───────────────────────

function AnimatedDoorSlot({ targetPos, targetRotY, targetScale, children }) {
  const groupRef = useRef()
  const curr     = useRef({ pos: [...targetPos], rotY: targetRotY, scale: targetScale })

  useFrame((_, delta) => {
    if (!groupRef.current) return
    const c = curr.current
    const t = 1 - Math.pow(0.006, delta)
    c.pos[0] += (targetPos[0] - c.pos[0]) * t
    c.pos[1] += (targetPos[1] - c.pos[1]) * t
    c.pos[2] += (targetPos[2] - c.pos[2]) * t
    c.rotY   += (targetRotY   - c.rotY)   * t
    c.scale  += (targetScale  - c.scale)  * t
    groupRef.current.position.set(c.pos[0], c.pos[1], c.pos[2])
    groupRef.current.rotation.y = c.rotY
    groupRef.current.scale.setScalar(c.scale)
  })

  return <group ref={groupRef}>{children}</group>
}

function ArcGallery({ selectedDesignId, onSelect, project }) {
  const slots = useMemo(() => {
    const half = Math.floor(ARC_VISIBLE / 2)
    return Array.from({ length: ARC_VISIBLE }, (_, i) => {
      const offset = i - half
      const id = ((selectedDesignId - 1 + offset + TOTAL_DESIGNS) % TOTAL_DESIGNS) + 1
      return { id, offset }
    })
  }, [selectedDesignId])

  return (
    <group position={[0, STAGE_H, STAGE_Z + 0.3]}>
      {slots.map(({ id, offset }) => {
        const isCenter = offset === 0
        const angle = (offset / (ARC_VISIBLE - 1)) * ARC_SPREAD - ARC_SPREAD / 20
        const x        = Math.sin(angle) * ARC_RADIUS
        const z        = -Math.cos(angle) * ARC_RADIUS + ARC_RADIUS - 1
        const rotY     = -angle * 1
        const scale    = isCenter ? 1.0 : Math.abs(offset) === 1 ? 0.76 : 0.55

        return (
          <AnimatedDoorSlot
            key={`door-${id}`} 
            targetPos={[x, 0, z]}
            targetRotY={rotY}
            targetScale={scale}
          >
            {!isCenter && (
              <mesh
                position={[0, 1.05, 0.08]}
                onClick={(e) => { e.stopPropagation(); onSelect(id) }}
                onPointerOver={() => { document.body.style.cursor = 'pointer' }}
                onPointerOut ={() => { document.body.style.cursor = 'default'  }}
              >
                <boxGeometry args={[1.1, 2.1, 0.1]} />
                <meshStandardMaterial transparent opacity={0} />
              </mesh>
            )}

            {isCenter && (
              <SpotLight
                position={[0, 4.5, 1.5]}
                intensity={0.1}
                angle={0.3}
                penumbra={0.7}
                color="#FFF5E0"
                castShadow
              />
            )}

            <Html position={[0, -0.35, 0.1]} center style={{ pointerEvents: 'none' }}>
              <div style={{
                background: isCenter
                  ? 'linear-gradient(135deg, #B8860B, #FFD700)'
                  : 'rgba(255,255,255,0.8)',
                color:      isCenter ? '#1a0a00' : '#666',
                padding:    '4px 16px',
                borderRadius: '20px',
                fontSize:   isCenter ? '13px' : '10px',
                fontWeight: isCenter ? '700'  : '500',
                fontFamily: 'Georgia, serif',
                letterSpacing: '0.5px',
                boxShadow:  isCenter ? '0 2px 10px rgba(184,134,11,0.5)' : 'none',
                whiteSpace: 'nowrap',
              }}>
                {isCenter ? `★ Design ${id}` : `Design ${id}`}
              </div>
            </Html>

            <ShowroomDoor
              designId={id}
              colorUrl={isCenter ? project?.door_color_url : null}
              frameColorUrl={isCenter ? project?.frame_color_url : null}
              isCenter={isCenter}
            />
          </AnimatedDoorSlot>
        )
      })}
    </group>
  )
}

// ─── Main export ──────────────────────────────────────────────────────────────

function RoomScene({ project, onUpdate }) {
  const selectedId = project?.door_design_id || 1

  const handleSelect = (id) => { if (onUpdate) onUpdate({ door_design_id: id }) }
  const handlePrev   = () => handleSelect(((selectedId - 2 + TOTAL_DESIGNS) % TOTAL_DESIGNS) + 1)
  const handleNext   = () => handleSelect((selectedId % TOTAL_DESIGNS) + 1)

  return (
    <>
      <ambientLight intensity={0.1} color="#FFF5E8" />
      <directionalLight position={[4, 8, 4]} intensity={0.5} color="#FFF8DC" castShadow
        shadow-mapSize-width={1024} shadow-mapSize-height={1024} />
      <pointLight position={[0, 4.7, 0]} intensity={0.55} distance={14} decay={2} />
      <pointLight position={[-4, 3, 3]} intensity={0.2} color="#FFE4B5" />
      <pointLight position={[ 4, 3, 3]} intensity={0.2} color="#FFE4B5" />

      <Floor />
      <Ceiling />
      <Walls />
      <Trim />
      <CeilingLightFixture position={[0,   4.85,  0]} />
      <CeilingLightFixture position={[3.5, 4.85, -3]} />
      <Window position={[8.94, 2.8, 3]} />
      <Window position={[8.94, 2.8,  -3]} />
      <Desk  position={[4.5, 0, 1.5]} />
      <Chair position={[4.5, 0, 2.8]} rotation={[0, Math.PI, 0]} />
      <WallShelf position={[-6.94, 2.6,  1.5]} rotation={[0, Math.PI / 2, 0]} />
      <WallShelf position={[-6.94, 2.6, -2.0]} rotation={[0, Math.PI / 2, 0]} />
      <FloorLamp position={[-5.8, 0,  5.5]} />
      <FloorLamp position={[ 5.8, 0,  5.5]} />
      <GeoSculpture position={[-5.8, 0, -2.8]} />
      <GeoSculpture position={[ 5.8, 0, -2.8]} />
      <WallBranding position={[0, 3.6, -8.8]} rotation={[0, 0, 0]} />
      <Stage />

      <ArcGallery selectedDesignId={selectedId} onSelect={handleSelect} project={project} />

      {/* ── Navigation arrows — centered bottom, always visible ───── */}
      <Html fullscreen>
        <div style={{
  position:  'fixed',
  bottom:    '40px',
  left:      '50%',
  transform: 'translateX(-50%)',
  display:   'flex',
  alignItems: 'center',
  gap:       '20px',
  zIndex:    99999,          // Increased z-index
  pointerEvents: 'none',
  width: 'auto',             // Added
  height: 'auto',            // Added
}}>
          <button onClick={handlePrev} style={arrowStyle}
            onMouseEnter={e => e.currentTarget.style.background = 'rgba(184,134,11,0.75)'}
            onMouseLeave={e => e.currentTarget.style.background = arrowStyle.background}
          >‹</button>

          <div style={counterStyle}>Design {selectedId} / {TOTAL_DESIGNS}</div>

          <button onClick={handleNext} style={arrowStyle}
            onMouseEnter={e => e.currentTarget.style.background = 'rgba(184,134,11,0.75)'}
            onMouseLeave={e => e.currentTarget.style.background = arrowStyle.background}
          >›</button>
        </div>
      </Html>
    </>
  )
}

const arrowStyle = {
  pointerEvents:  'all',
  width:  '52px', height: '52px',
  borderRadius:   '50%',
  border:         '2px solid rgba(255,215,0,0.65)',
  background:     'rgba(0,0,0,0.6)',
  color:          '#FFD700',
  fontSize:       '26px',
  cursor:         'pointer',
  display:        'flex',
  alignItems:     'center',
  justifyContent: 'center',
  backdropFilter: 'blur(8px)',
  boxShadow:      '0 4px 18px rgba(0,0,0,0.45)',
  transition:     'background 0.2s',
  lineHeight:     1,
}

const counterStyle = {
  color:          '#FFD700',
  fontFamily:     'Georgia, serif',
  fontSize:       '13px',
  fontWeight:     '600',
  letterSpacing:  '1px',
  textShadow:     '0 2px 8px rgba(0,0,0,0.9)',
  background:     'rgba(0,0,0,0.5)',
  padding:        '8px 22px',
  borderRadius:   '22px',
  backdropFilter: 'blur(8px)',
  border:         '1px solid rgba(255,215,0,0.28)',
}

export default RoomScene