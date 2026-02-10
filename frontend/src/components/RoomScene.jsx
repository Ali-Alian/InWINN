import { useMemo } from 'react'
import { Text3D, Center } from '@react-three/drei'
import * as THREE from 'three'
import Door from './Door'

// Create realistic wood floor texture
function createWoodFloorTexture() {
  const canvas = document.createElement('canvas')
  canvas.width = 1024
  canvas.height = 1024
  const ctx = canvas.getContext('2d')
  
  // Base wood color
  const gradient = ctx.createLinearGradient(0, 0, 1024, 0)
  gradient.addColorStop(0, '#8B7355')
  gradient.addColorStop(0.3, '#A0826D')
  gradient.addColorStop(0.6, '#8B7355')
  gradient.addColorStop(1, '#9B8268')
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, 1024, 1024)
  
  // Add wood grain lines
  ctx.strokeStyle = 'rgba(101, 67, 33, 0.3)'
  for (let i = 0; i < 150; i++) {
    ctx.lineWidth = Math.random() * 2 + 0.5
    ctx.beginPath()
    const x = Math.random() * 1024
    ctx.moveTo(x, 0)
    ctx.lineTo(x + (Math.random() - 0.5) * 50, 1024)
    ctx.stroke()
  }
  
  // Add planks
  ctx.strokeStyle = 'rgba(70, 50, 30, 0.4)'
  ctx.lineWidth = 2
  for (let y = 0; y < 1024; y += 120) {
    ctx.beginPath()
    ctx.moveTo(0, y)
    ctx.lineTo(1024, y)
    ctx.stroke()
  }
  
  const texture = new THREE.CanvasTexture(canvas)
  texture.wrapS = THREE.RepeatWrapping
  texture.wrapT = THREE.RepeatWrapping
  texture.repeat.set(6, 6)
  return texture
}

// Create wall texture with subtle pattern
function createWallTexture(baseColor) {
  const canvas = document.createElement('canvas')
  canvas.width = 512
  canvas.height = 512
  const ctx = canvas.getContext('2d')
  
  ctx.fillStyle = baseColor
  ctx.fillRect(0, 0, 512, 512)
  
  // Add subtle noise for texture
  for (let i = 0; i < 8000; i++) {
    const alpha = Math.random() * 0.015
    ctx.fillStyle = `rgba(0, 0, 0, ${alpha})`
    ctx.fillRect(
      Math.random() * 512,
      Math.random() * 512,
      Math.random() * 3 + 1,
      Math.random() * 3 + 1
    )
  }
  
  const texture = new THREE.CanvasTexture(canvas)
  texture.wrapS = THREE.RepeatWrapping
  texture.wrapT = THREE.RepeatWrapping
  texture.repeat.set(3, 3)
  return texture
}

// Realistic Floor Component
function Floor() {
  const woodTexture = useMemo(() => createWoodFloorTexture(), [])
  
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
      <planeGeometry args={[12, 12]} />
      <meshStandardMaterial 
        map={woodTexture}
        roughness={0.85}
        metalness={0.1}
      />
    </mesh>
  )
}

// Baseboard Component
function Baseboard({ position, rotation, width }) {
  return (
    <mesh position={position} rotation={rotation} castShadow receiveShadow>
      <boxGeometry args={[width, 0.15, 0.08]} />
      <meshStandardMaterial 
        color="#FFFFFF" 
        roughness={0.5}
        metalness={0.1}
      />
    </mesh>
  )
}

// Crown Molding
function CrownMolding() {
  return (
    <group>
      {/* Back wall molding */}
      <mesh position={[0, 4.95, -5.92]}>
        <boxGeometry args={[12, 0.1, 0.1]} />
        <meshStandardMaterial color="#F5F5F5" roughness={0.4} />
      </mesh>
      {/* Left wall molding */}
      <mesh position={[-5.92, 4.95, 0]} rotation={[0, Math.PI / 2, 0]}>
        <boxGeometry args={[12, 0.1, 0.1]} />
        <meshStandardMaterial color="#F5F5F5" roughness={0.4} />
      </mesh>
      {/* Right wall molding */}
      <mesh position={[5.92, 4.95, 0]} rotation={[0, -Math.PI / 2, 0]}>
        <boxGeometry args={[12, 0.1, 0.1]} />
        <meshStandardMaterial color="#F5F5F5" roughness={0.4} />
      </mesh>
    </group>
  )
}

// Ceiling with subtle texture
function Ceiling() {
  return (
    <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 5, 0]} receiveShadow>
      <planeGeometry args={[12, 12]} />
      <meshStandardMaterial 
        color="#FAFAFA"
        roughness={0.95}
        metalness={0.05}
      />
    </mesh>
  )
}

// Window Component
function Window({ position }) {
  return (
    <group position={position}>
      {/* Window frame */}
      <mesh castShadow>
        <boxGeometry args={[2.5, 3, 0.15]} />
        <meshStandardMaterial color="#FFFFFF" roughness={0.4} metalness={0.2} />
      </mesh>
      
      {/* Inner frame divisions */}
      <mesh position={[0, 0, 0.08]}>
        <boxGeometry args={[0.05, 3, 0.05]} />
        <meshStandardMaterial color="#E0E0E0" />
      </mesh>
      <mesh position={[0, 0, 0.08]}>
        <boxGeometry args={[2.5, 0.05, 0.05]} />
        <meshStandardMaterial color="#E0E0E0" />
      </mesh>
      
      {/* Glass panes with realistic transparency */}
      {[-0.6, 0.6].map((x, i) => (
        <mesh key={`pane-x-${i}`} position={[x, 0.75, 0.1]}>
          <planeGeometry args={[1.1, 1.4]} />
          <meshPhysicalMaterial 
            color="#E3F2FD"
            transparent
            opacity={0.25}
            roughness={0.05}
            metalness={0.1}
            transmission={0.95}
            thickness={0.5}
          />
        </mesh>
      ))}
      {[-0.6, 0.6].map((x, i) => (
        <mesh key={`pane-x2-${i}`} position={[x, -0.75, 0.1]}>
          <planeGeometry args={[1.1, 1.4]} />
          <meshPhysicalMaterial 
            color="#E3F2FD"
            transparent
            opacity={0.25}
            roughness={0.05}
            metalness={0.1}
            transmission={0.95}
            thickness={0.5}
          />
        </mesh>
      ))}
      
      {/* Window sill */}
      <mesh position={[0, -1.6, 0.1]} castShadow>
        <boxGeometry args={[2.7, 0.15, 0.25]} />
        <meshStandardMaterial color="#FFFFFF" roughness={0.5} />
      </mesh>
    </group>
  )
}

// Office Desk
function Desk({ position }) {
  return (
    <group position={position}>
      {/* Desktop */}
      <mesh position={[0, 0.75, 0]} castShadow receiveShadow>
        <boxGeometry args={[3, 0.08, 1.5]} />
        <meshStandardMaterial 
          color="#5D4037"
          roughness={0.4}
          metalness={0.2}
        />
      </mesh>
      
      {/* Desk legs */}
      {[
        [-1.35, 0.375, -0.65],
        [1.35, 0.375, -0.65],
        [-1.35, 0.375, 0.65],
        [1.35, 0.375, 0.65]
      ].map((pos, i) => (
        <mesh key={i} position={pos} castShadow>
          <boxGeometry args={[0.08, 0.75, 0.08]} />
          <meshStandardMaterial color="#424242" roughness={0.6} />
        </mesh>
      ))}
      
      {/* Drawer front */}
      <mesh position={[0, 0.5, -0.72]} castShadow>
        <boxGeometry args={[2, 0.2, 0.05]} />
        <meshStandardMaterial color="#4A3428" roughness={0.5} />
      </mesh>
      
      {/* Drawer handle */}
      <mesh position={[0, 0.5, -0.7]}>
        <boxGeometry args={[0.3, 0.03, 0.03]} />
        <meshStandardMaterial color="#9E9E9E" roughness={0.3} metalness={0.8} />
      </mesh>
    </group>
  )
}

// Office Chair
function Chair({ position, rotation }) {
  return (
    <group position={position} rotation={rotation}>
      {/* Seat */}
      <mesh position={[0, 0.5, 0]} castShadow receiveShadow>
        <boxGeometry args={[0.5, 0.08, 0.5]} />
        <meshStandardMaterial color="#212121" roughness={0.7} />
      </mesh>
      
      {/* Seat cushion detail */}
      <mesh position={[0, 0.54, 0]} castShadow>
        <boxGeometry args={[0.45, 0.02, 0.45]} />
        <meshStandardMaterial color="#1A1A1A" roughness={0.8} />
      </mesh>
      
      {/* Backrest */}
      <mesh position={[0, 0.95, -0.22]} castShadow>
        <boxGeometry args={[0.5, 0.7, 0.06]} />
        <meshStandardMaterial color="#212121" roughness={0.7} />
      </mesh>
      
      {/* Chair base (5-star) */}
      <mesh position={[0, 0.15, 0]}>
        <cylinderGeometry args={[0.05, 0.05, 0.3]} />
        <meshStandardMaterial color="#424242" roughness={0.4} metalness={0.6} />
      </mesh>
      
      {/* Wheels/legs */}
      {[0, 72, 144, 216, 288].map((angle, i) => {
        const rad = (angle * Math.PI) / 180
        return (
          <mesh key={i} position={[Math.cos(rad) * 0.25, 0.04, Math.sin(rad) * 0.25]}>
            <cylinderGeometry args={[0.03, 0.03, 0.08]} />
            <meshStandardMaterial color="#616161" roughness={0.5} metalness={0.5} />
          </mesh>
        )
      })}
    </group>
  )
}

// Bookshelf
function Bookshelf({ position }) {
  return (
    <group position={position}>
      {/* Main frame */}
      <mesh castShadow receiveShadow>
        <boxGeometry args={[1.8, 3.5, 0.35]} />
        <meshStandardMaterial color="#6D4C41" roughness={0.7} />
      </mesh>
      
      {/* Shelves */}
      {[0, 1, 2, 3].map((i) => (
        <mesh key={i} position={[0, -1.5 + i * 0.9, 0]} castShadow receiveShadow>
          <boxGeometry args={[1.75, 0.04, 0.33]} />
          <meshStandardMaterial color="#5D4037" roughness={0.6} />
        </mesh>
      ))}
      
      {/* Books on shelves */}
      {[0, 1, 2].map((shelfIndex) => {
        const books = []
        for (let b = 0; b < 8; b++) {
          const bookHeight = 0.15 + Math.random() * 0.1
          const bookWidth = 0.03 + Math.random() * 0.02
          const bookDepth = 0.25
          const colors = ['#8B0000', '#00008B', '#006400', '#8B4513', '#2F4F4F', '#483D8B']
          
          books.push(
            <mesh 
              key={`book-${shelfIndex}-${b}`}
              position={[-0.7 + b * 0.18, -1.5 + shelfIndex * 0.9 + bookHeight/2 + 0.02, -0.04]}
              castShadow
            >
              <boxGeometry args={[bookWidth, bookHeight, bookDepth]} />
              <meshStandardMaterial 
                color={colors[Math.floor(Math.random() * colors.length)]}
                roughness={0.8}
              />
            </mesh>
          )
        }
        return books
      })}
    </group>
  )
}

// Decorative Ceiling Light Fixture
function CeilingLight({ position }) {
  return (
    <group position={position}>
      {/* Light fixture base */}
      <mesh castShadow>
        <cylinderGeometry args={[0.15, 0.2, 0.1, 16]} />
        <meshStandardMaterial color="#FFFFFF" roughness={0.3} metalness={0.7} />
      </mesh>
      {/* Light bulb cover */}
      <mesh position={[0, -0.15, 0]}>
        <sphereGeometry args={[0.18, 16, 16]} />
        <meshPhysicalMaterial 
          color="#FFF8DC"
          transparent
          opacity={0.6}
          roughness={0.1}
          metalness={0.1}
          emissive="#FFFACD"
          emissiveIntensity={0.3}
        />
      </mesh>
    </group>
  )
}

// Decorative Wall Shelf
function WallShelf({ position }) {
  return (
    <group position={position}>
      {/* Shelf */}
      <mesh castShadow receiveShadow>
        <boxGeometry args={[1.5, 0.05, 0.25]} />
        <meshStandardMaterial color="#8B4513" roughness={0.6} />
      </mesh>
      {/* Decorative items on shelf */}
      <mesh position={[-0.5, 0.1, 0]} castShadow>
        <cylinderGeometry args={[0.06, 0.06, 0.15, 16]} />
        <meshStandardMaterial color="#B8860B" roughness={0.4} metalness={0.6} />
      </mesh>
      <mesh position={[0, 0.08, 0]} castShadow>
        <boxGeometry args={[0.12, 0.15, 0.08]} />
        <meshStandardMaterial color="#8B0000" roughness={0.7} />
      </mesh>
      <mesh position={[0.5, 0.12, 0]} castShadow>
        <sphereGeometry args={[0.08, 16, 16]} />
        <meshStandardMaterial color="#2E8B57" roughness={0.5} />
      </mesh>
    </group>
  )
}

// Plant in corner
function Plant({ position }) {
  return (
    <group position={position}>
      {/* Pot */}
      <mesh position={[0, 0.2, 0]} castShadow>
        <cylinderGeometry args={[0.15, 0.12, 0.4, 16]} />
        <meshStandardMaterial color="#D7CCC8" roughness={0.8} />
      </mesh>
      {/* Soil */}
      <mesh position={[0, 0.38, 0]}>
        <cylinderGeometry args={[0.14, 0.14, 0.05, 16]} />
        <meshStandardMaterial color="#3E2723" roughness={1} />
      </mesh>
      {/* Simple leaves */}
      {[0, 45, 90, 135, 180, 225, 270, 315].map((angle, i) => {
        const rad = (angle * Math.PI) / 180
        return (
          <mesh 
            key={i} 
            position={[Math.cos(rad) * 0.1, 0.5 + Math.random() * 0.3, Math.sin(rad) * 0.1]}
            rotation={[Math.random() * 0.5, angle * Math.PI / 180, 0]}
          >
            <boxGeometry args={[0.05, 0.3, 0.01]} />
            <meshStandardMaterial color="#2E7D32" roughness={0.6} />
          </mesh>
        )
      })}
    </group>
  )
}

// Wall Branding (kept from original)
function WallBranding({ position, rotation }) {
  const gradientTexture = useMemo(() => {
    const canvas = document.createElement('canvas')
    canvas.width = 256
    canvas.height = 256
    const ctx = canvas.getContext('2d')
    const gradient = ctx.createLinearGradient(0, 0, 0, 256)
    gradient.addColorStop(0, '#FFD700') 
    gradient.addColorStop(0.5, '#FF4500') 
    gradient.addColorStop(1, '#8B0000') 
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
                size={0.6} 
                height={0.15} 
                curveSegments={12} 
                bevelEnabled 
                bevelThickness={0.02} 
                bevelSize={0.02} 
                bevelOffset={0} 
                bevelSegments={5}
            >
                INWINN
                <meshStandardMaterial map={gradientTexture} metalness={0.8} roughness={0.2} />
            </Text3D>

            <Text3D 
                font="https://raw.githubusercontent.com/mrdoob/three.js/master/examples/fonts/helvetiker_regular.typeface.json"
                size={0.25} 
                height={0.08} 
                position={[0, -0.9, 0]}
            >
                UPVC DOOR WINDOW
                <meshStandardMaterial color="#FFD700" metalness={0.6} roughness={0.3} />
            </Text3D>
        </group>
      </Center>
    </group>
  )
}

// Enhanced Lighting
function RealisticLighting() {
  return (
    <>
      {/* Ambient light - soft overall illumination */}
      <ambientLight intensity={0.35} color="#FFEFD5" />
      
      {/* Main ceiling light */}
      <pointLight 
        position={[0, 4.8, 0]} 
        intensity={0.8} 
        distance={15} 
        decay={2}
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
      />
      
      {/* Window light (sunlight simulation) */}
      <directionalLight
        position={[8, 4, -3]}
        intensity={0.6}
        color="#FFF8DC"
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-left={-10}
        shadow-camera-right={10}
        shadow-camera-top={10}
        shadow-camera-bottom={-10}
      />
      
      {/* Fill lights */}
      <pointLight position={[-6, 3, 4]} intensity={0.25} color="#FFE4B5" />
      <pointLight position={[6, 3, 4]} intensity={0.25} color="#FFE4B5" />
      
      {/* Desk lamp simulation */}
      <pointLight position={[6, 1.2, 3]} intensity={0.4} color="#FFDEAD" distance={3} />
    </>
  )
}

// Main Room Scene
function RoomScene({ project }) {
  const wallTexture = useMemo(() => createWallTexture('#EAE7DC'), [])
  
  return (
    <>
      {/* Enhanced Lighting */}
      <RealisticLighting />
      
      {/* Floor */}
      <Floor />

      {/* Back Wall */}
      <mesh position={[0, 2.5, -6]} receiveShadow>
        <planeGeometry args={[12, 5]} />
        <meshStandardMaterial 
          map={wallTexture}
          roughness={0.9}
          metalness={0.05}
        />
      </mesh>
      
      {/* Baseboards */}
      <Baseboard position={[0, 0.075, -5.96]} rotation={[0, 0, 0]} width={12} />
      <Baseboard position={[-5.96, 0.075, 0]} rotation={[0, Math.PI / 2, 0]} width={12} />
      <Baseboard position={[5.96, 0.075, 0]} rotation={[0, -Math.PI / 2, 0]} width={12} />
      
      {/* Crown Molding */}
      <CrownMolding />
      
      {/* Ceiling */}
      <Ceiling />
      
      {/* Branding on back wall - moved higher to avoid overlap */}
      <WallBranding position={[0, 3.8, -5.8]} rotation={[0, 0, 0]} />

      {/* Left Wall */}
      <mesh rotation={[0, Math.PI / 2, 0]} position={[-6, 2.5, 0]} receiveShadow>
        <planeGeometry args={[12, 5]} />
        <meshStandardMaterial 
          color="#E8E4D9"
          roughness={0.9}
          metalness={0.05}
        />
      </mesh>

      {/* Right Wall */}
      <mesh rotation={[0, -Math.PI / 2, 0]} position={[6, 2.5, 0]} receiveShadow>
        <planeGeometry args={[12, 5]} />
        <meshStandardMaterial 
          color="#EAE7DC"
          roughness={0.9}
          metalness={0.05}
        />
      </mesh>

      {/* Windows - repositioned for smaller room */}
      <Window position={[5.92, 2.5, -2]} />
      <Window position={[5.92, 2.5, 2]} />
      
      {/* Office Furniture - repositioned */}
      <Desk position={[3.5, 0, 2]} />
      <Chair position={[3.5, 0, 3.2]} rotation={[0, Math.PI, 0]} />
      
      {/* Bookshelf - repositioned */}
      <Bookshelf position={[-5.82, 1.75, -4]} />
      
      {/* Decorative elements - picture frames removed, added shelves and lights */}
      <WallShelf position={[-5.92, 2.5, 1]} />
      <WallShelf position={[0, 2.2, -5.92]} />
      <CeilingLight position={[0, 4.8, 0]} />
      <CeilingLight position={[3, 4.8, 2]} />
      
      {/* Plants - repositioned */}
      <Plant position={[-4.5, 0, 4.5]} />
      <Plant position={[4.5, 0, 4.5]} />
      <Plant position={[-5, 0, -4]} />

      {/* Door */}
      {project && (
        <Door position={[0, 0, 0]} project={project} />
      )}
    </>
  )
}

export default RoomScene