import { useEffect, useRef, Suspense } from 'react'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const MODEL_URL = `${API_URL}/design/new_set.glb?v=${Date.now()}`

// Preload so all instances share the same cached GLTF
useGLTF.preload(MODEL_URL)

function ShowroomDoorModel({ designId, colorUrl, frameColorUrl, isCenter }) {
  const { scene: originalScene } = useGLTF(MODEL_URL, true)

  const clonedScene = useRef(null)
  const isCloned    = useRef(false)
  const originalMaterials = useRef({}) // Store original materials

  // Effect 1: clone once and save original materials
  useEffect(() => {
    if (!originalScene || isCloned.current) return
    clonedScene.current = originalScene.clone(true)
    
    // Save original materials for reset
    clonedScene.current.traverse((child) => {
      if (child.isMesh && child.material) {
        originalMaterials.current[child.uuid] = child.material.clone()
      }
    })
    
    isCloned.current = true
  }, [originalScene])

  // Effect 2: apply visibility & materials
  useEffect(() => {
    const scene = clonedScene.current
    if (!scene) return

    const targetMesh    = `d_${designId}`
    const textureLoader = new THREE.TextureLoader()
    textureLoader.setCrossOrigin('anonymous')

    scene.scale.set(0.014, 0.014, 0.014)
    scene.position.set(0, 0, 0)

    scene.traverse((child) => {
      child.frustumCulled = false
      const name = (child.name || '').toLowerCase()

      if (child.type === 'Scene' || name === 'scene') return

      // Frame — always visible
      // Frame always visible
      if (name.includes('frame')) {
        child.visible = true
        if (child.isMesh && frameColorUrl) {
          if (!child.userData.ownFrameMaterial) {
            child.material = child.material.clone()
            child.userData.ownFrameMaterial = true
          }
          
          // NEW: Handle restoring the original material
          if (frameColorUrl === 'original') {
            const originalMat = originalMaterials.current[child.uuid]
            if (originalMat) {
              child.material = originalMat.clone()
              child.material.needsUpdate = true
            }
          } 
          // EXISTING: Handle hex colors
          else if (frameColorUrl.startsWith('#')) {
            child.material.color.set(frameColorUrl)
            child.material.map         = null
            child.material.needsUpdate = true
          } 
          // EXISTING: Handle texture images
          else {
            const parts    = frameColorUrl.split('/')
            const filename = parts.pop()
            const finalUrl = `${API_URL}/design/colors/${filename}?t=${Date.now()}`
            const frameLoader = new THREE.TextureLoader()
            frameLoader.load(finalUrl, (texture) => {
              texture.wrapS      = THREE.ClampToEdgeWrapping
              texture.wrapT      = THREE.ClampToEdgeWrapping
              texture.colorSpace = THREE.SRGBColorSpace
              texture.anisotropy = 16
              if (child.material) {
                child.material.map          = texture
                child.material.color.setHex(0xffffff)
                child.material.roughness    = 0.85
                child.material.metalness    = 0.0
                child.material.needsUpdate  = true
              }
            })
          }
        }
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
        if (child.isMesh) {
          child.material = child.material.clone()
          child.material.color.set('#C0C0C0')
          child.material.roughness  = 0.15
          child.material.metalness  = 0.95
          child.material.needsUpdate = true
        }
        return
      }

      // Door panels — only the matching design is shown
      if (name.startsWith('d_') && /^d_\d+$/.test(name)) {
        const isTarget = name === targetMesh
        child.visible  = isTarget

        // Apply colour / texture to the centre door only
        if (isTarget && isCenter && colorUrl && child.isMesh) {
          if (!child.userData.ownMaterial) {
            child.material            = child.material.clone()
            child.userData.ownMaterial = true
          }

          // HANDLE "ORIGINAL" MATERIAL
          if (colorUrl === 'original') {
            // Reset to original GLTF material
            const originalMat = originalMaterials.current[child.uuid]
            if (originalMat) {
              child.material = originalMat.clone()
              child.material.needsUpdate = true
            }
          } 
          // HANDLE HEX COLOR
          else if (colorUrl.startsWith('#')) {
            child.material.color.set(colorUrl)
            child.material.map         = null
            child.material.normalMap   = null
            child.material.roughnessMap = null
            child.material.needsUpdate = true
          } 
          // HANDLE TEXTURE FILES
          else {
            let url        = colorUrl.startsWith('/') ? colorUrl.substring(1) : colorUrl
            const parts    = url.split('/')
            const filename = parts.pop()
            
            // Check if this is the realistic wood texture
            const isRealisticWood = filename.includes('Wood049')
            
            if (isRealisticWood) {
              // REALISTIC WOOD - Load all 3 textures
              const baseUrl = `${API_URL}/design/colors/`
              const colorMapUrl = `${baseUrl}Wood049_2K-JPG_Color.jpg?t=${Date.now()}`
              const normalMapUrl = `${baseUrl}Wood049_2K-JPG_NormalGL.jpg?t=${Date.now()}`
              const roughnessMapUrl = `${baseUrl}Wood049_2K-JPG_Roughness.jpg?t=${Date.now()}`
              
              // Color map
              textureLoader.load(colorMapUrl, (colorTex) => {
                colorTex.wrapS = THREE.ClampToEdgeWrapping
                colorTex.wrapT = THREE.ClampToEdgeWrapping
                colorTex.colorSpace = THREE.SRGBColorSpace
                colorTex.anisotropy = 16
                colorTex.rotation = Math.PI / 2
                colorTex.center.set(0.5, 0.5)
                
                if (child.material) {
                  child.material.map = colorTex
                  child.material.color.setHex(0xffffff)
                  child.material.needsUpdate = true
                }
              })
              
              // Normal map
              textureLoader.load(normalMapUrl, (normalTex) => {
                normalTex.wrapS = THREE.ClampToEdgeWrapping
                normalTex.wrapT = THREE.ClampToEdgeWrapping
                normalTex.anisotropy = 16
                normalTex.rotation = Math.PI / 2
                normalTex.center.set(0.5, 0.5)
                
                if (child.material) {
                  child.material.normalMap = normalTex
                  child.material.normalScale = new THREE.Vector2(1, 1)
                  child.material.needsUpdate = true
                }
              })
              
              // Roughness map
              textureLoader.load(roughnessMapUrl, (roughnessTex) => {
                roughnessTex.wrapS = THREE.ClampToEdgeWrapping
                roughnessTex.wrapT = THREE.ClampToEdgeWrapping
                roughnessTex.anisotropy = 16
                roughnessTex.rotation = Math.PI / 2
                roughnessTex.center.set(0.5, 0.5)
                
                if (child.material) {
                  child.material.roughnessMap = roughnessTex
                  child.material.roughness = 0.85
                  child.material.metalness = 0.0
                  child.material.envMapIntensity = 0.3
                  child.material.needsUpdate = true
                }
              })
              
            } else {
              // REGULAR TEXTURE - Single map
              const finalUrl = `${API_URL}/design/colors/${filename}?t=${Date.now()}`

              textureLoader.load(finalUrl, (texture) => {
                texture.wrapS = THREE.RepeatWrapping;
                texture.wrapT = THREE.RepeatWrapping;
                texture.repeat.set(0.3, 0.3)
                texture.center.set(0.5, 0.5)
                texture.rotation = Math.PI / 2 // for the rotation of the color
                texture.colorSpace = THREE.SRGBColorSpace
                texture.anisotropy = 16
                
                if (child.material) {
                  child.material.map          = texture
                  child.material.color.setHex(0xffffff)
                  child.material.roughness    = 2.85
                  child.material.metalness    = 0.05
                  child.material.envMapIntensity = 0.62
                  child.material.needsUpdate  = true
                }
              })
            }
          }
        }

        if (child.visible && child.parent && child.parent.name !== 'Scene') {
          child.parent.visible = true
        }
        return
      }

      child.visible = false
    })
  }, [designId, colorUrl, frameColorUrl, isCenter])

  if (!clonedScene.current) return null
  return <primitive object={clonedScene.current} />
}

function ShowroomDoor({ designId, colorUrl, frameColorUrl, isCenter, onClick }) {
  return (
    <group onClick={onClick} style={{ cursor: 'pointer' }}>
      <Suspense fallback={null}>
        <ShowroomDoorModel
          designId={designId}
          colorUrl={colorUrl}
          frameColorUrl={frameColorUrl}
          isCenter={isCenter}
        />
      </Suspense>
    </group>
  )
}

export default ShowroomDoor