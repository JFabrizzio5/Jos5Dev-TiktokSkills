"""Mide cómo se mueve lo fijo de la escena (interior del coche, pared, mesa) en cada cuadro, para pegarle algo encima sin que nade.

Uso: seguir.py carpeta_de_cuadros movimiento.json --base 60 --puntos "960,330 560,400 480,470 …" [--lado 88]
  carpeta    cuadros en orden (ffmpeg -i clip.mp4 cuadros/%04d.jpg)
  --base     número del cuadro de referencia: ahí se miden los puntos (el primero es el 1)
  --puntos   8 a 14 zonas con detalle que NO se muevan solas: ni manos, ni cara, ni lo que se ve por la ventana
Guarda por cuadro giro+escala y corrimiento. Lo que está a otra distancia (espejo, volante) se mide aparte, con sus propios puntos.
"""
import argparse, glob, json, os
from multiprocessing import Pool
import numpy as np
from PIL import Image


def cuadros(carpeta):
    return sorted(f for f in glob.glob(os.path.join(carpeta, '*')) if f.lower().endswith(('.jpg', '.png')))


def lleva(m, x, y):
    """Punto del cuadro base → dónde queda en el cuadro cuyo movimiento es m."""
    return m[0] * x - m[1] * y + m[2], m[1] * x + m[0] * y + m[3]


def gris(f):
    return np.asarray(Image.open(f).convert('L'), np.float32)


def corrimiento(a, b, hn):
    """Cuánto se movió b para llegar a a (correlación de fase con fracción de pixel) y qué tan clara fue la respuesta."""
    n = len(hn)
    c = np.fft.fft2((a - a.mean()) * hn) * np.conj(np.fft.fft2((b - b.mean()) * hn))
    c /= np.abs(c) ** .55 + 1e-3
    p = np.real(np.fft.ifft2(c))
    y, x = np.unravel_index(p.argmax(), p.shape)

    def fino(l, m, r):
        return .5 * (l - r) / (l - 2 * m + r) if abs(l - 2 * m + r) > 1e-9 else 0
    dy = y + fino(p[(y - 1) % n, x], p[y, x], p[(y + 1) % n, x])
    dx = x + fino(p[y, (x - 1) % n], p[y, x], p[y, (x + 1) % n])
    return dx - n * (dx > n / 2), dy - n * (dy > n / 2), p[y, x] / p.std()


def cadena(z):
    """Avanza cuadro por cuadro desde el base, corrigiendo siempre contra el base para que el error no se acumule."""
    F, base, pts, N, sentido = z
    hn = np.hanning(N)[:, None] * np.hanning(N)[None]
    G, M, R = gris(F[base - 1]), np.array([1, 0, 0, 0.]), {}
    H, W = G.shape
    for i in range(base, len(F) + 1) if sentido > 0 else range(base, 0, -1):
        g = gris(F[i - 1])
        for _ in range(2):
            Q = []
            for x, y in pts:
                X, Y = lleva(M, x, y)
                xi, yi, x0, y0 = int(round(X - N / 2)), int(round(Y - N / 2)), x - N // 2, y - N // 2
                if min(xi, yi, x0, y0) < 0 or max(xi, x0) + N > W or max(yi, y0) + N > H:
                    continue
                dx, dy, k = corrimiento(g[yi:yi + N, xi:xi + N], G[y0:y0 + N, x0:x0 + N], hn)
                if k > 5 and max(abs(dx), abs(dy)) < 24:
                    Q.append((x, y, xi + N / 2 + dx, yi + N / 2 + dy))
            if len(Q) < 3:
                continue
            Q = np.array(Q)
            a, b, ok = Q[:, 0] + 1j * Q[:, 1], Q[:, 2] + 1j * Q[:, 3], np.ones(len(Q), bool)
            for _ in range(4):                                             # se descartan los puntos que no van con los demás
                s, t = np.linalg.lstsq(np.c_[a[ok], np.ones(ok.sum())], b[ok], rcond=None)[0]
                e = np.abs(s * a + t - b)
                ok = e < max(1.5, 2 * np.median(e[ok]))
                ok = ok if ok.sum() >= 3 else np.ones(len(Q), bool)
            M = np.array([s.real, s.imag, t.real, t.imag])
        R[i] = (M.tolist(), len(Q), round(float(e[ok].mean()), 2) if len(Q) >= 3 else None)
    return R


def suaviza(m):
    """Mediana de 5 y un gaussiano corto: quita el temblor de la medida, no el de la cámara."""
    k = np.exp(-.5 * (np.arange(-8, 9) / 1.2) ** 2)
    k /= k.sum()
    n, o = len(m), []
    for c in range(4):
        v = np.array([np.median(m[max(0, q - 2):q + 3, c]) for q in range(n)])
        o.append(np.convolve(np.pad(v, 8, 'edge'), k, 'valid'))
    return np.stack(o, 1)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('carpeta')
    a.add_argument('salida')
    a.add_argument('--base', type=int, required=True)
    a.add_argument('--puntos', required=True)
    a.add_argument('--lado', type=int, default=88)
    a = a.parse_args()
    F, P = cuadros(a.carpeta), [tuple(map(int, p.split(','))) for p in a.puntos.split()]
    with Pool(2) as p:
        d, r = p.map(cadena, [(F, a.base, P, a.lado, s) for s in (1, -1)])
    r.update(d)
    crudo = np.array([r[i][0] for i in range(1, len(F) + 1)])
    json.dump(dict(base=a.base, n=len(F), m=suaviza(crudo).round(5).tolist(), crudo=crudo.round(5).tolist()), open(a.salida, 'w'))
    pocos = [i for i in r if r[i][1] < 4]
    err = [r[i][2] for i in r if r[i][2] is not None]
    print(f'{len(F)} cuadros | error típico {np.median(err):.2f} px, peor {max(err):.2f}', '| con pocos puntos: ' + str(sorted(pocos)) if pocos else '')
