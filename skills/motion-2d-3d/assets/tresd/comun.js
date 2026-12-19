// Ayudas de las tomas continuas: cámara que pasa de telefoto (2D) a lente normal (3D), pistas con cuadros clave y tiempos de la voz.
import * as T from 'three'; import {iv, mez, E} from './motor.js';
const n = (s) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
/** tiempos.json de la pieza → t.V[i] y t.p(i, 'palabra', vez). */
export const voz = (t) => ({...t, p: (i, w, vez = 1) => { let k = 0; for (const [a, s] of t.P[i]) if (a.startsWith(n(w)) && ++k === vez) return t.V[i] + s; throw new Error(`«${w}» no está en la frase ${i}`); }});
/** Cuadros clave [[t, valor | [valores]], …]; cada tramo frena al llegar. */
export const pista = (s, k, e = E) => { if (s <= k[0][0]) return k[0][1]; for (let i = 0; i < k.length - 1; i++) if (s < k[i + 1][0]) { const q = e((s - k[i][0]) / (k[i + 1][0] - k[i][0])), a = k[i][1], b = k[i + 1][1]; return Array.isArray(a) ? a.map((x, j) => mez(x, b[j], q)) : mez(a, b, q); } return k.at(-1)[1]; };
/** Cámara en órbita alrededor de tgt. k = 1 → telefoto (se ve plano) conservando el tamaño del objeto; k = 0 → fov normal. */
export const orbita = (cam, {tgt, az, el, dist, fov = 27}, k = 0) => { const f = mez(fov, 2.6, k), lj = dist * Math.tan(fov * Math.PI / 360) / Math.tan(f * Math.PI / 360); cam.fov = f; cam.near = Math.max(.1, lj - 90); cam.far = lj + 420; cam.up.set(-Math.sin(az) * Math.sin(el), Math.cos(el), -Math.cos(az) * Math.sin(el)); cam.position.set(tgt[0] + Math.sin(az) * Math.cos(el) * lj, tgt[1] + Math.sin(el) * lj, tgt[2] + Math.cos(az) * Math.cos(el) * lj); cam.lookAt(...tgt); return lj - dist; };
/** Tinte de un material entre dos colores. */
export const tinte = (() => { const a = new T.Color(), b = new T.Color(); return (m, c1, c2, k) => m.color.copy(a.set(c1)).lerp(b.set(c2), k); })();
/** Salida común: los últimos segundos se aplana, gira, se encoge y se apaga donde nace el logo. */
export const salida = (t, fin) => ({q: iv(t, fin - .62, fin - .02, (x) => x ** 2.4), luz: 1 - iv(t, fin - .42, fin - .04)});
