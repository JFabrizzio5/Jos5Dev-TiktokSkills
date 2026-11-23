/* Capturas de la película en Chrome sin ventana (no depende del panel del navegador).
 *
 * Uso: node capturar-pelicula.cjs <url> <carpeta> <ancho>x<alto> T1 T2 …
 *   PLAYWRIGHT=~/Documents/GitHub/OrbitRun/node_modules/playwright node <skill>/scripts/capturar-pelicula.cjs http://localhost:4660/ /tmp/c 1280x720 1.5 5 15.9 17 18.6 20.3 26
 *
 * T son segundos de película (window.__irT, solo con `npm run dev`). Playwright: el de la variable
 * PLAYWRIGHT o el que encuentre require; usa el Chrome instalado con SwiftShader (WebGL sin GPU).
 *
 * Guarda hero.png y T-<T>.png (window.__irT, solo con `npm run dev`) e imprime JSON con el costo de
 * dibujo de cada toma (llamadas, triángulos) y los errores de consola. Sale con 1 si hay errores.
 */
const fs = require('fs')
const path = require('path')
const pw = require(process.env.PLAYWRIGHT || 'playwright')

const [url, salida, tam, ...ts] = process.argv.slice(2)
const [ancho, alto] = (tam || '1280x800').split('x').map(Number)
const movil = ancho < 768
fs.mkdirSync(salida, { recursive: true })

;(async () => {
  const navegador = await pw.chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] })
  const errores = []
  const pagina = await navegador.newPage({ viewport: { width: ancho, height: alto }, deviceScaleFactor: 1, isMobile: movil, hasTouch: movil })
  pagina.on('console', (m) => { if ((m.type() === 'error' || m.type() === 'warning') && !m.text().includes('ReadPixels')) errores.push(`[${m.type()}] ${m.text()}`) })
  pagina.on('pageerror', (e) => errores.push(`[pageerror] ${e}`))
  await pagina.goto(url)
  await pagina.waitForSelector('#carga.listo', { state: 'attached', timeout: 90000 })
  await pagina.waitForTimeout(1500)
  await pagina.screenshot({ path: path.join(salida, 'hero.png') })
  const costo = {}
  for (const t of ts) {
    await pagina.evaluate((x) => window.__irT(x), Number(t))
    await pagina.waitForTimeout(500)
    await pagina.evaluate((x) => window.__irT(x), Number(t))
    await pagina.screenshot({ path: path.join(salida, `T-${t}.png`) })
    costo[t] = await pagina.evaluate(() => window.__motor.info())
  }
  await navegador.close()
  console.log(JSON.stringify({ costo, errores }, null, 1))
  if (errores.some((e) => e.startsWith('[pageerror]') || e.startsWith('[error]'))) process.exit(1)
})().catch((e) => { console.error(e); process.exit(1) })
