/**
 * Texturas del juego (public/mc, las sacan scripts/extraer-texturas.py y scripts/generar-aldea.py).
 *
 * - Bloques: un atlas armado con las texturas que usan los modelos de la aldea (ver crearAtlas).
 * - Entidades, ítems y partículas: texturas sueltas con NearestFilter (píxel nítido).
 * - Pasto, hojas y agua vienen en gris en el juego y se tiñen con el color de las planicies.
 */
import * as THREE from 'three'

const PX = 16
export const VERDE_PASTO = '#91bd59'
const TINTES: Record<string, string> = { pasto: VERDE_PASTO, hojas: '#77ab2f', agua: '#3f76e4' }

const imagenes = new Map<string, HTMLImageElement>()
let version = ''
export const versionMC = () => version
export const imagenMC = (nombre: string) => imagenes.get(nombre)

/** Carga todo lo que haya en public/mc. Devuelve cuántas texturas cargó (0 = no se extrajeron). */
export async function cargarTexturas(): Promise<number> {
  let indice: { version?: string; texturas?: string[] }
  try {
    const r = await fetch('mc/indice.json', { cache: 'no-cache' })
    if (!r.ok) return 0
    indice = await r.json()
  } catch {
    return 0
  }
  version = indice.version ?? ''
  await Promise.all((indice.texturas ?? []).map((n) => {
    const img = new Image()
    img.src = `mc/${n}.png`
    return img.decode().then(() => { imagenes.set(n, img) }, () => { /* si falta una, se nota en la consola */ })
  }))
  return imagenes.size
}

/** Lienzo de 16×16 con el primer cuadro (las animadas vienen en tira vertical) y su tinte. */
function cuadro(img: HTMLImageElement, tinte?: string, fila = 0) {
  const c = document.createElement('canvas')
  c.width = c.height = PX
  const ctx = c.getContext('2d', { willReadFrequently: true })!
  ctx.imageSmoothingEnabled = false
  ctx.drawImage(img, 0, fila * img.width, img.width, img.width, 0, 0, PX, PX)
  if (tinte) teñir(ctx, PX, PX, tinte)
  return c
}

function teñir(ctx: CanvasRenderingContext2D, w: number, h: number, tinte: string) {
  const d = ctx.getImageData(0, 0, w, h)
  const t = new THREE.Color(tinte)
  for (let q = 0; q < d.data.length; q += 4) {
    d.data[q] *= t.r
    d.data[q + 1] *= t.g
    d.data[q + 2] *= t.b
  }
  ctx.putImageData(d, 0, 0)
}

const nitida = <X extends THREE.Texture>(t: X, repetir = false): X => {
  t.magFilter = THREE.NearestFilter
  t.minFilter = THREE.NearestFilter
  t.generateMipmaps = false
  t.colorSpace = THREE.SRGBColorSpace
  if (repetir) t.wrapS = t.wrapT = THREE.RepeatWrapping
  t.needsUpdate = true
  return t
}

/**
 * Atlas de bloques armado con las texturas que usan los modelos de la aldea. Cada clave es una o más
 * capas encimadas ('block/grass_block_side|block/grass_block_side_overlay#pasto'); '#pasto', '#hojas' y
 * '#agua' tiñen la capa con el color de las planicies, como hace el juego.
 *
 * Las secuencias de cultivos (8 texturas por cultivo) van primero y alineadas a 8 casillas: así el shader
 * de los cultivos cambia de etapa sumando etapa/COLS a la u.
 */
export const COLS = 16
export type Atlas = { textura: THREE.CanvasTexture; uv: (t: number) => [number, number, number, number]; celda: (t: number) => number; filas: number }

let lienzo: HTMLCanvasElement | null = null
let atlas: THREE.CanvasTexture | null = null
let celdaAgua = -1
let filasAtlas = 1

export function crearAtlas(claves: string[], secuencias: number[][]): Atlas {
  const celdaDe = new Map<number, number>()
  let siguiente = 0
  for (const sec of secuencias) {
    siguiente = Math.ceil(siguiente / 8) * 8
    sec.forEach((t, k) => celdaDe.set(t, siguiente + k))
    siguiente += 8
  }
  // Una textura de cultivo puede repetirse en su secuencia (zanahoria: 4 etapas en 8 edades): se pinta en cada casilla.
  const extra: [number, number][] = []
  secuencias.forEach((sec, j) => sec.forEach((t, k) => { if (celdaDe.get(t) !== j * 8 + k) extra.push([t, j * 8 + k]) }))
  siguiente = Math.max(siguiente, secuencias.length * 8)
  claves.forEach((_, t) => { if (!celdaDe.has(t)) celdaDe.set(t, siguiente++) })
  filasAtlas = Math.ceil(siguiente / COLS)
  lienzo = document.createElement('canvas')
  lienzo.width = COLS * PX
  lienzo.height = filasAtlas * PX
  const ctx = lienzo.getContext('2d')!
  ctx.imageSmoothingEnabled = false
  const pintar = (t: number, celda: number) => ctx.drawImage(capas(claves[t]), (celda % COLS) * PX, Math.floor(celda / COLS) * PX)
  for (const [t, celda] of celdaDe) pintar(t, celda)
  for (const [t, celda] of extra) pintar(t, celda)
  celdaAgua = -1
  claves.forEach((c, t) => { if (c.startsWith('block/water_still')) celdaAgua = celdaDe.get(t)! })
  atlas = nitida(new THREE.CanvasTexture(lienzo))
  const m = 0.02
  return {
    textura: atlas,
    filas: filasAtlas,
    celda: (t) => celdaDe.get(t) ?? 0,
    uv: (t) => {
      const c = celdaDe.get(t) ?? 0
      const cx = c % COLS, cy = Math.floor(c / COLS)
      return [(cx + m) / COLS, 1 - (cy + 1 - m) / filasAtlas, (cx + 1 - m) / COLS, 1 - (cy + m) / filasAtlas]
    },
  }
}

/** Una casilla de 16×16 con las capas de la clave encimadas y teñidas. */
function capas(clave: string, fila = 0) {
  const c = document.createElement('canvas')
  c.width = c.height = PX
  const ctx = c.getContext('2d')!
  for (const capa of clave.split('|')) {
    const [nombre, tinte] = capa.split('#')
    const img = imagenes.get(nombre)
    if (img) ctx.drawImage(cuadro(img, tinte ? TINTES[tinte] : undefined, fila), 0, 0)
  }
  return c
}

/** El agua del juego viene en una tira de cuadros: se pinta el que toca (unas 8 veces por segundo). */
let cuadroAgua = -1
export function animarAgua(tiempo: number) {
  const img = imagenes.get('block/water_still')
  if (!img || !lienzo || !atlas || celdaAgua < 0) return
  const total = Math.max(1, Math.floor(img.height / img.width))
  const n = Math.floor(tiempo * 8) % total
  if (n === cuadroAgua) return
  cuadroAgua = n
  const ctx = lienzo.getContext('2d')!
  const x = (celdaAgua % COLS) * PX, y = Math.floor(celdaAgua / COLS) * PX
  ctx.clearRect(x, y, PX, PX)
  ctx.drawImage(cuadro(img, TINTES.agua, n), x, y)
  atlas.needsUpdate = true
}

const sueltas = new Map<string, THREE.Texture>()
/** Textura de three de una imagen del juego (p. ej. 'entity/creeper/creeper'). */
export function texturaMC(nombre: string, repetir = false): THREE.Texture {
  const clave = `${nombre}|${repetir}`
  let t = sueltas.get(clave)
  if (t) return t
  const img = imagenes.get(nombre)
  t = img ? nitida(new THREE.Texture(img), repetir) : vacia()
  sueltas.set(clave, t)
  return t
}

/**
 * Varias capas del juego encimadas en una sola textura (el aldeano: cuerpo + bioma + oficio).
 * Las capas comparten el modelo y sus UV, así que encimarlas da lo mismo que dibujarlas por separado.
 */
export function texturaCapas(nombres: string[]): THREE.Texture {
  const base = imagenes.get(nombres[0])
  if (!base) return vacia()
  const c = document.createElement('canvas')
  c.width = base.width
  c.height = base.height
  const ctx = c.getContext('2d')!
  ctx.imageSmoothingEnabled = false
  for (const n of nombres) {
    const img = imagenes.get(n)
    if (img) ctx.drawImage(img, 0, 0, c.width, c.height)
  }
  return nitida(new THREE.CanvasTexture(c))
}

function vacia() {
  const t = new THREE.DataTexture(new Uint8Array([255, 0, 255, 255]), 1, 1)
  t.needsUpdate = true
  return t
}
