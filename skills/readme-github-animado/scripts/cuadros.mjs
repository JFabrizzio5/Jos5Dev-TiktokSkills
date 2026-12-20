// Congela un SVG animado en varios segundos y guarda una captura de cada uno, para revisarlo sin esperar el ciclo.
// Uso: node cuadros.mjs archivo.svg 0,1.5,4.9   (requiere playwright y Chrome instalados)
import { chromium } from 'playwright'
import { readFileSync } from 'node:fs'
const [svg, tiempos = '0,2,4'] = process.argv.slice(2)
const s = readFileSync(svg, 'utf8'), [, , w, h] = s.match(/viewBox="([^"]+)"/)[1].split(' ').map(Number)
const b = await chromium.launch({ channel: 'chrome' })
const p = await b.newPage({ viewport: { width: Math.round(w / 2), height: Math.round(h / 2) }, deviceScaleFactor: 1.5 })
await p.setContent('<body style="margin:0">' + s.replace('<svg ', '<svg width="100%" '))
for (const t of tiempos.split(',')) {
  await p.evaluate(t => document.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000 }), +t)
  await p.waitForTimeout(150)
  const f = svg.replace(/\.svg$/, `-${t}s.png`)
  await p.screenshot({ path: f }); console.log(f)
}
await b.close()
