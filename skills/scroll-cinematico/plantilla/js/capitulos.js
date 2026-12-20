/**
 * Textos por rango de progreso (capítulos del hero de cometax.click): cada bloque declara en el HTML
 * cuándo entra y cuándo sale, data-desde y data-hasta en progreso 0..1, y una sola función los anima.
 * Con k > 0.5 se pone la clase .on (para que un CTA reciba clics solo mientras se ve).
 */
import { clamp } from './escena.js'

export function capitulos(raiz, { fundido = 0.03, recorrido = 18 } = {}) {
  const caps = [...raiz.querySelectorAll('[data-desde]')].map((el) => ({ el, a: +el.dataset.desde, b: +(el.dataset.hasta ?? 9) }))
  return (p) => {
    for (const { el, a, b } of caps) {
      const k = clamp((p - a) / fundido) * (1 - clamp((p - b) / fundido))
      el.style.opacity = k
      el.style.translate = `0 ${(1 - k) * recorrido}px`
      el.classList.toggle('on', k > 0.5)
    }
  }
}
