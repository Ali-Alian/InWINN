import { Suspense, useDeferredValue, useEffect, useMemo, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import * as THREE from 'three'
import Hallway from './Hallway'
import Door from './Door'
import { TONE } from './bakedLight'

const LOOK_AT = [0, 1.08, -0.07] // the middle of the door
const START = [0.85, 1.35, 3.3]
// The camera stays in this space, so it can never pass through a wall or a piece of furniture
const SPACE = new THREE.Box3(new THREE.Vector3(-2.3, 0.55, 0.3), new THREE.Vector3(2.6, 2.45, 3.45))
// The point it looks at stays on the door
const DOOR = new THREE.Box3(new THREE.Vector3(-0.42, 0.3, -0.07), new THREE.Vector3(0.42, 1.95, -0.07))

function Camera({ enabled }) {
  const controls = useRef()
  const camera = useThree((state) => state.camera)
  const { width, height } = useThree((state) => state.size)
  const way = useMemo(() => new THREE.Vector3(), [])

  // A narrow view needs a wider lens, otherwise the door does not fit
  useEffect(() => {
    camera.fov = width / height < 0.75 ? 52 : 42
    camera.updateProjectionMatrix()
  }, [camera, width, height])

  useFrame(() => {
    const target = controls.current?.target
    if (!target) return
    DOOR.clampPoint(target, target)
    // If the camera has left the space, it comes back along the line to the door
    way.copy(camera.position).sub(target)
    let part = 1
    for (const axis of ['x', 'y', 'z']) {
      if (way[axis] > 0) part = Math.min(part, (SPACE.max[axis] - target[axis]) / way[axis])
      if (way[axis] < 0) part = Math.min(part, (SPACE.min[axis] - target[axis]) / way[axis])
    }
    if (part < 1) camera.position.copy(target).addScaledVector(way, Math.max(part, 0.05))
  })

  return (
    <OrbitControls
      ref={controls}
      makeDefault
      enabled={enabled}
      target={LOOK_AT}
      enableDamping
      dampingFactor={0.08}
      rotateSpeed={0.5}
      zoomSpeed={0.7}
      panSpeed={0.6}
      minDistance={0.75}
      maxDistance={3.8}
      minAzimuthAngle={-1.05}
      maxAzimuthAngle={1.05}
      minPolarAngle={1}
      maxPolarAngle={1.75}
    />
  )
}

function ChosenDoor({ project }) {
  // The old door stays in place until everything for the new one has arrived
  const { door_design_id, door_color_url, frame_color_url } = useDeferredValue(project)
  return <Door design={door_design_id || 1} color={door_color_url} frameColor={frame_color_url} />
}

function RoomView({ project, enabled }) {
  return (
    <Canvas
      frameloop="demand"
      dpr={[1, 2]}
      gl={TONE}
      camera={{ position: START, fov: 42, near: 0.05, far: 20 }}
    >
      <color attach="background" args={['#E9E5DE']} />
      <Suspense fallback={null}>
        <Hallway />
        <ChosenDoor project={project} />
      </Suspense>
      <Camera enabled={enabled} />
    </Canvas>
  )
}

export default RoomView
