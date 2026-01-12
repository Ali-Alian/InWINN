import { useMemo } from 'react'
import { Text3D, Center } from '@react-three/drei'
import * as THREE from 'three'
import Door from './Door'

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
                size={0.8} height={0.2} curveSegments={12} bevelEnabled bevelThickness={0.02} bevelSize={0.02} bevelOffset={0} bevelSegments={5}
            >
                INWINN
                <meshStandardMaterial map={gradientTexture} metalness={0.8} roughness={0.2} />
            </Text3D>

            <Text3D 
                font="https://raw.githubusercontent.com/mrdoob/three.js/master/examples/fonts/helvetiker_regular.typeface.json"
                size={0.3} height={0.1} position={[0, -1.2, 0]}
            >
                UPVC DOOR WINDOW
                <meshStandardMaterial color="#FFD700" metalness={0.6} roughness={0.3} />
            </Text3D>
        </group>
      </Center>
    </group>
  )
}

function RoomScene({ project }) {
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
        <planeGeometry args={[10, 10]} />
        <meshStandardMaterial color="#e8e8e8" />
      </mesh>

      <mesh position={[0, 2.5, -5]} receiveShadow>
        <planeGeometry args={[10, 5]} />
        <meshStandardMaterial color="#f0f0f0" />
      </mesh>
      
      <WallBranding position={[0, 3, -4.8]} rotation={[0, 0, 0]} />

      <mesh rotation={[0, Math.PI / 2, 0]} position={[-5, 2.5, 0]} receiveShadow>
        <planeGeometry args={[10, 5]} />
        <meshStandardMaterial color="#f5f5f5" />
      </mesh>

      <mesh rotation={[0, -Math.PI / 2, 0]} position={[5, 2.5, 0]} receiveShadow>
        <planeGeometry args={[10, 5]} />
        <meshStandardMaterial color="#f5f5f5" />
      </mesh>

      {project && (
        <Door position={[0, 0, 0]} project={project} />
      )}
    </>
  )
}

export default RoomScene