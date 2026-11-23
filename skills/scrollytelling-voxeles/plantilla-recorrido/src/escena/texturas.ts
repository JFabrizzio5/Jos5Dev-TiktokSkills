/**
 * Atlas de 8×8 casillas de 16×16 px pintado en código (ruido con semilla + formas simples).
 *
 * El aspecto "de bloques" sale de dos cosas: texturas de 16 px y filtrado NearestFilter sin
 * mipmaps, así cada texel se ve como un píxel cuadrado y nítido a cualquier distancia.
 * Para usar PNG propios: dibuja la imagen con drawImage sobre la casilla en `lienzoAtlas()`
 * (cuidando `imageSmoothingEnabled = false`) y deja el pintor como respaldo.
 */
import * as THREE from 'three'
import { rng } from './rng'

/** 8×8 = 64 casillas. Si se acaban, sube FILAS a 16 (128 casillas): uvDe y el canvas se ajustan solos. */
export const COLS = 8
export const FILAS = 8
const PX = 16

export const T = {
  PASTO_ARRIBA: 0, PASTO_LADO: 1, TIERRA: 2, PIEDRA: 3, TRONCO_LADO: 4, TRONCO_ARRIBA: 5, HOJAS: 6, TABLAS: 7,
  ROCA: 8, ARENA: 9, AGUA: 10, DIAMANTE: 11, ORO: 12, LAVA: 13, LAMPARA: 14, CARBON: 15,
  OBSIDIANA: 16, FLOR_ROJA: 17, FLOR_AMARILLA: 18, PASTO_ALTO: 19, PIZARRA: 20, GRAVA: 21,
} as const

type RGBA = [number, number, number, number]
/** Devuelve el color del píxel (x, y) de la casilla, o null para transparente. `r` es aleatorio con semilla. */
type Pintor = (x: number, y: number, r: () => number) => RGBA | null
type C3 = [number, number, number]

const lim = (v: number) => Math.max(0, Math.min(255, Math.round(v)))
const var3 = (c: C3, r: () => number, a: number): RGBA => {
  const d = (r() - 0.5) * 2 * a
  return [lim(c[0] + d), lim(c[1] + d), lim(c[2] + d), 255]
}

/** Manchas de mineral sobre una base. */
function mineral(color: C3, borde: C3, semilla: number, base: C3 = [125, 125, 125]): Pintor {
  const r0 = rng(semilla)
  const puntos: [number, number][] = []
  for (let i = 0; i < 5; i++) puntos.push([2 + Math.floor(r0() * 12), 2 + Math.floor(r0() * 12)])
  return (x, y, r) => {
    let mejor = 99
    for (const [px, py] of puntos) mejor = Math.min(mejor, Math.abs(px - x) + Math.abs(py - y) * 1.2)
    if (mejor < 1.3) return var3(color, r, 18)
    if (mejor < 2.2) return var3(borde, r, 10)
    return var3(base, r, 14)
  }
}

/** Celdas tipo empedrado (Voronoi que se repite en los bordes): piedras con contorno oscuro. */
function empedrado(semilla: number, tono: (t: number) => C3, contorno: C3): Pintor {
  const r0 = rng(semilla)
  const pts: [number, number, number][] = []
  for (let i = 0; i < 9; i++) pts.push([r0() * 16, r0() * 16, r0()])
  return (x, y, r) => {
    let a = 99, b = 99, t = 0
    for (const [px, py, tt] of pts) {
      for (const [ox, oy] of [[0, 0], [16, 0], [-16, 0], [0, 16], [0, -16]]) {
        const d = Math.hypot(px + ox - x, py + oy - y)
        if (d < a) { b = a; a = d; t = tt } else if (d < b) b = d
      }
    }
    if (b - a < 1.1) return var3(contorno, r, 8)
    return var3(tono(t), r, 10)
  }
}

const pintores: Record<number, Pintor> = {
  [T.PASTO_ARRIBA]: (_x, _y, r) => (r() < 0.12 ? var3([70, 128, 38], r, 8) : var3([96, 160, 54], r, 16)),
  [T.PASTO_LADO]: (x, y, r) => {
    const corte = 3 + ((x * 7) % 3 === 0 ? 1 : 0) + ((x * 5) % 4 === 1 ? 1 : 0)
    if (y < corte) return var3([96, 160, 54], r, 16)
    return r() < 0.1 ? var3([105, 74, 50], r, 8) : var3([134, 96, 67], r, 14)
  },
  [T.TIERRA]: (_x, _y, r) => (r() < 0.12 ? var3([104, 72, 48], r, 8) : var3([134, 96, 67], r, 14)),
  [T.PIEDRA]: (_x, y, r) => var3(r() < 0.15 ? [105, 105, 105] : y % 5 === 0 && r() < 0.4 ? [140, 140, 140] : [125, 125, 125], r, 12),
  [T.TRONCO_LADO]: (x, _y, r) => var3(x % 4 === 0 || (x % 4 === 2 && r() < 0.5) ? [74, 58, 36] : [108, 84, 52], r, 10),
  [T.TRONCO_ARRIBA]: (x, y, r) => {
    const d = Math.max(Math.abs(x - 7.5), Math.abs(y - 7.5))
    if (d > 6.5) return var3([94, 72, 44], r, 8)
    return var3(Math.floor(d) % 2 === 0 ? [176, 140, 88] : [150, 118, 72], r, 8)
  },
  [T.HOJAS]: (_x, _y, r) => {
    const v = r()
    if (v < 0.22) return var3([34, 82, 26], r, 8)
    if (v < 0.3) return var3([96, 168, 64], r, 10)
    return var3([58, 124, 40], r, 14)
  },
  [T.TABLAS]: (x, y, r) => {
    const tabla = Math.floor(y / 4)
    if (y % 4 === 3) return var3([96, 72, 42], r, 6)
    if ((x + tabla * 5) % 16 === 0) return var3([110, 84, 50], r, 6)
    return var3([164, 130, 80], r, 10)
  },
  [T.ROCA]: empedrado(77, (t) => [100 + t * 50, 100 + t * 50, 100 + t * 50], [62, 62, 62]),
  [T.ARENA]: (_x, _y, r) => var3(r() < 0.1 ? [200, 186, 140] : [222, 210, 164], r, 10),
  [T.AGUA]: (x, y, r) => {
    const c = var3((x + y * 2) % 7 === 0 ? [92, 150, 240] : [52, 104, 222], r, 8)
    c[3] = 190
    return c
  },
  [T.DIAMANTE]: mineral([96, 236, 230], [30, 140, 150], 11),
  [T.ORO]: mineral([252, 228, 70], [190, 140, 20], 12),
  [T.LAVA]: (x, y, r) => {
    const v = Math.sin(x * 0.9 + y * 0.4) + Math.sin(y * 0.8 - x * 0.3) + r() * 0.8
    if (v > 1.1) return var3([255, 214, 70], r, 10)
    if (v > 0) return var3([248, 140, 20], r, 12)
    return var3([206, 80, 10], r, 12)
  },
  [T.LAMPARA]: (_x, _y, r) => {
    const v = r()
    if (v < 0.18) return var3([170, 120, 60], r, 10)
    if (v < 0.45) return var3([255, 236, 170], r, 8)
    return var3([246, 196, 110], r, 12)
  },
  [T.CARBON]: mineral([28, 28, 28], [70, 70, 70], 13),
  [T.OBSIDIANA]: (_x, _y, r) => (r() < 0.14 ? var3([84, 46, 132], r, 14) : var3([22, 16, 36], r, 8)),
  [T.FLOR_ROJA]: (x, y, r) => {
    if (y >= 3 && y <= 6 && x >= 6 && x <= 9) return var3([224, 36, 40], r, 16)
    if (y > 6 && x === 7) return var3([60, 130, 40], r, 10)
    return null
  },
  [T.FLOR_AMARILLA]: (x, y, r) => {
    if (y >= 4 && y <= 6 && x >= 6 && x <= 9) return var3([250, 220, 50], r, 12)
    if (y > 6 && x === 7) return var3([60, 130, 40], r, 10)
    return null
  },
  [T.PASTO_ALTO]: (x, y, r) => {
    const alto = [9, 4, 12, 6, 2, 10, 7, 3, 11, 5, 8, 2, 9, 6, 12, 7][x]
    if (y < alto || (x % 2 === 1 && y < alto + 3)) return null
    return var3([84, 146, 48], r, 18)
  },
  [T.PIZARRA]: (_x, y, r) => var3(y % 4 === 0 && r() < 0.6 ? [54, 54, 62] : [76, 76, 86], r, 8),
  [T.GRAVA]: empedrado(91, (t) => [110 + t * 40, 104 + t * 36, 100 + t * 34], [70, 66, 64]),
}

let atlas: THREE.CanvasTexture | null = null
let lienzo: HTMLCanvasElement | null = null

export function lienzoAtlas(): HTMLCanvasElement {
  if (lienzo) return lienzo
  const c = document.createElement('canvas')
  c.width = COLS * PX
  c.height = FILAS * PX
  const ctx = c.getContext('2d')!
  const img = ctx.createImageData(c.width, c.height)
  for (const [k, pintor] of Object.entries(pintores)) {
    const i = Number(k)
    const ox = (i % COLS) * PX, oy = Math.floor(i / COLS) * PX
    const r = rng(1000 + i * 31)
    for (let y = 0; y < PX; y++) {
      for (let x = 0; x < PX; x++) {
        const col = pintor(x, y, r)
        if (!col) continue
        const p = ((oy + y) * c.width + ox + x) * 4
        img.data[p] = col[0]; img.data[p + 1] = col[1]; img.data[p + 2] = col[2]; img.data[p + 3] = col[3]
      }
    }
  }
  ctx.putImageData(img, 0, 0)
  lienzo = c
  return c
}

/** El atlas como textura: NearestFilter y sin mipmaps (pixel art nítido). */
export function crearAtlas(): THREE.CanvasTexture {
  if (atlas) return atlas
  atlas = new THREE.CanvasTexture(lienzoAtlas())
  atlas.magFilter = THREE.NearestFilter
  atlas.minFilter = THREE.NearestFilter
  atlas.generateMipmaps = false
  atlas.colorSpace = THREE.SRGBColorSpace
  return atlas
}

/** Rectángulo UV de una casilla (con un margen mínimo para que no se cuele la vecina). */
export function uvDe(casilla: number): [number, number, number, number] {
  const m = 0.02
  const cx = casilla % COLS, cy = Math.floor(casilla / COLS)
  const u0 = (cx + m) / COLS, u1 = (cx + 1 - m) / COLS
  const v1 = 1 - (cy + m) / FILAS, v0 = 1 - (cy + 1 - m) / FILAS
  return [u0, v0, u1, v1]
}
