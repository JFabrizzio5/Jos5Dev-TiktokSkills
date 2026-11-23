/**
 * Un solo canvas: la aldea (bloques con luz horneada), los personajes, partículas, cielo y nubes,
 * y encima un velo con viñeta (oscurece las orillas como en cine y deja leer el título del inicio).
 *
 * Para gastar poco: sin luces ni sombras de three (todo va horneado en colores de vértice),
 * densidad de píxeles con tope, y cuando el scroll está quieto dibuja a 30 cuadros por segundo.
 * Se detiene si el canvas no está en pantalla o la pestaña está oculta.
 */
import * as THREE from 'three'
import { armarMundo, MUNDO, PISO, type DatosAldea } from './aldea'
import { Cielo, CIELO } from './cielo'
import { Pelicula } from './guion'
import { VERDE_PASTO, animarAgua, crearAtlas, imagenMC } from './texturas'
import { iluminar, mallar, type Ambiente } from './voxeles'

/** Luz horneada: base, luz del cielo (blanca de día) y luz cálida de fuentes (no hay en esta escena). */
const AMBIENTE: Ambiente = { ambiente: [0.07, 0.07, 0.085], cielo: [0.93, 0.93, 0.915], calido: [0.95, 0.75, 0.45] }

export type Estado = { T: number; velo: number }
const TROZO = 32

/**
 * Pasto que sigue más allá de la rejilla hasta la niebla: un plano con un hueco del tamaño de la
 * aldea y la textura del pasto repetida (una vez por bloque). Así las tomas aéreas no muestran la
 * orilla del mundo. La orilla de la rejilla es plana (aldea.ts) para que empalmen.
 */
function pisoInfinito() {
  const img = imagenMC('block/grass_block_top')
  const c = document.createElement('canvas')
  c.width = c.height = 16
  const ctx = c.getContext('2d')!
  if (img) ctx.drawImage(img, 0, 0, 16, 16, 0, 0, 16, 16)
  const tex = new THREE.CanvasTexture(c)
  tex.magFilter = tex.minFilter = THREE.NearestFilter
  tex.generateMipmaps = false
  tex.colorSpace = THREE.SRGBColorSpace
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping
  // En el plano xy con y = −z (después se acuesta con rotateX).
  const R = 600
  const forma = new THREE.Shape().moveTo(-R, -R).lineTo(R, -R).lineTo(R, R).lineTo(-R, R).lineTo(-R, -R)
  forma.holes.push(new THREE.Path().moveTo(0, 0).lineTo(0, -MUNDO.D).lineTo(MUNDO.W, -MUNDO.D).lineTo(MUNDO.W, 0).lineTo(0, 0))
  const piso = new THREE.Mesh(
    new THREE.ShapeGeometry(forma).rotateX(-Math.PI / 2),
    // Un poco más oscuro que el pasto: adentro de la aldea el pasto alto oscurece el piso.
    new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(VERDE_PASTO).multiplyScalar(0.85) }),
  )
  piso.position.y = PISO
  return piso
}

export class Motor {
  readonly estado: Estado = { T: 0, velo: 0.45 }
  quieto = false
  pelicula!: Pelicula
  private renderer: THREE.WebGLRenderer
  private escena = new THREE.Scene()
  private camara = new THREE.PerspectiveCamera(50, 1, 0.05, 1200)
  private cielo = new Cielo()
  private planos = new THREE.Scene()
  private camPlano = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
  private velo: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>
  private reloj = new THREE.Timer()
  private raf = 0
  private pausado = false
  private w = 1
  private h = 1
  private dpr = 1
  private ultimoT = -1
  private quietoDesde = 0
  private impar = false

  constructor(private canvas: HTMLCanvasElement, movil: boolean) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: !movil, powerPreference: 'high-performance' })
    this.renderer.autoClear = false
    this.renderer.info.autoReset = false
    // Con ?video (grabar-video.cjs) no hay tope: el video sale a la densidad real (1080×1920 con densidad 2).
    const video = new URLSearchParams(location.search).has('video')
    this.dpr = video ? window.devicePixelRatio || 1 : Math.min(window.devicePixelRatio || 1, movil ? 1.5 : 1.5)
    this.renderer.setPixelRatio(this.dpr)
    this.reloj.connect(document)
    this.escena.fog = new THREE.Fog(new THREE.Color(CIELO.horizonte), 55, 150)
    this.escena.add(this.cielo.grupo, this.cielo.capaNubes)

    this.velo = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
      transparent: true, depthTest: false, depthWrite: false,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      uniforms: { uRes: { value: new THREE.Vector2(1, 1) }, uVelo: { value: 0.45 } },
      vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: `uniform vec2 uRes; uniform float uVelo;
        void main(){
          vec2 uv = gl_FragCoord.xy / uRes;
          vec2 c = (uv - 0.5) * vec2(uRes.x / uRes.y, 1.0);
          float vineta = smoothstep(0.45, 1.25, length(c)) * 0.55;
          float abajo = smoothstep(0.32, 0.0, uv.y) * 0.45;
          float a = 1.0 - (1.0 - uVelo) * (1.0 - vineta) * (1.0 - abajo);
          gl_FragColor = vec4(vec3(0.01, 0.012, 0.02) * a, a);
        }`,
    }))
    this.velo.frustumCulled = false
    this.planos.add(this.velo)
    this.redimensionar()
    new ResizeObserver(() => {
      this.redimensionar()
      if (this.quieto) this.arrancar()
    }).observe(canvas.parentElement!)
  }

  /** Arma la aldea. Tarda unas décimas: se llama detrás de la pantalla de carga. */
  construir(datos: DatosAldea) {
    const atlas = crearAtlas(datos.texturas, Object.values(datos.cultivos))
    const v = armarMundo(datos)
    const luz = iluminar(v)
    const mat = new THREE.MeshBasicMaterial({ map: atlas.textura, vertexColors: true, alphaTest: 0.5 })
    // Agua y vidrios: transparentes, después de lo sólido y sin escribir profundidad.
    const matTranslucido = new THREE.MeshBasicMaterial({ map: atlas.textura, vertexColors: true, transparent: true, depthWrite: false, alphaTest: 0.02 })
    // El mundo va en trozos de 32×32: la cámara solo dibuja los que tiene enfrente.
    let caras = 0
    for (let z0 = 0; z0 < MUNDO.D; z0 += TROZO) {
      for (let x0 = 0; x0 < MUNDO.W; x0 += TROZO) {
        const m = mallar(v, luz, AMBIENTE, atlas.uv, { x0, z0, x1: Math.min(MUNDO.W, x0 + TROZO) - 1, z1: Math.min(MUNDO.D, z0 + TROZO) - 1 })
        for (const g of [m.normal, m.brillo]) if (g) { this.escena.add(new THREE.Mesh(g, mat)); caras += g.index!.count / 6 }
        if (m.translucido) {
          const t = new THREE.Mesh(m.translucido, matTranslucido)
          t.renderOrder = 2
          this.escena.add(t)
          caras += m.translucido.index!.count / 6
        }
      }
    }
    this.escena.add(pisoInfinito())
    this.pelicula = new Pelicula(this.escena, v, luz, AMBIENTE, datos, atlas)
    return { caras, trozos: Math.ceil(MUNDO.W / TROZO) * Math.ceil(MUNDO.D / TROZO), semilla: datos.semilla }
  }

  redimensionar() {
    const r = this.canvas.parentElement!.getBoundingClientRect()
    this.w = Math.max(1, r.width)
    this.h = Math.max(1, r.height)
    this.renderer.setSize(this.w, this.h, false)
    this.camara.aspect = this.w / this.h
    this.camara.updateProjectionMatrix()
    this.velo.material.uniforms.uRes.value.set(this.w * this.dpr, this.h * this.dpr)
  }

  pausar(p: boolean) {
    if (p === this.pausado) return
    this.pausado = p
    if (!p) this.arrancar()
  }

  arrancar() {
    cancelAnimationFrame(this.raf)
    const cuadro = (ms: number) => {
      if (this.pausado) return
      // Con el scroll quieto más de un segundo basta con 30 cuadros por segundo.
      const T = this.estado.T
      if (T !== this.ultimoT) { this.ultimoT = T; this.quietoDesde = ms }
      this.impar = !this.impar
      if (this.quieto || ms - this.quietoDesde < 1000 || this.impar) this.dibujar(ms)
      if (!this.quieto) this.raf = requestAnimationFrame(cuadro)
    }
    this.raf = requestAnimationFrame(cuadro)
  }

  /** Dibuja un cuadro ya (para capturas). */
  dibujarYa() {
    this.dibujar(performance.now())
  }

  private dibujar(ms: number) {
    this.reloj.update(ms)
    const tiempo = this.quieto ? 0 : this.reloj.getElapsed()
    const T = this.estado.T
    this.pelicula.actualizar(T, tiempo, this.camara, this.w / this.h)
    // Niebla según la altura de la cámara: cerca del piso esconde lo lejano; desde arriba deja ver la aldea.
    const alto = THREE.MathUtils.smoothstep(this.camara.position.y - PISO, 5, 35)
    const niebla = this.escena.fog as THREE.Fog
    niebla.near = THREE.MathUtils.lerp(55, 100, alto)
    niebla.far = THREE.MathUtils.lerp(150, 250, alto)
    this.pelicula.particulas.escala(this.h * this.dpr, this.camara.fov)
    this.cielo.actualizar(this.camara, tiempo, PISO + 45)
    animarAgua(tiempo)
    this.renderer.info.reset()
    this.renderer.clear()
    this.renderer.render(this.escena, this.camara)
    this.velo.material.uniforms.uVelo.value = this.estado.velo
    this.renderer.render(this.planos, this.camPlano)
  }

  /** Datos para medir el costo (dev). */
  info() {
    const i = this.renderer.info
    return { llamadas: i.render.calls, triangulos: i.render.triangles, texturas: i.memory.textures, geometrias: i.memory.geometries, dpr: this.dpr }
  }
}
