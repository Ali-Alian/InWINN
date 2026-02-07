import { useMemo, useEffect, Suspense } from 'react'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'

// --- 1. CONFIGURATION ---
const DESIGN_KEYWORDS = {
  1: 'flat',       // Matches "design_flat"
  2: '3panel',     // Matches "design_3panel"
  3: 'modern',     // Matches "modern_design"
  5: 'flat',
  6: '3panel'
}

function DoorModel({ project }) {
  // --- FILE PATH ---
  const modelUrl = "http://localhost:8000/design/door_v3.gltf";
  const { scene } = useGLTF(modelUrl, true) 

  // --- 2. SCALING ---
  useEffect(() => {
    if (scene && project) {
      let scaleX = project.door_width ? (project.door_width / 0.9) : 1;
      let scaleY = project.door_height ? (project.door_height / 2.1) : 1;
      if (scaleX < 0.1) scaleX = 1;
      if (scaleY < 0.1) scaleY = 1;
      scene.scale.set(scaleX, scaleY, 1);
    }
  }, [scene, project])

  // --- 3. MAIN LOGIC ---
  useEffect(() => {
    if (!scene || !project) return;

    const safeID = parseInt(project.door_design_id) || 1;
    const targetKeyword = DESIGN_KEYWORDS[safeID] || 'flat';
    const isModern = (targetKeyword === 'modern');

    console.log('🎨 Selected Design:', targetKeyword, 'isModern?', isModern);

    // --- TEXTURE LOADER ---
    const textureLoader = new THREE.TextureLoader();
    textureLoader.setCrossOrigin('anonymous');

    const applyToMat = (mat, tex, color, mode) => {
        mat.transparent = false;
        mat.opacity = 1.0;
        mat.side = THREE.DoubleSide; 
        
        if (!mat.userData.hasSavedOriginal) {
            mat.userData.originalMap = mat.map;
            mat.userData.originalColor = mat.color.clone();
            mat.userData.hasSavedOriginal = true;
        }
        if (mode === 'original') {
            mat.map = mat.userData.originalMap; 
            mat.color.copy(mat.userData.originalColor); 
            mat.needsUpdate = true;
        } else if (mode === 'tint') {
            mat.map = mat.userData.originalMap;
            mat.color.set(color);
            mat.needsUpdate = true;
        } else if (mode === 'texture') {
            mat.map = tex;
            mat.color.setHex(0xffffff); 
            mat.needsUpdate = true;
        }
    }

    const loadAndApply = (objectToPaint, rawUrl) => {
        if (!rawUrl) return;
        let url = rawUrl.trim();

        if (url === 'original' || url === '') {
            if (objectToPaint.material) applyToMat(objectToPaint.material, null, null, 'original');
            return;
        }
        if (url.startsWith('#')) {
             if (objectToPaint.material) applyToMat(objectToPaint.material, null, url, 'tint');
             return;
        }

        if (url.startsWith('/')) url = url.substring(1);
        let parts = url.split('/');
        let filename = parts.pop(); 
        let folders = parts.join('/').toLowerCase(); 
        if (!folders.includes('colors')) folders = 'design/colors';
        else if (!folders.includes('design')) folders = 'design/' + folders;
        let finalUrl = `http://localhost:8000/${folders}/${filename}`;
        finalUrl = `${finalUrl}?t=${Date.now()}`;
        
        textureLoader.load(
            finalUrl, 
            (texture) => {
                texture.wrapS = THREE.RepeatWrapping;
                texture.wrapT = THREE.RepeatWrapping;
                texture.colorSpace = THREE.SRGBColorSpace;
                if (objectToPaint.material) applyToMat(objectToPaint.material, texture, null, 'texture');
            },
            undefined,
            (err) => { console.error("❌ Texture Failed:", finalUrl); }
        );
    }

    // --- MAIN TRAVERSAL ---
    scene.traverse((child) => {
      child.frustumCulled = false; 
      const name = (child.name || '').toLowerCase();

      // Skip root
      if (child.type === 'Scene' || name === 'scene') return;

      let isVisible = false;

      // --- FRAME: ALWAYS VISIBLE ---
      if (name.includes('frame')) {
          isVisible = true;
          if (child.isMesh && project.frame_color_url) {
              loadAndApply(child, project.frame_color_url);
          }
          console.log('  ✅ FRAME visible');
      }
      // --- MODERN MODE ---
      else if (isModern) {
          // Show ANYTHING with 'modern' OR 'door2' in the name
          if (name.includes('modern') || name.includes('door2')) {
              isVisible = true;
              // Apply texture only to modern_design
              if (name.includes('modern_design') && child.isMesh && project.door_color_url) {
                  loadAndApply(child, project.door_color_url);
              }
              console.log('  ✅', name, '-> VISIBLE (modern mode)');
          } else {
              isVisible = false;
              console.log('  ❌', name, '-> HIDDEN (modern mode)');
          }
      }
      // --- STANDARD MODE (Flat / 3-Panel) ---
      else {
          // EXPLICITLY HIDE modern parts AND door2
          if (name.includes('modern') || name.includes('door2')) {
              isVisible = false;
              console.log('  ❌', name, '-> HIDDEN (blocking modern)');
          }
          // Show traditional hardware
          else if (name.includes('handle_inner') || name.includes('handle_outer') || name.includes('bolt')) {
              isVisible = true;
              console.log('  ✅', name, '-> VISIBLE (hardware)');
          }
          // Show the selected door panel
          else if (name.includes(targetKeyword)) {
              isVisible = true;
              if (child.isMesh && project.door_color_url) {
                  loadAndApply(child, project.door_color_url);
              }
              console.log('  ✅', name, '-> VISIBLE (door panel)');
          }
          // Hide everything else
          else {
              isVisible = false;
              console.log('  ❌', name, '-> HIDDEN');
          }
      }

      // APPLY VISIBILITY
      child.visible = isVisible;

      // Force parent visible if child is visible
      if (isVisible && child.parent && child.parent.name !== 'Scene') {
          child.parent.visible = true;
      }
    });

  }, [scene, project?.door_color_url, project?.frame_color_url, project?.door_design_id])

  if (!scene) return null
  return <primitive object={scene} />
}

function Door({ position, project }) {
  return (
    <group position={position}>
      <ambientLight intensity={1.5} />
      <directionalLight position={[5, 5, 5]} intensity={1.5} />
      <directionalLight position={[-5, 5, 5]} intensity={1.0} />
      <Suspense fallback={null}>
          <DoorModel project={project} />
      </Suspense>
    </group>
  )
}

export default Door