/* Revisión completa de la landing en Chrome sin ventana (no depende del panel del navegador).
 *
 * Uso: node capturar-recorrido.cjs <url> <carpeta-salida> <ancho>x<alto> t1 t2 …
 *   ej. node capturar-recorrido.cjs http://localhost:4620/ /tmp/capturas 1280x800 0.2 1.2 1.62 2.3
 *
 * Guarda en la carpeta:
 *   hero.png            antes de bajar
 *   t-<t>.png           cada punto del recorrido (window.__irA(t); solo existe con `npm run dev`)
 *   seccion-<n>.png     cada <section class="seccion"> después del recorrido
 *   reducido.png        la página completa con prefers-reduced-motion
 * e imprime un JSON con: tamaño del canvas, errores y avisos de consola, vistas tapadas
 * (window.__revisar(), si existe) y el chequeo de movimiento reducido (sin pin, con lista).
 * Se sale con código 1 si hay errores de página.
 *
 * Servidor: tiene que estar corriendo (`npm run dev`, o preview_start con su entrada en launch.json).
 * Playwright: el de la variable PLAYWRIGHT (ruta a node_modules/playwright) o el que encuentre
 * require. Usa el Chrome instalado (channel: 'chrome') con SwiftShader para que WebGL funcione sin GPU.
 */
const fs = require('fs')
const path = require('path')
const pw = require(process.env.PLAYWRIGHT || 'playwright')

const [url, salida, tam, ...ts] = process.argv.slice(2)
if (!url || !salida) {
  console.error('Uso: node capturar.cjs <url> <carpeta-salida> <ancho>x<alto> t1 t2 …')
  process.exit(1)
}
const [ancho, alto] = (tam || '1280x800').split('x').map(Number)
const movil = ancho < 768
fs.mkdirSync(salida, { recursive: true })

async function abrir(navegador, opciones, errores) {
  const pagina = await navegador.newPage({ viewport: { width: ancho, height: alto }, deviceScaleFactor: 1, isMobile: movil, hasTouch: movil, ...opciones })
  pagina.on('console', (m) => {
    // "GPU stall due to ReadPixels" lo provoca la propia captura con SwiftShader: no es de la página.
    if ((m.type() === 'error' || m.type() === 'warning') && !m.text().includes('ReadPixels')) errores.push(`[${m.type()}] ${m.text()}`)
  })
  pagina.on('pageerror', (e) => errores.push(`[pageerror] ${e}`))
  await pagina.goto(url)
  await pagina.waitForSelector('#carga.listo', { state: 'attached', timeout: 90000 })
  await pagina.waitForTimeout(2500) // las demás zonas se arman después de quitar la carga
  return pagina
}

;(async () => {
  const navegador = await pw.chromium.launch({
    channel: 'chrome', headless: true,
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  })
  const errores = []
  const pagina = await abrir(navegador, {}, errores)
  await pagina.screenshot({ path: path.join(salida, 'hero.png') })
  const hayIrA = await pagina.evaluate(() => typeof window.__irA === 'function')
  if (!hayIrA && ts.length) errores.push('[capturar] window.__irA no existe: ¿el servidor es `npm run dev`?')
  for (const t of hayIrA ? ts : []) {
    await pagina.evaluate((x) => window.__irA(x), Number(t))
    await pagina.waitForTimeout(1400)
    await pagina.screenshot({ path: path.join(salida, `t-${t}.png`) })
  }
  const lienzo = await pagina.evaluate(() => { const c = document.querySelector('canvas'); return c ? [c.clientWidth, c.clientHeight, c.width, c.height] : null })
  const vistas = await pagina.evaluate(() => (typeof window.__revisar === 'function' ? window.__revisar() : 'sin __revisar'))

  // Secciones de abajo: se baja hasta cada una (con Lenis si está) y se espera a que aparezca.
  const secciones = await pagina.evaluate(() => document.querySelectorAll('main > section.seccion').length)
  for (let i = 0; i < secciones; i++) {
    await pagina.evaluate((n) => {
      const el = document.querySelectorAll('main > section.seccion')[n]
      if (window.__lenis) window.__lenis.scrollTo(el, { immediate: true, force: true })
      else el.scrollIntoView()
    }, i)
    await pagina.waitForTimeout(1200)
    await pagina.screenshot({ path: path.join(salida, `seccion-${i + 1}.png`) })
  }
  await pagina.close()

  // Movimiento reducido: sin pin, con la lista del recorrido.
  const reducida = await abrir(navegador, { reducedMotion: 'reduce' }, errores)
  const reducido = await reducida.evaluate(() => ({
    pin: !!document.querySelector('.pin-spacer'),
    lista: !(document.querySelector('.recorrido-estatico')?.hidden ?? true),
    articulos: document.querySelectorAll('.recorrido-estatico article').length,
  }))
  await reducida.screenshot({ path: path.join(salida, 'reducido.png'), fullPage: true })
  await navegador.close()

  console.log(JSON.stringify({ lienzo: lienzo && { css: lienzo.slice(0, 2), px: lienzo.slice(2) }, vistas, secciones, reducido, errores }, null, 2))
  if (errores.some((e) => e.startsWith('[pageerror]') || e.startsWith('[error]'))) process.exit(1)
})().catch((e) => { console.error(e); process.exit(1) })
