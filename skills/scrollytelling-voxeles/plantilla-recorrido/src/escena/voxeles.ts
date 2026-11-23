/**
 * Bloques, luz y mallador de vóxeles.
 *
 * La luz funciona como en los juegos de bloques: la del cielo baja por las columnas abiertas y se
 * reparte perdiendo un nivel por bloque; la de lava, lámparas y antorchas se reparte igual desde
 * cada fuente (relleno por anchura). Se hornea en los colores de los vértices: luz suave (cada
 * esquina promedia sus vecinos), sombreado por cara y oclusión ambiental. Así una cueva queda
 * oscura salvo junto a la lava, y no hace falta ninguna luz de three.js (MeshBasicMaterial +
 * vertexColors).
 */
import * as THREE from 'three'
import { T, uvDe } from './texturas'

export const B = {
  AIRE: 0, PASTO: 1, TIERRA: 2, PIEDRA: 3, TRONCO: 4, HOJAS: 5, TABLAS: 6, ROCA: 7, ARENA: 8, AGUA: 9,
  DIAMANTE: 10, ORO: 11, LAVA: 12, LAMPARA: 13, CARBON: 14, OBSIDIANA: 15, FLOR_ROJA: 16, FLOR_AMARILLA: 17,
  PASTO_ALTO: 18, PIZARRA: 19, GRAVA: 20,
} as const

/**
 * `cruz`: planta en X (dos planos cruzados); sobre un bloque bajo baja con él.
 * `liquido`: semitransparente, no se tapa con su mismo tipo.
 * `rejilla`: cubo con huecos en la textura (vidrio, jaula, mesa con patas): se dibuja como cubo pero
 * no tapa las caras de sus vecinos ni frena la luz.
 */
type Tipo = 'cruz' | 'liquido' | 'rejilla'
/**
 * `brilla`: se ve encendido (sin sombra) y va en su propia malla. `luz`: nivel que emite (0..15).
 * `alto`: bloques más bajos que uno entero (p. ej. 13/16); los lados usan solo la parte baja de la
 * textura. Un bloque bajo no cuenta como opaco: sus vecinos dibujan la cara que da hacia él.
 */
type Def = { arriba: number; lado: number; abajo: number; tipo?: Tipo; brilla?: boolean; luz?: number; alto?: number }
const todo = (t: number, extra: Partial<Def> = {}): Def => ({ arriba: t, lado: t, abajo: t, ...extra })

export const DEFS: Record<number, Def> = {
  [B.PASTO]: { arriba: T.PASTO_ARRIBA, lado: T.PASTO_LADO, abajo: T.TIERRA },
  [B.TIERRA]: todo(T.TIERRA),
  [B.PIEDRA]: todo(T.PIEDRA),
  [B.TRONCO]: { arriba: T.TRONCO_ARRIBA, lado: T.TRONCO_LADO, abajo: T.TRONCO_ARRIBA },
  [B.HOJAS]: todo(T.HOJAS),
  [B.TABLAS]: todo(T.TABLAS),
  [B.ROCA]: todo(T.ROCA),
  [B.ARENA]: todo(T.ARENA),
  [B.AGUA]: todo(T.AGUA, { tipo: 'liquido' }),
  [B.DIAMANTE]: todo(T.DIAMANTE),
  [B.ORO]: todo(T.ORO),
  [B.LAVA]: todo(T.LAVA, { brilla: true, luz: 15 }),
  [B.LAMPARA]: todo(T.LAMPARA, { brilla: true, luz: 15 }),
  [B.CARBON]: todo(T.CARBON),
  [B.OBSIDIANA]: todo(T.OBSIDIANA),
  [B.FLOR_ROJA]: todo(T.FLOR_ROJA, { tipo: 'cruz' }),
  [B.FLOR_AMARILLA]: todo(T.FLOR_AMARILLA, { tipo: 'cruz' }),
  [B.PASTO_ALTO]: todo(T.PASTO_ALTO, { tipo: 'cruz' }),
  [B.PIZARRA]: todo(T.PIZARRA),
  [B.GRAVA]: todo(T.GRAVA),
}

/** Rejilla de bloques con origen en (0,0,0); el bloque x,y,z ocupa [x, x+1]. Fuera de rango es aire. */
export class Voxeles {
  readonly datos: Uint8Array
  constructor(readonly w: number, readonly h: number, readonly d: number) {
    this.datos = new Uint8Array(w * h * d)
  }
  dentro(x: number, y: number, z: number) {
    return x >= 0 && y >= 0 && z >= 0 && x < this.w && y < this.h && z < this.d
  }
  i(x: number, y: number, z: number) {
    return (y * this.d + z) * this.w + x
  }
  get(x: number, y: number, z: number) {
    return this.dentro(x, y, z) ? this.datos[this.i(x, y, z)] : 0
  }
  set(x: number, y: number, z: number, b: number) {
    if (this.dentro(x, y, z)) this.datos[this.i(x, y, z)] = b
  }
  /** Pone el bloque solo si ahí hay aire. */
  poner(x: number, y: number, z: number, b: number) {
    if (this.get(x, y, z) === 0) this.set(x, y, z, b)
  }
  /** Rellena una caja (límites incluidos). */
  caja(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, b: number) {
    for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) this.set(x, y, z, b)
  }
  /** Altura del bloque sólido más alto en (x,z) por debajo de `desde` (sin contar plantas ni agua), o -1. */
  techo(x: number, z: number, desde = this.h - 1) {
    for (let y = desde; y >= 0; y--) {
      const t = DEFS[this.get(x, y, z)]?.tipo
      if (this.get(x, y, z) && t !== 'cruz' && t !== 'liquido') return y
    }
    return -1
  }
}

/**
 * Opaco = cubo entero sin huecos: frena la luz y tapa la cara del vecino. Los ids caben en un byte
 * (hasta 255 bloques); el atlas trae 64 casillas (ver texturas.ts para crecerlo).
 */
const OPACO = new Uint8Array(256)
for (const [k, d] of Object.entries(DEFS)) OPACO[Number(k)] = d.tipo || (d.alto ?? 1) < 1 ? 0 : 1
export const opaco = (b: number) => OPACO[b] === 1

// ── Luz ───────────────────────────────────────────────────────────────────

export type Luz = { cielo: Uint8Array | null; bloque: Uint8Array }
export type Fuente = [number, number, number, number] // x, y, z, nivel

/** Relleno por anchura: cada celda de aire recibe la luz del vecino menos uno. */
function repartir(v: Voxeles, luz: Uint8Array, cola: number[]) {
  const { w, h, d } = v
  const capa = w * d
  for (let q = 0; q < cola.length; q++) {
    const i = cola[q]
    const l = luz[i]
    if (l <= 1) continue
    const x = i % w, z = Math.floor(i / w) % d, y = Math.floor(i / capa)
    const vecinos = [
      x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1,
      z > 0 ? i - w : -1, z < d - 1 ? i + w : -1,
      y > 0 ? i - capa : -1, y < h - 1 ? i + capa : -1,
    ]
    for (const j of vecinos) {
      if (j < 0 || OPACO[v.datos[j]]) continue
      if (luz[j] < l - 1) {
        luz[j] = l - 1
        cola.push(j)
      }
    }
  }
}

/** Calcula la luz de bloques (lava, lámparas, `fuentes`) y, si `cieloAbierto`, la del cielo. */
export function iluminar(v: Voxeles, cieloAbierto: boolean, fuentes: Fuente[] = []): Luz {
  const n = v.w * v.h * v.d
  const bloque = new Uint8Array(n)
  const colaB: number[] = []
  for (let i = 0; i < n; i++) {
    const l = DEFS[v.datos[i]]?.luz
    if (l) { bloque[i] = l; colaB.push(i) }
  }
  for (const [x, y, z, l] of fuentes) {
    if (!v.dentro(x, y, z)) continue
    const i = v.i(x, y, z)
    if (bloque[i] < l) { bloque[i] = l; colaB.push(i) }
  }
  repartir(v, bloque, colaB)

  let cielo: Uint8Array | null = null
  if (cieloAbierto) {
    cielo = new Uint8Array(n)
    const cola: number[] = []
    for (let z = 0; z < v.d; z++) {
      for (let x = 0; x < v.w; x++) {
        for (let y = v.h - 1; y >= 0; y--) {
          const i = v.i(x, y, z)
          if (OPACO[v.datos[i]]) break
          cielo[i] = 15
          cola.push(i)
        }
      }
    }
    repartir(v, cielo, cola)
  }
  return { cielo, bloque }
}

// ── Mallador ──────────────────────────────────────────────────────────────

/** Colores de la luz horneada: base (lo más oscuro), cielo (luz 15 del cielo) y cálido (luz 15 de lava/antorchas). */
export type Ambiente = { ambiente: [number, number, number]; cielo: [number, number, number]; calido: [number, number, number] }

// Cada cara: normal, ejes u y v (u × v = normal), origen de la esquina 0 y sombreado fijo por cara.
const CARAS = [
  { n: [1, 0, 0], u: [0, 0, -1], v: [0, 1, 0], o: [1, 0, 1], sombra: 0.8, lado: 'lado' },
  { n: [-1, 0, 0], u: [0, 0, 1], v: [0, 1, 0], o: [0, 0, 0], sombra: 0.8, lado: 'lado' },
  { n: [0, 1, 0], u: [1, 0, 0], v: [0, 0, -1], o: [0, 1, 1], sombra: 1.0, lado: 'arriba' },
  { n: [0, -1, 0], u: [1, 0, 0], v: [0, 0, 1], o: [0, 0, 0], sombra: 0.5, lado: 'abajo' },
  { n: [0, 0, 1], u: [1, 0, 0], v: [0, 1, 0], o: [0, 0, 1], sombra: 0.66, lado: 'lado' },
  { n: [0, 0, -1], u: [-1, 0, 0], v: [0, 1, 0], o: [1, 0, 0], sombra: 0.66, lado: 'lado' },
] as const
const ESQ = [[0, 0], [1, 0], [1, 1], [0, 1]] as const
/** Oclusión ambiental por esquina: 0 = rincón tapado por dos lados, 3 = libre. */
const AO = [0.5, 0.66, 0.82, 1]
/** Nivel de luz 0..15 → intensidad (cada nivel 20 % menos, como en los juegos de bloques). */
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

export type Mallas = { normal: THREE.BufferGeometry | null; brillo: THREE.BufferGeometry | null; agua: THREE.BufferGeometry | null }

/**
 * Malla de la rejilla en sus propias coordenadas. Solo emite las caras que dan a algo no opaco
 * (las demás nunca se ven) y hornea en cada vértice: luz suave + sombra por cara + AO.
 */
export function mallar(v: Voxeles, luz: Luz, amb: Ambiente): Mallas {
  const normal = new Buffers(), brillo = new Buffers(), agua = new Buffers()
  const fuera = luz.cielo ? 15 : 0
  const cieloEn = (x: number, y: number, z: number) => (v.dentro(x, y, z) ? (luz.cielo ? luz.cielo[v.i(x, y, z)] : 0) : fuera)
  const bloqueEn = (x: number, y: number, z: number) => (v.dentro(x, y, z) ? luz.bloque[v.i(x, y, z)] : 0)
  const color = (s: number, l: number, f: number): number[] => {
    const cs = curva(s), cb = curva(l)
    return [0, 1, 2].map((k) => Math.min(1.15, f * (amb.ambiente[k] + amb.cielo[k] * cs + amb.calido[k] * cb)))
  }

  for (let y = 0; y < v.h; y++) {
    for (let z = 0; z < v.d; z++) {
      for (let x = 0; x < v.w; x++) {
        const b = v.datos[v.i(x, y, z)]
        if (!b) continue
        const def = DEFS[b]
        if (!def) continue
        if (def.tipo === 'cruz') {
          const c = def.brilla ? [1, 1, 1] : color(cieloEn(x, y, z), bloqueEn(x, y, z), 0.92)
          // Sobre un bloque bajo (una mesa de 14/16) la planta baja con él en vez de flotar.
          const bajo = DEFS[v.get(x, y - 1, z)]?.alto ?? 1
          cruz(def.brilla ? brillo : normal, x, y + bajo - 1, z, def.lado, ((x * 7 + z * 13) % 5) / 10, c)
          continue
        }
        const destino = def.brilla ? brillo : def.tipo === 'liquido' ? agua : normal
        const alto = def.alto ?? 1
        for (const c of CARAS) {
          const fx = x + c.n[0], fy = y + c.n[1], fz = z + c.n[2]
          const vec = v.get(fx, fy, fz)
          // Un bloque bajo deja ver su cara de arriba aunque tenga algo encima.
          const tapada = opaco(vec) && !(alto < 1 && c.n[1] === 1)
          if (def.tipo === 'liquido' ? vec === b || opaco(vec) : tapada) continue
          const [u0, v0, u1, v1] = uvDe(def[c.lado])
          const p: number[][] = [], uv: number[][] = [], col: number[][] = []
          for (let k = 0; k < 4; k++) {
            const [a, bb] = ESQ[k]
            p.push([x + c.o[0] + c.u[0] * a + c.v[0] * bb, y + (c.o[1] + c.u[1] * a + c.v[1] * bb) * alto, z + c.o[2] + c.u[2] * a + c.v[2] * bb])
            uv.push([a ? u1 : u0, bb ? (c.n[1] === 0 ? v0 + (v1 - v0) * alto : v1) : v0])
            if (def.brilla) { col.push([0.82 + 0.18 * c.sombra, 0.82 + 0.18 * c.sombra, 0.82 + 0.18 * c.sombra]); continue }
            // Los tres vecinos de esta esquina en la capa de enfrente (más la celda de enfrente) dan la AO y la luz suave.
            const su = a ? 1 : -1, sv = bb ? 1 : -1
            const celdas = [
              [fx, fy, fz],
              [fx + c.u[0] * su, fy + c.u[1] * su, fz + c.u[2] * su],
              [fx + c.v[0] * sv, fy + c.v[1] * sv, fz + c.v[2] * sv],
              [fx + c.u[0] * su + c.v[0] * sv, fy + c.u[1] * su + c.v[1] * sv, fz + c.u[2] * su + c.v[2] * sv],
            ]
            const op = celdas.map(([cx, cy, cz]) => opaco(v.get(cx, cy, cz)))
            const nivel = op[1] && op[2] ? 0 : 3 - ((op[1] ? 1 : 0) + (op[2] ? 1 : 0) + (op[3] ? 1 : 0))
            let s = 0, l = 0, cuenta = 0
            celdas.forEach(([cx, cy, cz], j) => {
              if (j > 0 && (op[j] || (j === 3 && op[1] && op[2]))) return
              s += cieloEn(cx, cy, cz)
              l += bloqueEn(cx, cy, cz)
              cuenta++
            })
            col.push(color(s / cuenta, l / cuenta, c.sombra * AO[nivel]))
          }
          // La diagonal del cuadro une las esquinas más parecidas: así la AO no deja un triángulo marcado.
          const suma = col.map((k) => k[0] + k[1] + k[2])
          destino.quad(p, uv, col, Math.abs(suma[0] - suma[2]) > Math.abs(suma[1] - suma[3]))
        }
      }
    }
  }
  return { normal: normal.geometria(), brillo: brillo.geometria(), agua: agua.geometria() }
}

/** Planta en X (flores, pasto alto): dos planos cruzados, por ambos lados. */
function cruz(buf: Buffers, x: number, y: number, z: number, casilla: number, desfase: number, c: number[]) {
  const [u0, v0, u1, v1] = uvDe(casilla)
  const uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]
  const d = 0.12 + desfase * 0.2
  const cols = [c, c, c, c]
  const planos = [
    [[x + d, y, z + d], [x + 1 - d, y, z + 1 - d], [x + 1 - d, y + 1, z + 1 - d], [x + d, y + 1, z + d]],
    [[x + d, y, z + 1 - d], [x + 1 - d, y, z + d], [x + 1 - d, y + 1, z + d], [x + d, y + 1, z + 1 - d]],
  ]
  for (const p of planos) {
    buf.quad(p, uv, cols)
    buf.quad([p[1], p[0], p[3], p[2]], uv, cols)
  }
}
