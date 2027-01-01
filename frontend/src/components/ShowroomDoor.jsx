import { Suspense, useDeferredValue } from 'react'
import { useGLTF, useTexture } from '@react-three/drei'
import * as THREE from 'three'
import ErrorBoundary from './ErrorBoundary'
import { DOORS_URL, photoUrl } from '../webAssets'

const MODEL_SCALE = 0.014
const DRACO_FOLDER = '/draco/' // unpacks the door file, served by this site
const FRAME_PARTS = ['frame', 'frame_2']
const METAL_PARTS = ['top_hinges', 'center_hinges', 'bottom_hinges', 'door_handel']

// One file holds the shapes of all doors. It starts loading as soon as the designer opens.
useGLTF.preload(DOORS_URL, DRACO_FOLDER)

function WoodPhoto({ url }) {
  const photo = useTexture(url)
  photo.wrapS = photo.wrapT = THREE.MirroredRepeatWrapping
  photo.anisotropy = 16
  return <meshStandardMaterial map={photo} roughness={0.55} />
}

// A color is the address of a wood photo or a plain color such as #5D4037
const isPlain = (color) => color?.startsWith('#')

function Wood({ color }) {
  if (isPlain(color)) return <meshStandardMaterial color={color} roughness={0.55} />
  const url = photoUrl(color)
  return (
    // If a photo cannot be loaded, the door turns plain brown instead of taking the whole room down.
    // Forgetting the failed photo allows another try when the color is chosen again.
    <ErrorBoundary
      key={url}
      onError={() => useTexture.clear(url)}
      fallback={<meshStandardMaterial color="#A1826A" roughness={0.55} />}
    >
      <WoodPhoto url={url} />
    </ErrorBoundary>
  )
}

function ShowroomDoorModel({ designId, colorUrl, frameColorUrl }) {
  // The photos load at the same time as the doors, not after them
  for (const color of [colorUrl, frameColorUrl]) if (!isPlain(color)) useTexture.preload(photoUrl(color))
  const { nodes } = useGLTF(DOORS_URL, DRACO_FOLDER)
  // The old color stays on the door until the photo of the new one has arrived
  const doorColor = useDeferredValue(colorUrl)
  const frameColor = useDeferredValue(frameColorUrl)

  return (
    <group scale={MODEL_SCALE}>
      <mesh geometry={nodes[`d_${designId}`].geometry}>
        <Wood color={doorColor} />
      </mesh>
      {FRAME_PARTS.map((name) => (
        <mesh key={name} geometry={nodes[name].geometry}>
          <Wood color={frameColor} />
        </mesh>
      ))}
      {METAL_PARTS.map((name) => (
        <mesh key={name} geometry={nodes[name].geometry}>
          <meshStandardMaterial color="#C0C0C0" roughness={0.15} metalness={0.95} />
        </mesh>
      ))}
    </group>
  )
}

function ShowroomDoor({ designId, colorUrl, frameColorUrl }) {
  return (
    <Suspense fallback={null}>
      <ShowroomDoorModel designId={designId} colorUrl={colorUrl} frameColorUrl={frameColorUrl} />
    </Suspense>
  )
}

export default ShowroomDoor
