/**
 * La aldea: la arma scripts/generar-aldea.py con las piezas oficiales del juego (pozo, calles, casas,
 * granjas, faroles) ensambladas como lo hace el juego, y los modelos reales de cada bloque. Aquí solo
 * se carga (public/mc/aldea.json) y se sacan los puntos que usa el guion.
 *
 * Coordenadas: x = este, z = sur, y = arriba; el bloque (x, y, z) ocupa [x, x+1]. El piso está en
 * y = G (se camina en y = G + 1).
 *
 * La escena (Steve sembrando, Alex, el creeper) se escribió en un marco propio: Alex en el origen
 * de ese marco mirando hacia +x (hacia el creeper). `M(x, y, z)` pasa de ese marco al mundo; así las
 * tomas de cámara no dependen de dónde quedó la granja en la aldea.
 */
import * as THREE from 'three'
import { type Ambiente, type Luz, type Modelo, Voxeles, colorEn } from './voxeles'
import { COLS, type Atlas } from './texturas'

export type DatosAldea = {
  version: string
  semilla: number
  mundo: { W: number; H: number; D: number; G: number }
  paleta: string[]
  modelos: Modelo[]
  texturas: string[]
  cultivos: Record<string, number[]>
  celdas: number[]
  marcas: {
    centro: number[]
    granja: { n: string; caja: number[]; giro: number }
    bosque: { x0: number; x1: number; z0: number; z1: number; zc: number }
    piezas: { n: string; caja: number[]; giro: number; calle: boolean }[]
    aldeanos: { tipo: string; pos: number[] }[]
  }
}

export const MUNDO = { W: 1, H: 1, D: 1, G: 10 }
/** Altura donde se para un personaje. */
export let PISO = 11

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z)

/** Puntos con nombre (se llenan en prepararPuntos con lo que trae la aldea). */
export const P = {
  pozo: V(0, 0, 0),
  alex: V(0, 0, 0),
  /** Hacia dónde apunta Alex (hacia el bosque) y su derecha. */
  adelante: V(1, 0, 0),
  derecha: V(0, 0, 1),
  creeperSale: V(0, 0, 0),
  creeperPara: V(0, 0, 0),
  /** Steve camina por el borde de troncos de la granja sembrando la fila de junto. */
  steveDesde: V(0, 0, 0),
  steveHasta: V(0, 0, 0),
  fila: [] as THREE.Vector3[],
}
/** Giro del marco de la escena respecto al mundo (radianes alrededor de y). */
export let GIRO = 0
/** Alex en el marco de la escena (donde se escribieron las tomas). */
const ORIGEN = V(49.5, 0, 55.5)

/** Del marco de la escena (Alex en ORIGEN mirando a +x) al mundo. */
export function M(x: number, y: number, z: number) {
  const dx = x - ORIGEN.x, dz = z - ORIGEN.z
  const c = Math.cos(GIRO), s = Math.sin(GIRO)
  return V(P.alex.x + dx * c + dz * s, y, P.alex.z - dx * s + dz * c)
}

export async function cargarAldea(): Promise<DatosAldea | null> {
  try {
    const r = await fetch('mc/aldea.json', { cache: 'no-cache' })
    return r.ok ? await r.json() : null
  } catch {
    return null
  }
}

export function armarMundo(d: DatosAldea): Voxeles {
  const { W, H, D, G } = d.mundo
  Object.assign(MUNDO, d.mundo)
  PISO = G + 1
  const v = new Voxeles(W, H, D, d.modelos)
  let k = 0
  for (let i = 0; i < d.celdas.length; i += 2) {
    v.celdas.fill(d.celdas[i + 1], k, k + d.celdas[i])
    k += d.celdas[i]
  }
  prepararPuntos(d, v)
  return v
}

/**
 * Puntos de la escena a partir de la granja que eligió el generador (la grande; el bosque queda al
 * oeste): Alex a 3.5 bloques de su borde oeste, el creeper sale del bosque a 24 y se para a 15, y Steve
 * siembra la fila de junto al borde norte caminando sobre los troncos de este a oeste.
 */
function prepararPuntos(d: DatosAldea, v: Voxeles) {
  const [x0, , z0, x1, , z1] = d.marcas.granja.caja
  const zc = Math.floor((z0 + z1) / 2) + 0.5
  const c = d.marcas.centro
  P.pozo.set((c[0] + c[3] + 1) / 2, PISO, (c[2] + c[5] + 1) / 2)
  P.adelante.set(-1, 0, 0)
  P.derecha.set(0, 0, -1)
  GIRO = Math.PI
  P.alex.set(x0 - 3.5, PISO, zc)
  P.creeperPara.copy(P.alex).addScaledVector(P.adelante, 15)
  P.creeperSale.copy(P.alex).addScaledVector(P.adelante, 24)
  P.steveDesde.set(x1 - 0.4, PISO, z0 + 0.5)
  P.steveHasta.set(x0 - 0.4, PISO, z0 + 0.5)
  P.fila = []
  for (let x = x1; x >= x0; x--) if (v.modelo(x, PISO, z0 + 1)?.cultivo) P.fila.push(V(x + 0.5, PISO, z0 + 1.5))
  if (!P.fila.length) console.warn('[aldea] la granja no tiene cultivos junto al borde norte: revisa la semilla')
}

// ── Cultivos ─────────────────────────────────────────────────────────────

/**
 * Trigo, zanahorias, papas y betabeles como malla aparte: forma de # (como el modelo "crop" del juego)
 * y un shader que elige la etapa según el tiempo de la película; así crecen y se siembran sin rehacer la
 * malla. Por planta: `aNace` (cuándo se siembra; muy negativo = ya estaba) y `aBase` (etapa inicial).
 * Las 8 etapas de cada cultivo están juntas en el atlas: la etapa se suma a la u.
 */
export function mallaCultivos(v: Voxeles, luz: Luz, amb: Ambiente, d: DatosAldea, atlas: Atlas, siembra: (x: number, z: number) => number) {
  const pos: number[] = [], uv: number[] = [], col: number[] = [], nace: number[] = [], base: number[] = [], idx: number[] = []
  for (let y = 0; y < v.h; y++) {
    for (let z = 0; z < v.d; z++) {
      for (let x = 0; x < v.w; x++) {
        const m = v.modelos[v.celdas[v.i(x, y, z)]]
        if (!m.cultivo) continue
        const sec = d.cultivos[m.cultivo]
        if (!sec) continue
        const [u0, v0, u1, v1] = atlas.uv(sec[0])
        const n = siembra(x, z)
        const b = n > -999 ? 0 : Math.min(3, m.edad ?? 0)
        const c = colorEn(v, luz, amb, x, y, z, 0.92)
        const y0 = y - 1 / 16, y1 = y0 + 1
        const planos = [
          [[x + 0.25, z], [x + 0.25, z + 1]], [[x + 0.75, z + 1], [x + 0.75, z]],
          [[x + 1, z + 0.25], [x, z + 0.25]], [[x, z + 0.75], [x + 1, z + 0.75]],
        ]
        for (const [[ax, az], [bx, bz]] of planos) {
          const k = pos.length / 3
          pos.push(ax, y0, az, bx, y0, bz, bx, y1, bz, ax, y1, az)
          uv.push(u0, v0, u1, v0, u1, v1, u0, v1)
          for (let q = 0; q < 4; q++) { col.push(...c); nace.push(n); base.push(b) }
          idx.push(k, k + 1, k + 2, k, k + 2, k + 3)
        }
      }
    }
  }
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3))
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2))
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3))
  g.setAttribute('aNace', new THREE.Float32BufferAttribute(nace, 1))
  g.setAttribute('aBase', new THREE.Float32BufferAttribute(base, 1))
  g.setIndex(idx)
  const u = { uT: { value: 0 }, uCreceIni: { value: 0 }, uCreceFin: { value: 1 } }
  const mat = new THREE.MeshBasicMaterial({ map: atlas.textura, vertexColors: true, alphaTest: 0.5, side: THREE.DoubleSide })
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u)
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute float aNace; attribute float aBase; uniform float uT; uniform float uCreceIni; uniform float uCreceFin; varying float vVivo;`)
      .replace('#include <uv_vertex>', `#include <uv_vertex>
        float crece = clamp((uT - uCreceIni) / (uCreceFin - uCreceIni), 0.0, 1.0);
        float etapa = floor(clamp(aBase + crece * 7.0, 0.0, 7.0));
        vMapUv.x += etapa / ${COLS.toFixed(1)};
        vVivo = step(aNace, uT);`)
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying float vVivo;')
      .replace('#include <alphatest_fragment>', 'if (vVivo < 0.5) discard;\n#include <alphatest_fragment>')
  }
  return { malla: new THREE.Mesh(g, mat), u }
}

/** Altura del piso bajo (x, z) buscando hacia abajo desde `desde` (para pararse y para las sombras). */
export function pisoEn(v: Voxeles, x: number, z: number, desde = MUNDO.H - 1): number {
  const fx = Math.floor(x), fz = Math.floor(z)
  for (let y = Math.floor(desde); y >= 0; y--) {
    const m = v.modelo(fx, y, fz)
    if (m && (m.h ?? 0) > 0) return y + (m.h ?? 1)
  }
  return 0
}
