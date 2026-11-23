/**
 * Las zonas del recorrido, cada una en su propia rejilla (y su propia escena):
 *
 *  superficie  isla flotante con árboles, flores, un estanque y un portal en una plaza plana
 *  cueva       caverna cerrada que solo alumbran la lava, las lámparas y el portal de salida
 *
 * Todo sale de ruido con semilla: el mundo es igual en cada carga. Las coordenadas son las de
 * la rejilla (el bloque x,y,z ocupa [x, x+1]). Para cambiar de tema, cambia los bloques y el
 * generador.
 *
 * Los puntos importantes (portales, la plaza, lo que enfoca cada parada) se definen AQUÍ como
 * constantes exportadas: el generador los usa para dejar libre su alrededor (sin árboles en la
 * plaza del portal) y mundo.ts arma las cámaras relativas a ellos. Así mover un punto no rompe
 * el recorrido y nada tapa la vista. Revisa las vistas con `window.__revisar()` en desarrollo.
 */
import { B, Voxeles, type Ambiente } from './voxeles'
import { fbm2, rng, ruido3 } from './rng'
import { PALETA_PORTAL, type OpcParticulas } from './efectos'

export type P3 = [number, number, number]
export type Decor =
  | { tipo: 'antorcha'; p: P3 }
  /** `luz`: nivel con que el hueco alumbra lo de alrededor (11 si no se dice; 0 = no alumbra). */
  | { tipo: 'portal'; centro: P3; ancho: number; alto: number; normal: 'x' | 'z'; luz?: number }
  | { tipo: 'particulas'; p: P3; opc: OpcParticulas }

export type Zona = {
  nombre: 'superficie' | 'cueva'
  vox: Voxeles
  /** true: la luz del cielo baja por las columnas abiertas. false: solo alumbran las fuentes. */
  cieloAbierto: boolean
  ambiente: Ambiente
  decor: Decor[]
  /** Niebla y color de fondo: esconden la orilla del mundo. */
  niebla: { color: string; cerca: number; lejos: number }
  cielo?: { arriba: string; horizonte: string }
}

export const SUP = { W: 72, H: 48, D: 72, SUELO: 22, PORTAL: { x: 34, z: 30 } }
export const CUEVA = { W: 56, H: 34, D: 56, PISO: 6, PORTAL: { x: 26, z: 44 } }

/** Centro del hueco de un marco de 4×5 con base en (x0, y0, z): ver `marcoPortal`. */
const centroPortal = (x0: number, y0: number, z: number): P3 => [x0 + 2, y0 + 2.5, z + 0.5]
export const PORTALES: Record<Zona['nombre'], P3> = {
  superficie: centroPortal(SUP.PORTAL.x, SUP.SUELO + 1, SUP.PORTAL.z),
  cueva: centroPortal(CUEVA.PORTAL.x, CUEVA.PISO + 1, CUEVA.PORTAL.z),
}

// ── Piezas comunes ────────────────────────────────────────────────────────

function arbol(v: Voxeles, x: number, y: number, z: number, alto: number, r: () => number) {
  for (let i = 0; i < alto; i++) v.set(x, y + i, z, B.TRONCO)
  const tope = y + alto
  for (let dy = -2; dy <= 1; dy++) {
    const rad = dy < 0 ? 2 : 1
    for (let dz = -rad; dz <= rad; dz++) {
      for (let dx = -rad; dx <= rad; dx++) {
        const esquina = Math.abs(dx) === rad && Math.abs(dz) === rad
        if (esquina && (dy === 1 || r() < 0.5)) continue
        if (dy === 1 && Math.abs(dx) + Math.abs(dz) > 1) continue
        v.poner(x + dx, tope + dy, z + dz, B.HOJAS)
      }
    }
  }
}

/**
 * Marco de 4×5 bloques de obsidiana con hueco de 2×3, mirando hacia ±z. Agrega el portal a `decor`.
 * `luz`: cuánto alumbra el hueco (0 si la zona debe quedar iluminada solo por otra fuente).
 */
function marcoPortal(v: Voxeles, x0: number, y0: number, z: number, decor: Decor[], luz = 11) {
  for (let a = 0; a < 4; a++) {
    for (let b = 0; b < 5; b++) {
      const borde = a === 0 || a === 3 || b === 0 || b === 4
      v.set(x0 + a, y0 + b, z, borde ? B.OBSIDIANA : B.AIRE)
    }
  }
  const centro = centroPortal(x0, y0, z)
  decor.push({ tipo: 'portal', centro, ancho: 2, alto: 3, normal: 'z', luz })
  decor.push({ tipo: 'particulas', p: [centro[0], y0, centro[2]], opc: { color: PALETA_PORTAL.particulas, cantidad: 40, caja: [4, 5, 3], vel: 0.5, tam: 0.1, semilla: x0 } })
}

// ── Superficie ────────────────────────────────────────────────────────────

export function zonaSuperficie(): Zona {
  const { W, H, D, SUELO, PORTAL } = SUP
  const v = new Voxeles(W, H, D)
  const r = rng(7)
  const decor: Decor[] = []
  const AGUA = SUELO - 2
  const cx = W / 2, cz = D / 2, RADIO = 31
  const plaza = (x: number, z: number) => Math.hypot(x - (PORTAL.x + 2), z - (PORTAL.z + 2))

  for (let z = 0; z < D; z++) {
    for (let x = 0; x < W; x++) {
      // Contorno irregular de la isla: distancia al centro con ruido.
      const d = Math.hypot(x - cx, z - cz) / RADIO + (fbm2(x * 0.08, z * 0.08, 11, 3) - 0.5) * 0.35
      if (d > 1) continue
      // Relieve suave, plano en la plaza del portal y bajando en la orilla.
      const llano = Math.min(1, Math.max(0, (plaza(x, z) - 6) / 8))
      let h = SUELO + (fbm2(x * 0.06, z * 0.06, 3, 4) - 0.5) * 16 * llano
      h -= Math.max(0, d - 0.8) * 18
      const tope = Math.round(h)
      // Panza de la isla: termina en punta hacia abajo.
      const fondo = Math.round(SUELO - 4 - (1 - d) * 16 + (fbm2(x * 0.15, z * 0.15, 23, 2) - 0.5) * 6)
      const playa = tope <= AGUA + 1
      for (let y = Math.max(0, fondo); y <= tope; y++) {
        v.set(x, y, z, y === tope ? (playa ? B.ARENA : B.PASTO) : y > tope - 4 ? (playa ? B.ARENA : B.TIERRA) : B.PIEDRA)
      }
      if (d < 0.8) for (let y = tope + 1; y <= AGUA; y++) v.set(x, y, z, B.AGUA)
    }
  }

  for (let i = 0; i < 70; i++) {
    const x = 3 + Math.floor(r() * (W - 6)), z = 3 + Math.floor(r() * (D - 6))
    if (plaza(x, z) < 9) continue
    const y = v.techo(x, z)
    if (y < 0 || v.get(x, y, z) !== B.PASTO) continue
    arbol(v, x, y + 1, z, 4 + Math.floor(r() * 3), r)
  }
  for (let z = 0; z < D; z++) {
    for (let x = 0; x < W; x++) {
      const y = v.techo(x, z)
      if (y < 0 || v.get(x, y, z) !== B.PASTO || v.get(x, y + 1, z) !== B.AIRE) continue
      const p = r()
      if (p < 0.08) v.set(x, y + 1, z, B.PASTO_ALTO)
      else if (p < 0.1) v.set(x, y + 1, z, B.FLOR_ROJA)
      else if (p < 0.115) v.set(x, y + 1, z, B.FLOR_AMARILLA)
    }
  }

  // Plaza de tablas frente al portal y antorchas a los lados.
  v.caja(PORTAL.x - 1, SUELO, PORTAL.z + 1, PORTAL.x + 4, SUELO, PORTAL.z + 4, B.TABLAS)
  v.caja(PORTAL.x - 1, SUELO + 1, PORTAL.z - 1, PORTAL.x + 4, SUELO + 6, PORTAL.z + 4, B.AIRE)
  marcoPortal(v, PORTAL.x, SUELO + 1, PORTAL.z, decor)
  decor.push({ tipo: 'antorcha', p: [PORTAL.x - 1, SUELO + 1, PORTAL.z + 1] }, { tipo: 'antorcha', p: [PORTAL.x + 4, SUELO + 1, PORTAL.z + 1] })

  return {
    nombre: 'superficie', vox: v, cieloAbierto: true, decor,
    ambiente: { ambiente: [0.2, 0.2, 0.26], cielo: [0.84, 0.86, 0.92], calido: [1.0, 0.68, 0.38] },
    niebla: { color: '#bcd9f2', cerca: 60, lejos: 190 },
    cielo: { arriba: '#4f8fe6', horizonte: '#cfe6fa' },
  }
}

// ── Cueva ─────────────────────────────────────────────────────────────────

export function zonaCueva(): Zona {
  const { W, H, D, PISO, PORTAL } = CUEVA
  const v = new Voxeles(W, H, D)
  const r = rng(19)
  const decor: Decor[] = []
  v.caja(0, 0, 0, W - 1, H - 1, D - 1, B.PIEDRA)

  // Caverna: un elipsoide deformado con ruido 3D.
  for (let y = PISO + 1; y < H - 2; y++) {
    for (let z = 1; z < D - 1; z++) {
      for (let x = 1; x < W - 1; x++) {
        const d = ((x - 28) / 22) ** 2 + ((y - 14) / 10) ** 2 + ((z - 26) / 22) ** 2
        if (d + (ruido3(x * 0.12, y * 0.12, z * 0.12, 5) - 0.5) * 0.7 < 1) v.set(x, y, z, B.AIRE)
      }
    }
  }
  // Piso con lagos de lava y grava.
  for (let z = 0; z < D; z++) {
    for (let x = 0; x < W; x++) {
      if (v.get(x, PISO + 1, z) !== B.AIRE) continue
      if (fbm2(x * 0.09, z * 0.09, 9, 3) > 0.6) v.set(x, PISO, z, B.LAVA)
      else if (r() < 0.15) v.set(x, PISO, z, B.GRAVA)
    }
  }
  // Cámara del portal: piso firme, sin lava.
  v.caja(PORTAL.x - 4, PISO, PORTAL.z - 8, PORTAL.x + 7, PISO, PORTAL.z + 2, B.PIEDRA)
  v.caja(PORTAL.x - 4, PISO + 1, PORTAL.z - 8, PORTAL.x + 7, PISO + 8, PORTAL.z + 2, B.AIRE)
  marcoPortal(v, PORTAL.x, PISO + 1, PORTAL.z, decor)
  decor.push({ tipo: 'antorcha', p: [PORTAL.x - 1, PISO + 1, PORTAL.z - 1] }, { tipo: 'antorcha', p: [PORTAL.x + 4, PISO + 1, PORTAL.z - 1] })

  // Minerales y lámparas solo en la piedra que da al aire (lo de adentro nunca se ve).
  const daAlAire = (x: number, y: number, z: number) =>
    [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]].some(([a, b, c]) => v.get(x + a, y + b, z + c) === B.AIRE)
  for (let y = 1; y < H - 1; y++) {
    for (let z = 1; z < D - 1; z++) {
      for (let x = 1; x < W - 1; x++) {
        if (v.get(x, y, z) !== B.PIEDRA || !daAlAire(x, y, z)) continue
        const p = r()
        if (y > PISO + 7 && v.get(x, y - 1, z) === B.AIRE && p < 0.025) v.set(x, y, z, B.LAMPARA)
        else if (p < 0.03) v.set(x, y, z, B.DIAMANTE)
        else if (p < 0.06) v.set(x, y, z, B.ORO)
        else if (p < 0.11) v.set(x, y, z, B.CARBON)
        else if (p < 0.22) v.set(x, y, z, B.PIZARRA)
      }
    }
  }
  // Chispas que suben de la lava.
  decor.push({ tipo: 'particulas', p: [28, PISO + 1, 24], opc: { color: 0xff8a2a, cantidad: 120, caja: [40, 14, 40], vel: 0.7, tam: 0.08, semilla: 3 } })

  return {
    nombre: 'cueva', vox: v, cieloAbierto: false, decor,
    ambiente: { ambiente: [0.07, 0.06, 0.09], cielo: [0, 0, 0], calido: [1.15, 0.74, 0.46] },
    niebla: { color: '#120a08', cerca: 14, lejos: 70 },
  }
}
