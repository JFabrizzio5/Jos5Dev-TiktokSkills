/**
 * Landing con scrollytelling 3D: GSAP + ScrollTrigger + SplitText con Lenis para el scroll suave.
 *
 * Hero: título grande sobre el mundo de bloques visto de lejos. Al bajar, el hero se fija (pin) y
 * una sola línea de tiempo con `scrub` mueve dos números: `u` (0..1, la entrada desde el hero) y
 * `t` (0..FIN, el recorrido por las paradas). `aplicar()` pasa esos números al motor 3D y al texto.
 * Después del recorrido siguen secciones normales que aparecen al entrar en pantalla.
 */
import './estilos.css'
import 'lenis/dist/lenis.css'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { SplitText } from 'gsap/SplitText'
import Lenis from 'lenis'
import { Motor, VELO_HERO } from './escena/motor'
import { PARADAS, paradaDe, suave, TRAMOS } from './escena/mundo'

gsap.registerPlugin(ScrollTrigger, SplitText)

type Paso = { titulo: string; sub: string }
/** Texto de cada parada, en el orden de PARADAS (mundo.ts). */
const PASOS: Paso[] = [
  { titulo: 'La isla', sub: 'Un mundo de bloques flotando en el cielo. Cada esquina guarda su propia luz y su sombra.' },
  { titulo: 'El portal', sub: 'Un marco de obsidiana y un remolino que nunca se queda quieto. Del otro lado hay otra cosa.' },
  { titulo: 'La caverna', sub: 'Bajo tierra solo alumbran la lava y las lámparas. Nada de luces en tiempo real: todo está horneado.' },
]

/** Largo de scroll de cada tramo (parada + viaje) en unidades de la línea de tiempo: más largo = más lento. */
const DURACION = [1.2, 1.8, 1.4]
const INICIO = DURACION.map((_, k) => 1 + DURACION.slice(0, k).reduce((a, b) => a + b, 0))
const TOTAL = INICIO[TRAMOS - 1] + DURACION[TRAMOS - 1] + 0.15
/** Scroll por unidad de la línea de tiempo (× alto de la ventana). */
const SCROLL = 0.8

if (PASOS.length !== PARADAS.length || DURACION.length !== TRAMOS) console.warn('main.ts: PASOS y DURACION deben tener una entrada por parada')

const $ = <T extends HTMLElement = HTMLElement>(s: string, raiz: ParentNode = document) => raiz.querySelector<T>(s)!
const $$ = <T extends HTMLElement = HTMLElement>(s: string, raiz: ParentNode = document) => Array.from(raiz.querySelectorAll<T>(s))
const ceder = () => new Promise<void>((r) => setTimeout(r, 16))
const sinMovimiento = window.matchMedia('(prefers-reduced-motion: reduce)').matches
const movil = window.matchMedia('(max-width: 1023px)').matches
const hero = $('#hero')

let motor: Motor
const prog = { u: 0, t: 0 }
let activo = -1

function armarHistoria() {
  $('.titulos').innerHTML = PASOS.map((p, i) => `<h2 class="titular cambia" data-i="${i}" aria-hidden="true">${p.titulo}</h2>`).join('')
  $('.subs').innerHTML = PASOS.map((p, i) => `<p class="cambia" data-i="${i}" aria-hidden="true">${p.sub}</p>`).join('')
  $('.recorrido-estatico').innerHTML = PASOS.map((p, i) =>
    `<article><p class="ui gris">${String(i + 1).padStart(2, '0')}</p><h2 class="titular">${p.titulo}</h2><p>${p.sub}</p></article>`).join('')
}

function marcarActivo(i: number) {
  if (i === activo) return
  activo = i
  $$('.historia .cambia').forEach((el) => {
    const si = Number(el.dataset.i) === i
    el.classList.toggle('activo', si)
    el.setAttribute('aria-hidden', String(!si))
  })
  $('.contador').innerHTML = `<b>${String(i + 1).padStart(2, '0')}</b> / ${String(PASOS.length).padStart(2, '0')}`
}

/** Pasa el avance del scroll al motor 3D y al texto. */
function aplicar() {
  const { u, t } = prog
  const e = motor.estado
  e.t = t
  e.entrada = u
  e.velo = VELO_HERO - (VELO_HERO - 0.08) * suave(u / 0.9)
  e.degradado = suave((u - 0.45) / 0.5)
  marcarActivo(paradaDe(t))
}

function arrancarRecorrido(lenis: Lenis | null) {
  armarHistoria()
  aplicar()
  // Sin movimiento: el hero se queda como hero (vista lejana, un solo cuadro) y el recorrido sale como lista.
  motor.quieto = sinMovimiento
  motor.arrancar()
  window.addEventListener('pointermove', (ev) => {
    if (ev.pointerType !== 'mouse') return
    motor.moverMouse((ev.clientX / innerWidth - 0.5) * 2, (ev.clientY / innerHeight - 0.5) * 2)
  }, { passive: true })
  new IntersectionObserver(([en]) => motor.pausar(!en.isIntersecting)).observe(hero)
  $('#raiz').classList.remove('preparando')

  // Ayudas para encuadrar en desarrollo (en la consola o desde Playwright):
  //   __pose()                   → zona, posición y punto al que mira la cámara ahora (para copiar a PARADAS)
  //   __probar(pos, mira, zona?) → deja la cámara fija en esa pose; __probar() la suelta
  //   __revisar()                → paradas con la cámara dentro de un bloque o con algo tapando la vista
  if (import.meta.env.DEV) {
    const redibujar = () => { if (motor.quieto) motor.arrancar() }
    Object.assign(window, {
      __motor: motor,
      __pose: () => motor.mundo.ultima,
      __probar: (pos?: [number, number, number], mira?: [number, number, number], zona = motor.mundo.ultima.zona) => {
        motor.mundo.prueba = pos && mira ? { zona, pos, mira } : null
        redibujar()
      },
      __revisar: () => motor.mundo.revisarVistas(),
    })
  }

  if (sinMovimiento) {
    $('.recorrido-estatico').hidden = false
    return
  }

  // Entrada (~1 s): letras que suben desde una máscara.
  const letras = (el: HTMLElement) => SplitText.create(el, { type: 'words,chars', mask: 'chars' }).chars
  gsap.timeline({ defaults: { ease: 'expo.out' } })
    .from(letras($('.palabra1')), { yPercent: 115, duration: 0.8, stagger: 0.03 }, 0.1)
    .from(letras($('.palabra2')), { yPercent: 115, duration: 0.8, stagger: 0.03 }, 0.2)
    .from(['.kicker', '.sub-hero', '.pista'], { autoAlpha: 0, y: 14, duration: 0.6 }, 0.35)

  // Scroll: el hero se fija, las palabras salen, la cámara baja a la primera parada y empieza el viaje.
  const tl = gsap.timeline({
    scrollTrigger: {
      trigger: hero, start: 'top top', end: () => `+=${innerHeight * SCROLL * TOTAL}`,
      scrub: 0.3, pin: true, anticipatePin: 1, invalidateOnRefresh: true,
    },
    defaults: { ease: 'none' },
  })
    .fromTo('.palabra1', { yPercent: 0, opacity: 1 }, { yPercent: -160, opacity: 0, duration: 0.8, immediateRender: false }, 0)
    .fromTo(['.palabra2', '.sub-hero'], { yPercent: 0, opacity: 1 }, { yPercent: 160, opacity: 0, duration: 0.8, immediateRender: false }, 0)
    .fromTo(['.kicker', '.pista'], { opacity: 1 }, { opacity: 0, duration: 0.4, immediateRender: false }, 0)
    .fromTo(prog, { u: 0 }, { u: 1, duration: 1, immediateRender: false, onUpdate: aplicar }, 0)
    .fromTo('.historia', { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3, immediateRender: false }, 0.75)
  // Un tramo por parada, cada uno con su largo de scroll.
  DURACION.forEach((d, k) => {
    tl.fromTo(prog, { t: k }, { t: k + 1, duration: d, immediateRender: false, onUpdate: aplicar }, INICIO[k])
  })
  tl.to({}, { duration: 0.15 }, INICIO[TRAMOS - 1] + DURACION[TRAMOS - 1])

  // En desarrollo: window.__irA(t) salta a un punto del recorrido (t de 0 a FIN).
  if (import.meta.env.DEV) {
    Object.assign(window, {
      __lenis: lenis,
      __irA: (t: number) => {
        const st = tl.scrollTrigger!
        const k = Math.min(TRAMOS - 1, Math.max(0, Math.floor(t)))
        const tiempo = INICIO[k] + (t - k) * DURACION[k]
        const y = st.start + (tiempo / tl.duration()) * (st.end - st.start)
        if (lenis) lenis.scrollTo(y, { immediate: true, force: true })
        else window.scrollTo(0, y)
      },
    })
  }

  // El menú se vuelve sólido al llegar a la primera sección después del recorrido (abajo ya no hay fondo 3D).
  const primeraSeccion = document.querySelector<HTMLElement>('main > section.seccion')
  if (primeraSeccion) ScrollTrigger.create({ trigger: primeraSeccion, start: 'top 70px', end: 'max', onToggle: (st) => $('.nav').classList.toggle('solida', st.isActive) })
  else console.warn('main.ts: no hay ninguna <section class="seccion"> después del hero; el menú no se volverá sólido')

  // Secciones: títulos letra por letra, textos y tarjetas que suben.
  $$('[data-anim="letras"]').forEach((el) => {
    gsap.from(SplitText.create(el, { type: 'words,chars', mask: 'chars' }).chars, {
      yPercent: 110, duration: 0.7, stagger: 0.025, ease: 'expo.out', scrollTrigger: { trigger: el, start: 'top 85%' },
    })
  })
  $$('[data-anim="subir"]').forEach((el) => {
    gsap.from(el, { y: 26, autoAlpha: 0, duration: 0.7, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 88%' } })
  })
  $$('[data-anim="tarjetas"]').forEach((el) => {
    gsap.from(el.children, { y: 40, autoAlpha: 0, duration: 0.7, stagger: 0.08, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 85%' } })
  })
  // Los enlaces internos bajan con Lenis. Un href="#" de relleno no hace nada (si no, el navegador
  // saltaría al inicio pasando por todo el recorrido).
  $$<HTMLAnchorElement>('a[href^="#"]').forEach((a) => a.addEventListener('click', (ev) => {
    const id = a.getAttribute('href')!
    ev.preventDefault()
    if (id.length < 2 || !lenis) return
    lenis.scrollTo(id === '#hero' ? 0 : id, { offset: -10 })
  }))
}

// ── Arranque ──────────────────────────────────────────────────────────────

async function iniciar() {
  history.scrollRestoration = 'manual'
  window.scrollTo(0, 0)
  motor = new Motor($<HTMLCanvasElement>('#lienzo'), movil)
  let lenis: Lenis | null = null
  if (!sinMovimiento) {
    const l = new Lenis({ lerp: 0.12 })
    l.on('scroll', ScrollTrigger.update)
    gsap.ticker.add((t) => l.raf(t * 1000))
    gsap.ticker.lagSmoothing(0)
    l.stop()
    lenis = l
  }
  // La primera zona se arma antes de quitar la carga; las otras siguen después, cediendo el hilo.
  const barra = $('.carga-barra span')
  let listo: () => void = () => {}
  const primera = new Promise<void>((r) => { listo = r })
  motor.mundo.construir((p) => {
    barra.style.width = `${Math.max(30, p * 100)}%`
    if (motor.mundo.primeraLista) listo()
  }, ceder)
  await Promise.all([primera, document.fonts.ready])
  barra.style.width = '100%'
  await new Promise((r) => setTimeout(r, 250))
  $('#carga').classList.add('listo')
  lenis?.start()
  arrancarRecorrido(lenis)
  ScrollTrigger.refresh()
}

iniciar()
