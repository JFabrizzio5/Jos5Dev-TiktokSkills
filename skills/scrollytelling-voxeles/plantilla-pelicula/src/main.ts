/**
 * Scroll → tiempo de película. La sección #pelicula se fija (pin) y una línea de tiempo de GSAP con
 * scrub mueve `pelicula.T`; cada tramo de TRAMOS se lleva su parte del scroll (la persecución de la
 * flecha se lleva más: por eso se ve en cámara lenta). El motor dibuja con su propio requestAnimationFrame.
 */
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import Lenis from 'lenis'
import { Motor } from './escena/motor'
import { CAPITULOS, K, TRAMOS } from './escena/guion'
import { cargarTexturas } from './escena/texturas'
import { cargarAldea } from './escena/aldea'
import './estilos.css'

gsap.registerPlugin(ScrollTrigger)

const DEV = import.meta.env.DEV
const sinMovimiento = matchMedia('(prefers-reduced-motion: reduce)').matches
const movil = matchMedia('(max-width: 767px)').matches || matchMedia('(pointer: coarse)').matches
/** Altos de pantalla de scroll por unidad de peso. */
const SCROLL = 0.85

const $ = <E extends Element>(s: string) => document.querySelector<E>(s)!
const seccion = $<HTMLElement>('#pelicula')
const subtitulos = $<HTMLElement>('.subtitulos')
const contador = $<HTMLElement>('.contador .tc')
const nav = $<HTMLElement>('.nav')

const ceder = () => new Promise<void>((r) => requestAnimationFrame(() => setTimeout(r, 0)))

async function iniciar() {
  // ?video (grabar-video.cjs): subtítulos en la zona segura de TikTok y sin densidad tope (ver motor.ts).
  if (new URLSearchParams(location.search).has('video')) document.documentElement.classList.add('video')
  history.scrollRestoration = 'manual'
  window.scrollTo(0, 0)
  const n = await cargarTexturas()
  if (!n) {
    $('.carga-titulo').textContent = 'No se encontraron las texturas'
    $('.carga-barra').remove()
    $<HTMLElement>('.carga-error').hidden = false
    return
  }
  const aldea = await cargarAldea()
  if (!aldea) {
    $('.carga-titulo').textContent = 'Falta generar la aldea'
    $('.carga-barra').remove()
    const e = $<HTMLElement>('.carga-error')
    e.innerHTML = 'Corre <code>npm run texturas</code> (saca las texturas y arma la aldea con las piezas del juego) y recarga.'
    e.hidden = false
    return
  }
  await ceder()
  const motor = new Motor($<HTMLCanvasElement>('#lienzo'), movil)
  const datos = motor.construir(aldea)
  motor.quieto = sinMovimiento
  motor.arrancar()
  if (DEV) console.info('[aldea]', datos)
  await ceder()
  $('#carga').classList.add('listo')

  // Subtítulos: uno por capítulo, apilados.
  const caps = CAPITULOS.map((c) => {
    const el = document.createElement('div')
    el.className = 'cap'
    el.innerHTML = `<p class="titulo"></p>${c.texto ? '<p class="texto"></p>' : ''}`
    el.querySelector('.titulo')!.textContent = c.titulo
    if (c.texto) el.querySelector('.texto')!.textContent = c.texto
    subtitulos.append(el)
    return el
  })

  const aplicar = (T: number) => {
    motor.estado.T = T
    motor.estado.velo = 0.45 * (1 - Math.min(1, T / 0.4))
    seccion.classList.toggle('rodando', T > 0.05)
    nav.classList.toggle('dentro', T > 0.05)
    CAPITULOS.forEach((c, i) => caps[i].classList.toggle('activo', T >= c.desde && T < c.hasta))
    const s = Math.floor(T)
    contador.textContent = `00:${String(s).padStart(2, '0')}`
  }

  if (DEV) Object.assign(window, { __motor: motor })

  if (sinMovimiento) {
    // Sin pin ni scrub: el primer cuadro quieto y los capítulos en una lista debajo.
    document.documentElement.classList.add('reducido')
    const lista = document.createElement('section')
    lista.className = 'capitulos-lista'
    lista.setAttribute('aria-label', 'Capítulos de la animación')
    for (const c of CAPITULOS) {
      const art = document.createElement('article')
      art.innerHTML = '<h3></h3><p></p>'
      art.querySelector('h3')!.textContent = c.titulo
      art.querySelector('p')!.textContent = c.texto || ' '
      lista.append(art)
    }
    seccion.after(lista)
    aplicar(0)
    return
  }

  const lenis = new Lenis({ lerp: 0.09 })
  lenis.on('scroll', ScrollTrigger.update)
  gsap.ticker.add((t) => lenis.raf(t * 1000))
  gsap.ticker.lagSmoothing(0)

  const pelicula = { T: 0 }
  const total = TRAMOS.reduce((a, t) => a + t.peso, 0)
  const tl = gsap.timeline({
    defaults: { ease: 'none' },
    scrollTrigger: {
      trigger: seccion,
      start: 'top top',
      end: () => `+=${innerHeight * SCROLL * total}`,
      pin: true,
      scrub: 0.6,
      invalidateOnRefresh: true,
    },
    onUpdate: () => aplicar(pelicula.T),
  })
  for (const t of TRAMOS) tl.to(pelicula, { T: t.hasta, duration: t.peso, immediateRender: false })

  // Enlace "Verla otra vez": vuelve al inicio sin saltos raros.
  document.addEventListener('click', (ev) => {
    const a = (ev.target as Element).closest('a[href^="#"]')
    if (!a) return
    ev.preventDefault()
    lenis.scrollTo(0, { duration: 1.6 })
  })

  // Se pausa si la película sale de la pantalla.
  new IntersectionObserver(([e]) => motor.pausar(!e.isIntersecting)).observe(seccion)

  if (DEV) {
    /** Salta al segundo T de la película (para revisar tomas o capturar). */
    const irT = (T: number) => {
      let acum = 0, prev = 0
      for (const t of TRAMOS) {
        if (T <= t.hasta) { acum += ((T - prev) / (t.hasta - prev)) * t.peso; break }
        acum += t.peso
        prev = t.hasta
      }
      const st = tl.scrollTrigger!
      const y = st.start + (acum / total) * (st.end - st.start)
      lenis.scrollTo(y, { immediate: true, force: true })
      tl.progress(acum / total)
      aplicar(pelicula.T)
      motor.dibujarYa()
    }
    /** Cuánto scroll se lleva cada tramo (el peso de TRAMOS): lo único que mide la "cámara lenta" de la web.
     *  Ni las capturas ni el video lo reflejan, porque saltan directo a T. */
    const tramos = () => {
      let prev = 0
      return TRAMOS.map((t) => {
        const fila = { de: prev, hasta: +t.hasta.toFixed(2), peso: t.peso, px: Math.round(innerHeight * SCROLL * t.peso), pxPorSegundo: Math.round((innerHeight * SCROLL * t.peso) / (t.hasta - prev)) }
        prev = t.hasta
        return fila
      })
    }
    Object.assign(window, { __lenis: lenis, __irT: irT, __K: K, __tramos: tramos })
  }
}

iniciar()
