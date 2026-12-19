// Esferas dentro de una botella boca abajo: caen, se atoran en el cuello y, cuando se abre, salen. Cálculo fijo (siempre igual): lo usan el 3D y el primer cuadro en 2D.
export const R = .42, YB = -2.3, YT = 4.1;
/** radio interior de la botella a la altura y, con el cuello abierto a (0 cerrado, 1 abierto) */
export const perfil = (y, a) => { const c = .4 + a * 1.35, s = Math.max(0, Math.min(1, (y + .1) / 1.7)), q = s * s * (3 - 2 * s), b = 2.45, r = c + (b - c) * q; return y > YT - .7 ? r * Math.sqrt(Math.max(.02, 1 - ((y - YT + .7) / .72) ** 2)) : r; };
const azar = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
/** abre(s): apertura en el tiempo s (desde 0). Devuelve cuadros a 60 por segundo: [[x,y,z], …] por esfera. */
export function simula(dur, abre, n = 58, suelo = -5) {
  const p = [], v = [], out = []; for (let i = 0; i < n; i++) { const a = azar(i) * 6.28, r = Math.sqrt(azar(i + 90)) * 1.7; p.push([Math.cos(a) * r, 1.4 + i * .075 + azar(i + 50) * .2, Math.sin(a) * r]); v.push([0, 0, 0]); }
  const paso = (a, dt, g = 4.2) => { for (let i = 0; i < n; i++) { v[i][1] -= g * dt; const o = p[i].slice(); for (let k = 0; k < 3; k++) p[i][k] += v[i][k] * dt; p[i].o = o; }
    for (let it = 0; it < 5; it++) { for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const d = [0, 1, 2].map((k) => p[j][k] - p[i][k]), l = Math.hypot(...d) || 1e-4; if (l < 2 * R) { const m = (2 * R - l) / 2 / l; for (let k = 0; k < 3; k++) { p[i][k] -= d[k] * m; p[j][k] += d[k] * m; } } }
      for (let i = 0; i < n; i++) { const q = p[i], h = Math.hypot(q[0], q[2]) || 1e-4; if (q[1] > YB) { const lim = Math.max(0, perfil(q[1], a) - R); if (h > lim) { const e = (h - lim), pen = (perfil(q[1] + .05, a) - perfil(q[1] - .05, a)) / .1, f = 1 / (1 + pen * pen); q[0] -= q[0] / h * e * f; q[2] -= q[2] / h * e * f; q[1] += e * pen * f; } } if (q[1] > YT - R - .05 && q[1] < YT + 1) q[1] = YT - R - .05; if (q[1] < suelo + R) q[1] = suelo + R; } }
    for (let i = 0; i < n; i++) { const en = p[i][1] <= suelo + R + .01; for (let k = 0; k < 3; k++) v[i][k] = Math.max(-11, Math.min(11, (p[i][k] - p[i].o[k]) / dt)) * (en ? .985 : .992); } };
  for (let i = 0; i < 1400; i++) paso(0, 1 / 240, 15); for (const q of v) q.fill(0); const N = Math.ceil(dur * 60) + 2;
  for (let f = 0; f < N; f++) { out.push(p.map((q) => [q[0], q[1], q[2]])); for (let k = 0; k < 4; k++) paso(abre((f + k / 4) / 60), 1 / 240); } return out;
}
