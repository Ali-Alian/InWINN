import { useEffect, useRef, Suspense } from 'react'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'

const MODEL_URL = "http://localhost:8000/design/new_set.gltf"

// Preload so all instances share the same cached GLTF
useGLTF.preload(MODEL_URL)

function ShowroomDoorModel({ designId, colorUrl, isCenter }) {
  const { scene: originalScene } = useGLTF(MODEL_URL, true)

  // ── clonedScene is created ONCE when originalScene is first available ───────
  // Previously both the clone-init and the material-update lived in the same
  // useEffect([originalScene]), so every time designId or colorUrl changed the
  // entire scene was re-cloned, which caused React / R3F to tear down and
  // re-add the <primitive>, momentarily removing the mesh from the scene graph.
  // R3F interprets that as a geometry change and recalculates the scene
  // bounding box, which some OrbitControls builds use to re-center the camera.
  const clonedScene = useRef(null)
  const isCloned    = useRef(false)

  // Effect 1: clone once
  useEffect(() => {
    if (!originalScene || isCloned.current) return
    clonedScene.current = originalScene.clone(true)
    isCloned.current    = true
  }, [originalScene])

  // Effect 2: apply visibility & materials — does NOT re-clone
  useEffect(() => {
    const scene = clonedScene.current
    if (!scene) return

    const targetMesh    = `d_${designId}`
    const textureLoader = new THREE.TextureLoader()
    textureLoader.setCrossOrigin('anonymous')

    scene.scale.set(0.01, 0.01, 0.01)

    scene.traverse((child) => {
      child.frustumCulled = false
      const name = (child.name || '').toLowerCase()

      if (child.type === 'Scene' || name === 'scene') return

      // Frame — always visible
      if (name.includes('frame')) {
        child.visible = true
        return
      }

      // Hardware — always visible
      if (
        name.includes('door_handel') ||
        name.includes('top_hinges')  ||
        name.includes('center_hinges') ||
        name.includes('bottom_hinges')
      ) {
        child.visible = true
        return
      }

      // Door panels — only the matching design is shown
      if (name.startsWith('d_') && /^d_\d+$/.test(name)) {
        const isTarget = name === targetMesh
        child.visible  = isTarget

        // Apply colour / texture to the centre door only
        if (isTarget && isCenter && colorUrl && child.isMesh) {
          // ── FIX: clone the material so mutations don't affect other slots ──
          if (!child.userData.ownMaterial) {
            child.material            = child.material.clone()
            child.userData.ownMaterial = true
          }

          if (colorUrl.startsWith('#')) {
            child.material.color.set(colorUrl)
            child.material.map        = null
            child.material.needsUpdate = true
          } else {
            let url   = colorUrl.startsWith('/') ? colorUrl.substring(1) : colorUrl
            const parts   = url.split('/')
            const filename = parts.pop()
            const finalUrl = `http://localhost:8000/design/colors/${filename}?t=${Date.now()}`

            textureLoader.load(finalUrl, (texture) => {
              texture.wrapS       = THREE.RepeatWrapping
              texture.wrapT       = THREE.RepeatWrapping
              texture.colorSpace  = THREE.SRGBColorSpace
              if (child.material) {
                child.material.map   = texture
                child.material.color.setHex(0xffffff)
                child.material.needsUpdate = true
              }
            })
          }
        }

        if (child.visible && child.parent && child.parent.name !== 'Scene') {
          child.parent.visible = true
        }
        return
      }

      child.visible = false
    })
    // NOTE: clonedScene.current is intentionally NOT in the dep array here —
    // we only want this effect to re-run when design or colour actually changes.
  }, [designId, colorUrl, isCenter]) // eslint-disable-line react-hooks/exhaustive-deps

  if (!clonedScene.current) return null
  return <primitive object={clonedScene.current} />
}

function ShowroomDoor({ designId, colorUrl, isCenter, onClick }) {
  return (
    <group onClick={onClick} style={{ cursor: 'pointer' }}>
      <Suspense fallback={null}>
        <ShowroomDoorModel
          designId={designId}
          colorUrl={colorUrl}
          isCenter={isCenter}
        />
      </Suspense>
    </group>
  )
}

export default ShowroomDoor