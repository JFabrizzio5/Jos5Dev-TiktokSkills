/**
 * Película por cuadros en un canvas (hero «El edificio» de cometax.click): N JPG de un video, el scroll
 * escoge el cuadro y se funde con el siguiente para que se vea continuo aunque haya pocos.
 *
 * Carga: primero una pasada gruesa (1 de cada 8, para que cualquier punto tenga algo cerca), luego el
 * resto, siempre 4 descargas en paralelo encadenadas. Mientras falta un cuadro se usa el más cercano.
 * En LITE solo baja 1 de cada `pasoLite` (arreglo respecto al sitio: allá la pasada gruesa se sumaba y
 * bajaba el doble de lo prometido).
 */
import { LITE } from './escena.js'

export function peliculaCuadros(canvas, { dir, total, ext = 'jpg', digitos = 4, pasoLite = 10, paralelo = 4, dprMax = 1.5, fondo = '#050506' }) {
  const ctx = canvas.getContext('2d', { alpha: false })
  const paso = LITE ? pasoLite : 1
  const cuadros = new Array(total)
  const orden = []
  if (paso === 1) for (let i = 0; i < total; i += 8) orden.push(i)
  for (let i = 0; i < total; i += paso) if (!orden.includes(i)) orden.push(i)
  if (!orden.includes(total - 1)) orden.push(total - 1)

  let W = 0, H = 0, ultimo = -1, pActual = 0
  const ajustar = () => {
    const d = Math.min(devicePixelRatio || 1, dprMax)
    W = canvas.width = Math.round(canvas.clientWidth * d)
    H = canvas.height = Math.round(canvas.clientHeight * d)
    ultimo = -1
    pinta(pActual)
  }

  let cola = 0
  const siguiente = () => {
    if (cola >= orden.length) return
    const i = orden[cola++]
    const im = new Image()
    im.decoding = 'async'
    im.onload = () => { cuadros[i] = im; if (Math.abs(i - pActual * (total - 1)) <= 8) { ultimo = -1; pinta(pActual) } siguiente() }
    im.onerror = siguiente
    im.src = `${dir}${String(i + 1).padStart(digitos, '0')}.${ext}`
  }
  for (let k = 0; k < paralelo; k++) siguiente()

  const cercano = (i) => {
    for (let d = 1; d < total; d++) {
      if (cuadros[i - d]) return cuadros[i - d]
      if (cuadros[i + d]) return cuadros[i + d]
    }
    return null
  }
  /** object-fit: cover con un poco de sobreescaneo (1.03) para que no se vea la orilla al fundir. */
  const cubrir = (im, alfa) => {
    const s = Math.max(W / im.naturalWidth, H / im.naturalHeight) * 1.03
    const w = im.naturalWidth * s, h = im.naturalHeight * s
    ctx.globalAlpha = alfa
    ctx.drawImage(im, (W - w) / 2, (H - h) / 2, w, h)
    ctx.globalAlpha = 1
  }

  function pinta(p) {
    pActual = p
    if (!W) return
    const f = p * (total - 1)
    const a = Math.floor(f / paso) * paso, b = Math.min(total - 1, a + paso), u = (f - a) / paso
    const clave = Math.round(f * 4)
    if (clave === ultimo) return   // solo repinta si cambió (¼ de cuadro)
    ultimo = clave
    ctx.fillStyle = fondo
    ctx.fillRect(0, 0, W, H)
    const A = cuadros[a] || cercano(a), B = cuadros[b]
    if (A) cubrir(A, 1)
    if (B && u > 0 && B !== A) cubrir(B, u)
  }

  new ResizeObserver(ajustar).observe(canvas)
  return { pinta }
}
