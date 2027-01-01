// Prepares one part of the door model: how the wood photo lies on it, and its shading.
import { unweldPrimitive, weldPrimitive } from '@gltf-transform/functions'

// Outside measures of the door frame in the model, in centimeters
const LEFT = -0.39, RIGHT = 95.21, TOP = 212.3, FRONT = -6.59
const WIDTH = RIGHT - LEFT

// One photo covers the whole door, with the grain running up and down.
// 0, 0 is the lower left corner of the photo and 1, 1 the upper right one.
// Adding the depth (z) gives the sides of a groove their own strip of the photo.
function photoPosition(x, y, z, lyingBoard) {
  const across = (lyingBoard ? TOP - y : x - LEFT) + z - FRONT
  const along = lyingBoard ? x - LEFT : y
  return [across / WIDTH, along / TOP]
}

// Faces that meet at less than 30 degrees look rounded, all others keep a sharp edge.
function smoothNormals(positions) {
  const faces = []
  const corners = new Map()
  for (let i = 0; i < positions.length; i += 9) {
    const [ax, ay, az, bx, by, bz, cx, cy, cz] = positions.subarray(i, i + 9)
    const [ux, uy, uz, vx, vy, vz] = [bx - ax, by - ay, bz - az, cx - ax, cy - ay, cz - az]
    const normal = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx] // as long as the face is large
    faces.push({ normal, length: Math.hypot(...normal) })
  }
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
  const key = (v) => positions.slice(v * 3, v * 3 + 3).map((n) => Math.round(n * 1000)).join()
  for (let v = 0; v < positions.length / 3; v++) {
    if (!corners.has(key(v))) corners.set(key(v), [])
    corners.get(key(v)).push(faces[Math.floor(v / 3)])
  }
  const normals = new Float32Array(positions.length)
  for (let v = 0; v < positions.length / 3; v++) {
    const own = faces[Math.floor(v / 3)]
    const sum = [0, 0, 0]
    for (const face of corners.get(key(v))) {
      if (dot(face.normal, own.normal) < Math.cos(Math.PI / 6) * face.length * own.length) continue
      face.normal.forEach((n, i) => { sum[i] += n })
    }
    const length = Math.hypot(...sum) || 1
    sum.forEach((n, i) => { normals[v * 3 + i] = n / length })
  }
  return normals
}

// Returns the part as plain lists, three corners per triangle, for drawing the catalog pictures.
export function prepareShape(node) {
  const [part] = node.getMesh().listPrimitives()
  unweldPrimitive(part)
  const positions = part.getAttribute('POSITION').getArray()
  if (node.getName() === 'd_6') part.getAttribute('NORMAL').setArray(smoothNormals(positions)) // wrong in the original

  const photo = new Float32Array(positions.length / 3 * 2)
  for (let i = 0; i < positions.length; i += 9) {
    // The frame is cut at 45 degrees in the top corners. The board above the door lies on its side.
    const x = (positions[i] + positions[i + 3] + positions[i + 6]) / 3
    const y = (positions[i + 1] + positions[i + 4] + positions[i + 7]) / 3
    const lyingBoard = node.getName().startsWith('frame') && TOP - y < Math.min(x - LEFT, RIGHT - x)
    for (let v = 0; v < 3; v++) {
      photo.set(photoPosition(...positions.subarray(i + v * 3, i + v * 3 + 3), lyingBoard), i / 3 * 2 + v * 2)
    }
  }
  part.getAttribute('TEXCOORD_0').setArray(photo)
  const shape = { positions: positions.slice(), normals: part.getAttribute('NORMAL').getArray().slice(), photo }
  weldPrimitive(part)
  return shape
}
