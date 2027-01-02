import { useMemo } from 'react'
import { useGLTF, useTexture } from '@react-three/drei'
import * as THREE from 'three'
import { ROOM_URL, roomPictureUrl, STRENGTH } from '../webAssets'
import { lightOn, reflectOnly, useReflections } from './bakedLight'

const DRACO_FOLDER = '/draco/' // unpacks the 3D files, served by this site
const PICTURES = ['walls', 'furniture', 'floor', 'floor-wood'].map(roomPictureUrl)

useGLTF.preload(ROOM_URL, DRACO_FOLDER)
useTexture.preload(PICTURES)

// The hallway comes finished out of Blender, see tools/room. This only puts the pictures on it.
function Hallway() {
  const { nodes } = useGLTF(ROOM_URL, DRACO_FOLDER)
  const [walls, furniture, floorLight, floorWood] = useTexture(PICTURES)
  const reflections = useReflections()

  useMemo(() => {
    for (const picture of [walls, furniture]) {
      picture.flipY = false
      picture.anisotropy = 8
    }
    floorWood.wrapS = floorWood.wrapT = THREE.RepeatWrapping
    floorWood.anisotropy = 16
  }, [walls, furniture, floorWood])

  return (
    <>
      <mesh geometry={nodes.walls.geometry}>
        <meshBasicMaterial map={walls} color={new THREE.Color().setScalar(STRENGTH.walls)} dithering />
      </mesh>
      <mesh geometry={nodes.furniture.geometry}>
        <meshBasicMaterial map={furniture} color={new THREE.Color().setScalar(STRENGTH.furniture)} />
      </mesh>
      <mesh geometry={nodes.soft.geometry}>
        <meshBasicMaterial vertexColors color={new THREE.Color().setScalar(STRENGTH.soft)} side={THREE.DoubleSide} />
      </mesh>
      <mesh geometry={nodes.floor.geometry}>
        <meshStandardMaterial map={floorWood} roughness={0.42} {...lightOn(floorLight, STRENGTH.floor)} {...reflections} onBeforeCompile={reflectOnly} />
      </mesh>
      {/* The bright sky outside the window */}
      <mesh position={[-3.2, 1.2, 2]} rotation={[0, Math.PI / 2, 0]}>
        <planeGeometry args={[6, 4]} />
        <meshBasicMaterial color="#F4F8FB" toneMapped={false} />
      </mesh>
      {/* Darkness in the gap under the door */}
      <mesh position={[0, 1.04, -0.24]}>
        <boxGeometry args={[0.88, 2.1, 0.3]} />
        <meshBasicMaterial color="#0B0A09" side={THREE.BackSide} toneMapped={false} />
      </mesh>
    </>
  )
}

export default Hallway
