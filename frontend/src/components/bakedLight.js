// The light in the room was calculated once in Blender (tools/room) and saved in pictures.
// So nothing here is a lamp: the materials only show that light, plus reflections of the room.
import * as THREE from 'three'
import { useTexture } from '@react-three/drei'
import { roomPictureUrl, STRENGTH } from '../webAssets'

// Shows colors as they are, so a white door is white and a dark door is dark. Only very
// bright places get softer. This is the "Neutral" curve of the Khronos group, made for products,
// with half of its contrast in the shadows, because that made dark wood too orange.
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
  'vec3 CustomToneMapping( vec3 color ) { return color; }',
  `vec3 CustomToneMapping( vec3 color ) {
    color *= toneMappingExposure;
    float low = min( color.r, min( color.g, color.b ) );
    color -= low < 0.04 ? low - 12.5 * low * low : 0.02;
    float peak = max( color.r, max( color.g, color.b ) );
    if ( peak < 0.78 ) return color;
    float soft = 1.0 - 0.0484 / ( peak - 0.56 );
    color *= soft / peak;
    return mix( vec3( soft ), color, 1.0 / ( 0.15 * ( peak - soft ) + 1.0 ) );
  }`,
)
export const TONE = { toneMapping: THREE.CustomToneMapping, toneMappingExposure: 1.6 }

// A picture of light on something: which set of positions it uses, and how strong it is
export function lightOn(texture, strength, channel = 1) {
  texture.channel = channel
  texture.colorSpace = THREE.SRGBColorSpace
  texture.flipY = false
  return { lightMap: texture, lightMapIntensity: Math.PI * strength }
}

// The room as shiny surfaces reflect it
export function useReflections() {
  const around = useTexture(roomPictureUrl('around'))
  around.mapping = THREE.EquirectangularReflectionMapping
  around.colorSpace = THREE.SRGBColorSpace
  return { envMap: around, envMapIntensity: STRENGTH.around }
}

// three.js would add the light of the reflections to the saved light, which already has it.
// The second change makes the reflections sit at the right place inside the room.
const number = (value) => value.toFixed(4)
export function reflectOnly(shader) {
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <envmap_physical_pars_fragment>', THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
      'vec4 envMapColor = textureCubeUV( envMap, reflectVec, roughness );',
      `vec3 here = cameraPosition - inverseTransformDirection( vViewPosition, viewMatrix );
       vec3 wall = max( ( vec3( ${ROOM.max.map(number)} ) - here ) / reflectVec, ( vec3( ${ROOM.min.map(number)} ) - here ) / reflectVec );
       reflectVec = here + reflectVec * max( 0.0, min( wall.x, min( wall.y, wall.z ) ) ) - vec3( 0.0, 1.2, 0.6 );
       vec4 envMapColor = textureCubeUV( envMap, normalize( reflectVec ), roughness );`,
    ))
    .replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps.replace(
      'iblIrradiance += getIBLIrradiance( geometryNormal );', '',
    ))
}

// The inside of the hallway in meters. The middle of the door is x = 0, and z points to the visitor.
export const ROOM = { min: [-2.6, 0, -0.081], max: [2.9, 2.7, 3.6] }
