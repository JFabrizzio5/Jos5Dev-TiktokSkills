/* Capturas de las escenas en Chrome sin ventana, en puntos exactos del progreso (window.__ir).
 *
 *   PLAYWRIGHT=~/Documents/GitHub/OrbitRun/node_modules/playwright \
 *   node scripts/capturar.cjs http://localhost:<puerto>/ <carpeta> 1280x800 hero:0 hero:0.05 hero:0.2 viaje:0.5 vitrina:0.3
 *
 * Cada punto es <id de la sección>:<p de 0 a 1>. Agrega ?lite=1 a la URL para probar el modo ligero.
 * Imprime JSON con errores de consola, si el modo ligero quedó activo y cuánto pesó la carga inicial.
 * Sale con 1 si hubo errores.
 */
const fs = require('fs')
const path = require('path')
const pw = require(process.env.PLAYWRIGHT || 'playwright')

const [url, salida, tam = '1280x800', ...puntos] = process.argv.slice(2)
const [ancho, alto] = tam.split('x').map(Number)
const movil = ancho < 768
fs.mkdirSync(salida, { recursive: true })

;(async () => {
  const nav = await pw.chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] })
  const pagina = await nav.newPage({ viewport: { width: ancho, height: alto }, isMobile: movil, hasTouch: movil, deviceScaleFactor: 1 })
  const errores = []
  let bytes = 0
  pagina.on('console', (m) => { if (m.type() === 'error') errores.push(m.text()) })
  pagina.on('pageerror', (e) => errores.push(String(e)))
  pagina.on('response', async (r) => { try { bytes += (await r.body()).length } catch {} })
  await pagina.goto(url, { waitUntil: 'load' })
  await pagina.waitForTimeout(1200)
  const inicial = bytes
  await pagina.screenshot({ path: path.join(salida, 'inicio.png') })
  for (const punto of puntos) {
    const [id, p] = punto.split(':')
    const ok = await pagina.evaluate(([i, x]) => { if (!window.__escenas?.[i]) return false; window.__ir(i, x); return true }, [id, Number(p)])
    if (!ok) { errores.push(`no existe la escena "${id}"`); continue }
    await pagina.waitForTimeout(700)   // imágenes que llegan y transiciones CSS
    await pagina.evaluate(([i, x]) => window.__ir(i, x), [id, Number(p)])
    await pagina.screenshot({ path: path.join(salida, `${id}-${p}.png`) })
  }
  const lite = await pagina.evaluate(() => window.LITE)
  await nav.close()
  console.log(JSON.stringify({ lite, cargaInicialKB: Math.round(inicial / 1024), totalKB: Math.round(bytes / 1024), errores }, null, 1))
  process.exit(errores.length ? 1 : 0)
})().catch((e) => { console.error(e); process.exit(1) })
