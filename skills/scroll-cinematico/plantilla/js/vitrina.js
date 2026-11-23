/**
 * Vitrina de producto (cometax.click): laptop y celular hechos con CSS 3D, sin WebGL. La tapa se abre,
 * la captura larga de la web "se desplaza" dentro de la pantalla, entra el celular, da una vuelta y
 * cambia de producto. Todo sale de p con tramos seg(p, a, b). Solo transform y opacity.
 *
 * Tabla de tiempos (p 0..1), cámbiala aquí:
 *   0.00–0.14  la laptop se abre y se acerca
 *   0.10–0.40  la captura de PC del producto A se desplaza (hasta 85 % para no enseñar el pie)
 *   0.16–0.30  entra el celular;  0.24–0.46 se desplaza su captura
 *   0.46–0.60  cambio de producto: "bache" (sin(π·sw)), la tapa se cierra a medias y el celular gira 360°
 *   0.53       cambia el texto, la URL y la pestaña (cuando la tapa está más cerrada)
 *   0.58–0.95  se desplazan las capturas del producto B;  0.85–1 remate
 */
import { seg, cubica, lerp, LITE } from './escena.js'

export function vitrina(sec, productos) {
  const $ = (s) => sec.querySelector(s)
  const rig = $('.rig'), tapa = $('.tapa'), cel = $('.cel'), escala = $('.escala'), url = $('.url')
  const pcs = [...sec.querySelectorAll('.pantalla .captura')]
  const moviles = [...sec.querySelectorAll('.cel-pantalla .captura')]
  const textos = [...sec.querySelectorAll('[data-producto]')]
  const pestanas = [...sec.querySelectorAll('[data-ir]')]
  let mx = 0, my = 0, actual = -1, pActual = 0

  // Rango que puede recorrer cada captura dentro de su pantalla (se mide de nuevo al cargar y al cambiar el tamaño).
  const rango = (img) => Math.max(0, img.offsetHeight - img.parentElement.offsetHeight)
  const ajustar = () => {
    const caja = $('.escenario')
    escala.style.transform = `scale(${Math.min(caja.clientWidth / 1720, caja.clientHeight / 1080)})`
    pinta(pActual)
  }

  // Las capturas pesan: se piden cuando la sección está cerca (data-src → src).
  new IntersectionObserver(([e], io) => {
    if (!e.isIntersecting) return
    sec.querySelectorAll('img[data-src]').forEach((im) => { im.src = im.dataset.src; im.addEventListener('load', ajustar, { once: true }) })
    io.disconnect()
  }, { rootMargin: '300px 0px' }).observe(sec)
  new ResizeObserver(ajustar).observe($('.escenario'))

  // Paralaje con el mouse: solo con puntero fino y fuera de LITE; un rAF por movimiento, sin bucle fijo.
  if (!LITE && matchMedia('(hover: hover)').matches) {
    let pendiente = false
    sec.addEventListener('pointermove', (ev) => {
      mx = ev.clientX / innerWidth - 0.5; my = ev.clientY / innerHeight - 0.5
      if (!pendiente) { pendiente = true; requestAnimationFrame(() => { pendiente = false; pinta(pActual) }) }
    })
  }

  // Pestañas: saltan a una fracción del recorrido de la sección.
  pestanas.forEach((b) => b.addEventListener('click', () => {
    const total = sec.offsetHeight - innerHeight
    scrollTo({ top: sec.getBoundingClientRect().top + scrollY + total * +b.dataset.ir, behavior: 'smooth' })
  }))

  function pinta(p) {
    pActual = p
    const abre = cubica(seg(p, 0, 0.14))
    const sw = cubica(seg(p, 0.46, 0.6))
    const bache = Math.sin(sw * Math.PI)
    const fin = cubica(seg(p, 0.85, 1))
    rig.style.transform = `translate3d(-40px, ${lerp(430, 250, abre) + bache * 30}px, 0) rotateX(${lerp(-30, -11, abre) - my * 3}deg) rotateY(${lerp(-40, -20, abre) + bache * 8 + fin * 6 + mx * 5}deg)`
    tapa.style.transform = `rotateX(${lerp(-86, 14, abre) - bache * 55}deg)`

    // Capturas de PC: A se desplaza, luego entra B encima y se desplaza.
    if (pcs[0]) pcs[0].style.transform = `translate3d(0, ${-cubica(seg(p, 0.1, 0.4)) * rango(pcs[0]) * 0.85}px, 0)`
    if (pcs[1]) {
      pcs[1].parentElement.style.opacity = seg(p, 0.5, 0.55)
      pcs[1].style.transform = `translate3d(0, ${-cubica(seg(p, 0.58, 0.95)) * rango(pcs[1]) * 0.85}px, 0)`
    }

    // Celular: entra por la derecha, desplaza su captura y gira 360° en el cambio.
    const entra = cubica(seg(p, 0.16, 0.3))
    cel.style.opacity = seg(p, 0.15, 0.21)
    cel.style.transform = `translate3d(${lerp(1220, 520, entra)}px, ${lerp(-20, -300, entra) - bache * 40}px, ${lerp(-60, 260, entra) + bache * 120}px) rotateY(${lerp(-80, 12, entra) + sw * 360}deg)`
    if (moviles[0]) moviles[0].style.transform = `translate3d(0, ${-cubica(seg(p, 0.24, 0.46)) * rango(moviles[0]) * 0.9}px, 0)`
    if (moviles[1]) {
      moviles[1].parentElement.style.opacity = seg(p, 0.52, 0.56)
      moviles[1].style.transform = `translate3d(0, ${-cubica(seg(p, 0.6, 0.95)) * rango(moviles[1]) * 0.9}px, 0)`
    }

    // Texto, URL y pestaña: cambian de golpe cuando la tapa está más cerrada (nadie lo ve cambiar).
    const k = p < 0.53 ? 0 : 1
    if (k !== actual) {
      actual = k
      textos.forEach((t, i) => t.classList.toggle('off', i !== k))
      pestanas.forEach((b, i) => b.classList.toggle('on', i === k))
      if (url && productos[k]) url.textContent = productos[k].url
    }
  }
  return { pinta }
}
