/**
 * Núcleo de todo: una sección que mide varias pantallas, su contenido se queda fijo (sticky) y el scroll
 * se convierte en UN número de progreso p (0..1). Cada efecto se pinta a partir de p, repartido en tramos
 * con seg(p, a, b). Así se puede regresar, saltar a cualquier punto (__ir) y capturar sin estado guardado.
 *
 * Receta de cometax.click (hero «El edificio» y vitrina): sticky + -rect.top / (alto - innerHeight),
 * suavizado propio con dt·k y rAF solo mientras la sección se ve. Arreglo respecto a ese sitio: el bucle
 * se detiene cuando p alcanza al scroll (allá seguía escribiendo estilos en cada cuadro sin scroll).
 */
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
/** Progreso local del tramo [a, b] dentro de p. */
export const seg = (p, a, b) => clamp((p - a) / (b - a))
export const suave = (t) => t * t * (3 - 2 * t)
export const cubica = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2)
export const lerp = (a, b, t) => a + (b - a) * t

/** Lo decide el <script> del <head> antes del primer pintado (ver index.html). */
export const LITE = !!window.LITE
export const REDUCE = matchMedia('(prefers-reduced-motion: reduce)').matches

const registro = (window.__escenas = window.__escenas || {})
/** Para capturas y pruebas: __ir('hero', 0.4) lleva el scroll a ese punto y pinta ya. */
window.__ir = (id, p) => registro[id]?.ir(p)

/**
 * @param {HTMLElement} sec  la sección alta (su primer hijo lleva position: sticky)
 * @param {object} o
 * @param {(p: number) => void} o.pinta   dibuja el estado para el progreso p
 * @param {number} [o.suavizado=7]        0 = sin inercia; 7 ≈ la de cometax.click
 * @param {number} [o.fijo]               p que se queda con movimiento reducido (la sección deja de ser sticky)
 */
export function escena(sec, { pinta, suavizado = 7, fijo = 1 } = {}) {
  let objetivo = 0, p = 0, raf = 0, previo = 0, visible = false
  const medir = () => {
    const total = sec.offsetHeight - innerHeight
    return total > 0 ? clamp(-sec.getBoundingClientRect().top / total) : 0
  }
  const bucle = (ahora) => {
    const dt = Math.min(0.05, (ahora - previo) / 1000)
    previo = ahora
    p += (objetivo - p) * Math.min(1, dt * suavizado)
    const llego = Math.abs(objetivo - p) < 0.0004
    if (llego) p = objetivo
    pinta(p)
    raf = llego ? 0 : requestAnimationFrame(bucle)
  }
  const alScroll = () => {
    if (!visible) return
    objetivo = medir()
    if (!suavizado) { p = objetivo; pinta(p); return }
    if (!raf) { previo = performance.now(); raf = requestAnimationFrame(bucle) }
  }

  const api = {
    get p() { return p },
    ir(x) {
      const total = sec.offsetHeight - innerHeight
      scrollTo({ top: sec.getBoundingClientRect().top + scrollY + x * Math.max(0, total), behavior: 'instant' })
      cancelAnimationFrame(raf); raf = 0
      objetivo = p = clamp(x)
      pinta(p)
    },
    repintar() { pinta(p) },
  }
  if (sec.id) registro[sec.id] = api

  if (REDUCE) {
    // Sin sticky ni inercia: un cuadro representativo y el contenido como lista (lo resuelve el CSS).
    p = objetivo = fijo
    pinta(p)
    return api
  }
  new IntersectionObserver(([e]) => {
    visible = e.isIntersecting
    if (visible) alScroll()
    else { cancelAnimationFrame(raf); raf = 0 }
  }).observe(sec)
  addEventListener('scroll', alScroll, { passive: true })
  addEventListener('resize', () => { objetivo = p = medir(); pinta(p) })
  pinta(p)
  return api
}

/** Barra de progreso fina: transform scaleX, nunca width. */
export const barra = (el) => (p) => { el.style.transform = `scaleX(${p})` }
