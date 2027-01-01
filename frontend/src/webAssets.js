// Addresses of the door file and the pictures. webAssets.json is written by tools/web-assets.
import manifest from './webAssets.json'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const address = (file) => `${API_URL}/design/web/${file}`

export const DOORS_URL = address(manifest.doors)
export const TOTAL_DESIGNS = Object.keys(manifest.designs).length
export const designPictureUrl = (id) => address(manifest.designs[id])
export const FLOOR_URLS = Object.fromEntries(
  Object.entries(manifest.floor).map(([use, file]) => [use, address(file)]),
)

// A color is stored as the address of its original photo. A photo that the script
// has not made smaller yet, such as a new one, is used as it is.
const smallVersion = (files, url) => {
  const file = files[url.split('/').pop()]
  if (file) return address(file)
  return url.startsWith('http') ? url : API_URL + url
}
export const swatchUrl = (url) => smallVersion(manifest.swatches, url)
export const photoUrl = (url) =>
  !url || url === 'original' ? address(manifest.photos.default) : smallVersion(manifest.photos, url)
