/**
 * Arma la página: cada escena fija recibe una función pinta(p) que reparte su progreso entre efectos.
 * Para quitar una escena, borra su <section> del HTML y su bloque aquí.
 */
import { escena, barra, seg, suave, LITE } from './escena.js'
import { peliculaCuadros } from './cuadros.js'
import { viajePortales } from './portal.js'
import { capitulos } from './capitulos.js'
import { vitrina } from './vitrina.js'
import { aparecer, contadores, videosPerezosos } from './aparecer.js'

const $ = (s, r = document) => r.querySelector(s)

// ── 1. Hero: película por cuadros dentro de una ventana que se abre a pantalla completa ──
{
  const sec = $('#hero')
  const lienzo = $('canvas', sec)
  const peli = peliculaCuadros(lienzo, { dir: 'assets/cuadros/c', total: 120 })
  const caps = capitulos(sec)
  const progreso = barra($('.progreso i', sec))
  const titulo = [...sec.querySelectorAll('.titulo-partido span')]
  const pista = $('.pista', sec)
  const movil = matchMedia('(max-width: 767px)')
  escena(sec, {
    fijo: 0.5,
    pinta: (p) => {
      // Primer 10 %: la ventana crece hasta llenar la pantalla (clip-path inset con esquinas).
      const e = suave(seg(p, 0, 0.1))
      const w0 = movil.matches ? innerWidth * 0.62 : Math.min(innerWidth * 0.26, 420)
      const h0 = Math.min(w0 * 1.42, innerHeight * 0.62)
      const ix = ((innerWidth - w0) / 2) * (1 - e), iy = ((innerHeight - h0) / 2) * (1 - e)
      lienzo.style.clipPath = e >= 1 ? 'none' : `inset(${iy}px ${ix}px ${iy}px ${ix}px round ${14 * (1 - e)}px)`
      // El título se parte hacia los lados (en celular, arriba y abajo).
      titulo.forEach((s, i) => {
        const lado = i === 0 ? -1 : 1
        s.style.transform = movil.matches ? `translateY(${lado * e * 30}vh)` : `translateX(${lado * e * innerWidth * 0.3}px)`
        s.style.opacity = 1 - e
      })
      peli.pinta(seg(p, 0.04, 1))
      caps(p)
      progreso(p)
      pista.style.opacity = 1 - seg(p, 0.88, 0.92)
    },
  })
}

// ── 2. Viaje por portales: 4 fotos, se entra a la siguiente por un punto de la actual ──
{
  const sec = $('#viaje')
  const fotos = [
    { src: 'assets/viaje/v1.jpg', portal: { x: 0.62, y: 0.38, w: 0.14, h: 0.12 } },
    { src: 'assets/viaje/v2.jpg', portal: { x: 0.35, y: 0.55, w: 0.12, h: 0.12, tipo: 'circulo' } },
    { src: 'assets/viaje/v3.jpg', portal: { x: 0.5, y: 0.45, w: 0.16, h: 0.1 } },
    { src: 'assets/viaje/v4.jpg' },
  ]
  const viaje = viajePortales($('canvas', sec), fotos)
  const textos = [...sec.querySelectorAll('[data-paso]')]
  const contador = $('.paso-actual', sec)
  const progreso = barra($('.progreso i', sec))
  escena(sec, {
    fijo: 0,
    pinta: (p) => {
      const t = p * viaje.n
      viaje.pinta(t)
      const activo = Math.min(viaje.n, Math.floor(t + 0.45))
      textos.forEach((el, i) => el.classList.toggle('on', i === activo))
      contador.textContent = String(activo + 1).padStart(2, '0')
      progreso(p)
    },
  })
}

// ── 3. Vitrina: laptop y celular en CSS 3D ──
{
  const sec = $('#vitrina')
  const v = vitrina(sec, [{ url: 'producto-a.demo' }, { url: 'producto-b.demo' }])
  const progreso = barra($('.progreso i', sec))
  escena(sec, { suavizado: 0, fijo: 0.3, pinta: (p) => { v.pinta(p); progreso(p) } })
}

// ── 4. SVG que se dibuja con el scroll (stroke-dashoffset) ──
{
  const sec = $('#plano')
  const trazos = [...sec.querySelectorAll('[data-trazo]')].map((el) => {
    const L = el.getTotalLength()
    el.style.strokeDasharray = L
    el.style.strokeDashoffset = L
    return { el, L, a: +el.dataset.trazo }
  })
  const rellenos = [...sec.querySelectorAll('[data-relleno]')]
  escena(sec, {
    fijo: 1,
    pinta: (p) => {
      const q = 0.06 + p * 0.94   // el primer instante ya enseña algo
      for (const t of trazos) t.el.style.strokeDashoffset = (t.L * (1 - suave(seg(q, t.a, t.a + 0.12)))).toFixed(1)
      for (const r of rellenos) r.style.opacity = suave(seg(q, +r.dataset.relleno, +r.dataset.relleno + 0.08))
    },
  })
}

aparecer()
contadores()
videosPerezosos()
if (LITE) console.info('[scroll] modo ligero')
