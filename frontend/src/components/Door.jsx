import { useMemo, useEffect, Suspense } from 'react'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'

// Map design IDs (1-16) to mesh names in new_set.gltf
const DESIGN_MAP = {
  1: 'd_1',
  2: 'd_2',
  3: 'd_3',
  4: 'd_4',
  5: 'd_5',
  6: 'd_6',
  7: 'd_7',
  8: 'd_8',
  9: 'd_9',
  10: 'd_10',
  11: 'd_11',
  12: 'd_12',
  13: 'd_13',
  14: 'd_14',
  15: 'd_15',
  16: 'd_16'
}

function DoorModel({ project }) {
  // NEW GLTF FILE
  const modelUrl = "http://localhost:8000/design/new_set.gltf";
  const { scene } = useGLTF(modelUrl, true) 

  // Scaling
  // Scaling
  useEffect(() => {
    if (scene && project) {
      // 1. Define the conversion from Model Units (cm) to Scene Units (m)
      // Since your model is in cm (e.g. 90 wide), we need to scale it down by 0.01
      const UNIT_CONVERSION = 0.01;

      // 2. Calculate the dynamic scaling factors
      // We keep your logic: Target Size / Base Size
      let scaleX = project.door_width ? (project.door_width / 0.9) : 1;
      let scaleY = project.door_height ? (project.door_height / 2.1) : 1;

      // Safety checks
      if (scaleX < 0.1) scaleX = 1;
      if (scaleY < 0.1) scaleY = 1;

      // 3. Apply the scale COMBINED with the unit conversion
      // We also scale Z by UNIT_CONVERSION to ensure the door thickness isn't 5 meters thick
      scene.scale.set(
        scaleX * UNIT_CONVERSION, 
        scaleY * UNIT_CONVERSION, 
        UNIT_CONVERSION
      );
    }
  }, [scene, project])
  // Main rendering logic
  useEffect(() => {
    if (!scene || !project) return;

    const designId = parseInt(project.door_design_id) || 1;
    const targetDesign = DESIGN_MAP[designId] || 'd_1';
    
    console.log('🎨 Selected Design:', designId, '→', targetDesign);

    // Texture loader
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

    // Scene traversal
    scene.traverse((child) => {
      child.frustumCulled = false; 
      const name = (child.name || '').toLowerCase();

      // Skip root
      if (child.type === 'Scene' || name === 'scene') return;

      let isVisible = false;

      // RULE 1: Frames - always visible
      if (name.includes('frame')) {
          isVisible = true;
          if (child.isMesh && project.frame_color_url) {
              loadAndApply(child, project.frame_color_url);
          }
          console.log('  ✅ FRAME:', name, '-> VISIBLE');
      }
      
      // RULE 2: Hardware - always visible for ALL designs
      else if (name.includes('door_handel') || 
               name.includes('top_hinges') || 
               name.includes('center_hinges') || 
               name.includes('bottom_hinges')) {
          isVisible = true;
          console.log('  ✅ HARDWARE:', name, '-> VISIBLE');
      }
      
      // RULE 3: Door designs (d_1 through d_16)
      else if (name.startsWith('d_') && /^d_\d+$/.test(name)) {
          if (name === targetDesign) {
              isVisible = true;
              if (child.isMesh && project.door_color_url) {
                  loadAndApply(child, project.door_color_url);
              }
              console.log('  ✅ DOOR:', name, '-> VISIBLE (selected)');
          } else {
              isVisible = false;
              console.log('  ❌ DOOR:', name, '-> HIDDEN');
          }
      }
      
      // RULE 4: Everything else - hide
      else {
          isVisible = false;
      }

      // Apply visibility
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