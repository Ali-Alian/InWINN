import { useMemo } from 'react'
import { useGLTF, useTexture } from '@react-three/drei'
import * as THREE from 'three'
import ErrorBoundary from './ErrorBoundary'
import { DOORS_URL, doorLightUrl, isPlainColor, photoUrl, STRENGTH } from '../webAssets'
import { lightOn, reflectOnly, useReflections } from './bakedLight'

const DRACO_FOLDER = '/draco/' // unpacks the door file, served by this site
const SCALE = 0.01 // the file is in centimeters
const MIDDLE = -0.474 // the file starts at the left edge of the frame
const FRAME = { left: -0.39, bottom: 0, width: 95.6, height: 212.3 } // outside measures in the file
const FRAME_PARTS = ['frame', 'frame_2']
const METAL_PARTS = ['top_hinges', 'center_hinges', 'bottom_hinges', 'door_handel']
const METALS = {
  steel: { color: '#D2D2D0', roughness: 0.28, metalness: 1 },
  black: { color: '#1B1B1C', roughness: 0.42, metalness: 0.3 },
}

// A design that was made from a picture brings its own parts, such as d17_frame. The others share one frame and handle.
function partsOf(design, nodes) {
  if (!nodes[`d${design}_frame`]) return { frames: FRAME_PARTS, metals: METAL_PARTS.map((name) => [name, METALS.steel]) }
  return {
    frames: [`d${design}_frame`],
    metals: [[`d${design}_lines`, METALS.black], [`d${design}_handle`, METALS.black], [`d${design}_lock`, METALS.steel]]
      .filter(([name]) => nodes[name]),
  }
}

// One file holds the shapes of all doors. It starts loading as soon as the designer opens.
useGLTF.preload(DOORS_URL, DRACO_FOLDER)

// The picture of light was taken straight from the front, so the place of a point on the door
// is also its place in the picture. In a deep frame the boards beside the door can't be seen from there.
// They take the light from the door next to them, as far from the corner as the point is in front of it.
function addLightPositions(geometry, doorFront) {
  if (geometry.attributes.uv1) return
  const { position, normal } = geometry.attributes
  const places = new Float32Array(position.count * 2)
  for (let i = 0; i < position.count; i++) {
    const sideways = Math.abs(normal.getZ(i)) < 0.3
    const shift = sideways && doorFront !== undefined ? Math.max(0, position.getZ(i) - doorFront) : 0
    let across = (position.getX(i) + normal.getX(i) * shift - FRAME.left) / FRAME.width
    // The handle and the black lines hide the light on the door, so these boards take it from a free place:
    // the left one from the right side, the upper and lower one from the left half
    if (shift && normal.getX(i) > 0.7) across = 1 - across
    if (shift && Math.abs(normal.getY(i)) > 0.7) across = 0.1 + across * 0.45
    places[i * 2] = across
    // The last lines of the picture already show the floor
    places[i * 2 + 1] = Math.min(0.997, 1 - (position.getY(i) + normal.getY(i) * shift - FRAME.bottom) / FRAME.height)
  }
  geometry.setAttribute('uv1', new THREE.BufferAttribute(places, 2))
}

function WoodPhoto({ url, ...shared }) {
  const photo = useTexture(url)
  photo.wrapS = photo.wrapT = THREE.MirroredRepeatWrapping
  photo.anisotropy = 16
  return <meshStandardMaterial map={photo} {...shared} />
}

// A color is the address of a wood photo or a plain color such as #5D4037
function Wood({ color, ...shared }) {
  if (isPlainColor(color)) return <meshStandardMaterial color={color} {...shared} />
  const url = photoUrl(color)
  return (
    // If a photo cannot be loaded, the door turns plain brown instead of taking the whole room down.
    // Forgetting the failed photo allows another try when the color is chosen again.
    <ErrorBoundary
      key={url}
      onError={() => useTexture.clear(url)}
      fallback={<meshStandardMaterial color="#A1826A" {...shared} />}
    >
      <WoodPhoto url={url} {...shared} />
    </ErrorBoundary>
  )
}

function Door({ design, color, frameColor }) {
  // The photos load at the same time as the doors, not after them
  for (const one of [color, frameColor]) if (!isPlainColor(one)) useTexture.preload(photoUrl(one))
  const { nodes } = useGLTF(DOORS_URL, DRACO_FOLDER)
  const light = useTexture(doorLightUrl(design))
  const reflections = useReflections()
  const leaf = nodes[`d_${design}`].geometry
  const { frames, metals } = useMemo(() => {
    const parts = partsOf(design, nodes)
    leaf.computeBoundingBox()
    const ownFront = parts.frames === FRAME_PARTS ? undefined : leaf.boundingBox.max.z
    addLightPositions(leaf)
    parts.frames.forEach((name) => addLightPositions(nodes[name].geometry, ownFront))
    return parts
  }, [design, leaf, nodes])

  const wood = { roughness: 0.5, ...lightOn(light, STRENGTH.doors), ...reflections, onBeforeCompile: reflectOnly }
  return (
    <group scale={SCALE} position-x={MIDDLE}>
      <mesh geometry={leaf}>
        <Wood color={color} {...wood} />
      </mesh>
      {frames.map((name) => (
        <mesh key={name} geometry={nodes[name].geometry}>
          <Wood color={frameColor} {...wood} />
        </mesh>
      ))}
      {metals.map(([name, metal]) => (
        <mesh key={name} geometry={nodes[name].geometry}>
          <meshStandardMaterial {...metal} {...reflections} onBeforeCompile={reflectOnly} />
        </mesh>
      ))}
    </group>
  )
}

export default Door
