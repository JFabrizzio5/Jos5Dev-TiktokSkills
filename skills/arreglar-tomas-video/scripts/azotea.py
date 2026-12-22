"""Sigue SOLO la pared del fondo, por la orilla de su azotea y los aparatitos que tiene encima (22-dic: con la columna y la jardinera el letrero bailaba,
porque están cerca y se mueven distinto que la pared). La pared está lejos: basta el giro de la cámara (3 números por cuadro), sin suavizar.
  azotea.py <zona-gris.npy> <base-gris.npy> <base-cuadro> <salida.npy>      → homografía base→cuadro (n, 3, 3) y calidad"""
import sys, numpy as np
from multiprocessing import Pool
F0 = 1400.; CX, CY = 540., 520.                                                   # focal aproximada y centro óptico, en coordenadas de la zona (la zona empieza en 0, 440)
K = np.array([[F0, 0, CX], [0, F0, CY], [0, 0, 1.]]); KI = np.linalg.inv(K)
def giro(a, b, c):
    A, B, C = np.cos([a, b, c]); D, E, F = np.sin([a, b, c])
    return K @ (np.array([[C, -F, 0], [F, C, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, B, -E], [0, E, B]]) @ np.array([[A, 0, D], [0, 1, 0], [-D, 0, A]])) @ KI
def pasa(h, p): q = np.concatenate([p, np.ones((len(p), 1))], 1) @ h.T; return q[:, :2] / q[:, 2:]
def caja(I, a, b): c = np.cumsum(np.pad(I, ((1, 0), (0, 0))), 0, dtype=np.float64); n = len(I); y = np.arange(n); u = np.clip(y + a, 0, n); v = np.clip(y + b, 0, n); return (c[v] - c[u]) / np.maximum(v - u, 1)[:, None]
X = np.arange(3, 300, 3); JB, JA = 230., .15                                        # la jardinera sale siempre ~230 px debajo de la azotea y .15 menos inclinada: esa pareja la delata
def campos(I): J = (I[:, :-2].astype(np.float32) + I[:, 1:-1] + I[:, 2:]) / 3; J = J[:, X]; m = caja(J, 4, 54); return caja(J, -5, -1) - caja(J, 2, 8), m, caja(J * J, 4, 54) - m * m
def afina(D, s2, a, b, tols=(3., 2., 1.4, 1.4), r=4):
    """Posición sub-píxel de la orilla en todas las columnas que la ven, y recta con las que coinciden."""
    c = np.arange(len(X)); n = 0
    for tol in tols:
        L = a * (X - 100) + b; k = np.arange(-r, r + 1); q = np.clip(np.round(L).astype(int)[None] + k[:, None], 1, len(D) - 2); E = D[q, c]; g = np.where(s2[q, c] < 40, E, -9); j = g.argmax(0); bien = (j > 0) & (j < 2 * r) & (g[j, c] > 1.6) & (L > 12) & (L < len(D) - 60)
        e0, e1, e2 = E[np.maximum(j - 1, 0), c], E[j, c], E[np.minimum(j + 1, 2 * r), c]; z = q[j, c] + np.clip(.5 * (e0 - e2) / np.minimum(e0 + e2 - 2 * e1, -1e-3), -.5, .5); w = bien * (np.abs(z - L) < tol) * np.clip(e1, 0, 10); n = int((w > 0).sum())
        if n < 7: return a, b, 0
        B = np.stack([X - 100., np.ones(len(X))], 1); a, b = np.linalg.solve((B * w[:, None]).T @ B + np.eye(2) * 1e-6, (B * w[:, None]).T @ z)
    return a, b, n
def lineas(I, cuantas=4):
    """Orillas posibles: arriba más claro (cielo), abajo 50 px lisos (pared). Lista de (pendiente, altura en x=100, columnas que la confirman)."""
    D, m, s2 = campos(I); O = []; ok = (D > 2.2) & (s2 < 14) & (m > 90) & (D >= np.roll(D, 1, 0)) & (D >= np.roll(D, -1, 0)); ok[:12] = False; ok[-60:] = False; y, i = np.nonzero(ok); d = np.minimum(D[y, i], 12); x = X[i].astype(float); y = y.astype(float)
    for _ in range(cuantas):
        if len(y) < 10: break
        o = np.argsort(-d)[:150]; xx, yy, dd = x[o], y[o], d[o]; u, v = np.triu_indices(len(xx), 1); k = np.abs(xx[u] - xx[v]) > 36; u, v = u[k], v[k]; a = (yy[v] - yy[u]) / (xx[v] - xx[u]); k = (a > -.12) & (a < .6); u, a = u[k], a[k]
        if not len(a): break
        if len(a) > 4000: k = np.random.default_rng(1).choice(len(a), 4000, False); u, a = u[k], a[k]
        r = np.abs(yy[None] - (yy[u][:, None] + a[:, None] * (xx[None] - xx[u][:, None]))); j = int(((r < 1.4) * dd[None]).sum(1).argmax()); a, b, n = afina(D, s2, a[j], yy[u[j]] + a[j] * (100 - xx[u[j]]))
        if n >= 8: O.append((a, b, n))
        k = np.abs(y - (a * (x - 100) + b)) > 6; x, y, d = x[k], y[k], d[k]
    return O
def camino(C):
    """Escoge la azotea en cada cuadro: la que trae jardinera abajo, sin brincos de un cuadro a otro."""
    Q = []
    for c in C:
        q = []
        for a, b, n in c:
            par = any(abs(b2 - b - JB) < 16 and .07 < a - a2 < .23 for a2, b2, _ in c); esj = any(abs(b - b2 - JB) < 16 and .07 < a2 - a < .23 for a2, b2, _ in c)
            if not esj: q.append((a, b, n, min(n, 45) + 18 * par))
            if a < .22 and not par: q.append((a + JA, b - JB, 0, 9 if not esj else 0))     # si solo se ve la jardinera, la azotea debe ir 230 px arriba
        Q.append(q)
    costo, atras = [[-x[3] / 9 for x in Q[0]] + [0.]], [[0] * (len(Q[0]) + 1)]
    for k in range(1, len(Q)):
        c, p = Q[k], Q[k - 1]; w, v = [], []
        for i in range(len(c) + 1):
            t = [costo[-1][j] + (1.2 if i == len(c) or j == len(p) else min(9., abs(c[i][1] - p[j][1]) / 4)) for j in range(len(p) + 1)]; j = int(np.argmin(t)); w.append(j); v.append(t[j] - (c[i][3] / 9 if i < len(c) else 0))
        costo.append(v); atras.append(w)
    i = int(np.argmin(costo[-1])); R = []
    for k in range(len(Q) - 1, -1, -1): R.append(Q[k][i][:3] if i < len(Q[k]) else (np.nan, np.nan, 0)); i = atras[k][i]
    R = np.array(R[::-1], float); ix = np.arange(len(R)); v = np.isfinite(R[:, 1])
    for j in (0, 1): R[~v, j] = np.interp(ix[~v], ix[v], R[v, j])
    return R
def repasa(I, a, b):
    """Segunda vuelta: ya se sabe por dónde va, así que se busca solo ahí (sirve con la toma barrida o casi tapada)."""
    D, m, s2 = campos(I); s2 = np.where(m > 90, s2, 99); return max((afina(D, s2, a, b + d, (6., 3., 1.6, 1.4), 8) for d in (0, -10, 10)), key=lambda r: r[2])
def fija(I, a, b):
    """Cuando solo asoma un pedacito de azotea, la inclinación se toma de los cuadros vecinos y aquí se busca nada más la altura."""
    D, m, s2 = campos(I); G = np.where((s2 < 40) & (m > 90), np.clip(D, 0, 8), 0); d = np.arange(-14, 14.1, .25); y = a * (X - 100) + b + d[:, None]; ok = (y > 3) & (y < len(D) - 60); q = np.clip(y, 0, len(D) - 2); i = q.astype(int); u = q - i; c = np.arange(len(X)); v = (np.where(ok, G[i, c] * (1 - u) + G[i + 1, c] * u, 0) * np.where(X < 78, 1, .1)).sum(1) - .03 * d * d; j = int(v.argmax()); return a, b + d[j], 24
def resuelve(yaw, a, b, a0, b0, ini=(0., 0.)):
    """Con el giro horizontal dado, los otros dos giros salen de que la azotea de la base caiga justo en la línea medida."""
    p, r = ini; P = np.array([[20., a0 * (20 - 100) + b0], [220., a0 * (220 - 100) + b0]]); f = lambda p, r: (lambda q: q[:, 1] - (a * (q[:, 0] - 100) + b))(pasa(giro(yaw, p, r), P))
    for _ in range(4): e = f(p, r); J = np.stack([(f(p + 1e-4, r) - e) / 1e-4, (f(p, r + 1e-4) - e) / 1e-4], 1); d = np.linalg.solve(J, -e); p, r = p + d[0], r + d[1]
    return p, r
U = np.arange(-190, 330, 1.); NN = np.arange(-13., 6.5, 1.5)
NB = np.array([3., 6., 9., 13., 17., 22., 27., 32.]); NT = np.concatenate([NN, NB])
def franja(I, h, a0, b0):
    """La azotea vista en coordenadas de la base: renglones de -13 a +5 px alrededor de la orilla. Solo cuentan las columnas con pared lisa abajo (ni poste ni hojas)."""
    p = np.stack([np.tile(U, len(NT)), np.repeat(NT, len(U)) + np.tile(a0 * (U - 100) + b0, len(NT))], 1); q = pasa(h, p); x, y = q[:, 0], q[:, 1]; H, W = I.shape; ok = (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2); x = np.clip(x, 0, W - 2); y = np.clip(y, 0, H - 2); i, j = x.astype(int), y.astype(int); u, v = x - i, y - j
    T = np.where(ok, I[j, i] * (1 - u) * (1 - v) + I[j, i + 1] * u * (1 - v) + I[j + 1, i] * (1 - u) * v + I[j + 1, i + 1] * u * v, np.nan).reshape(len(NT), len(U)); B, G = T[:len(NN)], T[len(NN):]
    if not np.isfinite(G).any(): return B * np.nan
    m = np.nanmean(G, 0); no = ~(np.isfinite(G).all(0) & (np.nanmax(G, 0) - np.nanmin(G, 0) < 20) & (np.abs(m - np.nanmedian(m)) < 16)); B[:, np.convolve(no, np.ones(7), 'same') > .5] = np.nan; return B
def mueve(I0, I1, b0, b1):
    """Cuánto se movió de lado lo que está cerca (poste y hojas) entre dos cuadros, a la altura de la pared. Fino, pero trae paralaje: solo sirve para el movimiento rápido."""
    n = 90; q = lambda I, b, dx, dy: (lambda y: I[y][:, 0:300])(np.clip(np.arange(n) + int(round(b)) + 6, 0, len(I) - 1)); P, Q = q(I0, b0, 0, 0).astype(np.float32), q(I1, b1, 0, 0).astype(np.float32); p, r = P[::3, ::2] - np.median(P), Q[::3, ::2] - np.median(Q); m = (9e9, 0)
    for d in range(-20, 21): u = r[:, max(0, d):150 + min(0, d)]; v = p[:, max(0, -d):150 - max(0, d)]; e = np.minimum(np.abs(u - v), 30).mean(); m = min(m, (e, d))
    dx, dy = 2. * m[1], 0.; X0, Y0 = np.meshgrid(np.arange(30, 270.), np.arange(3, n - 3.)); T = P[3:n - 3, 30:270]
    for _ in range(6):
        x, y = np.clip(X0 + dx, 0, 298), np.clip(Y0 + dy, 0, n - 2.01); i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; W = Q[j, i] * (1 - u) * (1 - v) + Q[j, i + 1] * u * (1 - v) + Q[j + 1, i] * (1 - u) * v + Q[j + 1, i + 1] * u * v
        gx = np.gradient(W, axis=1); gy = np.gradient(W, axis=0); e = W - T; w = 1 / (1 + (e / 8) ** 2) * (np.hypot(gx, gy) > 3) * ((X0 + dx > 0) & (X0 + dx < 298)); M = np.array([[(w * gx * gx).sum() + 1, (w * gx * gy).sum()], [(w * gx * gy).sum(), (w * gy * gy).sum() + 1]]); d = np.linalg.solve(M, [(w * gx * e).sum(), (w * gy * e).sum()]); dx -= d[0]; dy -= d[1]
    return dx if abs(dx - 2 * m[1]) < 4 else 2. * m[1]
def detalle(B, s=9):                                                               # sin lo que cambia despacio a lo largo de la azotea: quedan los aparatitos
    ok = np.isfinite(B); Z = np.where(ok, B, 0); k = np.ones(2 * s + 1); c = np.array([np.convolve(z, k, 'same') for z in Z]); n = np.array([np.convolve(o.astype(float), k, 'same') for o in ok]); return np.where(ok & (n > s), np.clip(Z - c / np.maximum(n, 1), -25, 25), np.nan)
def pares(A, B): ok = np.isfinite(A) & np.isfinite(B); n = ok.sum(); a, b = np.where(ok, A, 0), np.where(ok, B, 0); return ((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-6), n)
def horizontal(I, l, l0, M, y0, R, paso, minimo=420):
    """Prueba giros horizontales y se queda con el que hace coincidir los aparatitos con el mosaico."""
    Y = y0 + np.arange(-R, R + paso / 2, paso) / F0; V = []; pr = (0., 0.)
    for y in Y:
        pr = resuelve(y, l[0], l[1], l0[0], l0[1], pr); c, n = pares(detalle(franja(I, giro(y, *pr), *l0)), M); V.append(c if n > minimo else -1)
    V = np.array(V); i = int(V.argmax()); e = 0
    if 0 < i < len(V) - 1 and V[i - 1] > -1 and V[i + 1] > -1: d = V[i - 1] + V[i + 1] - 2 * V[i]; e = np.clip(.5 * (V[i - 1] - V[i + 1]) / d, -.5, .5) if d < 0 else 0
    return Y[i] + e * paso / F0, V[i]
# ---------------------------------------------------------------- la toma completa
def _abre(f): return np.load(f, mmap_mode='r')
def _calla(): np.seterr(all='ignore'); import warnings; warnings.filterwarnings('ignore')
def _lin(a): F = _abre(a[0]); return [lineas(np.asarray(F[i])) for i in a[1]]
def _rep(a): F = _abre(a[0]); return [repasa(np.asarray(F[i]), *a[2][i][:2]) for i in a[1]]
def _fij(a): F = _abre(a[0]); return [fija(np.asarray(F[i]), *a[2][i][:2]) for i in a[1]]
def _mue(a): F = _abre(a[0]); return [mueve(np.asarray(F[i - 1]), np.asarray(F[i]), a[2][i - 1][1], a[2][i][1]) if i else 0. for i in a[1]]
def _lado(a): f, ix, L, l0, M, y0, R, p = a; F = _abre(f); _calla(); return [horizontal(np.asarray(F[i]).astype(np.float32), L[i], l0, M, y0[i], R, p) for i in ix]
def _curva(a):
    """Parecido con el mosaico para muchos giros horizontales (búsqueda amplia, sin suponer dónde está)."""
    f, ix, L, l0, M, Y = a; F = _abre(f); _calla(); O = []
    for i in ix:
        I = np.asarray(F[i]).astype(np.float32); pr = (0., 0.); v = []
        for y in Y: pr = resuelve(y, L[i][0], L[i][1], l0[0], l0[1], pr); c, n = pares(detalle(franja(I, giro(y, *pr), *l0)), M); v.append(c if n > 420 else 0)
        O.append(v)
    return O
def poste(I, b, prev=None):
    """Orilla izquierda del poste que tapa la pared: a su izquierda 26 px lisos (pared), a su derecha más oscuro. Devuelve (x a la altura de la azotea, inclinación, renglones que la confirman)."""
    y = np.arange(int(b) + 14, min(int(b) + 170, len(I) - 4), 3); J = np.stack([I[k - 1:k + 2, :330].mean(0) for k in y]).astype(np.float32); c = np.cumsum(np.pad(J, ((0, 0), (1, 0))), 1, dtype=np.float64); c2 = np.cumsum(np.pad(J * J, ((0, 0), (1, 0))), 1, dtype=np.float64); x = np.arange(30, 322); m = lambda a, d: (c[:, x + d] - c[:, x + a]) / (d - a)
    D = m(-5, -1) - m(1, 5); v = (c2[:, x - 2] - c2[:, x - 28]) / 26 - ((c[:, x - 2] - c[:, x - 28]) / 26) ** 2; ok = (D > 9) & (v < 16) & (D >= np.roll(D, 1, 1)) & (D >= np.roll(D, -1, 1)); r, q = np.nonzero(ok)
    if len(r) < 6: return prev if prev is not None else (999., 0., 0)
    X, Yy, W = x[q].astype(float), y[r] - b, np.minimum(D[r, q], 40); u, w = np.triu_indices(len(X), 1); k = np.abs(Yy[u] - Yy[w]) > 20; u, w = u[k], w[k]
    if not len(u): return prev if prev is not None else (999., 0., 0)
    if len(u) > 4000: k = np.random.default_rng(1).choice(len(u), 4000, False); u, w = u[k], w[k]
    d = (X[w] - X[u]) / (Yy[w] - Yy[u]); k = np.abs(d) < .3; u, d = u[k], d[k]
    if not len(u): return prev if prev is not None else (999., 0., 0)
    e = np.abs(X[None] - (X[u][:, None] + d[:, None] * (Yy[None] - Yy[u][:, None]))); j = int(((e < 1.5) * W[None]).sum(1).argmax()); a, b0 = d[j], X[u[j]] - d[j] * Yy[u[j]]
    for _ in range(3):
        z = np.clip(np.round(b0 + a * (y - b)).astype(int)[:, None] + np.arange(-3, 4)[None] - 30, 1, len(x) - 2); E = np.take_along_axis(D, z, 1); h = E.argmax(1); n = np.arange(len(y)); e0, e1, e2 = E[n, np.maximum(h - 1, 0)], E[n, h], E[n, np.minimum(h + 1, 6)]; xs = x[z[n, h]] + np.clip(.5 * (e0 - e2) / np.minimum(e0 + e2 - 2 * e1, -1e-3), -.5, .5); g = (h > 0) & (h < 6) & (e1 > 7) & (np.abs(xs - (b0 + a * (y - b))) < 2)
        if g.sum() < 6: return prev if prev is not None else (999., 0., 0)
        B = np.stack([(y - b)[g], np.ones(g.sum())], 1); a, b0 = np.linalg.lstsq(B, xs[g], rcond=None)[0]
    return b0, a, int(g.sum())
def _pos(a): F = _abre(a[0]); return [poste(np.asarray(F[i]), a[2][i][1]) for i in a[1]]
def postes(gris, L, usar=None, procesos=6):
    """La orilla del poste en cada cuadro; donde no se reconoce, se toma de los vecinos."""
    N = len(_abre(gris)); t = np.arange(N); ix = np.concatenate([np.arange(max(0, a), min(N, b)) for a, b in (usar or [(0, N)])]); P = np.full((N, 3), np.nan)
    with Pool(procesos) as p: P[ix] = np.array([x for q in p.map(_pos, [(gris, k, L) for k in np.array_split(ix, procesos * 2) if len(k)]) for x in q])
    m = np.array([np.nanmedian(P[max(0, k - 6):k + 7, 0]) if np.isfinite(P[max(0, k - 6):k + 7, 0]).any() else np.nan for k in t]); mal = ~np.isfinite(P[:, 0]) | (P[:, 2] < 8) | (np.abs(P[:, 0] - m) > 14)
    for j in (0, 1): P[mal, j] = np.interp(t[mal], t[~mal], P[~mal, j])
    return P, int(mal[ix].sum())
def suave(v, s): k = np.exp(-.5 * (np.arange(-3 * int(np.ceil(s)), 3 * int(np.ceil(s)) + 1) / s) ** 2); p = len(k) // 2; return np.convolve(np.pad(v, p, 'edge'), k / k.sum(), 'valid')
def sigue(gris, mosaico, usar=None, procesos=4, di=print):
    """Homografía base→cuadro para cada cuadro de `gris` (n, alto, ancho). `usar`: lista de (a, b) si solo interesan esos tramos. Devuelve H (n,3,3), calidad (n)."""
    F = _abre(gris); N = len(F); z = np.load(mosaico); l0, M = z['l0'], z['M']; T = [(max(0, a), min(N, b)) for a, b in (usar or [(0, N)])]; t = np.arange(N); Q = np.zeros(N); yf = np.zeros(N)
    with Pool(procesos) as p:
        parte = lambda f, ix, *r: [x for q in p.map(f, [(gris, t, *r) for t in np.array_split(ix, procesos * 2) if len(t)]) for x in q]
        L = np.array(parte(_rep, t, camino(parte(_lin, t)))); bien = L[:, 2] >= 7
        for j in (0, 1): L[~bien, j] = np.interp(t[~bien], t[bien], L[bien, j])
        md = np.array([np.median(L[max(0, k - 30):k + 31, 0]) for k in t]); raro = (L[:, 2] < 27) & (np.abs(L[:, 0] - md) > .018)
        if raro.any():
            G = L.copy()
            for j in (0, 1): G[raro, j] = np.interp(t[raro], t[~raro], L[~raro, j])
            L[raro] = np.array(parte(_fij, t[raro], G))
        for a, b in T:
            ix = np.arange(a, b); m = np.array(parte(_mue, ix, L)); m[0] = 0; X = np.cumsum(m); s = np.unique(np.r_[ix[::5], ix[-1]]); Y = np.arange(-190, 111, 3.); V = np.array(parte(_curva, s, L, l0, M, Y / F0)); c = -V[0] * 6; at = []
            for k in range(1, len(s)):                                                  # el camino más parecido al mosaico que además se mueve como el poste
                q = c[None] + np.minimum(np.maximum(np.abs(Y[:, None] - Y[None] - (X[s[k] - a] - X[s[k - 1] - a])) - 2.5, 0) / 1.2, 25); j = q.argmin(1); at.append(j); c = q[np.arange(len(Y)), j] - V[k] * 6
            i = int(c.argmin()); cam = [i]
            for j in at[::-1]: i = int(j[i]); cam.append(i)
            y = np.full(N, 0.); y[ix] = X + np.interp(ix, s, Y[np.array(cam[::-1])] - X[s - a])
            for R, paso in ((9, 1.), (2, .5)):
                r = np.array(parte(_lado, ix, L, l0, M, y / F0, R, paso)); q = r[:, 0] * F0 - X; ok = np.isfinite(q) & (r[:, 1] > .35); Q[ix] = r[:, 1]
                if ok.sum() < 5: di(f'tramo {a}-{b}: no se reconoce la azotea'); break
                q = np.interp(ix, ix[ok], q[ok]); q = np.array([np.median(q[max(0, k - 3):k + 4]) for k in range(len(q))]); y[ix] = X + suave(q, 2.5)                 # rápido: el poste; despacio: la azotea
            yf[ix] = y[ix]; di(f'tramo {a}-{b}: parecido med {np.median(Q[ix]):.2f}, flojos {int((Q[ix] < .35).sum())}, sin línea {int((~bien[ix]).sum())}')
    H = np.array([giro(yf[k] / F0, *resuelve(yf[k] / F0, L[k, 0], L[k, 1], *l0)) if any(a <= k < b for a, b in T) else np.eye(3) for k in t]); return H, Q, L, yf
if __name__ == '__main__':
    import time; T = time.time(); g, m, sal = sys.argv[1:4]; us = [tuple(map(int, x.split('-'))) for x in sys.argv[4:]] or None; H, Q, L, y = sigue(g, m, us); np.savez(sal, H=H, Q=Q, L=L, y=y); print(round(time.time() - T, 1), 's')
