/**
 * Viaje por portales (recorrido de rankit.pro): pocas fotos, la cámara se acerca a un punto de la foto
 * (un marcador, un balón) y por ahí se abre un rectángulo o círculo que crece hasta llenar la pantalla
 * con la foto siguiente. Un solo canvas 2D, dos drawImage y un clip por cuadro. Mucho más ligero que
 * una película por cuadros: 4 fotos en vez de 190 cuadros.
 *
 * El progreso del viaje es t de 0 a n (n = fotos − 1): t = 1.5 es la mitad del paso de la foto 1 a la 2.
 * El crecimiento es exponencial (G = Z^p) porque así se siente velocidad constante.
 */
import { clamp, suave, lerp } from './escena.js'

/** Fase de cada paso: 6 % de pausa al inicio y al final para que la foto se lea. */
export function fase(t, n) {
  const tt = clamp(t, 0, n)
  const i = Math.min(n - 1, Math.floor(tt))
  return { i, p: suave(clamp((tt - i - 0.06) / 0.88)), activo: Math.min(n, Math.floor(tt + 0.45)) }
}

/**
 * @param {HTMLCanvasElement} canvas
 * @param {{ src: string, srcMovil?: string, portal?: { x: number, y: number, w: number, h: number, tipo?: 'rect'|'circulo' }, portalMovil?: object }[]} fotos
 *   portal: centro (x, y) y tamaño (w, h) en fracciones 0..1 de la FOTO, por donde se entra a la siguiente.
 */
export function viajePortales(canvas, fotos, { dprMax = 1.5, zoomMax = 3.2, movil = matchMedia('(max-width: 767px)') } = {}) {
  const ctx = canvas.getContext('2d', { alpha: false })
  ctx.imageSmoothingQuality = 'medium'   // 'low' deja brillitos al acercar
  const n = fotos.length - 1
  const imgs = new Array(fotos.length)
  let W = 0, H = 0, tActual = 0, clave = ''

  const cargar = (i) => {
    if (imgs[i] !== undefined || i >= fotos.length) return
    imgs[i] = null
    const im = new Image()
    im.src = movil.matches && fotos[i].srcMovil ? fotos[i].srcMovil : fotos[i].src
    im.decode().then(() => {
      imgs[i] = im
      ctx.drawImage(im, 0, 0, 1, 1)   // la "sube a la tarjeta" ya: sin tirón la primera vez que sale
      clave = ''
      pinta(tActual)
    }).catch(() => {})
  }
  cargar(0)
  /** Las demás fotos se piden con el primer avance real (o cuando tú digas). */
  const activar = () => fotos.forEach((_, i) => cargar(i))

  const medir = (foto, im) => {
    const s = Math.max(W / im.naturalWidth, H / im.naturalHeight)
    const ox = (W - im.naturalWidth * s) / 2, oy = (H - im.naturalHeight * s) / 2
    const q = (movil.matches && foto.portalMovil) || foto.portal
    const fx = ox + q.x * im.naturalWidth * s, fy = oy + q.y * im.naturalHeight * s
    const w0 = q.w * im.naturalWidth * s, h0 = q.h * im.naturalHeight * s
    const dx = Math.max(fx, W - fx), dy = Math.max(fy, H - fy)
    const circulo = q.tipo === 'circulo'
    const Z = (circulo ? Math.hypot(dx, dy) / (w0 / 2) : Math.max((2 * dx) / w0, (2 * dy) / h0)) * 1.02
    return { s, ox, oy, fx, fy, w0, h0, Z, circulo, k0: Math.max(w0 / W, h0 / H) }
  }

  const cubrirZoom = (im, m, g) => {
    ctx.drawImage(im, m.fx + (m.ox - m.fx) * g, m.fy + (m.oy - m.fy) * g, im.naturalWidth * m.s * g, im.naturalHeight * m.s * g)
  }

  function pinta(t) {
    tActual = t
    if (!W) return
    if (t > 0.001) activar()
    const { i, p } = fase(t, n)
    const k = `${i}:${p.toFixed(4)}:${W}`
    if (k === clave) return
    const a = imgs[i], b = imgs[i + 1]
    if (!a) return
    clave = k
    const m = medir(fotos[i], a)
    // Si la siguiente foto no ha llegado, la actual se sigue acercando y el portal espera.
    const G = Math.pow(m.Z, b ? p : p * 0.3)
    ctx.fillStyle = '#000'
    ctx.fillRect(0, 0, W, H)
    cubrirZoom(a, m, Math.min(G, zoomMax))   // más allá de ~3× la foto se pixela
    if (!b || p <= 0) return
    const abre = suave(clamp(p / 0.12))
    ctx.save()
    ctx.beginPath()
    if (m.circulo) ctx.arc(m.fx, m.fy, (m.w0 / 2) * G * abre, 0, Math.PI * 2)
    else ctx.roundRect(m.fx - (m.w0 * G * abre) / 2, m.fy - (m.h0 * G * abre) / 2, m.w0 * G * abre, m.h0 * G * abre, 6 * (1 - p))
    ctx.clip()
    const escala = Math.min(1, m.k0 * G * 1.12)
    const q = suave(clamp((escala - m.k0) / (1 - m.k0)))
    const cx = lerp(m.fx, W / 2, q), cy = lerp(m.fy, H / 2, q)
    const sb = Math.max(W / b.naturalWidth, H / b.naturalHeight) * escala
    ctx.drawImage(b, cx - (b.naturalWidth * sb) / 2, cy - (b.naturalHeight * sb) / 2, b.naturalWidth * sb, b.naturalHeight * sb)
    ctx.restore()
  }

  const ajustar = () => {
    const d = Math.min(devicePixelRatio || 1, dprMax)
    W = canvas.width = Math.round(canvas.clientWidth * d)
    H = canvas.height = Math.round(canvas.clientHeight * d)
    clave = ''
    pinta(tActual)
  }
  new ResizeObserver(ajustar).observe(canvas)
  movil.addEventListener?.('change', () => { imgs.fill(undefined); cargar(0); if (tActual > 0) activar() })
  return { pinta, activar, n }
}
