/**
 * Un solo canvas para todo, en este orden:
 *   1. la zona del mundo donde va la cámara,
 *   2. el efecto del portal cuando se cruza uno (cubre la pantalla al cambiar de zona),
 *   3. un velo: oscuro parejo en el hero (para leer el título) y degradados detrás del texto
 *      durante el recorrido.
 *
 * La página solo le pasa el estado (`motor.estado`) y el motor dibuja. Si quieres un objeto que
 * flote encima (un logo, un ítem, una cabeza), va como 4.ª capa con su propia escena y cámara
 * después de `clearDepth()`, para que nunca lo tape el mundo.
 */
import * as THREE from 'three'
import { Mundo } from './mundo'
import { materialCruce } from './efectos'

export type Estado = {
  /** Avance del recorrido (0..FIN). */
  t: number
  /** Entrada desde el hero (0 = vista lejana, 1 = ya en la primera parada). */
  entrada: number
  /** Velo negro parejo (0..1). */
  velo: number
  /** Fuerza de los degradados detrás del texto del recorrido (0..1). */
  degradado: number
}

/** Velo del hero (antes de bajar). Súbelo si el título no se lee; bájalo si la escena ya es oscura. */
export const VELO_HERO = 0.55

export class Motor {
  readonly estado: Estado = { t: 0, entrada: 0, velo: VELO_HERO, degradado: 0 }
  readonly mundo = new Mundo()
  /**
   * Movimiento reducido: dibuja un solo cuadro con el tiempo en 0 (sin vaivén, agua, portal ni
   * partículas en movimiento) y vuelve a dibujar solo al cambiar de tamaño o al volver a la pantalla.
   */
  quieto = false
  private renderer: THREE.WebGLRenderer
  private camara = new THREE.PerspectiveCamera(40, 1, 0.3, 1500)
  private escenaPlano = new THREE.Scene()
  private camPlano = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)
  private velo: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>
  private cruce: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>
  private reloj = new THREE.Timer()
  private pausado = false
  private raf = 0
  private w = 1
  private h = 1
  private dpr = 1
  private mouse = { x: 0, y: 0, sx: 0, sy: 0 }

  constructor(private canvas: HTMLCanvasElement, movil: boolean) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' })
    this.renderer.autoClear = false
    // Tope de densidad: con pixel art no se nota la diferencia y el celular lo agradece.
    // Con ?video (grabar-video.cjs) no hay tope: el video sale a la densidad real (1080×1920 con densidad 2).
    const video = new URLSearchParams(location.search).has('video')
    this.dpr = video ? window.devicePixelRatio || 1 : Math.min(window.devicePixelRatio || 1, movil ? 1.5 : 1.75)
    this.renderer.setPixelRatio(this.dpr)
    this.reloj.connect(document)

    const plano = (mat: THREE.ShaderMaterial) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat)
      m.frustumCulled = false
      return m
    }
    this.cruce = plano(materialCruce())
    this.velo = plano(new THREE.ShaderMaterial({
      transparent: true, depthTest: false, depthWrite: false,
      blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      uniforms: { uRes: { value: new THREE.Vector2(1, 1) }, uVelo: { value: VELO_HERO }, uDegr: { value: 0 }, uMovil: { value: movil ? 1 : 0 } },
      vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0.0, 1.0); }',
      // Degradado abajo y a la izquierda (donde va el texto); en celular, solo abajo.
      fragmentShader: `uniform vec2 uRes; uniform float uVelo; uniform float uDegr; uniform float uMovil;
        void main(){
          vec2 uv = gl_FragCoord.xy / uRes;
          float abajo = smoothstep(0.6, 0.0, uv.y) * 0.9;
          float arriba = smoothstep(0.84, 1.0, uv.y) * 0.5;
          float izq = (1.0 - uMovil) * smoothstep(0.6, 0.0, uv.x) * 0.8;
          float g = max(max(abajo * (uMovil * 0.2 + 0.8), arriba), izq) * uDegr;
          float a = 1.0 - (1.0 - uVelo) * (1.0 - g);
          gl_FragColor = vec4(vec3(0.012, 0.01, 0.02) * a, a);
        }`,
    }))
    this.redimensionar()
    // ResizeObserver y no window.resize: si el contenedor mide 0 al arrancar (pestaña oculta, panel
    // cerrado) y crece antes de registrar el listener, el canvas se quedaría en 1×1 px.
    new ResizeObserver(() => {
      this.redimensionar()
      if (this.quieto) this.arrancar()
    }).observe(canvas.parentElement!)
  }

  redimensionar() {
    const r = this.canvas.parentElement!.getBoundingClientRect()
    this.w = Math.max(1, r.width)
    this.h = Math.max(1, r.height)
    this.renderer.setSize(this.w, this.h, false)
    this.camara.aspect = this.w / this.h
    this.camara.updateProjectionMatrix()
    this.velo.material.uniforms.uRes.value.set(this.w * this.dpr, this.h * this.dpr)
    this.cruce.material.uniforms.uRes.value.set(this.w * this.dpr, this.h * this.dpr)
  }

  /** Posición del mouse en −1..1 (paralaje mínimo de la cámara). */
  moverMouse(x: number, y: number) {
    this.mouse.x = x
    this.mouse.y = y
  }

  /** Se pausa cuando el hero sale de la pantalla (IntersectionObserver en main.ts). */
  pausar(p: boolean) {
    if (p === this.pausado) return
    this.pausado = p
    if (!p) this.arrancar()
  }

  arrancar() {
    cancelAnimationFrame(this.raf)
    const cuadro = (ms: number) => {
      if (this.pausado) return
      this.dibujar(ms)
      if (!this.quieto) this.raf = requestAnimationFrame(cuadro)
    }
    this.raf = requestAnimationFrame(cuadro)
  }

  private dibujar(ms: number) {
    this.reloj.update(ms)
    const dt = this.quieto ? 0 : Math.min(0.05, this.reloj.getDelta())
    const tiempo = this.quieto ? 0 : this.reloj.getElapsed()
    const e = this.estado
    this.mundo.actualizar(this.camara, e.t, e.entrada, tiempo, this.w / this.h)
    this.mouse.sx += (this.mouse.x - this.mouse.sx) * Math.min(1, dt * 4)
    this.mouse.sy += (this.mouse.y - this.mouse.sy) * Math.min(1, dt * 4)
    this.camara.rotateY(-this.mouse.sx * 0.025)
    this.camara.rotateX(-this.mouse.sy * 0.018)

    this.renderer.clear()
    this.renderer.render(this.mundo.escena, this.camara)

    if (this.mundo.cruce > 0.001) {
      const u = this.cruce.material.uniforms
      u.uFuerza.value = this.mundo.cruce
      u.uTiempo.value = tiempo
      this.plano(this.cruce)
    }
    const u = this.velo.material.uniforms
    u.uVelo.value = e.velo
    u.uDegr.value = e.degradado
    this.plano(this.velo)
  }

  /** Dibuja un plano de pantalla completa encima de lo que ya hay. */
  private plano(m: THREE.Mesh) {
    this.escenaPlano.add(m)
    this.renderer.render(this.escenaPlano, this.camPlano)
    this.escenaPlano.remove(m)
  }
}
