/* Graba la animación como video (MP4) cuadro por cuadro, con reloj virtual: sin cuadros perdidos ni tirones,
 * aunque la máquina sea lenta. Sirve para los dos modos y para formato vertical de TikTok/Reels/Shorts.
 *
 * Uso:
 *   PLAYWRIGHT=~/Documents/GitHub/OrbitRun/node_modules/playwright \
 *   node grabar-video.cjs <url> <plan.json> <salida.mp4> [opciones]
 *
 * Opciones:
 *   --tam 540x960     tamaño CSS de la pantalla (por omisión 540x960 = celular; el video sale al doble: 1080×1920)
 *   --densidad 2      multiplicador de píxeles (2 → 1080×1920 con 540x960)
 *   --fps 30
 *   --ocultar ".nav"  selectores CSS que no salen en el video (separados por coma). Por omisión, el menú.
 *   --gpu             usa la GPU (Metal) en vez de SwiftShader: mucho más rápido; si sale negro, quítalo.
 *   --cuadros         conserva la carpeta de cuadros JPG junto al MP4.
 *
 * plan.json: tramos seguidos. Cada uno va de `desde` a `hasta` en `dur` segundos de video:
 *   [{"desde": 0, "hasta": 9.5, "dur": 6}, {"desde": 15.9, "hasta": 20.3, "dur": 8, "curva": "suave"}]
 *   - Película: desde/hasta son segundos de película T (window.__irT). Recorrido: paradas t (window.__irA).
 *   - `curva`: "lineal" (por omisión) o "suave" (arranca y frena). Más `dur` para el mismo tramo = cámara lenta.
 *   - Un tramo que no empieza donde acabó el anterior es un corte seco.
 *
 * Ojo: lo que se mueve con transiciones o animaciones CSS (fundidos de subtítulos) va en tiempo real, no en el
 * reloj virtual. Con --gpu se graba casi a tiempo real y se ve bien; sin GPU los fundidos salen más rápidos.
 *
 * Requiere el servidor de desarrollo (`npm run dev`): __irT/__irA solo existen ahí. La URL lleva ?video para
 * que el motor no limite la densidad de píxeles (el script lo agrega si falta). Necesita ffmpeg.
 */
const fs = require('fs')
const os = require('os')
const path = require('path')
const { execFileSync } = require('child_process')
const pw = require(process.env.PLAYWRIGHT || 'playwright')

const args = process.argv.slice(2)
const opcion = (nombre, def) => { const i = args.indexOf(nombre); return i >= 0 ? args.splice(i, 2)[1] : def }
const bandera = (nombre) => { const i = args.indexOf(nombre); if (i >= 0) args.splice(i, 1); return i >= 0 }
const [ancho, alto] = opcion('--tam', '540x960').split('x').map(Number)
const densidad = parseFloat(opcion('--densidad', '2'))
const fps = parseInt(opcion('--fps', '30'))
const ocultar = opcion('--ocultar', '.nav')
const gpu = bandera('--gpu')
const guardarCuadros = bandera('--cuadros')
const [urlA, planA, salidaA] = args
if (!urlA || !planA || !salidaA) {
  console.error('Uso: node grabar-video.cjs <url> <plan.json> <salida.mp4> [--tam 540x960] [--densidad 2] [--fps 30] [--ocultar ".nav"] [--gpu] [--cuadros]')
  process.exit(2)
}
const url = new URL(urlA)
url.searchParams.set('video', '')
const plan = JSON.parse(fs.readFileSync(planA, 'utf8'))
const salida = path.resolve(salidaA)
const carpeta = guardarCuadros ? salida.replace(/\.mp4$/i, '') + '-cuadros' : fs.mkdtempSync(path.join(os.tmpdir(), 'voxeles-video-'))
fs.mkdirSync(carpeta, { recursive: true })

// Reloj virtual: performance.now, Date.now y requestAnimationFrame los avanza este script. Mientras la página
// carga corre solo, en tiempo real; con __manual() se queda quieto hasta cada __avanzar(ms).
const RELOJ = `(() => {
  let ahora = 0, cola = [], id = 0
  const inicio = Date.now()
  performance.now = () => ahora
  Date.now = () => inicio + ahora
  window.requestAnimationFrame = (cb) => { cola.push([++id, cb]); return id }
  window.cancelAnimationFrame = (x) => { cola = cola.filter(([i]) => i !== x) }
  window.__avanzar = (ms) => { ahora += ms; const q = cola; cola = []; for (const [, cb] of q) { try { cb(ahora) } catch (e) { console.error(e) } } }
  let bomba = setInterval(() => window.__avanzar(1000 / 60), 16)
  window.__manual = () => { clearInterval(bomba); bomba = null }
})()`

;(async () => {
  const banderas = gpu
    ? ['--enable-gpu', '--use-angle=metal', '--ignore-gpu-blocklist']
    : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
  const navegador = await pw.chromium.launch({ channel: 'chrome', headless: true, args: banderas })
  const movil = ancho < 768
  const pagina = await navegador.newPage({ viewport: { width: ancho, height: alto }, deviceScaleFactor: densidad, isMobile: movil, hasTouch: movil })
  const errores = []
  pagina.on('pageerror', (e) => errores.push(String(e)))
  pagina.on('console', (m) => { if (m.type() === 'error' && !m.text().includes('ReadPixels')) errores.push(m.text()) })
  await pagina.addInitScript(RELOJ)
  await pagina.goto(url.href)
  await pagina.waitForSelector('#carga.listo', { state: 'attached', timeout: 120000 })
  await pagina.waitForFunction(() => window.__irT || window.__irA, null, { timeout: 30000 })
    .catch(() => { throw new Error('No existe window.__irT ni window.__irA: ¿el servidor es `npm run dev`?') })
  if (ocultar) await pagina.addStyleTag({ content: `${ocultar} { visibility: hidden !important; }` })
  await pagina.waitForTimeout(1500)
  const ir = await pagina.evaluate(() => (window.__irT ? '__irT' : '__irA'))
  await pagina.evaluate(() => window.__manual())

  const paso = 1000 / fps
  const curva = (u, c) => (c === 'suave' ? u * u * (3 - 2 * u) : u)
  let cuadro = 0, anterior = null
  const t0 = Date.now()
  for (const tramo of plan) {
    const total = Math.max(1, Math.round(tramo.dur * fps))
    // Al empezar o al haber corte, deja que la escena se asiente sin grabar.
    if (anterior === null || Math.abs(anterior - tramo.desde) > 1e-6) {
      for (let i = 0; i < 20; i++) await pagina.evaluate(([f, x, ms]) => { window[f](x); window.__avanzar(ms) }, [ir, tramo.desde, paso])
      // Las transiciones CSS (títulos, subtítulos, menú) corren en tiempo real, no en el reloj virtual:
      // hay que darles tiempo de verdad para que no salgan a medio fundido en el primer cuadro.
      await pagina.waitForTimeout(1200)
    }
    for (let i = 0; i < total; i++) {
      const u = total > 1 ? i / (total - 1) : 1
      const x = tramo.desde + (tramo.hasta - tramo.desde) * curva(u, tramo.curva)
      await pagina.evaluate(([f, x, ms]) => { window[f](x); window.__avanzar(ms) }, [ir, x, paso])
      await pagina.screenshot({ path: path.join(carpeta, `c${String(cuadro).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92 })
      cuadro++
      if (cuadro % 60 === 0) console.error(`${cuadro} cuadros, ${((Date.now() - t0) / 1000).toFixed(0)} s`)
    }
    anterior = tramo.hasta
  }
  await navegador.close()

  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(carpeta, 'c%05d.jpg'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', salida])
  if (!guardarCuadros) fs.rmSync(carpeta, { recursive: true, force: true })
  console.log(JSON.stringify({ salida, cuadros: cuadro, segundos: +(cuadro / fps).toFixed(2), tam: `${ancho * densidad}x${alto * densidad}`, modo: ir === '__irT' ? 'pelicula' : 'recorrido', errores }, null, 1))
  process.exit(errores.length ? 1 : 0)
})().catch((e) => { console.error(e); process.exit(1) })
