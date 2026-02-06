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
  // --- CORRECT FILE PATH ---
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

  // --- 3. MAIN LOGIC (NON-DESTRUCTIVE) ---
  useEffect(() => {
    if (!scene || !project) return;

    const safeID = parseInt(project.door_design_id) || 1;
    const targetKeyword = DESIGN_KEYWORDS[safeID] || 'flat';
    const isModern = (targetKeyword === 'modern');

    // --- TEXTURE LOADER ---
    const textureLoader = new THREE.TextureLoader();
    textureLoader.setCrossOrigin('anonymous');

    // Helper: Material Manager
    const applyToMat = (mat, tex, color, mode) => {
        // FORCE VISIBILITY
        mat.transparent = false;
        mat.opacity = 1.0;
        mat.side = THREE.DoubleSide; // Show both sides
        
        // Save Original
        if (!mat.userData.hasSavedOriginal) {
            mat.userData.originalMap = mat.map;
            mat.userData.originalColor = mat.color.clone();
            mat.userData.hasSavedOriginal = true;
        }

        if (mode === 'original') {
            mat.map = mat.userData.originalMap; 
            mat.color.copy(mat.userData.originalColor); 
            mat.needsUpdate = true;
        } 
        else if (mode === 'tint') {
            mat.map = mat.userData.originalMap;
            mat.color.set(color);
            mat.needsUpdate = true;
        } 
        else if (mode === 'texture') {
            mat.map = tex;
            mat.color.setHex(0xffffff); // White base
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

        // Texture Logic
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
            (err) => {
                console.error("Texture Failed:", finalUrl);
            }
        );
    }

    // --- SAFETY LOOP: RESET EVERYTHING TO VISIBLE FIRST ---
    scene.traverse((child) => {
        // 1. Force everything Visible by default
        child.visible = true; 
        child.frustumCulled = false; // Stop it from disappearing at angles
    });

    // --- FILTER LOOP: HIDE ONLY WHAT IS WRONG ---
    scene.traverse((child) => {
      const name = (child.name || '').toLowerCase();

      // Definition of Keywords
      const isDoor = name.includes('flat') || name.includes('3panel') || name.includes('modern');
      const isHardware = name.includes('hinge') || name.includes('handle') || name.includes('lock') || name.includes('bolt') || name.includes('key');

      // A. DOOR LOGIC
      if (isDoor) {
          // If this is a door, but NOT the one we want -> Hide it.
          if (!name.includes(targetKeyword)) {
              child.visible = false;
          } else {
              // It IS the door we want -> Apply Color
              if (child.isMesh && project.door_color_url) {
                  loadAndApply(child, project.door_color_url);
              }
          }
      }

      // B. HARDWARE LOGIC
      else if (isHardware) {
          const isModernHardware = name.includes('modern');
          // If Modern Door -> Hide Old Hardware
          if (isModern && !isModernHardware) child.visible = false;
          // If Classic Door -> Hide Modern Hardware
          if (!isModern && isModernHardware) child.visible = false;
      }

      // C. FRAME LOGIC (Always stays visible, just apply color)
      else if (name.includes('frame')) {
          if (child.isMesh && project.frame_color_url) {
              loadAndApply(child, project.frame_color_url);
          }
      }

      // D. EVERYTHING ELSE (Scene, Groups, Lights) -> DO NOT TOUCH.
      // This ensures the Root Node "Scene" stays visible.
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