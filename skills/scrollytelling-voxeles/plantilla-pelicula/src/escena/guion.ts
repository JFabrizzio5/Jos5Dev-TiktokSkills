/**
 * La película: dónde está cada quien, qué hace y dónde va la cámara en cada instante `T` (segundos
 * de película). El scroll solo mueve `T` (main.ts); todo lo demás se calcula aquí desde cero en cada
 * cuadro, así que se puede ir hacia atrás y hacia adelante sin estados raros.
 *
 * Tomas:
 *   0  aérea de la aldea al amanecer
 *   1  la cámara baja hasta Steve, que siembra una fila de trigo junto al canal
 *   2  "unos días después": el trigo crece; Alex llega con su arco
 *   3  a ras de pasto: el creeper sale del bosque
 *   4  de frente a Alex: levanta y tensa el arco
 *   5  la flecha sale hacia la cámara, pasa junto a ella y la cámara gira para seguirla
 *   6  persecución en cámara lenta detrás de la flecha (chispas de golpe crítico)
 *   7  impacto: el creeper se pone rojo, sale empujado, cae de lado y desaparece en humo; deja pólvora
 *   8  Steve llega con Alex y la cámara sube hasta ver toda la aldea
 */
import * as THREE from 'three'
import { GIRO, M, P, PISO, mallaCultivos, pisoEn, type DatosAldea } from './aldea'
import { Aldeano, Creeper, Humano, Item } from './entidades'
import { CELDA, Particulas, azar } from './particulas'
import type { Atlas } from './texturas'
import { colorEn, type Ambiente, type Luz, type Voxeles } from './voxeles'

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z)
/** Un punto del mundo (coordenadas de esta aldea). */
const W = V
/** Un punto relativo a Alex: `a` hacia el creeper, `b` a su derecha, `h` de altura. */
const L = (a: number, b: number, h: number) => P.alex.clone().addScaledVector(P.adelante, a).addScaledVector(P.derecha, b).setY(h)
/** Rumbo (giro en y) para mirar en la dirección `d`. */
const rumboDe = (d: THREE.Vector3) => Math.atan2(d.x, d.z)
const lim = THREE.MathUtils.clamp
const suave = (a: number, b: number, t: number) => THREE.MathUtils.smoothstep(t, a, b)
const tramoDe = (a: number, b: number, t: number) => lim((t - a) / (b - a), 0, 1)

/** Momentos clave (segundos de película). */
export const K = {
  siembra: [3.0, 7.4],
  crece: [7.8, 11.0],
  alexCamina: [7.0, 10.8],
  creeperCamina: [10.3, 16.2],
  levanta: [13.9, 14.4],
  tensa: [14.4, 16.0],
  suelta: 16.3,
  /** Cuando la flecha pasa junto a la cámara de la toma 4. */
  pasa: 17.25,
  impacto: 20.0,
  /** La animación de muerte dura un segundo (20 ticks) y luego sale el humo. */
  humo: 21.0,
  steveVa: [23.2, 25.6],
  fin: 30,
}

/** Cuánto scroll (en altos de pantalla) se lleva cada tramo: más peso = más lento. */
export const TRAMOS = [
  { hasta: 3.0, peso: 1.0 },
  { hasta: 7.6, peso: 1.5 },
  { hasta: 11.0, peso: 1.2 },
  { hasta: 13.9, peso: 1.2 },
  { hasta: 16.3, peso: 1.3 },
  { hasta: K.pasa + 0.1, peso: 1.4 },
  { hasta: K.impacto, peso: 2.8 },
  { hasta: 23.2, peso: 1.6 },
  { hasta: K.fin, peso: 1.8 },
]

/** Textos de cada capítulo (en pantalla mientras T esté en su rango). */
export const CAPITULOS = [
  { desde: 0.35, hasta: 2.8, titulo: 'Amanece en la aldea', texto: 'Los aldeanos salen a trabajar antes que nadie.' },
  { desde: 3.3, hasta: 7.4, titulo: 'Steve siembra', texto: 'Una fila nueva de trigo junto al canal.' },
  { desde: 7.9, hasta: 10.9, titulo: 'Unos días después', texto: 'El trigo ya creció. Alex llega con su arco.' },
  { desde: 11.3, hasta: 13.8, titulo: 'Algo sale del bosque', texto: 'Ssss…' },
  { desde: 14.0, hasta: 16.2, titulo: 'Alex tensa el arco', texto: '' },
  { desde: 17.6, hasta: 19.7, titulo: 'Un solo disparo', texto: '' },
  { desde: 21.3, hasta: 23.1, titulo: 'Ni alcanzó a explotar', texto: 'Deja su pólvora en el pasto.' },
  { desde: 24.6, hasta: 30, titulo: 'Otra mañana tranquila', texto: 'Jos5 SMP' },
]

type Toma = { pos: THREE.Vector3; mira: THREE.Vector3; fov: number }

/** Donde está el herrero, junto al pozo (coordenadas de esta aldea). */
const HERRERO = W(51.3, 0, 103.8)

/** Recorre una lista de puntos a velocidad pareja entre t0 y t1. Devuelve posición, rumbo y distancia andada. */
function recorrido(puntos: THREE.Vector3[], t0: number, t1: number, T: number) {
  const largos = puntos.slice(1).map((p, i) => p.distanceTo(puntos[i]))
  const total = largos.reduce((a, b) => a + b, 0)
  const d = tramoDe(t0, t1, T) * total
  let resto = d
  for (let i = 0; i < largos.length; i++) {
    if (resto <= largos[i] || i === largos.length - 1) {
      const k = largos[i] ? Math.min(1, resto / largos[i]) : 0
      const pos = puntos[i].clone().lerp(puntos[i + 1], k)
      const dir = puntos[i + 1].clone().sub(puntos[i])
      return { pos, rumbo: Math.atan2(dir.x, dir.z), andado: d, andando: T > t0 && T < t1 }
    }
    resto -= largos[i]
  }
  return { pos: puntos[0].clone(), rumbo: 0, andado: 0, andando: false }
}

/** Giro de cabeza (en la convención del juego) para que alguien parado en `desde` con `rumbo` vea `a`. */
function mirar(desde: THREE.Vector3, ojos: number, rumbo: number, a: THREE.Vector3, tope = 1.2) {
  const dx = a.x - desde.x, dz = a.z - desde.z, dy = a.y - (desde.y + ojos)
  let yaw = Math.atan2(dx, dz) - rumbo
  yaw = Math.atan2(Math.sin(yaw), Math.cos(yaw))
  return { yaw: -lim(yaw, -tope, tope), pitch: -Math.atan2(dy, Math.hypot(dx, dz)) }
}

/** Ángulo intermedio por el camino corto. */
function mezclaAng(a: number, b: number, k: number) {
  const d = Math.atan2(Math.sin(b - a), Math.cos(b - a))
  return a + d * k
}

export class Pelicula {
  readonly steve = new Humano('entity/player/wide/steve', false)
  readonly alex = new Humano('entity/player/slim/alex', true)
  readonly creeper = new Creeper()
  readonly aldeanos = {
    granjero: new Aldeano('farmer'),
    bibliotecario: new Aldeano('librarian'),
    herrero: new Aldeano('armorer'),
    flechero: new Aldeano('fletcher'),
  }
  readonly particulas = new Particulas()
  private azada = new Item(['item/iron_hoe'], [4, 11])
  private arco = new Item(['item/bow', 'item/bow_pulling_0', 'item/bow_pulling_1', 'item/bow_pulling_2'], [4, 4])
  private flecha = new Item(['item/arrow'], [8, 8], 0.95)
  private polvora = new Item(['item/gunpowder'], [8, 8], 0.5)
  private cultivos: ReturnType<typeof mallaCultivos>
  /** Flecha clavada: su pose dentro del cuerpo del creeper. */
  private clavada = new THREE.Matrix4()
  private sacudida = new THREE.Vector3()
  /** Centro de la granja de la escena (la órbita del trigo que crece). */
  private centroGranja: THREE.Vector3
  /** Ancho/alto de la pantalla: en vertical la persecución va más atrás y más arriba. */
  private aspecto = 1.6

  constructor(escena: THREE.Scene, private v: Voxeles, private luz: Luz, private amb: Ambiente, datos: DatosAldea, atlas: Atlas) {
    const g = datos.marcas.granja.caja
    this.centroGranja = V((g[0] + g[3] + 1) / 2, PISO, (g[2] + g[5] + 1) / 2)
    this.cultivos = mallaCultivos(v, luz, amb, datos, atlas, (x, z) => this.cuandoSiembra(x, z))
    this.cultivos.u.uCreceIni.value = K.crece[0]
    this.cultivos.u.uCreceFin.value = K.crece[1]
    escena.add(this.cultivos.malla)

    // Herramientas en la mano: el mango hacia el frente y la punta hacia arriba (ver extruir()).
    // `torcer` gira el ítem sobre el eje del brazo que apunta hacia arriba al apuntar (z del brazo):
    // el arco va un poco de lado para que se vea desde el frente (como en tercera persona del juego).
    const enMano = (item: Item, mano: THREE.Group, torcer = 0) => {
      const s = Math.SQRT1_2
      const m = new THREE.Matrix4().makeBasis(V(0, s, s), V(0, -s, s), V(1, 0, 0))
      item.grupo.quaternion.setFromAxisAngle(V(0, 0, 1), torcer).multiply(new THREE.Quaternion().setFromRotationMatrix(m))
      mano.add(item.grupo)
    }
    enMano(this.azada, this.steve.manoDer)
    enMano(this.arco, this.alex.manoDer, 0.6)

    for (const e of [this.steve, this.alex, this.creeper, ...Object.values(this.aldeanos)]) escena.add(e.grupo, e.sombra.malla)
    escena.add(this.flecha.grupo, this.polvora.grupo, this.particulas.puntos)

    // Pose de la flecha clavada, relativa al cuerpo del creeper en el momento del impacto.
    const fin = this.flechaEn(K.impacto)
    const mundoFlecha = new THREE.Matrix4().compose(fin.pos.clone().addScaledVector(fin.dir, -0.25), this.orientarFlecha(fin.dir, 0.35 * Math.sin((K.impacto - K.suelta) * 1.6)), new THREE.Vector3(1, 1, 1))
    const cuerpo = new THREE.Matrix4().compose(P.creeperPara, new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), rumboDe(P.adelante.clone().negate())), new THREE.Vector3(1, 1, 1))
    this.clavada.copy(cuerpo.invert().multiply(mundoFlecha))
  }

  /** Cuándo Steve siembra la planta de (x, z): al pasar junto a ella. Las demás ya estaban. */
  private cuandoSiembra(x: number, z: number) {
    if (!P.fila.some((p) => Math.floor(p.x) === x && Math.floor(p.z) === z)) return -1e4
    const [s0, s1] = K.siembra
    const camino = P.steveHasta.clone().sub(P.steveDesde)
    const avance = V(x + 0.5, 0, z + 0.5).sub(P.steveDesde).setY(0).dot(camino) / camino.lengthSq()
    return s0 + (avance - 0.01) * (s1 - s0)
  }

  /** Trayectoria de la flecha: de la mano de Alex al cuerpo del creeper, con su parábola. */
  private flechaEn(T: number) {
    const ini = L(0.6, 0.22, PISO + 1.38)
    const fin = L(14.9, 0, PISO + 1.05)
    const s = tramoDe(K.suelta, K.impacto, T)
    const arco = 0.45
    const pos = ini.clone().lerp(fin, s)
    pos.y += 4 * arco * s * (1 - s)
    const dir = fin.clone().sub(ini)
    dir.y += 4 * arco * (1 - 2 * s)
    return { pos, dir: dir.normalize(), s }
  }

  /** La punta del sprite (arriba a la derecha) hacia `dir`; `giro` la hace rodar sobre su eje. */
  private orientarFlecha(dir: THREE.Vector3, giro: number) {
    const arriba = V(0, 1, 0).addScaledVector(dir, -dir.y).normalize().applyAxisAngle(dir, giro)
    const s = Math.SQRT1_2
    const x = dir.clone().sub(arriba).multiplyScalar(s)
    const y = dir.clone().add(arriba).multiplyScalar(s)
    const z = x.clone().cross(y)
    return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z))
  }

  private luzEn(p: THREE.Vector3): [number, number, number] {
    return colorEn(this.v, this.luz, this.amb, p.x, p.y + 0.6, p.z)
  }

  private suelo(x: number, z: number) {
    // Desde la altura de los pies: así nadie acaba encima de un techo o del muro sobre una puerta.
    return pisoEn(this.v, x, z, PISO)
  }

  actualizar(T: number, tiempo: number, camara: THREE.PerspectiveCamera, aspecto: number) {
    this.cultivos.u.uT.value = T
    this.aspecto = aspecto
    const pCreeper = this.ponerCreeper(T, tiempo)
    this.ponerSteve(T, tiempo, pCreeper)
    this.ponerAlex(T, tiempo, pCreeper)
    this.ponerAldeanos(T, tiempo, pCreeper)
    const f = this.ponerFlecha(T)
    this.ponerPolvora(T, tiempo, pCreeper)
    this.ponerParticulas(T, tiempo, pCreeper)
    this.camara(T, camara, aspecto, f, pCreeper)
  }

  // ── Personajes ──

  private ponerSteve(T: number, tiempo: number, creeper: THREE.Vector3) {
    const [s0, s1] = K.siembra
    const haciaFila = P.fila[0] ? P.fila[0].z - P.steveDesde.z : 1
    let pos: THREE.Vector3, rumbo: number, andar = 0, paso = 0, golpe = 0
    let objetivo = V(0, 0, 0)
    if (T < K.steveVa[0]) {
      const r = recorrido([P.steveDesde, P.steveHasta], s0, s1, T)
      pos = r.pos
      rumbo = r.rumbo
      paso = r.andado * 4
      andar = r.andando ? 0.6 : 0
      // Un golpe de azada al pasar junto a cada planta de la fila.
      const dir = P.steveHasta.clone().sub(P.steveDesde).normalize()
      for (const planta of P.fila) {
        const g = (planta.clone().sub(pos).dot(dir) * -1 + 0.35) / 0.55
        if (g > 0 && g < 1 && r.andando) golpe = g
      }
      objetivo = r.andando || T < s0 ? pos.clone().addScaledVector(dir, 0.8).setZ(pos.z + haciaFila) : M(44, PISO, 55)
      if (T > 11.6) objetivo = creeper.clone().setY(PISO + 1.2)
      if (T > K.humo + 0.3) objetivo = this.alex.grupo.position.clone().setY(PISO + 1.5)
      if (!r.andando && T > s1) rumbo = mezclaAng(r.rumbo, Math.atan2(objetivo.x - pos.x, objetivo.z - pos.z), suave(s1, s1 + 0.6, T) * 0.7)
    } else {
      const r = recorrido([P.steveHasta, M(48.2, PISO, 58.6), L(-1.25, 1.35, PISO)], K.steveVa[0], K.steveVa[1], T)
      pos = r.pos
      const haciaAlex = Math.atan2(P.alex.x - pos.x, P.alex.z - pos.z)
      rumbo = r.andando ? r.rumbo : mezclaAng(r.rumbo, haciaAlex, suave(K.steveVa[1], K.steveVa[1] + 0.5, T))
      paso = r.andado * 4
      andar = r.andando ? 0.85 : 0
      objetivo = this.alex.grupo.position.clone().setY(PISO + 1.5)
    }
    pos.y = this.suelo(pos.x, pos.z)
    this.steve.poner(pos.x, pos.y, pos.z, rumbo)
    this.steve.pose({ paso, andar, golpe, tiempo, cabeza: mirar(pos, 1.6, rumbo, objetivo) })
    this.steve.luz(this.luzEn(pos))
    this.azada.luz(this.luzEn(pos))
  }

  private ponerAlex(T: number, tiempo: number, creeper: THREE.Vector3) {
    const r = recorrido([W(50.0, PISO, 106.5), W(48.6, PISO, 108.2), W(34.0, PISO, 108.2), P.alex], K.alexCamina[0], K.alexCamina[1], T)
    const pos = r.pos
    pos.y = this.suelo(pos.x, pos.z)
    let rumbo = r.andando || T < K.alexCamina[0] ? r.rumbo : mezclaAng(r.rumbo, rumboDe(P.adelante), suave(K.alexCamina[1], K.alexCamina[1] + 0.8, T))
    // Antes de irse platica con el herrero junto al pozo.
    let objetivo = T < K.alexCamina[0] ? HERRERO.clone().setY(PISO + 1.4) : L(4, 0, PISO + 1.4)
    if (T > 11.4) objetivo = creeper.clone().setY(PISO + 1.6 + 0.9 * suave(K.levanta[0], K.levanta[1], T) * (T < K.impacto ? 1 : 0))
    if (T > K.steveVa[0] + 0.6) objetivo = this.steve.grupo.position.clone().setY(PISO + 1.5)
    if (T < K.alexCamina[0]) rumbo = Math.atan2(HERRERO.x - pos.x, HERRERO.z - pos.z)
    const arco = T < K.suelta + 0.5 ? suave(K.levanta[0], K.levanta[1], T) : 1 - suave(K.suelta + 0.5, K.suelta + 1.3, T)
    // Texturas del arco: tenso en tres pasos (como al jalarlo en el juego).
    const tension = tramoDe(K.tensa[0], K.tensa[1], T)
    this.arco.usar(T < K.tensa[0] || T >= K.suelta ? 'item/bow' : tension < 0.4 ? 'item/bow_pulling_0' : tension < 0.8 ? 'item/bow_pulling_1' : 'item/bow_pulling_2')
    this.alex.poner(pos.x, pos.y, pos.z, rumbo)
    this.alex.pose({ paso: r.andado * 4, andar: r.andando ? 0.7 : 0, arco, tiempo, cabeza: mirar(pos, 1.55, rumbo, objetivo) })
    this.alex.luz(this.luzEn(pos))
    this.arco.luz(this.luzEn(pos))
  }

  private ponerCreeper(T: number, tiempo: number): THREE.Vector3 {
    const [c0, c1] = K.creeperCamina
    const r = recorrido([P.creeperSale, L(20, -0.5, PISO), P.creeperPara], c0, c1, T)
    const pos = r.pos
    // Empujón del flechazo y saltito.
    const golpe = tramoDe(K.impacto, K.impacto + 0.35, T)
    pos.addScaledVector(P.adelante, 0.75 * (1 - (1 - golpe) * (1 - golpe)))
    const salto = T > K.impacto ? Math.max(0, Math.sin(golpe * Math.PI)) * 0.35 : 0
    const suelo = this.suelo(pos.x, pos.z)
    pos.y = suelo + salto
    const muerte = tramoDe(K.impacto, K.humo, T)
    const vivo = T < K.humo
    this.creeper.grupo.visible = vivo
    this.creeper.sombra.malla.visible = vivo
    const rumbo = r.andando ? r.rumbo : rumboDe(P.adelante.clone().negate())
    this.creeper.poner(pos.x, pos.y, pos.z, rumbo, muerte)
    this.creeper.sombra.poner(pos.x, suelo, pos.z, salto, vivo ? 1 : 0)
    // Se hincha al ver a Alex; el flechazo lo corta.
    const hincha = T < K.impacto ? lim((T - c1 + 0.2) / 5.2, 0, 1) : 0
    const daño = T >= K.impacto ? 1 : 0
    const cabeza = { yaw: Math.sin(tiempo * 0.7) * 0.15 * (r.andando ? 1 : 0.3), pitch: T > c1 ? -0.1 : 0 }
    this.creeper.pose(r.andado * 4, r.andando ? 0.55 : 0, hincha, cabeza, tiempo, daño)
    this.creeper.luz(this.luzEn(pos))
    return pos.clone().setY(suelo)
  }

  private ponerAldeanos(T: number, tiempo: number, _creeper: THREE.Vector3) {
    const a = this.aldeanos
    // Granjero: va y viene por el camino junto a la granja, mirando la siembra.
    {
      const vuelta = (T * 0.22) % 2
      const ida = vuelta < 1 ? vuelta : 2 - vuelta
      const pos = W(48.5, PISO, 110.6 + ida * 5.2)
      const andando = Math.abs((T * 0.22) % 1 - 0.5) < 0.42
      const rumbo = vuelta < 1 ? 0 : Math.PI
      pos.y = this.suelo(pos.x, pos.z)
      a.granjero.poner(pos.x, pos.y, pos.z, rumbo)
      a.granjero.pose(T * 2.2, andando ? 0.5 : 0, mirar(pos, 1.6, rumbo, this.steve.grupo.position.clone().setY(PISO + 1.4), 1.0))
      a.granjero.luz(this.luzEn(pos))
    }
    // Bibliotecario: baja por la calle hacia el pozo.
    {
      const r = recorrido([W(56.4, PISO, 70), W(56.4, PISO, 98.5)], -2, 30, T)
      const pos = r.pos
      pos.y = this.suelo(pos.x, pos.z)
      a.bibliotecario.poner(pos.x, pos.y, pos.z, r.rumbo)
      a.bibliotecario.pose(r.andado * 4, r.andando ? 0.5 : 0, { yaw: Math.sin(tiempo * 0.4) * 0.5, pitch: 0 })
      a.bibliotecario.luz(this.luzEn(pos))
    }
    // Herrero: junto al pozo, platica con Alex y luego ve a todos lados.
    {
      const pos = HERRERO.clone()
      pos.y = this.suelo(pos.x, pos.z)
      const rumbo = Math.PI * 0.75
      const objetivo = T < K.alexCamina[0] + 1 ? this.alex.grupo.position.clone().setY(PISO + 1.5) : W(56.5 + Math.sin(tiempo * 0.4) * 6, PISO + 1.4, 112)
      a.herrero.poner(pos.x, pos.y, pos.z, rumbo)
      a.herrero.pose(0, 0, mirar(pos, 1.6, rumbo, objetivo, 1.0))
      a.herrero.luz(this.luzEn(pos))
    }
    // Flechero: camina hacia la calle y se queda viendo pasar a la gente.
    {
      const r = recorrido([W(60.0, PISO, 99.0), W(58.2, PISO, 97.4), W(57.6, PISO, 96.0)], 4, 9, T)
      const pos = r.pos
      pos.y = this.suelo(pos.x, pos.z)
      const rumbo = r.andando ? r.rumbo : -2.4
      a.flechero.poner(pos.x, pos.y, pos.z, rumbo)
      a.flechero.pose(r.andado * 4, r.andando ? 0.5 : 0, { yaw: Math.sin(tiempo * 0.5) * 0.4, pitch: 0 })
      a.flechero.luz(this.luzEn(pos))
    }
  }

  // ── Flecha, pólvora y partículas ──

  private ponerFlecha(T: number) {
    const f = this.flechaEn(T)
    const g = this.flecha.grupo
    g.visible = T >= K.suelta && T < K.humo
    if (T < K.impacto) {
      // Se mece un poco sobre su eje: así se ve que es un ítem en 3D.
      g.position.copy(f.pos)
      g.quaternion.copy(this.orientarFlecha(f.dir, 0.35 * Math.sin((T - K.suelta) * 1.6)))
    } else {
      // Clavada: sigue al creeper (empujón y caída).
      this.creeper.grupo.updateMatrixWorld(true)
      const m = this.creeper.cuerpoMundo().multiply(this.clavada)
      m.decompose(g.position, g.quaternion, g.scale)
      g.scale.set(1, 1, 1)
    }
    this.flecha.luz(this.luzEn(f.pos))
    return f
  }

  private ponerPolvora(T: number, tiempo: number, creeper: THREE.Vector3) {
    const g = this.polvora.grupo
    g.visible = T >= K.humo
    if (!g.visible) return
    const t = T - K.humo
    // Sale disparada un poco hacia arriba, cae y se queda flotando y girando como cualquier ítem tirado.
    const caida = Math.min(t, 0.42)
    const y = Math.max(0, 0.45 + 2.6 * caida - 9 * caida * caida)
    const flota = t > 0.42 ? Math.sin(tiempo * 2) * 0.1 + 0.1 : 0
    g.position.set(creeper.x + 0.25 * Math.min(t, 0.42), creeper.y + 0.13 + y + flota, creeper.z + 0.15 * Math.min(t, 0.42))
    g.rotation.set(0, tiempo * 1.0, 0)
    this.polvora.luz(this.luzEn(g.position))
  }

  private ponerParticulas(T: number, tiempo: number, creeper: THREE.Vector3) {
    const p = this.particulas
    p.empezar()
    // Chispas de golpe crítico detrás de la flecha (un arco tensado al máximo las suelta en cada tick).
    if (T > K.suelta) {
      const hasta = Math.min(T, K.impacto)
      for (let i = 0, ts = K.suelta; ts <= hasta; i++, ts += 0.035) {
        const edad = T - ts
        const vida = 0.55 + azar(i, 1) * 0.3
        if (edad > vida) continue
        const o = this.flechaEn(ts).pos
        const k = edad / vida
        p.agregar(
          o.x + (azar(i, 2) - 0.5) * 0.25 + (azar(i, 5) - 0.5) * edad * 0.6,
          o.y + (azar(i, 3) - 0.5) * 0.25 + edad * 0.15,
          o.z + (azar(i, 4) - 0.5) * 0.25 + (azar(i, 6) - 0.5) * edad * 0.6,
          0.16 * (1 - k * 0.6), CELDA.CRITICO, 1, 1, 1, 1,
        )
      }
    }
    // Estallido de chispas al pegar.
    if (T >= K.impacto && T < K.impacto + 0.8) {
      const edad = T - K.impacto
      const c = this.flechaEn(K.impacto).pos
      for (let i = 0; i < 18; i++) {
        const a = azar(i, 11) * Math.PI * 2, b = (azar(i, 12) - 0.3) * 1.6
        const vel = 2 + azar(i, 13) * 2.5
        p.agregar(c.x + Math.cos(a) * Math.cos(b) * vel * edad, c.y + Math.sin(b) * vel * edad - 2 * edad * edad, c.z + Math.sin(a) * Math.cos(b) * vel * edad, 0.18 * (1 - edad / 0.8), CELDA.CRITICO)
      }
    }
    // Humo al morir (el "poof" del juego: nubes que se encogen de generic_7 a generic_0).
    if (T >= K.humo && T < K.humo + 2.2) {
      const edad = T - K.humo
      for (let i = 0; i < 24; i++) {
        const vida = 0.6 + azar(i, 21) * 1.4
        if (edad > vida) continue
        const k = edad / vida
        const gris = 0.7 + azar(i, 22) * 0.3
        const sx = (azar(i, 23) - 0.5) * 0.9, sz = (azar(i, 24) - 0.5) * 0.9, sy = azar(i, 25) * 1.4
        p.agregar(creeper.x + sx + sx * edad * 0.6, creeper.y + 0.2 + sy + edad * 0.35, creeper.z + sz + sz * edad * 0.6, 0.8 + azar(i, 26) * 0.5, CELDA.HUMO + 7 - Math.min(7, Math.floor(k * 8)), gris, gris, gris)
      }
    }
    // Aldeanos contentos al final: brillitos verdes alrededor de la cabeza.
    if (T > 23.8) {
      for (const [n, ald] of [this.aldeanos.granjero, this.aldeanos.herrero, this.aldeanos.flechero].entries()) {
        const c = ald.grupo.position
        for (let i = 0; i < 6; i++) {
          const ciclo = 1.1
          const fase = (tiempo + i * (ciclo / 6) + n * 0.37) % ciclo
          const id = Math.floor((tiempo + i * (ciclo / 6) + n * 0.37) / ciclo) * 7 + i + n * 101
          p.agregar(c.x + (azar(id, 1) - 0.5) * 1.1, c.y + 1.3 + azar(id, 2) * 0.9 + fase * 0.25, c.z + (azar(id, 3) - 0.5) * 1.1, 0.16 * (1 - fase / ciclo), CELDA.BRILLO)
        }
      }
    }
    p.terminar()
  }

  // ── Cámara ──

  private camara(T: number, cam: THREE.PerspectiveCamera, aspecto: number, flecha: { pos: THREE.Vector3; dir: THREE.Vector3 }, creeper: THREE.Vector3) {
    let toma = this.toma(T, flecha, creeper)
    // Las tomas que se encadenan sin corte se mezclan unos instantes.
    for (const [corte, dura] of [[K.pasa + 0.1, 0.0], [K.impacto, 0.7]] as const) {
      if (dura > 0 && T >= corte && T < corte + dura) {
        const antes = this.toma(corte - 0.0001, this.flechaEn(corte - 0.0001), creeper)
        const k = suave(corte, corte + dura, T)
        toma = { pos: antes.pos.lerp(toma.pos, k), mira: antes.mira.lerp(toma.mira, k), fov: THREE.MathUtils.lerp(antes.fov, toma.fov, k) }
      }
    }
    // Sacudida corta al pegar la flecha.
    if (T > K.impacto && T < K.impacto + 0.45) {
      const f = (1 - (T - K.impacto) / 0.45) * 0.06
      this.sacudida.set(Math.sin(T * 91) * f, Math.sin(T * 73 + 1) * f, Math.sin(T * 67 + 2) * f)
      toma.pos.add(this.sacudida)
    }
    cam.position.copy(toma.pos)
    cam.lookAt(toma.mira)
    // En vertical (celular) abre el lente para que quepa la escena.
    cam.fov = aspecto < 1 ? toma.fov * (1 + (1 - aspecto) * 0.6) : toma.fov
    cam.updateProjectionMatrix()
  }

  private toma(T: number, flecha: { pos: THREE.Vector3; dir: THREE.Vector3 }, creeper: THREE.Vector3): Toma {
    const cabezaSteve = this.steve.grupo.position.clone().add(V(0, 1.45, 0))
    const cabezaAlex = this.alex.grupo.position.clone().add(V(0, 1.5, 0))
    // 0 · Aérea
    if (T < K.siembra[0]) {
      const k = suave(0, K.siembra[0], T)
      return { pos: W(100, 48, 40).lerp(W(64, 28, 84), k), mira: P.pozo.clone().setY(10).lerp(W(42, 11, 112), k), fov: 52 }
    }
    // 1 · Baja hasta Steve
    if (T < 7.6) {
      const k = suave(K.siembra[0], 7.6, T)
      const curva = new THREE.CatmullRomCurve3([W(64, 28, 84), M(36, 18, 74), M(41.5, 13.9, 66.5), M(44.6, 12.75, 64.3)], false, 'centripetal')
      const mira = W(42, 11, 112).lerp(cabezaSteve, suave(0, 0.45, k))
      return { pos: curva.getPoint(k), mira, fov: THREE.MathUtils.lerp(52, 44, k) }
    }
    // 2 · El trigo crece; Alex llega
    if (T < 11.0) {
      const k = tramoDe(7.6, 11.0, T)
      const ang = THREE.MathUtils.lerp(-0.6, 0.15, k) + GIRO
      const c = this.centroGranja
      const radio = THREE.MathUtils.lerp(13, 11.5, k)
      return { pos: c.clone().add(V(Math.sin(ang) * radio, THREE.MathUtils.lerp(9, 7, k), Math.cos(ang) * radio)), mira: c.clone().addScaledVector(P.adelante, 1.5).setY(PISO + 0.4), fov: 48 }
    }
    // 3 · El creeper sale del bosque (a ras de pasto)
    if (T < K.levanta[0]) {
      const k = tramoDe(11.0, K.levanta[0], T)
      const pos = L(12.6, 2.6, PISO + 0.55).lerp(L(12.0, 2.8, PISO + 0.6), k)
      return { pos, mira: creeper.clone().add(V(0, 1.15, 0)), fov: 40 }
    }
    // 4 · De frente a Alex
    if (T < K.suelta) {
      const k = suave(K.levanta[0], K.suelta, T)
      return { pos: M(54.8, PISO + 1.36, 57.3).lerp(M(53.9, PISO + 1.3, 57.15), k), mira: cabezaAlex.clone().add(V(0, -0.12, 0.1)), fov: THREE.MathUtils.lerp(36, 31, k) }
    }
    const fija = M(53.9, PISO + 1.3, 57.15)
    // 5 · La flecha viene, pasa junto a la cámara y ésta gira para seguirla
    if (T < K.pasa + 0.1) {
      const vista = cabezaAlex.clone().add(V(0, -0.1, 0.1)).lerp(flecha.pos, suave(K.suelta, K.suelta + 0.25, T))
      // Ya que pasó, la vista se va hacia adelante de la flecha (el giro de la cámara).
      // Igual que el arranque de la persecución, para que no brinque la mira en el corte.
      const adelante = flecha.pos.clone().addScaledVector(flecha.dir, this.aspecto < 1 ? 1.0 : 1.6)
      vista.lerp(adelante, suave(K.pasa - 0.08, K.pasa + 0.1, T))
      return { pos: fija, mira: vista, fov: 31 + 15 * suave(K.pasa - 0.25, K.pasa + 0.1, T) }
    }
    // 6 · Persecución: detrás y a un lado de la flecha; al final se queda atrás para ver el golpe
    if (T < K.impacto) {
      const lado = V(0, 1, 0).cross(flecha.dir).normalize()
      const vertical = this.aspecto < 1
      const [atras, aLado, arriba, adelante] = vertical ? [1.7, 0.45, 0.75, 3.2] : [1.2, 0.9, 0.4, 1.6]
      const sigue = flecha.pos.clone().addScaledVector(flecha.dir, -atras).addScaledVector(lado, -aLado).add(V(0, arriba, 0))
      const k = suave(K.pasa + 0.1, K.pasa + 0.9, T)
      const pos = fija.clone().lerp(sigue, k)
      // Últimas décimas: la cámara frena y deja que la flecha se adelante.
      const frena = suave(K.impacto - 0.75, K.impacto, T)
      const freno = this.flechaEn(K.impacto - 0.75).pos.addScaledVector(flecha.dir, -atras).addScaledVector(lado, -aLado).add(V(0, arriba, 0))
      pos.lerp(freno, frena)
      const mira = flecha.pos.clone().addScaledVector(flecha.dir, THREE.MathUtils.lerp(vertical ? 1.0 : 1.6, adelante, k)).lerp(creeper.clone().add(V(0, 1, 0)), frena * 0.8)
      return { pos, mira, fov: THREE.MathUtils.lerp(46, 40, k) + 6 * frena }
    }
    // 7 · Impacto y muerte: gira despacio alrededor del creeper
    if (T < 23.2) {
      const k = tramoDe(K.impacto, 23.2, T)
      const ang = THREE.MathUtils.lerp(-1.75, -0.55, suave(0, 1, k)) + GIRO
      const c = creeper.clone()
      return { pos: c.clone().add(V(Math.sin(ang) * 4.6, 1.7 + k * 0.6, Math.cos(ang) * 4.6)), mira: c.add(V(0, 0.65, 0)), fov: 45 }
    }
    // 8 · Steve llega con Alex y la cámara sube hasta ver la aldea
    const k = suave(23.2, K.fin, T)
    const curva = new THREE.CatmullRomCurve3([M(55.5, PISO + 1.9, 61.5), M(57, PISO + 4, 65), W(18, 24, 130), W(8, 36, 150)], false, 'centripetal')
    const juntos = cabezaAlex.clone().lerp(cabezaSteve, 0.5).add(V(0, -0.3, 0))
    return { pos: curva.getPoint(k), mira: juntos.lerp(P.pozo.clone().setY(10), suave(0.35, 1, k)), fov: THREE.MathUtils.lerp(42, 55, k) }
  }
}
