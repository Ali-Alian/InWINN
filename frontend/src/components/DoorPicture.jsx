import { doorLightUrl, isPlainColor, photoUrl } from '../webAssets'
import './DoorPicture.css'

// The 3D view uses the same photos, and the browser lets it do so only if they were loaded with crossOrigin.
// So never show them as a CSS background.
function Paint({ part, color }) {
  if (isPlainColor(color)) return <div className={part} style={{ backgroundColor: color }} />
  return <img className={part} src={photoUrl(color)} alt="" crossOrigin="anonymous" />
}

// A small picture of a door in its own colors, without 3D: the two colors, with the light of the hallway on top
function DoorPicture({ request }) {
  const design = request.door_design_id || 1
  return (
    <div className={`door-picture ${design === 17 ? 'black-handle' : ''}`} aria-hidden="true">
      <Paint part="door-frame" color={request.frame_color_url} />
      <Paint part="door-leaf" color={request.door_color_url} />
      <img className="door-light" src={doorLightUrl(design)} alt="" crossOrigin="anonymous" />
      <i />
    </div>
  )
}

export default DoorPicture
