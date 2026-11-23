/** Aleatorio con semilla (mulberry32): el mundo sale igual en cada carga. */
export function rng(semilla: number) {
  let a = semilla >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

/** Valor pseudoaleatorio fijo para una coordenada entera. */
function hash(x: number, y: number, z: number, s: number) {
  let h = (x * 374761393 + y * 668265263 + z * 2147483647 + s * 144665) | 0
  h = Math.imul(h ^ (h >>> 13), 1274126177)
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296
}

const suave = (t: number) => t * t * (3 - 2 * t)
const mezcla = (a: number, b: number, t: number) => a + (b - a) * t

/** Ruido de valor 2D (0..1). Suficiente para relieves de islas pequeñas. */
export function ruido2(x: number, y: number, s = 0) {
  const xi = Math.floor(x), yi = Math.floor(y)
  const xf = suave(x - xi), yf = suave(y - yi)
  const a = hash(xi, yi, 0, s), b = hash(xi + 1, yi, 0, s)
  const c = hash(xi, yi + 1, 0, s), d = hash(xi + 1, yi + 1, 0, s)
  return mezcla(mezcla(a, b, xf), mezcla(c, d, xf), yf)
}

/** Ruido de valor 3D (0..1), para cuevas. */
export function ruido3(x: number, y: number, z: number, s = 0) {
  const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z)
  const xf = suave(x - xi), yf = suave(y - yi), zf = suave(z - zi)
  const v = (dx: number, dy: number, dz: number) => hash(xi + dx, yi + dy, zi + dz, s)
  const x00 = mezcla(v(0, 0, 0), v(1, 0, 0), xf), x10 = mezcla(v(0, 1, 0), v(1, 1, 0), xf)
  const x01 = mezcla(v(0, 0, 1), v(1, 0, 1), xf), x11 = mezcla(v(0, 1, 1), v(1, 1, 1), xf)
  return mezcla(mezcla(x00, x10, yf), mezcla(x01, x11, yf), zf)
}

/** Ruido fractal 2D (varias octavas). */
export function fbm2(x: number, y: number, s = 0, oct = 3) {
  let v = 0, amp = 0.5, f = 1, tot = 0
  for (let i = 0; i < oct; i++) {
    v += ruido2(x * f, y * f, s + i * 17) * amp
    tot += amp
    amp *= 0.5
    f *= 2
  }
  return v / tot
}
