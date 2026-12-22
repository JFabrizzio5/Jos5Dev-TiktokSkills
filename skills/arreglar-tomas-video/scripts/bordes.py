"""Encuentra la orilla real de un marco (cristal, pantalla, pared) en todos los cuadros, por su FORMA y no por su brillo.
Una máscara por brillo se come el marco cuando el fondo viene muy blanco; esto no.

Uso: bordes.py carpeta_de_cuadros movimiento.json piezas.json bordes.json [--persona mascaras/] [--ver 1,30,60 hoja.jpg]
  movimiento.json  lo que sale de seguir.py
  piezas.json      {"marco": {"puntos": [[x,y], …], "hacia": [x,y], "rango": [-7,27], "paso": 5, "por_color": false}, …}
                   puntos: el borde trazado a ojo sobre el cuadro base · hacia: un punto del lado del fondo que se va a cambiar
                   rango: pixeles que busca hacia adentro del marco y hacia el fondo · por_color: si el marco no es oscuro
  --persona        máscaras de la persona (blanco = persona), una por cuadro: donde ella tapa el borde, no se mide
Una pieza por cada cosa que se mueva distinto (techo y poste van aparte). Error normal: 0.2–0.4 px; arriba de 1, revisa con --ver.
"""
import argparse, json, warnings
import numpy as np
from PIL import Image, ImageDraw
from seguir import cuadros, lleva

LUM = np.array([.299, .587, .114], np.float32)


def trazo(P, paso):
    """Puntos cada `paso` px a lo largo del trazo, suavizados, y su normal."""
    P = np.array(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.arange(0, d[-1], paso)
    q = np.stack([np.interp(s, d, P[:, k]) for k in (0, 1)], 1)
    k = np.exp(-.5 * (np.arange(-9, 10) / 3.5) ** 2)
    k /= k.sum()
    q = np.stack([np.convolve(np.pad(q[:, j], 9, 'reflect', reflect_type='odd'), k, 'valid') for j in (0, 1)], 1)
    t = np.gradient(q, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return q, np.stack([-t[:, 1], t[:, 0]], 1)


def muestra(l, x, y):
    x, y = np.clip(x, 0, l.shape[1] - 1.1), np.clip(y, 0, l.shape[0] - 1.1)
    a, b = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - a, y - b
    return l[b, a] * (1 - u) * (1 - v) + l[b, a + 1] * u * (1 - v) + l[b + 1, a] * (1 - u) * v + l[b + 1, a + 1] * u * v


def cruce(v, c3, T, por_color):
    """Dónde pasa de marco a fondo, a la mitad del cambio (con fracción de pixel). None si no se distingue."""
    if por_color:
        d, s = np.median(c3[T < T[0] + 7], 0), np.median(c3[T > T[-1] - 7], 0)
        q = float((d - s) @ (d - s))
        if q < 26 ** 2:
            return None
        p = ((c3 - s) @ (d - s)) / q
        w = np.where(p < .5)[0]
        return T[w[0] - 1] + .5 * (p[w[0] - 1] - .5) / (p[w[0] - 1] - p[w[0]]) if len(w) and w[0] > 0 and p[w[0] - 1] >= .5 else None
    j = int(np.argmin(v[:40]))
    osc, cal = v[j], np.median(v[-12:])
    if osc > 48 or cal - osc < 48:
        return None
    mid = osc + .5 * (cal - osc)
    w = np.where(v[j:] > mid)[0]
    if not len(w) or w[0] == 0:
        return None
    a = j + w[0]
    return T[a - 1] + .5 * (mid - v[a - 1]) / (v[a] - v[a - 1])


def suave(t, medio, s):
    t = np.array([np.median(t[max(0, k - medio):k + medio + 1]) for k in range(len(t))])
    w = int(3 * s) + 1
    g = np.exp(-.5 * (np.arange(-w, w + 1) / s) ** 2)
    return np.convolve(np.pad(t, w, 'edge'), g / g.sum(), 'valid')


def rellena(t):
    ok = np.isfinite(t)
    return np.interp(np.arange(len(t)), np.where(ok)[0], t[ok])


def mide(F, M, pieza, personas=None):
    q, nn = trazo(pieza['puntos'], pieza.get('paso', 5))
    if (np.array(pieza['hacia']) - q.mean(0)) @ nn.mean(0) < 0:
        nn = -nn
    a, b = pieza.get('rango', [-7, 27])
    T, n = np.arange(a, b, .5), len(F)
    R = np.full((n, len(q)), np.nan)
    X = q[None] + nn[None] * T[:, None, None]
    for i in range(n):
        im = np.asarray(Image.open(F[i]).convert('RGB'), np.float32)
        xy = lleva(M[i], X[..., 0], X[..., 1])
        v = muestra(im @ LUM, *xy)
        c3 = np.stack([muestra(im[..., h], *xy) for h in range(3)], -1)
        tapa = muestra(np.asarray(Image.open(personas[i]).convert('L').resize(im.shape[1::-1]), np.float32), *xy).max(0) if personas else np.zeros(len(q))
        for k in range(len(q)):
            if tapa[k] <= 38 and 4 < xy[0][:, k].min() and xy[0][:, k].max() < im.shape[1] - 4:
                r = cruce(v[:, k], c3[:, k], T, pieza.get('por_color', False))
                R[i, k] = np.nan if r is None else r
    veces, junta = np.isfinite(R).sum(0), min(25, len(q) // 2)
    t = suave(rellena(np.where(veces >= 8, np.nanmedian(R, axis=0), np.nan)), 3, 2.5)
    # cada cuadro: corrimiento en x,y + giro + escala, con ajuste robusto (los cuadros con cielo quemado no mandan)
    pc = q - q.mean(0)
    B = np.stack([nn[:, 0], nn[:, 1], (nn[:, 1] * pc[:, 0] - nn[:, 0] * pc[:, 1]) / 100, (nn * pc).sum(1) / 100], 1)
    A, freno = np.full((n, 4), np.nan), np.diag([.3, .3, 4., 4.])
    for _ in range(5):
        for i in range(n):
            e, g = R[i] - t, np.isfinite(R[i])
            if g.sum() < junta:
                A[i] = np.nan
                continue
            e, w, x = np.where(g, e, 0), g.astype(float), np.zeros(4)
            s0 = max(1., np.median(np.abs(e[g] - np.median(e[g]))) * 1.5)
            for k in range(14):
                w = g / (1 + ((e - B @ x) / max(.7, s0 * .8 ** k)) ** 2) ** 1.5 if k else w
                x = np.linalg.solve((B * w[:, None]).T @ B + freno, (B * w[:, None]).T @ e)
            A[i] = x
        t = suave(rellena(np.where(veces >= 8, np.nanmedian(R - A @ B.T, axis=0), np.nan)), 2, 1.8)
    A = np.stack([rellena(A[:, k]) for k in range(4)], 1)
    mv = A @ B.T                                                           # solo se corrige el cuadro que se dispara contra sus vecinos
    raro = np.abs(mv - np.stack([np.median(mv[max(0, j - 2):j + 3], axis=0) for j in range(n)])).max(1) > 5
    A = np.where(raro[:, None], np.stack([np.median(A[max(0, j - 2):j + 3], axis=0) for j in range(n)]), A)
    e = np.abs(R - t - A @ B.T)
    peor = np.array([np.nanmedian(x) if np.isfinite(x).any() else 0 for x in e])
    print(f'  {int((veces >= 8).sum())} de {len(q)} puntos | error típico {np.nanmedian(e):.2f} px, 90 % {np.nanpercentile(e, 90):.2f} | peores cuadros', [(int(k) + 1, round(float(peor[k]), 1)) for k in np.argsort(-peor)[:5]])
    return dict(q=q.round(3).tolist(), n=nn.round(5).tolist(), t=t.round(3).tolist(), m=A.round(4).tolist())


def linea(pieza, M, i, h=0.):
    """La orilla en el cuadro i (desde 0), corrida h px hacia el fondo. Con esto se arma el polígono de la máscara."""
    q, nn, t = (np.array(pieza[k]) for k in 'qnt')
    dx, dy, w, e = pieza['m'][i]
    pc = q - q.mean(0)
    p = q + nn * (t + h)[:, None] + np.stack([dx - w * pc[:, 1] / 100 + e * pc[:, 0] / 100, dy + w * pc[:, 0] / 100 + e * pc[:, 1] / 100], 1)
    return np.stack(lleva(M[i], p[:, 0], p[:, 1]), 1)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for x in ('carpeta', 'movimiento', 'piezas', 'salida'):
        a.add_argument(x)
    a.add_argument('--persona')
    a.add_argument('--ver', nargs=2)
    a = a.parse_args()
    warnings.filterwarnings('ignore')
    np.seterr(all='ignore')
    F, M, P, O = cuadros(a.carpeta), json.load(open(a.movimiento))['m'], json.load(open(a.piezas)), {}
    for k, p in P.items():
        print(k)
        O[k] = mide(F, M, p, cuadros(a.persona) if a.persona else None)
    json.dump(O, open(a.salida, 'w'))
    if a.ver:
        I = [int(x) - 1 for x in a.ver[0].split(',')]
        hoja = Image.new('RGB', (len(I) * 304, len(O) * 304))
        for c, i in enumerate(I):
            im = Image.open(F[i]).convert('RGB')
            for r, p in enumerate(O.values()):                              # acercamiento de 5x a la mitad de cada pieza
                L = linea(p, M, i)
                x, y = L[len(L) // 2]
                t = im.crop((int(x) - 30, int(y) - 30, int(x) + 30, int(y) + 30)).resize((300, 300), Image.LANCZOS)
                ImageDraw.Draw(t).line([((u - int(x) + 30.5) * 5, (v - int(y) + 30.5) * 5) for u, v in L], fill=(255, 0, 90))
                hoja.paste(t, (c * 304, r * 304))
        hoja.save(a.ver[1], quality=92)
        print(a.ver[1], hoja.size)
