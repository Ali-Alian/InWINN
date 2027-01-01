// Makes the small files that the website loads, from the originals in backend/design.
// Run it again after changing a door or a wood photo. README.md shows the command.
//
// It writes
//   backend/design/web/          the door file and all pictures
//   frontend/src/webAssets.json  their names, for the website
import { createHash } from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { NodeIO } from '@gltf-transform/core'
import { KHRONOS_EXTENSIONS } from '@gltf-transform/extensions'
import { clearNodeTransform, draco, flatten, prune } from '@gltf-transform/functions'
import draco3d from 'draco3dgltf'
import sharp from 'sharp'
import { prepareShape } from './shape.mjs'
import { drawDoor } from './picture.mjs'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')
const design = path.join(root, 'backend/design')
const web = path.join(design, 'web')
fs.mkdirSync(web, { recursive: true })

const manifest = { doors: '', designs: {}, photos: {}, swatches: {}, floor: {} }
const saved = []

// The name contains a fingerprint of the content. A changed file gets a new name,
// so browsers can keep every file for a year and still see changes at once.
function save(name, bytes) {
  const { name: base, ext } = path.parse(name)
  const file = `${base}.${createHash('sha256').update(bytes).digest('hex').slice(0, 10)}${ext}`
  fs.writeFileSync(path.join(web, file), bytes)
  saved.push(file)
  console.log(`${(bytes.length / 1024).toFixed(0).padStart(5)} KB  ${file}`)
  return file
}

// Doors: shapes only. The website and drawDoor add the wood and the metal.
const io = new NodeIO().registerExtensions(KHRONOS_EXTENSIONS).registerDependencies({
  'draco3d.encoder': await draco3d.createEncoderModule(),
  'draco3d.decoder': await draco3d.createDecoderModule(),
})
const doors = await io.read(path.join(design, 'new_set.glb'))
doors.getRoot().listMaterials().forEach((material) => material.dispose())
await doors.transform(flatten())
const shapes = {}
for (const node of doors.getRoot().listNodes()) {
  if (!node.getMesh()) continue // a camera or a light, for example
  node.setMesh(node.getMesh().clone()) // Blender lets copies share one shape
  clearNodeTransform(node)
  shapes[node.getName()] = prepareShape(node)
}
await doors.transform(prune({ keepAttributes: true }), draco())
manifest.doors = save('doors.glb', Buffer.from(await io.writeBinary(doors)))

// Wood photos for doors and frames, and a small one of each for the color list
const colors = fs.readdirSync(path.join(design, 'colors'))
  .filter((file) => /\.(jpe?g|png)$/i.test(file) && !file.startsWith('Wood049_')) // those are the floor
for (const file of colors) {
  const { name } = path.parse(file)
  // The grain of Wood049 runs sideways in the photo
  const photo = sharp(path.join(design, 'colors', file)).rotate(name === 'Wood049' ? 90 : 0)
  manifest.photos[file] = save(`${name}.webp`, await photo.clone().resize(1024, 2048).webp({ quality: 75 }).toBuffer())
  manifest.swatches[file] = save(`${name}-swatch.webp`, await photo.clone().resize(160, 100).webp({ quality: 80 }).toBuffer())
}
// Shown where no color is chosen, and in the catalog
const plainWood = await sharp(path.join(design, 'Wood058_2K-JPG_Color.jpg')).resize(1024, 2048).webp({ quality: 75 }).toBuffer()
manifest.photos.default = save('default.webp', plainWood)

// Floor of the room
for (const [use, name] of Object.entries({ map: 'Color', normalMap: 'NormalGL', roughnessMap: 'Roughness' })) {
  manifest.floor[use] = save(`floor-${name}.webp`,
    await sharp(path.join(design, `colors/Wood049_2K-JPG_${name}.jpg`)).resize(1024).webp({ quality: 75 }).toBuffer())
}

// A picture of every design for the catalog
for (const name of Object.keys(shapes).filter((name) => /^d_\d+$/.test(name))) {
  const number = name.slice(2)
  manifest.designs[number] = save(`design-${number}.webp`, await drawDoor(shapes, name, plainWood))
}

fs.writeFileSync(path.join(root, 'frontend/src/webAssets.json'), JSON.stringify(manifest, null, 2) + '\n')
// Old files go last, so the website keeps working if something above fails
fs.readdirSync(web).filter((file) => !saved.includes(file)).forEach((file) => fs.rmSync(path.join(web, file)))
