/**
 * Mundo de bloques con los modelos del juego (horneados por scripts/generar-aldea.py), luz y mallado.
 *
 * Cada celda guarda el índice de su estado de bloque. Cada estado trae sus cuadros ya calculados desde
 * los modelos oficiales (escaleras, cercas, vidrios, puertas, antorchas…): posición en el bloque, UV en
 * texeles, textura, cara contra la que se descarta y dirección para el sombreado.
 *
 * La luz funciona como en el juego: la del cielo baja por las columnas abiertas y se reparte perdiendo un
 * nivel por bloque (las hojas y el agua le quitan uno más); la de antorchas y faroles se reparte igual
 * desde cada fuente. Se hornea en los colores de los vértices: luz suave e interpolada en las caras que dan
 * al exterior del bloque (con oclusión ambiental) y la luz de la propia celda en las caras de adentro.
 */
import * as THREE from 'three'

/** Estado de bloque horneado (ver generar-aldea.py). */
export type Modelo = {
  n: string
  /** Cuadros: [dir, cull, 12 posiciones, 8 uv (texeles), textura, sombra]. dir/cull en el orden ORDEN. */
  q?: number[][]
  /** Cubo lleno y sin huecos: tapa las caras de sus vecinos y frena la luz. */
  o?: 1
  /** Luz que emite (0..15) y cuánto le quita a la que pasa. */
  l?: number
  a?: number
  /** Altura donde uno se para (0 = no se pisa: plantas, antorchas). */
  h?: number
  /** Translúcido (vidrio de color, en el juego también el vidrio de 26.x): va en la malla transparente. */
  tr?: 1
  liquido?: 'water' | 'lava'
  nivel?: number
  t?: number
  cultivo?: string
  edad?: number
  aire?: 1
}

/** Orden de las direcciones en los datos (el mismo de generar-aldea.py). */
export const ORDEN = ['down', 'up', 'north', 'south', 'west', 'east'] as const
const N: [number, number, number][] = [[0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]]
/** Sombreado del juego por cara: abajo 0.5, arriba 1, norte/sur 0.8, este/oeste 0.6. */
const SOMBRA = [0.5, 1, 0.8, 0.8, 0.6, 0.6]

export class Voxeles {
  readonly celdas: Uint16Array
  readonly opaco: Uint8Array
  constructor(readonly w: number, readonly h: number, readonly d: number, readonly modelos: Modelo[]) {
    this.celdas = new Uint16Array(w * h * d)
    this.opaco = new Uint8Array(modelos.length)
    modelos.forEach((m, k) => { this.opaco[k] = m.o ? 1 : 0 })
  }
  dentro(x: number, y: number, z: number) {
    return x >= 0 && y >= 0 && z >= 0 && x < this.w && y < this.h && z < this.d
  }
  i(x: number, y: number, z: number) {
    return (y * this.d + z) * this.w + x
  }
  get(x: number, y: number, z: number) {
    return this.dentro(x, y, z) ? this.celdas[this.i(x, y, z)] : 0
  }
  set(x: number, y: number, z: number, b: number) {
    if (this.dentro(x, y, z)) this.celdas[this.i(x, y, z)] = b
  }
  esOpaco(x: number, y: number, z: number) {
    return this.opaco[this.get(x, y, z)] === 1
  }
  modelo(x: number, y: number, z: number) {
    return this.modelos[this.get(x, y, z)]
  }
}

// ── Luz ───────────────────────────────────────────────────────────────────

export type Luz = { cielo: Uint8Array; bloque: Uint8Array }

function repartir(v: Voxeles, luz: Uint8Array, cola: number[]) {
  const { w, h, d } = v
  const capa = w * d
  for (let q = 0; q < cola.length; q++) {
    const i = cola[q]
    const l = luz[i]
    if (l <= 1) continue
    const x = i % w, z = Math.floor(i / w) % d, y = Math.floor(i / capa)
    const vecinos = [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, z > 0 ? i - w : -1, z < d - 1 ? i + w : -1, y > 0 ? i - capa : -1, y < h - 1 ? i + capa : -1]
    for (const j of vecinos) {
      if (j < 0) continue
      const m = v.celdas[j]
      if (v.opaco[m]) continue
      const nl = l - 1 - (v.modelos[m].a ?? 0)
      if (luz[j] < nl) {
        luz[j] = nl
        cola.push(j)
      }
    }
  }
}

export function iluminar(v: Voxeles): Luz {
  const n = v.w * v.h * v.d
  const bloque = new Uint8Array(n)
  const colaB: number[] = []
  for (let i = 0; i < n; i++) {
    const l = v.modelos[v.celdas[i]].l
    if (l) { bloque[i] = l; colaB.push(i) }
  }
  repartir(v, bloque, colaB)
  const cielo = new Uint8Array(n)
  const cola: number[] = []
  for (let z = 0; z < v.d; z++) {
    for (let x = 0; x < v.w; x++) {
      let l = 15
      for (let y = v.h - 1; y >= 0 && l > 0; y--) {
        const i = v.i(x, y, z)
        const m = v.celdas[i]
        if (v.opaco[m]) break
        l -= v.modelos[m].a ?? 0
        cielo[i] = l
        cola.push(i)
      }
    }
  }
  repartir(v, cielo, cola)
  return { cielo, bloque }
}

// ── Mallado ───────────────────────────────────────────────────────────────

/** Colores de la luz horneada: base (lo más oscuro), cielo (luz 15 del cielo) y cálido (antorchas). */
export type Ambiente = { ambiente: [number, number, number]; cielo: [number, number, number]; calido: [number, number, number] }
/** Atlas: cada textura (índice de la lista de aldea.json) → su rectángulo UV. */
export type UVs = (textura: number) => [number, number, number, number]

// Para cada dirección: ejes u y v de la cara y la esquina de origen (en el bloque).
const CARA: { u: [number, number, number]; v: [number, number, number]; o: [number, number, number] }[] = [
  { u: [1, 0, 0], v: [0, 0, 1], o: [0, 0, 0] }, // abajo
  { u: [1, 0, 0], v: [0, 0, -1], o: [0, 1, 1] }, // arriba
  { u: [-1, 0, 0], v: [0, 1, 0], o: [1, 0, 0] }, // norte
  { u: [1, 0, 0], v: [0, 1, 0], o: [0, 0, 1] }, // sur
  { u: [0, 0, 1], v: [0, 1, 0], o: [0, 0, 0] }, // oeste
  { u: [0, 0, -1], v: [0, 1, 0], o: [1, 0, 1] }, // este
]
const AO = [0.5, 0.66, 0.82, 1]
const curva = (l: number) => (l <= 0 ? 0 : Math.pow(0.8, 15 - l))

class Buffers {
  pos: number[] = []
  uv: number[] = []
  col: number[] = []
  idx: number[] = []
  quad(p: number[][], uv: number[][], col: number[][], voltear = false) {
    const base = this.pos.length / 3
    for (let k = 0; k < 4; k++) {
      this.pos.push(p[k][0], p[k][1], p[k][2])
      this.uv.push(uv[k][0], uv[k][1])
      this.col.push(col[k][0], col[k][1], col[k][2])
    }
    if (voltear) this.idx.push(base + 1, base + 2, base + 3, base + 1, base + 3, base)
    else this.idx.push(base, base + 1, base + 2, base, base + 2, base + 3)
  }
  geometria(): THREE.BufferGeometry | null {
    if (!this.idx.length) return null
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3))
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2))
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3))
    g.setIndex(this.pos.length / 3 > 65535 ? new THREE.Uint32BufferAttribute(this.idx, 1) : new THREE.Uint16BufferAttribute(this.idx, 1))
    g.computeBoundingSphere()
    return g
  }
}

export type Mallas = { normal: THREE.BufferGeometry | null; translucido: THREE.BufferGeometry | null; brillo: THREE.BufferGeometry | null }
export type Rect = { x0: number; x1: number; z0: number; z1: number }

/** Color horneado de un punto suelto (personajes, cultivos): la luz de la celda con la misma curva. */
export function colorEn(v: Voxeles, luz: Luz, amb: Ambiente, x: number, y: number, z: number, sombra = 1): [number, number, number] {
  const fx = Math.floor(x), fy = Math.floor(y), fz = Math.floor(z)
  const s = v.dentro(fx, fy, fz) ? luz.cielo[v.i(fx, fy, fz)] : 15
  const l = v.dentro(fx, fy, fz) ? luz.bloque[v.i(fx, fy, fz)] : 0
  return mezcla(amb, s, l, sombra)
}

function mezcla(amb: Ambiente, s: number, l: number, f: number): [number, number, number] {
  const cs = curva(s), cb = curva(l)
  return [0, 1, 2].map((k) => Math.min(1.15, f * (amb.ambiente[k] + amb.cielo[k] * cs + amb.calido[k] * cb))) as [number, number, number]
}

/**
 * Malla del trozo `r` del mundo. Descarta las caras tapadas por un cubo lleno vecino (cullface) y
 * hornea la luz. Los cultivos y el aire no se mallan aquí (los cultivos van en su malla aparte).
 */
export function mallar(v: Voxeles, luz: Luz, amb: Ambiente, uvs: UVs, r: Rect): Mallas {
  const normal = new Buffers(), translucido = new Buffers(), brillo = new Buffers()
  const cieloEn = (x: number, y: number, z: number) => (v.dentro(x, y, z) ? luz.cielo[v.i(x, y, z)] : y >= 0 ? 15 : 0)
  const bloqueEn = (x: number, y: number, z: number) => (v.dentro(x, y, z) ? luz.bloque[v.i(x, y, z)] : 0)

  /** Luz suave y AO de las cuatro esquinas de la cara `d` del bloque (x, y, z): [a][b] → color. */
  const esquinasDe = (x: number, y: number, z: number, d: number, sombra: number) => {
    const n = N[d], c = CARA[d]
    const fx = x + n[0], fy = y + n[1], fz = z + n[2]
    const res: number[][] = []
    for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
      const su = a ? 1 : -1, sv = b ? 1 : -1
      const celdas = [
        [fx, fy, fz],
        [fx + c.u[0] * su, fy + c.u[1] * su, fz + c.u[2] * su],
        [fx + c.v[0] * sv, fy + c.v[1] * sv, fz + c.v[2] * sv],
        [fx + c.u[0] * su + c.v[0] * sv, fy + c.u[1] * su + c.v[1] * sv, fz + c.u[2] * su + c.v[2] * sv],
      ]
      const op = celdas.map(([cx, cy, cz]) => v.esOpaco(cx, cy, cz))
      const nivel = op[1] && op[2] ? 0 : 3 - ((op[1] ? 1 : 0) + (op[2] ? 1 : 0) + (op[3] ? 1 : 0))
      let s = 0, l = 0, cuenta = 0
      celdas.forEach(([cx, cy, cz], j) => {
        if (j > 0 && (op[j] || (j === 3 && op[1] && op[2]))) return
        s += cieloEn(cx, cy, cz)
        l += bloqueEn(cx, cy, cz)
        cuenta++
      })
      res.push(mezcla(amb, s / cuenta, l / cuenta, sombra * AO[nivel]))
    }
    return res // orden: (0,0), (1,0), (0,1), (1,1)
  }

  for (let y = 0; y < v.h; y++) {
    for (let z = r.z0; z <= r.z1; z++) {
      for (let x = r.x0; x <= r.x1; x++) {
        const id = v.celdas[v.i(x, y, z)]
        if (!id) continue
        const m = v.modelos[id]
        if (m.aire || m.cultivo) continue
        if (m.liquido) {
          liquido(v, luz, amb, uvs, x, y, z, m, m.liquido === 'lava' ? brillo : translucido)
          continue
        }
        const destino = m.tr ? translucido : normal
        const propia = mezcla(amb, cieloEn(x, y, z), bloqueEn(x, y, z), 1)
        for (const q of m.q ?? []) {
          const d = q[0], cull = q[1]
          if (cull >= 0) {
            const n = N[cull]
            if (v.esOpaco(x + n[0], y + n[1], z + n[2])) continue
          }
          const sombra = q[23] ? SOMBRA[d] : 1
          const p: number[][] = [], uv: number[][] = [], col: number[][] = []
          const [u0, v0, u1, v1] = uvs(q[22])
          for (let k = 0; k < 4; k++) {
            p.push([x + q[2 + k * 3], y + q[3 + k * 3], z + q[4 + k * 3]])
            uv.push([u0 + (u1 - u0) * (q[14 + k * 2] / 16), v1 - (v1 - v0) * (q[15 + k * 2] / 16)])
          }
          // ¿La cara está en la orilla del bloque y mira hacia afuera? Entonces luz suave del vecino.
          const n = N[d], ej = n[0] ? 0 : n[1] ? 1 : 2, borde = n[ej] > 0 ? 1 : 0
          const enBorde = [0, 1, 2, 3].every((k) => Math.abs(q[2 + k * 3 + ej] - borde) < 1e-3)
          if (enBorde) {
            const esq = esquinasDe(x, y, z, d, sombra)
            const c = CARA[d]
            for (let k = 0; k < 4; k++) {
              const rel = [q[2 + k * 3] - c.o[0], q[3 + k * 3] - c.o[1], q[4 + k * 3] - c.o[2]]
              const a = THREE.MathUtils.clamp(rel[0] * c.u[0] + rel[1] * c.u[1] + rel[2] * c.u[2], 0, 1)
              const b = THREE.MathUtils.clamp(rel[0] * c.v[0] + rel[1] * c.v[1] + rel[2] * c.v[2], 0, 1)
              col.push([0, 1, 2].map((j) => (esq[0][j] * (1 - a) + esq[1][j] * a) * (1 - b) + (esq[2][j] * (1 - a) + esq[3][j] * a) * b))
            }
          } else {
            for (let k = 0; k < 4; k++) col.push(propia.map((c) => c * sombra))
          }
          const suma = col.map((k) => k[0] + k[1] + k[2])
          destino.quad(p, uv, col, Math.abs(suma[0] - suma[2]) > Math.abs(suma[1] - suma[3]))
        }
      }
    }
  }
  return { normal: normal.geometria(), translucido: translucido.geometria(), brillo: brillo.geometria() }
}

/** Agua y lava: caja con la cara de arriba a la altura del nivel; solo las caras que dan a algo que no es igual ni opaco. */
function liquido(v: Voxeles, luz: Luz, amb: Ambiente, uvs: UVs, x: number, y: number, z: number, m: Modelo, buf: Buffers) {
  const igual = (dx: number, dy: number, dz: number) => v.modelo(x + dx, y + dy, z + dz)?.liquido === m.liquido
  const nivel = m.nivel ?? 0
  const alto = igual(0, 1, 0) || nivel >= 8 ? 1 : (8 - Math.min(7, nivel)) / 9
  const [u0, v0, u1, v1] = uvs(m.t ?? 0)
  const c = m.liquido === 'lava' ? [1, 1, 1] : colorEn(v, luz, amb, x, y, z)
  for (let d = 0; d < 6; d++) {
    const n = N[d]
    if (igual(n[0], n[1], n[2]) || v.esOpaco(x + n[0], y + n[1], z + n[2])) continue
    const cara = CARA[d]
    const p: number[][] = []
    for (const [a, b] of [[0, 1], [0, 0], [1, 0], [1, 1]]) {
      const q = [cara.o[0] + cara.u[0] * a + cara.v[0] * b, cara.o[1] + cara.u[1] * a + cara.v[1] * b, cara.o[2] + cara.u[2] * a + cara.v[2] * b]
      p.push([x + q[0], y + q[1] * alto, z + q[2]])
    }
    const s = SOMBRA[d]
    const col = [0, 1, 2, 3].map(() => c.map((k) => k * (m.liquido === 'lava' ? 1 : s)))
    buf.quad(p, [[u0, v1], [u0, v0], [u1, v0], [u1, v1]], col)
  }
}
