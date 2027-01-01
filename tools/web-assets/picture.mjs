// Draws the catalog picture of a door, seen straight from the front.
import sharp from 'sharp'

const WIDTH = 240           // of the finished picture, in pixels
const DETAIL = 3            // drawn three times larger, then made smaller for smooth edges
const W = WIDTH * DETAIL
const SCALE = W / 95.6      // pixels per centimeter, the frame fills the picture
const H = Math.round(212.3 * SCALE)
const METAL = /hinges|handel|lock/
const BLACK = /^d\d+_(lines|handle)$/
const LIGHT = [-0.5, 0.66, 0.56] // from the upper left, in front of the door

const toLinear = (value) => (value / 255) ** 2.2
const toScreen = (value) => 255 * Math.min(1, value) ** (1 / 2.2)

// Average height of the surface around every pixel
function blur(source, radius) {
  let from = source
  for (const [step, line, count, lines] of [[1, W, W, H], [W, 1, H, W]]) {
    const to = new Float32Array(from.length)
    for (let l = 0; l < lines; l++) {
      const at = (i) => l * line + Math.max(0, Math.min(count - 1, i)) * step
      let sum = 0
      for (let i = -radius; i <= radius; i++) sum += from[at(i)]
      for (let i = 0; i < count; i++) {
        to[at(i)] = sum / (2 * radius + 1)
        sum += from[at(i + radius + 1)] - from[at(i - radius)]
      }
    }
    from = to
  }
  return from
}

export async function drawDoor(shapes, design, woodPhoto) {
  const wood = await sharp(woodPhoto).resize(512, 1024, { fit: 'cover' }).removeAlpha().raw().toBuffer()
  const height = new Float32Array(W * H).fill(-26)   // nothing there: a dark gap
  const color = new Float32Array(W * H * 3)

  // A design from a picture has its own frame and handle, such as d17_frame. The others share one.
  const own = Object.keys(shapes).filter((name) => name.startsWith(`${design.replace('_', '')}_`))
  const parts = [design, ...(own.length ? own : Object.keys(shapes).filter((name) => !/^d_?\d/.test(name)))]

  for (const [name, { positions, normals, photo }] of Object.entries(shapes)) {
    if (!parts.includes(name)) continue
    for (let t = 0; t < positions.length / 9; t++) {
      const corner = [0, 1, 2].map((v) => t * 9 + v * 3)
      const [x0, x1, x2] = corner.map((c) => (positions[c] + 0.39) * SCALE)
      const [y0, y1, y2] = corner.map((c) => H - positions[c + 1] * SCALE)
      const area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
      if (area >= 0) continue // seen from behind
      for (let y = Math.max(0, Math.floor(Math.min(y0, y1, y2))); y < Math.min(H, Math.max(y0, y1, y2)); y++) {
        for (let x = Math.max(0, Math.floor(Math.min(x0, x1, x2))); x < Math.min(W, Math.max(x0, x1, x2)); x++) {
          const b = ((x + 0.5 - x0) * (y2 - y0) - (y + 0.5 - y0) * (x2 - x0)) / area
          const c = ((x1 - x0) * (y + 0.5 - y0) - (y1 - y0) * (x + 0.5 - x0)) / area
          const a = 1 - b - c
          if (a < 0 || b < 0 || c < 0) continue
          const mix = (list, size, i) => a * list[t * size * 3 + i] + b * list[t * size * 3 + size + i] + c * list[t * size * 3 + size * 2 + i]
          const z = mix(positions, 3, 2)
          const pixel = y * W + x
          if (z <= height[pixel]) continue
          height[pixel] = z

          const normal = [mix(normals, 3, 0), mix(normals, 3, 1), mix(normals, 3, 2)]
          const length = Math.hypot(...normal)
          const facing = (direction) => Math.max(0, normal.reduce((sum, n, i) => sum + n * direction[i], 0) / length)
          let rgb
          if (BLACK.test(name)) {
            rgb = Array(3).fill(0.01 + 0.03 * facing(LIGHT))
          } else if (METAL.test(name)) {
            rgb = Array(3).fill(0.12 + 0.55 * facing(LIGHT) ** 2 + 0.9 * facing([-0.22, 0.29, 0.93]) ** 40)
          } else {
            const mirrored = (value, size) => Math.floor((1 - Math.abs(1 - Math.abs(value % 2))) * (size - 1))
            const spot = (mirrored(1 - mix(photo, 2, 1), 1024) * 512 + mirrored(mix(photo, 2, 0), 512)) * 3
            const light = 0.4 + 1.05 * facing(LIGHT)
            rgb = [0, 1, 2].map((i) => toLinear(wood[spot + i]) * light)
          }
          color.set(rgb, pixel * 3)
        }
      }
    }
  }

  // Places lower than their surroundings get less light: grooves, and the gap around the door
  const near = blur(height, Math.round(0.5 * SCALE)), far = blur(height, Math.round(2.5 * SCALE))
  const picture = Buffer.alloc(W * H * 3)
  for (let pixel = 0; pixel < W * H; pixel++) {
    const depth = Math.max(0, near[pixel] - height[pixel]) * 2.2 + Math.max(0, far[pixel] - height[pixel]) * 0.5
    for (let i = 0; i < 3; i++) picture[pixel * 3 + i] = toScreen(color[pixel * 3 + i] / (1 + depth))
  }
  return sharp(picture, { raw: { width: W, height: H, channels: 3 } }).resize(WIDTH).webp({ quality: 80 }).toBuffer()
}
