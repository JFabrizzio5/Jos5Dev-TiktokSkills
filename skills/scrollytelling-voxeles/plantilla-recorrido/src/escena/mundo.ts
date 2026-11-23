/**
 * El mundo de fondo: arma las zonas (cada una su escena de three.js) y mueve la cámara por el
 * recorrido con el scroll:
 *
 *   0 la isla desde arriba → (vuelo) → 1 frente al portal → (cruza el portal) → 2 la caverna
 *
 * El avance `t` va de 0 a FIN. Cada tramo k (de k a k+1) tiene una parte quieta (la cámara se
 * desliza poco de `desde` a `hasta`, para leer el texto) y luego el viaje a la siguiente parada.
 * En los portales la cámara entra al marco, el efecto cubre la pantalla, a la mitad se cambia de
 * zona y la cámara sale por el portal del otro lado: así el cambio de escena no se ve.
 */
import * as THREE from 'three'
import { crearAtlas } from './texturas'
import { iluminar, mallar, opaco, type Fuente } from './voxeles'
import { PORTALES, SUP, zonaCueva, zonaSuperficie, type Decor, type P3, type Zona } from './zonas'
import { halo3D, materialCielo, materialPortal, PALETA_PORTAL, particulas } from './efectos'

type NombreZona = Zona['nombre']
type Pose = { pos: P3; mira: P3 }
type Parada = { zona: NombreZona; desde: Pose; hasta: Pose }
type Camino = { pos: P3[]; mira: P3[] }
/** `camino`: vuelo dentro de la misma zona. `portal`: entra por un portal y sale por otro en la zona siguiente. */
type Transicion = { tipo: 'camino'; camino: Camino } | { tipo: 'portal'; entrada: Camino; salida: Camino }

const mas = (p: P3, dx: number, dy: number, dz: number): P3 => [p[0] + dx, p[1] + dy, p[2] + dz]
const PS = PORTALES.superficie, PC = PORTALES.cueva
/** Centro de la isla, 3 bloques arriba del suelo: un punto de mira va en el aire, nunca dentro de un bloque. */
const CENTRO: P3 = [SUP.W / 2, SUP.SUELO + 3, SUP.D / 2]

export const PARADAS: Parada[] = [
  // 0 · la isla desde arriba
  { zona: 'superficie', desde: { pos: [86, 54, 90], mira: CENTRO }, hasta: { pos: [78, 50, 94], mira: CENTRO } },
  // 1 · frente al portal
  { zona: 'superficie', desde: { pos: mas(PS, 4, 2, 10.5), mira: PS }, hasta: { pos: mas(PS, 2.5, 1.5, 8.5), mira: PS } },
  // 2 · la caverna, de espaldas al portal de salida
  { zona: 'cueva', desde: { pos: mas(PC, 4, 3.5, -6.5), mira: mas(PC, -6, -1.5, -22.5) }, hasta: { pos: mas(PC, 1, 3, -5.5), mira: mas(PC, -8, -1.5, -22.5) } },
]
/** Vista lejana del hero, antes de bajar (se mezcla con la parada 0 según `entrada`). */
const HERO: Pose = { pos: [104, 74, 110], mira: CENTRO }

/** Una por cada par de paradas seguidas (TRANSICIONES[k] lleva de la parada k a la k+1). */
const TRANSICIONES: Transicion[] = [
  { tipo: 'camino', camino: { pos: [[62, 40, 72], mas(PS, 8, 6, 22)], mira: [mas(CENTRO, 0, -1, -2), mas(PS, 0, 0, -1)] } },
  { tipo: 'portal',
    entrada: { pos: [mas(PS, 1, 0.5, 4.5), mas(PS, 0, 0.1, 1.1), mas(PS, 0, 0, 0.1)], mira: [mas(PS, 0, 0, -0.5), mas(PS, 0, 0, -6.5), mas(PS, 0, 0, -12.5)] },
    salida: { pos: [mas(PC, 0, 0, -0.2), mas(PC, 0.5, 1, -4.5)], mira: [mas(PC, 0, 0, -6.5), mas(PC, -1, -0.5, -12.5)] } },
]

const ULT = PARADAS.length - 1
/** Cuántos tramos tiene el recorrido (uno por parada; el último no tiene viaje). */
export const TRAMOS = ULT + 1
/** Avance máximo del recorrido. */
export const FIN = ULT + 1
/** Parte de cada tramo en que la cámara se queda en la parada; el resto es el viaje. Uno por parada. */
const QUIETO = [0.45, 0.45, 1]
/** Portales, en partes del viaje: hasta ENTRA la cámara entra al marco; de ENTRA a SALE la pantalla queda cubierta. */
const ENTRA = 0.3, SALE = 0.7

if (TRANSICIONES.length !== ULT || QUIETO.length !== PARADAS.length) console.warn('mundo.ts: TRANSICIONES debe tener una menos que PARADAS y QUIETO una por parada')

export const suave = (x: number) => { const c = Math.min(1, Math.max(0, x)); return c * c * (3 - 2 * c) }
const tramo = (t: number) => {
  t = Math.min(FIN, Math.max(0, t))
  const k = Math.min(ULT, Math.floor(t))
  return { k, s: t - k, q: QUIETO[k] }
}
const v3 = (p: P3) => new THREE.Vector3(p[0], p[1], p[2])
const curva = (pts: P3[]) => new THREE.CatmullRomCurve3(pts.map(v3), false, 'centripetal', 0.5)

/** Qué parada se muestra (el texto) para un avance `t`: cambia a la mitad del viaje. */
export function paradaDe(t: number) {
  const { k, s, q } = tramo(t)
  if (k >= ULT || s < q) return k
  return (s - q) / (1 - q) >= 0.5 ? k + 1 : k
}

type ZonaViva = { def: Zona; escena: THREE.Scene; animar: ((t: number) => void)[] }

export class Mundo {
  private zonas = new Map<NombreZona, ZonaViva>()
  private curvas: { pos: THREE.CatmullRomCurve3; mira: THREE.CatmullRomCurve3; pos2?: THREE.CatmullRomCurve3; mira2?: THREE.CatmullRomCurve3 }[]
  private vacia = new THREE.Scene()
  escena: THREE.Scene = this.vacia
  /** Efecto del portal en pantalla: 0..1 (1 = cubre todo). */
  cruce = 0
  /** Solo para encuadrar en desarrollo: si hay pose de prueba, la cámara se queda ahí (`window.__probar`). */
  prueba: { zona: NombreZona; pos: P3; mira: P3 } | null = null
  /** Última pose dibujada (`window.__pose`). */
  ultima = { zona: PARADAS[0].zona as NombreZona, pos: [0, 0, 0] as P3, mira: [0, 0, 0] as P3 }

  constructor() {
    this.vacia.background = new THREE.Color('#050505')
    this.curvas = TRANSICIONES.map((tr, k) => {
      const a = PARADAS[k].hasta, b = PARADAS[k + 1].desde
      if (tr.tipo === 'camino') return { pos: curva([a.pos, ...tr.camino.pos, b.pos]), mira: curva([a.mira, ...tr.camino.mira, b.mira]) }
      return {
        pos: curva([a.pos, ...tr.entrada.pos]), mira: curva([a.mira, ...tr.entrada.mira]),
        pos2: curva([...tr.salida.pos, b.pos]), mira2: curva([...tr.salida.mira, b.mira]),
      }
    })
  }

  /** Arma la primera zona (la del hero) de inmediato y las demás después, cediendo el hilo entre una y otra. */
  async construir(alAvanzar: (p: number) => void, ceder: () => Promise<void>) {
    const fabricas = [zonaSuperficie, zonaCueva]
    for (let i = 0; i < fabricas.length; i++) {
      await ceder()
      this.montar(fabricas[i]())
      alAvanzar((i + 1) / fabricas.length)
    }
  }

  get primeraLista() {
    return this.zonas.has(PARADAS[0].zona)
  }

  private montar(z: Zona) {
    const escena = new THREE.Scene()
    const animar: ((t: number) => void)[] = []
    escena.background = new THREE.Color(z.niebla.color)
    escena.fog = new THREE.Fog(z.niebla.color, z.niebla.cerca, z.niebla.lejos)

    // Fuentes de luz que no son bloques: antorchas y el hueco de los portales.
    const fuentes: Fuente[] = []
    for (const d of z.decor) {
      if (d.tipo === 'antorcha') fuentes.push([Math.floor(d.p[0]), Math.floor(d.p[1]), Math.floor(d.p[2]), 14])
      if (d.tipo === 'portal' && (d.luz ?? 11) > 0) {
        for (let a = 0; a < d.ancho; a++) for (let b = 0; b < d.alto; b++) {
          const x = d.normal === 'z' ? Math.floor(d.centro[0] - d.ancho / 2 + a) : Math.floor(d.centro[0])
          const zz = d.normal === 'z' ? Math.floor(d.centro[2]) : Math.floor(d.centro[2] - d.ancho / 2 + a)
          fuentes.push([x, Math.floor(d.centro[1] - d.alto / 2 + b), zz, d.luz ?? 11])
        }
      }
    }
    const luz = iluminar(z.vox, z.cieloAbierto, fuentes)
    const m = mallar(z.vox, luz, z.ambiente)
    const atlas = crearAtlas()
    // alphaTest para las plantas (texels transparentes); el agua va aparte, semitransparente y sin escribir profundidad.
    if (m.normal) escena.add(new THREE.Mesh(m.normal, new THREE.MeshBasicMaterial({ map: atlas, vertexColors: true, alphaTest: 0.5 })))
    if (m.brillo) escena.add(new THREE.Mesh(m.brillo, new THREE.MeshBasicMaterial({ map: atlas, vertexColors: true, alphaTest: 0.5 })))
    if (m.agua) escena.add(new THREE.Mesh(m.agua, new THREE.MeshBasicMaterial({ map: atlas, vertexColors: true, transparent: true, opacity: 0.8, depthWrite: false })))

    if (z.cielo) {
      const cielo = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 16), materialCielo(z.cielo.arriba, z.cielo.horizonte))
      cielo.renderOrder = -2
      cielo.frustumCulled = false
      cielo.onBeforeRender = (_r, _s, cam) => cielo.position.copy(cam.position)
      escena.add(cielo)
    }
    for (const d of z.decor) {
      const obj = decoracion(d, animar)
      if (obj) escena.add(obj)
    }
    this.zonas.set(z.nombre, { def: z, escena, animar })
  }

  /**
   * Coloca la cámara para el avance `t` (0..FIN) y la `entrada` desde el hero
   * (0 = vista lejana, 1 = ya en la primera parada). Elige la escena a dibujar.
   */
  actualizar(camara: THREE.PerspectiveCamera, t: number, entrada: number, tiempo: number, aspecto: number) {
    const { k, s, q } = tramo(t)
    let zona: NombreZona = PARADAS[k].zona
    let fov = 40
    this.cruce = 0
    const pos = new THREE.Vector3(), mira = new THREE.Vector3()

    if (this.prueba) {
      zona = this.prueba.zona
      pos.copy(v3(this.prueba.pos))
      mira.copy(v3(this.prueba.mira))
    } else if (k < ULT && s > q) {
      const r = (s - q) / (1 - q)
      const tr = TRANSICIONES[k], c = this.curvas[k]
      if (tr.tipo === 'camino') {
        const e = suave(r)
        c.pos.getPoint(e, pos)
        c.mira.getPoint(e, mira)
        fov = 40 + Math.sin(Math.PI * e) * 10 // abre un poco el lente a medio vuelo: se siente velocidad
      } else {
        if (r < 0.5) {
          const e = suave(r / ENTRA)
          c.pos.getPoint(e, pos)
          c.mira.getPoint(e, mira)
        } else {
          const e = suave((r - SALE) / (1 - SALE))
          c.pos2!.getPoint(e, pos)
          c.mira2!.getPoint(e, mira)
          zona = PARADAS[k + 1].zona
        }
        fov = 40 + 32 * suave((r - ENTRA * 0.4) / (ENTRA * 0.6)) * (1 - suave((r - SALE) / ((1 - SALE) * 0.6)))
        this.cruce = suave((r - ENTRA * 0.55) / (ENTRA * 0.45)) * (1 - suave((r - SALE) / ((1 - SALE) * 0.5)))
      }
    } else {
      const p = PARADAS[k]
      const e = suave(s / q)
      pos.lerpVectors(v3(p.desde.pos), v3(p.hasta.pos), e)
      mira.lerpVectors(v3(p.desde.mira), v3(p.hasta.mira), e)
      if (k === 0 && entrada < 1) {
        const f = 1 - suave(entrada)
        pos.lerp(v3(HERO.pos), f)
        mira.lerp(v3(HERO.mira), f)
      }
    }
    // En vertical (celular) se abre el lente para que quepa la escena.
    if (aspecto < 1) fov *= 1 + (1 - aspecto) * 0.55
    const r1 = (x: number) => Math.round(x * 10) / 10
    this.ultima = { zona, pos: [r1(pos.x), r1(pos.y), r1(pos.z)], mira: [r1(mira.x), r1(mira.y), r1(mira.z)] }
    // Un vaivén mínimo para que el fondo nunca quede congelado.
    pos.y += Math.sin(tiempo * 0.6) * 0.12
    camara.position.copy(pos)
    camara.lookAt(mira)
    if (Math.abs(camara.fov - fov) > 0.01) { camara.fov = fov; camara.updateProjectionMatrix() }

    const viva = this.zonas.get(zona)
    this.escena = viva?.escena ?? this.vacia
    if (viva) for (const f of viva.animar) f(tiempo)
  }

  /**
   * Revisa cada parada (pose `desde` y `hasta`): que la cámara no esté dentro de un bloque y que
   * nada sólido tape la línea hasta lo que mira (sin contar los últimos 2 bloques, donde suele
   * estar el objeto enfocado). Por eso el punto de mira va en el aire frente a lo que enfocas: si
   * cae dentro del suelo, siempre sale tapado. Devuelve los problemas; en desarrollo, `window.__revisar()`.
   */
  revisarVistas() {
    const problemas: { parada: number; pose: 'desde' | 'hasta'; problema: string; bloque: P3; id: number }[] = []
    PARADAS.forEach((p, k) => {
      const vox = this.zonas.get(p.zona)?.def.vox
      if (!vox) return
      for (const nombre of ['desde', 'hasta'] as const) {
        const a = v3(p[nombre].pos), b = v3(p[nombre].mira)
        const largo = a.distanceTo(b)
        for (let d = 0; d <= largo - 2; d += 0.25) {
          const c = a.clone().lerp(b, d / largo)
          const x = Math.floor(c.x), y = Math.floor(c.y), z = Math.floor(c.z)
          const id = vox.get(x, y, z)
          if (!opaco(id)) continue
          problemas.push({ parada: k, pose: nombre, problema: d === 0 ? 'la cámara está dentro de un bloque' : `algo tapa la vista a ${d.toFixed(1)} bloques`, bloque: [x, y, z], id })
          break
        }
      }
    })
    return problemas
  }
}

const matCaja = (color: number) => new THREE.MeshBasicMaterial({ color })
function caja(w: number, h: number, d: number, mat: THREE.Material, x: number, y: number, z: number) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat)
  m.position.set(x, y, z)
  return m
}

/** Objetos que no son bloques: antorchas, portales y partículas. */
function decoracion(d: Decor, animar: ((t: number) => void)[]): THREE.Object3D | null {
  switch (d.tipo) {
    case 'antorcha': {
      const g = new THREE.Group()
      g.position.set(d.p[0] + 0.5, d.p[1], d.p[2] + 0.5)
      g.add(caja(0.14, 0.6, 0.14, matCaja(0x7a5230), 0, 0.3, 0))
      g.add(caja(0.2, 0.2, 0.2, matCaja(0xffd060), 0, 0.68, 0))
      const h = halo3D(0xff9a30, 3.4, 0.75)
      h.position.y = 0.7
      g.add(h)
      animar.push((t) => { h.material.opacity = 0.65 + Math.sin(t * 9 + d.p[0] * 3) * 0.08 })
      return g
    }
    case 'portal': {
      const g = new THREE.Group()
      g.position.set(...d.centro)
      const mat = materialPortal(new THREE.Vector2(d.ancho, d.alto))
      const plano = new THREE.Mesh(new THREE.PlaneGeometry(d.ancho, d.alto), mat)
      if (d.normal === 'x') plano.rotation.y = Math.PI / 2
      g.add(plano)
      g.add(halo3D(PALETA_PORTAL.halo, 9, 0.5, 3))
      animar.push((t) => { mat.uniforms.uTiempo.value = t })
      return g
    }
    case 'particulas': {
      const p = particulas(d.opc)
      p.position.set(...d.p)
      animar.push((t) => { (p.material as THREE.ShaderMaterial).uniforms.uTiempo.value = t })
      return p
    }
  }
}
