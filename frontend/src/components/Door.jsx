import { useMemo, useEffect, Suspense } from 'react'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'

// --- CONFIGURATION ---
const DESIGN_MAP = {
  1: 'design_flat',
  2: 'design_3panel',
  3: 'design_modern',
  5: 'design_flat',
  6: 'design_3panel'
}
const DEFAULT_MESH = 'design_flat'

function DoorModel({ project }) {
  // Use door_v3.gltf
  const modelUrl = "http://localhost:8000/Design/door_v3.gltf?v=FINAL_V3";
  const { scene } = useGLTF(modelUrl) 

  const doorScene = useMemo(() => {
    if (!scene) return null
    return scene.clone(true)
  }, [scene])

  // Scale logic
  useEffect(() => {
    if (doorScene && project) {
      const scaleX = project.door_width / 0.9
      const scaleY = project.door_height / 2.1
      doorScene.scale.set(scaleX, scaleY, 1)
    }
  }, [doorScene, project])

  // --- LOGIC LOOP ---
  useEffect(() => {
    if (!doorScene || !project) return;

    const targetName = (DESIGN_MAP[project.door_design_id] || DEFAULT_MESH).toLowerCase();
    const isModern = targetName.includes('design_modern');
    
    // -----------------------------------------------------------------
    // 1. SAVE ORIGINAL STATE (Run once to remember the factory look)
    // -----------------------------------------------------------------
    doorScene.traverse((child) => {
        if (child.isMesh) {
            const materials = Array.isArray(child.material) ? child.material : [child.material];
            materials.forEach(mat => {
                if (!mat.userData.hasSavedOriginal) {
                    mat.userData.originalMap = mat.map; 
                    mat.userData.originalColor = mat.color.clone(); 
                    mat.userData.originalRoughness = mat.roughness;
                    mat.userData.originalMetalness = mat.metalness;
                    mat.userData.hasSavedOriginal = true;
                }
            });
        }
    });

    // 2. TEXTURE LOADER
    const textureLoader = new THREE.TextureLoader();
    textureLoader.setCrossOrigin('anonymous');

    // 3. MASTER MATERIAL FUNCTION
    const loadAndApply = (objectToPaint, rawUrl) => {
        if (!rawUrl) return;
        
        // --- MODE A: RESET ---
        if (rawUrl === 'original') {
            applyMaterialSettings(objectToPaint, null, 'original');
            return;
        }

        // --- MODE B: TINT (Hex Color) ---
        // Example: "#8B4513"
        if (rawUrl.startsWith('#')) {
             applyMaterialSettings(objectToPaint, null, 'tint', rawUrl);
             return;
        }

        // --- MODE C: NEW TEXTURE (Image URL) ---
        // Example: "Oak_Seamless.jpg"
        let finalUrl = rawUrl;
        if (!finalUrl.startsWith('http')) {
             if (finalUrl.startsWith('/')) finalUrl = finalUrl.substring(1);
             finalUrl = finalUrl.includes('Design') ? finalUrl : `Design/Colors/${finalUrl}`;
             finalUrl = `http://localhost:8000/${finalUrl}`;
        }
        finalUrl = `${finalUrl}?t=${Date.now()}`;

        textureLoader.load(finalUrl, (texture) => {
            texture.wrapS = THREE.RepeatWrapping;
            texture.wrapT = THREE.RepeatWrapping;
            texture.colorSpace = THREE.SRGBColorSpace;
            applyMaterialSettings(objectToPaint, texture, 'texture');
        });
    }

    // 4. HELPER TO APPLY CHANGES CLEANLY
    const applyMaterialSettings = (objectToPaint, texture, mode, colorValue = 0xffffff) => {
        objectToPaint.traverse((child) => {
            if (child.isMesh) {
                const materials = Array.isArray(child.material) ? child.material : [child.material];
                materials.forEach(mat => {
                    const mName = (mat.name || '').toLowerCase();
                    
                    // STRICT FILTER: Only touch wood parts
                    if (
                        (mName.includes('door') || mName.includes('wood') || mName.includes('frame')) &&
                        !mName.includes('hinge') && !mName.includes('handle') && 
                        !mName.includes('lock') && !mName.includes('metal')
                    ) {
                        
                        // RESTORE TEXTURE (For Tinting or Resetting)
                        if (mode === 'original' || mode === 'tint') {
                            if (mat.userData.hasSavedOriginal) {
                                mat.map = mat.userData.originalMap; // Use the perfect GLTF grain
                            }
                        }

                        // APPLY COLOR / MODE
                        if (mode === 'original') {
                            mat.color.setHex(0xffffff); // Pure White = Standard
                        } 
                        else if (mode === 'tint') {
                            // "Dye" the wood with this color
                            mat.color.set(colorValue); 
                        } 
                        else if (mode === 'texture') {
                            // Replace the wood skin entirely
                            mat.map = texture; 
                            mat.color.setHex(0xffffff);
                        }
                        
                        // Standardize Look (Matte, non-metal)
                        mat.roughness = 0.8;
                        mat.metalness = 0.0;
                        mat.needsUpdate = true;
                    }
                });
            }
        });
    }

    // 5. HARDWARE CONFIG
    const OLD_HARDWARE = ['handle_inner', 'handle_outer', 'bolt', 'inner_lock'];
    const NEW_HARDWARE = ['modern', 'hinge']; 

    // 6. SCENE TRAVERSAL
    doorScene.traverse((child) => {
      const name = (child.name || '').toLowerCase();

      // --- FRAME ---
      if (name.includes('frame')) {
          child.visible = true;
          if (child.isMesh && project.frame_color_url) loadAndApply(child, project.frame_color_url);
      }

      // --- MODERN DOOR ---
      else if (name.includes('design_modern') || name.includes('door2_door2')) {
          child.visible = isModern;
          if (child.isMesh && isModern && project.door_color_url) {
              loadAndApply(child, project.door_color_url);
          }
      }

      // --- OLD DOORS ---
      else if (name.includes('design_flat') || name.includes('design_3panel')) {
          if (name.includes(targetName)) {
              child.visible = true;
              if (child.isMesh && project.door_color_url) loadAndApply(child, project.door_color_url);
          } else {
              child.visible = false;
          }
      }

      // --- HARDWARE ---
      else if (OLD_HARDWARE.some(h => name.includes(h))) {
          child.visible = !isModern;
      }
      else if (NEW_HARDWARE.some(h => name.includes(h))) {
          child.visible = isModern;
      }
    });

  }, [doorScene, project?.door_color_url, project?.frame_color_url, project?.door_design_id])

  if (!doorScene) return null
  return <primitive object={doorScene} />
}

function Door({ position, project }) {
  return (
    <group position={position}>
      {/* Soft, neutral lighting for accurate colors */}
      <ambientLight intensity={1.0} />
      <directionalLight position={[5, 5, 5]} intensity={1.0} />
      <Suspense fallback={null}>
          <DoorModel project={project} />
      </Suspense>
    </group>
  )
}

export default Door