// Saca muchos cuadros con un solo navegador. Uso: node herramientas/cuadros.mjs <id> <carpeta> [segundos,separados,por,comas] [escala]
// Sin segundos, saca uno poco antes de que termine cada frase: es cuando la escena ya está completa. Los segundos raros se revisan aparte.
import {mkdirSync, readFileSync} from 'fs'; import {bundle} from '@remotion/bundler'; import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
const [,, id, out, seg, tam = '0.3'] = process.argv; mkdirSync(out, {recursive: true}); const d = JSON.parse(readFileSync(`src/${id}.json`)), op = {browserExecutable: process.env.CHROME || null, chromiumOptions: {gl: 'angle'}};
const L = seg && seg !== '-' ? seg.split(',').map(Number) : d.frases.map((f, i) => (d.frases[i + 1]?.[0] ?? d.dur) - 0.45);
const serveUrl = await bundle({entryPoint: `${process.cwd()}/src/index.tsx`, publicDir: `${process.cwd()}/public`}), b = await openBrowser('chrome', op), c = await selectComposition({serveUrl, id, puppeteerInstance: b, ...op}); let n = 0;
const uno = async () => { while (n < L.length) { const i = n++; await renderStill({composition: c, serveUrl, output: `${out}/${String(i).padStart(3, '0')}.jpg`, frame: Math.min(c.durationInFrames - 1, Math.max(0, Math.round(L[i] * c.fps))), imageFormat: 'jpeg', scale: +tam, puppeteerInstance: b, overwrite: true, ...op}); } };
await Promise.all([uno(), uno(), uno()]); await b.close({silent: true}); console.log(`${L.length} cuadros en ${out}`); process.exit(0);
