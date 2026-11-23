/**
 * Efectos baratos al entrar a la pantalla (no dependen del progreso de una escena):
 * - .aparece: sube 28 px y se funde una vez (IntersectionObserver, threshold .12). En LITE o con
 *   movimiento reducido ni se crea el observador: el CSS ya los deja visibles.
 * - [data-contador]: odómetro; cada dígito es una columna 0–9 que rueda (rankit.pro, cifras).
 * - video[data-src]: video en bucle perezoso; se asigna a 800 px de distancia (con pin, loading=lazy
 *   no basta: lo pide al cargar) y se pausa fuera de pantalla.
 */
import { LITE, REDUCE } from './escena.js'

export function aparecer() {
  if (LITE || REDUCE) return
  document.documentElement.classList.add('anima')
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return
    e.target.classList.add('visto')
    io.unobserve(e.target)
  }), { threshold: 0.12 })
  document.querySelectorAll('.aparece').forEach((el) => io.observe(el))
}

export function contadores() {
  document.querySelectorAll('[data-contador]').forEach((el) => {
    const texto = el.dataset.contador
    el.setAttribute('aria-label', texto)
    el.textContent = ''
    const columnas = []
    ;[...texto].forEach((c, i) => {
      if (!/\d/.test(c)) { const s = document.createElement('span'); s.textContent = c; s.setAttribute('aria-hidden', 'true'); el.append(s); return }
      const caja = document.createElement('span')
      caja.className = 'digito'
      caja.setAttribute('aria-hidden', 'true')
      const col = document.createElement('span')
      col.className = 'columna'
      col.style.transitionDelay = `${i * 90}ms`
      for (let d = 0; d < 10; d++) { const s = document.createElement('span'); s.textContent = d; col.append(s) }
      caja.append(col)
      el.append(caja)
      columnas.push([col, +c])
    })
    const mostrar = () => columnas.forEach(([col, d]) => { col.style.transform = `translateY(-${d}em)` })
    if (LITE || REDUCE) { columnas.forEach(([col]) => { col.style.transition = 'none' }); mostrar(); return }
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { mostrar(); io.disconnect() } }, { threshold: 0.4 })
    io.observe(el)
  })
}

export function videosPerezosos() {
  document.querySelectorAll('video[data-src]').forEach((v) => {
    if (LITE || REDUCE) return   // se queda el póster
    new IntersectionObserver(([e], io) => {
      if (!e.isIntersecting) return
      v.src = v.dataset.src
      io.disconnect()
    }, { rootMargin: '800px 0px' }).observe(v)
    new IntersectionObserver(([e]) => { if (e.isIntersecting && v.src) v.play().catch(() => {}); else v.pause() }, { threshold: 0.15 }).observe(v)
  })
}
