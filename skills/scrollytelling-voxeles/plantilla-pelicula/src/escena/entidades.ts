/**
 * Personajes con los modelos y las texturas del juego: Steve (brazos de 4 px), Alex (brazos de 3 px),
 * aldeanos (cuerpo + bioma + oficio encimados) y el creeper. Más los ítems en 3D: cada píxel opaco
 * del sprite se vuelve un cubito (la flecha, el arco, la azada, la pólvora).
 *
 * Los giros siguen la convención del juego (ver modeloMC.ts); las animaciones copian las fórmulas de
 * HumanoidModel y LivingEntityRenderer (caminar, golpe, apuntar con arco, caer al morir).
 */
import * as THREE from 'three'
import { armarModelo, girar, materialEntidad, type Parte } from './modeloMC'
import { imagenMC, texturaCapas, texturaMC } from './texturas'

const PX = 1 / 16
/** Los renderers del jugador y del aldeano escalan el modelo a 15/16. */
const ESCALA = 0.9375

type P3 = [number, number, number]
const conCapa = (pos: P3, o: P3, t: P3, uv: [number, number], capa: [number, number], infla: number): Parte => ({
  pos, cajas: [{ o, t, uv }, { o, t, uv: capa, infla }],
})

function modeloJugador(delgado: boolean): Record<string, Parte> {
  const ancho = delgado ? 3 : 4, hombro = delgado ? 2.5 : 2
  return {
    cabeza: conCapa([0, 0, 0], [-4, -8, -4], [8, 8, 8], [0, 0], [32, 0], 0.5),
    cuerpo: conCapa([0, 0, 0], [-4, 0, -2], [8, 12, 4], [16, 16], [16, 32], 0.25),
    brazoDer: conCapa([-5, hombro, 0], [delgado ? -2 : -3, -2, -2], [ancho, 12, 4], [40, 16], [40, 32], 0.25),
    brazoIzq: conCapa([5, hombro, 0], [-1, -2, -2], [ancho, 12, 4], [32, 48], [48, 48], 0.25),
    piernaDer: conCapa([-1.9, 12, 0], [-2, 0, -2], [4, 12, 4], [0, 16], [0, 32], 0.25),
    piernaIzq: conCapa([1.9, 12, 0], [-2, 0, -2], [4, 12, 4], [16, 48], [0, 48], 0.25),
  }
}

/** Sombra redonda bajo los pies (misc/shadow.png), como la del juego. */
export class Sombra {
  readonly malla: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial>
  constructor(radio = 0.5) {
    this.malla = new THREE.Mesh(
      new THREE.PlaneGeometry(radio * 2, radio * 2).rotateX(-Math.PI / 2),
      new THREE.MeshBasicMaterial({ map: texturaMC('misc/shadow'), transparent: true, depthWrite: false, color: 0x000000, opacity: 0.55, polygonOffset: true, polygonOffsetFactor: -2 }),
    )
    this.malla.renderOrder = 1
  }
  /** `alto`: cuánto está el personaje sobre el piso (se desvanece al saltar). */
  poner(x: number, piso: number, z: number, alto = 0, fuerza = 1) {
    this.malla.position.set(x, piso + 0.01, z)
    this.malla.material.opacity = 0.55 * fuerza * Math.max(0, 1 - alto / 2.5)
    this.malla.visible = this.malla.material.opacity > 0.01
  }
}

/** Pose de un humanoide en un cuadro. Todo es opcional: lo que no se pasa queda en reposo. */
export type PoseHumano = {
  /** Fase del paso (en "pasos" del juego) y fuerza (0 quieto, 1 caminando, 1.4 corriendo). */
  paso?: number
  andar?: number
  cabeza?: { yaw: number; pitch: number }
  /** Golpe con el brazo derecho (0..1, como attackTime). */
  golpe?: number
  /** Brazos al frente apuntando con el arco (0..1). */
  arco?: number
  tiempo?: number
}

export class Humano {
  readonly grupo = new THREE.Group()
  readonly sombra = new Sombra(0.5)
  readonly manoDer = new THREE.Group()
  readonly manoIzq = new THREE.Group()
  private p: Record<string, THREE.Group>
  private mat: THREE.MeshBasicMaterial

  constructor(skin: string, delgado: boolean) {
    this.mat = materialEntidad(texturaMC(skin), { alphaTest: 0.5 }).mat
    const { raiz, piezas } = armarModelo(modeloJugador(delgado), 64, 64, () => this.mat)
    this.p = piezas
    raiz.position.y = 24 * PX
    raiz.scale.setScalar(1)
    const modelo = new THREE.Group()
    modelo.add(raiz)
    modelo.scale.setScalar(ESCALA)
    this.grupo.add(modelo)
    // La mano: abajo del brazo, al centro de su ancho.
    const cx = delgado ? -0.5 : -1
    this.manoDer.position.set(cx * PX, -10 * PX, 0)
    this.manoIzq.position.set(-cx * PX, -10 * PX, 0)
    this.p.brazoDer.add(this.manoDer)
    this.p.brazoIzq.add(this.manoIzq)
  }

  luz(c: [number, number, number]) {
    this.mat.color.setRGB(c[0], c[1], c[2])
    for (const m of [this.manoDer, this.manoIzq]) m.traverse((o) => { if (o instanceof THREE.Mesh) (o.material as THREE.MeshBasicMaterial).color.setRGB(c[0], c[1], c[2]) })
  }

  /** Coloca al personaje: pies en (x, y, z) mirando hacia `rumbo` (radianes; 0 = +z). */
  poner(x: number, y: number, z: number, rumbo: number) {
    this.grupo.position.set(x, y, z)
    this.grupo.rotation.set(0, rumbo, 0)
    this.sombra.poner(x, y, z)
  }

  pose(o: PoseHumano) {
    const p = this.p
    const t = o.tiempo ?? 0
    const cab = o.cabeza ?? { yaw: 0, pitch: 0 }
    const paso = (o.paso ?? 0) * 0.6662, fuerza = o.andar ?? 0
    // HumanoidModel.setupAnim: brazos y piernas en contrafase.
    let bdX = Math.cos(paso + Math.PI) * fuerza, biX = Math.cos(paso) * fuerza
    let bdY = 0, biY = 0, bdZ = 0, biZ = 0
    const pdX = Math.cos(paso) * 1.4 * fuerza * 0.7, piX = Math.cos(paso + Math.PI) * 1.4 * fuerza * 0.7
    // Respiración: los brazos se mecen apenas.
    bdZ += Math.cos(t * 1.8) * 0.05 + 0.05
    biZ -= Math.cos(t * 1.8) * 0.05 + 0.05
    bdX += Math.sin(t * 1.34) * 0.05
    biX -= Math.sin(t * 1.34) * 0.05
    let cuerpoY = 0

    const arco = o.arco ?? 0
    if (arco > 0) {
      // ArmPose.BOW_AND_ARROW
      const k = THREE.MathUtils.smoothstep(arco, 0, 1)
      bdX = THREE.MathUtils.lerp(bdX, -Math.PI / 2 + cab.pitch, k)
      biX = THREE.MathUtils.lerp(biX, -Math.PI / 2 + cab.pitch, k)
      bdY = THREE.MathUtils.lerp(bdY, -0.1 + cab.yaw, k)
      biY = THREE.MathUtils.lerp(biY, 0.1 + cab.yaw + 0.4, k)
      bdZ *= 1 - k
      biZ *= 1 - k
    }
    const golpe = o.golpe ?? 0
    if (golpe > 0 && golpe < 1) {
      // HumanoidModel.setupAttackAnimation (brazo derecho)
      cuerpoY = Math.sin(Math.sqrt(golpe) * Math.PI * 2) * 0.2
      let f = 1 - golpe
      f = 1 - f * f * f * f
      const g = Math.sin(f * Math.PI)
      const h = Math.sin(golpe * Math.PI) * -(cab.pitch - 0.7) * 0.75
      bdX -= g * 1.2 + h
      bdY += cuerpoY * 2
      bdZ += Math.sin(golpe * Math.PI) * -0.4
    }
    girar(p.cuerpo, 0, cuerpoY, 0)
    girar(p.cabeza, cab.pitch, cab.yaw, 0)
    girar(p.brazoDer, bdX, bdY, bdZ)
    girar(p.brazoIzq, biX, biY, biZ)
    girar(p.piernaDer, pdX, 0, 0)
    girar(p.piernaIzq, piX, 0, 0)
    // Los brazos y piernas siguen al cuerpo al girar en el golpe (como en el juego).
    p.brazoDer.position.x = -5 * PX * Math.cos(cuerpoY); p.brazoDer.position.z = 5 * PX * Math.sin(cuerpoY)
    p.brazoIzq.position.x = 5 * PX * Math.cos(cuerpoY); p.brazoIzq.position.z = -5 * PX * Math.sin(cuerpoY)
  }
}

// ── Aldeano ──────────────────────────────────────────────────────────────

/** VillagerModel de la 26.3 (sacado con javap del cliente). */
const MODELO_ALDEANO: Record<string, Parte> = {
  cabeza: {
    cajas: [{ o: [-4, -10, -4], t: [8, 10, 8], uv: [0, 0] }],
    hijos: {
      sombrero: {
        cajas: [{ o: [-4, -10, -4], t: [8, 10, 8], uv: [32, 0], infla: 0.51 }],
        hijos: { ala: { rot: [-Math.PI / 2, 0, 0], cajas: [{ o: [-8, -8, -6], t: [16, 16, 1], uv: [30, 47] }] } },
      },
      nariz: { pos: [0, -2, 0], cajas: [{ o: [-1, -1, -6], t: [2, 4, 2], uv: [24, 0] }] },
    },
  },
  cuerpo: {
    cajas: [{ o: [-4, 0, -3], t: [8, 12, 6], uv: [16, 20] }],
    hijos: { tunica: { cajas: [{ o: [-4, 0, -3], t: [8, 20, 6], uv: [0, 38], infla: 0.5 }] } },
  },
  brazos: {
    pos: [0, 3, -1], rot: [-0.75, 0, 0],
    cajas: [
      { o: [-8, -2, -2], t: [4, 8, 4], uv: [44, 22] },
      { o: [4, -2, -2], t: [4, 8, 4], uv: [44, 22], espejo: true },
      { o: [-4, 2, -2], t: [8, 4, 4], uv: [40, 38] },
    ],
  },
  piernaDer: { pos: [-2, 12, 0], cajas: [{ o: [-2, 0, -2], t: [4, 12, 4], uv: [0, 22] }] },
  piernaIzq: { pos: [2, 12, 0], cajas: [{ o: [-2, 0, -2], t: [4, 12, 4], uv: [0, 22], espejo: true }] },
}

export class Aldeano {
  readonly grupo = new THREE.Group()
  readonly sombra = new Sombra(0.5)
  private p: Record<string, THREE.Group>
  private mat: THREE.MeshBasicMaterial

  constructor(oficio: string, bioma = 'plains') {
    const tex = texturaCapas(['entity/villager/villager', `entity/villager/type/${bioma}`, `entity/villager/profession/${oficio}`])
    this.mat = materialEntidad(tex, { alphaTest: 0.5 }).mat
    const { raiz, piezas } = armarModelo(MODELO_ALDEANO, 64, 64, () => this.mat)
    this.p = piezas
    raiz.position.y = 24 * PX
    const modelo = new THREE.Group()
    modelo.add(raiz)
    modelo.scale.setScalar(ESCALA)
    this.grupo.add(modelo)
  }

  luz(c: [number, number, number]) {
    this.mat.color.setRGB(c[0], c[1], c[2])
  }

  poner(x: number, y: number, z: number, rumbo: number) {
    this.grupo.position.set(x, y, z)
    this.grupo.rotation.set(0, rumbo, 0)
    this.sombra.poner(x, y, z)
  }

  /** `niega`: el "no" con la cabeza de los aldeanos (0..1 de la sacudida). */
  pose(paso: number, andar: number, cabeza: { yaw: number; pitch: number }, niega = 0) {
    const f = paso * 0.6662
    girar(this.p.piernaDer, Math.cos(f) * 1.4 * andar * 0.5, 0, 0)
    girar(this.p.piernaIzq, Math.cos(f + Math.PI) * 1.4 * andar * 0.5, 0, 0)
    const sacude = niega > 0 ? 0.3 * Math.sin(niega * Math.PI * 6) * Math.sin(niega * Math.PI) : 0
    girar(this.p.cabeza, cabeza.pitch, cabeza.yaw, sacude)
  }
}

// ── Creeper ──────────────────────────────────────────────────────────────

export class Creeper {
  readonly grupo = new THREE.Group()
  readonly sombra = new Sombra(0.5)
  private cuerpo = new THREE.Group()
  private p: Record<string, THREE.Group>
  private mat: THREE.MeshBasicMaterial
  private u: { uBlanco: { value: number }; uRojo: { value: number } }

  constructor() {
    const { mat, u } = materialEntidad(texturaMC('entity/creeper/creeper'))
    this.mat = mat
    this.u = u
    // CreeperModel: cabeza 8×8×8, cuerpo 8×12×4, patas 4×6×4 (textura de 64×32).
    const pata = (x: number, z: number): Parte => ({ pos: [x, 18, z], cajas: [{ o: [-2, 0, -2], t: [4, 6, 4], uv: [0, 16] }] })
    const { raiz, piezas } = armarModelo({
      cabeza: { pos: [0, 6, 0], cajas: [{ o: [-4, -8, -4], t: [8, 8, 8], uv: [0, 0] }] },
      cuerpo: { pos: [0, 6, 0], cajas: [{ o: [-4, 0, -2], t: [8, 12, 4], uv: [16, 16] }] },
      pataDerAtras: pata(-2, 4), pataIzqAtras: pata(2, 4), pataDerFrente: pata(-2, -4), pataIzqFrente: pata(2, -4),
    }, 64, 32, () => this.mat)
    this.p = piezas
    raiz.position.y = 24 * PX
    this.cuerpo.add(raiz)
    this.grupo.add(this.cuerpo)
  }

  luz(c: [number, number, number]) {
    this.mat.color.setRGB(c[0], c[1], c[2])
  }

  /** Matriz del cuerpo en el mundo (para clavarle la flecha). Llama antes a grupo.updateMatrixWorld. */
  cuerpoMundo() {
    return this.cuerpo.matrixWorld.clone()
  }

  /**
   * `muerte` 0..1: se cae de lado como en LivingEntityRenderer (√(t·1.6) hasta 90°) y se pone rojo.
   * `daño` 0..1: el tinte rojo de cuando recibe un golpe.
   */
  poner(x: number, y: number, z: number, rumbo: number, muerte = 0) {
    this.grupo.position.set(x, y, z)
    this.grupo.rotation.set(0, rumbo, 0)
    const caida = Math.min(1, Math.sqrt(muerte * 1.6))
    this.cuerpo.rotation.z = caida * Math.PI / 2
    this.sombra.poner(x, y, z, 0, 1 - muerte * 0.5)
  }

  pose(paso: number, andar: number, hinchado: number, cabeza: { yaw: number; pitch: number }, tiempo: number, daño: number) {
    const a = Math.cos(paso * 0.6662) * 1.4 * andar
    girar(this.p.pataDerAtras, a, 0, 0)
    girar(this.p.pataIzqFrente, a, 0, 0)
    girar(this.p.pataIzqAtras, -a, 0, 0)
    girar(this.p.pataDerFrente, -a, 0, 0)
    girar(this.p.cabeza, cabeza.pitch, cabeza.yaw, 0)
    // CreeperRenderer.scale: se infla de lado, tiembla y parpadea en blanco cada vez más rápido.
    const temblor = 1 + Math.sin(tiempo * 100) * 0.01 * hinchado
    const h = hinchado * hinchado * hinchado * hinchado
    const lado = (1 + h * 0.4) * temblor, alto = (1 + h * 0.1) / temblor
    this.cuerpo.scale.set(lado, alto, lado)
    const parpadeo = Math.floor(hinchado * 10) % 2 === 1 ? 1 : 0
    this.u.uBlanco.value = hinchado > 0.05 ? parpadeo * THREE.MathUtils.clamp(hinchado, 0.5, 1) * 0.8 : 0
    this.u.uRojo.value = daño
  }
}

// ── Ítems en 3D ──────────────────────────────────────────────────────────

/** Sombra de cada cara del cubito, como la de los ítems del juego. */
const LUZ_CARA = { frente: 1, atras: 0.62, arriba: 0.9, abajo: 0.55, lado: 0.74 }

/**
 * Extruye un sprite de 16×16: cada píxel opaco es un cubito de 1 px de grueso con su color.
 * `ancla` es el píxel que queda en el origen (el mango de una herramienta, el centro de la flecha).
 * Sale con el sprite en el plano xy (x a la derecha, y arriba) y el grueso en z.
 */
export function extruir(nombre: string, ancla: [number, number] = [8, 8], escala = 1): THREE.BufferGeometry {
  const img = imagenMC(nombre)
  const g = new THREE.BufferGeometry()
  if (!img) return g
  const n = img.width
  const c = document.createElement('canvas')
  c.width = c.height = n
  const ctx = c.getContext('2d', { willReadFrequently: true })!
  ctx.drawImage(img, 0, 0, n, n, 0, 0, n, n)
  const d = ctx.getImageData(0, 0, n, n).data
  const opaco = (x: number, y: number) => x >= 0 && y >= 0 && x < n && y < n && d[(y * n + x) * 4 + 3] > 127
  const s = (escala * 16) / n / 16
  const pos: number[] = [], col: number[] = []
  const color = new THREE.Color()
  const quad = (a: number[], b: number[], cc: number[], dd: number[], luz: number) => {
    pos.push(...a, ...b, ...cc, ...a, ...cc, ...dd)
    for (let k = 0; k < 6; k++) col.push(color.r * luz, color.g * luz, color.b * luz)
  }
  const z0 = -0.5 * s, z1 = 0.5 * s
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      if (!opaco(x, y)) continue
      const q = (y * n + x) * 4
      color.setRGB(d[q] / 255, d[q + 1] / 255, d[q + 2] / 255, THREE.SRGBColorSpace)
      const xa = (x - ancla[0]) * s, xb = xa + s
      const ya = (ancla[1] - y - 1) * s, yb = ya + s
      quad([xa, ya, z1], [xb, ya, z1], [xb, yb, z1], [xa, yb, z1], LUZ_CARA.frente)
      quad([xb, ya, z0], [xa, ya, z0], [xa, yb, z0], [xb, yb, z0], LUZ_CARA.atras)
      if (!opaco(x, y - 1)) quad([xa, yb, z1], [xb, yb, z1], [xb, yb, z0], [xa, yb, z0], LUZ_CARA.arriba)
      if (!opaco(x, y + 1)) quad([xa, ya, z0], [xb, ya, z0], [xb, ya, z1], [xa, ya, z1], LUZ_CARA.abajo)
      if (!opaco(x - 1, y)) quad([xa, ya, z0], [xa, ya, z1], [xa, yb, z1], [xa, yb, z0], LUZ_CARA.lado)
      if (!opaco(x + 1, y)) quad([xb, ya, z1], [xb, ya, z0], [xb, yb, z0], [xb, yb, z1], LUZ_CARA.lado)
    }
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3))
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3))
  g.computeBoundingSphere()
  return g
}

/** Material de los ítems extruidos (los colores van en los vértices; `color` es la luz del lugar). */
export const materialItem = () => new THREE.MeshBasicMaterial({ vertexColors: true })

/** Ítem 3D con varias texturas que se cambian (el arco al tensarse). */
export class Item {
  readonly grupo = new THREE.Group()
  private mallas = new Map<string, THREE.Mesh>()
  private actual = ''
  constructor(nombres: string[], ancla: [number, number] = [8, 8], escala = 1) {
    const mat = materialItem()
    for (const n of nombres) {
      const m = new THREE.Mesh(extruir(n, ancla, escala), mat)
      m.visible = false
      this.mallas.set(n, m)
      this.grupo.add(m)
    }
    this.usar(nombres[0])
  }
  usar(nombre: string) {
    if (nombre === this.actual) return
    const antes = this.mallas.get(this.actual)
    if (antes) antes.visible = false
    const m = this.mallas.get(nombre)
    if (m) m.visible = true
    this.actual = nombre
  }
  luz(c: [number, number, number]) {
    for (const m of this.mallas.values()) (m.material as THREE.MeshBasicMaterial).color.setRGB(c[0], c[1], c[2])
  }
}
