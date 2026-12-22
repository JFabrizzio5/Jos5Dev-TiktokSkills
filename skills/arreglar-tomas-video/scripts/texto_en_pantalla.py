"""Escribe un número o un texto EN una pantalla de la toma (velocímetro, tablero, celular), con la inclinación de esa pantalla.
De frente se nota pegado; así se ve parte del aparato.

Uso: texto_en_pantalla.py cuadros/ listo/ --base 60 PLANO --texto 28 [opciones]
  PLANO, medido en pixeles sobre el cuadro base; una de dos:
    --elipse "x,y x,y …" --horizontal "x,y x,y"   ocho o más puntos sobre un aro redondo, y una raya que en la pantalla sea horizontal (barrita, base de un ícono)
    --esquinas "x,y x,y x,y x,y"                  pantalla rectangular: arriba-izq, arriba-der, abajo-der, abajo-izq
  --texto 28  ·  --rampa 26:29        texto fijo, o número que cambia de principio a fin del clip
  --abajo "km/h"                      renglón chico debajo, como lo traen los tableros
  --en 0,-0.1  --alto 0.36            lugar y tamaño; la unidad es el radio del aro (o media altura de la pantalla)
  --borra 0.55,0.42                   medio ancho y medio alto de lo que se limpia antes de escribir; 0,0 = nada
  --movimiento movimiento.json        lo que sale de seguir.py, si la cámara se mueve
  --cuadros 12,30,60                  solo esos, para probar      --fuente ruta.ttc:indice
Copia el tamaño, lo borroso y el brillo de lo que ya había en la pantalla. Lo que pase por delante (una mano) no se escribe encima.
"""
import argparse, json, os
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from seguir import cuadros


def puntos(t):
    return np.array([[float(v) for v in p.split(',')] for p in t.split()])


def homografia(src, dst):
    A, B = [], []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.append(np.linalg.solve(np.array(A, float), np.array(B, float)), 1).reshape(3, 3)


def plano_de_elipse(P, raya):
    """El aro es un círculo visto de lado: la elipse da la inclinación y la raya dice hacia dónde queda la derecha."""
    m = P.mean(0)
    X, Y = (P - m).T
    k = np.linalg.lstsq(np.stack([X * X, X * Y, Y * Y, X, Y], 1), np.ones(len(X)), rcond=None)[0]
    Q = np.array([[k[0], k[1] / 2], [k[1] / 2, k[2]]])
    c = -np.linalg.solve(2 * Q, k[3:])
    w, V = np.linalg.eigh(Q / (1 + c @ Q @ c))
    E = V @ np.diag(1 / np.sqrt(w)) @ V.T
    u = np.linalg.solve(E, raya[1] - raya[0])
    u /= np.linalg.norm(u)
    T = np.stack([E @ u, E @ np.array([-u[1], u[0]])], 1)
    r = np.linalg.norm(np.linalg.solve(E, (P - c - m).T), axis=0)
    print(f'aro: centro {(c + m).round(1)}, inclinación {np.degrees(np.arctan2(T[1, 0], T[0, 0])):.0f}°, ancho/alto {np.linalg.norm(T[:, 0]) / np.linalg.norm(T[:, 1]):.2f}, error {np.abs(r - 1).max() * 100:.1f} %')
    return np.array([[T[0, 0], T[0, 1], c[0] + m[0]], [T[1, 0], T[1, 1], c[1] + m[1]], [0, 0, 1]])


def plano_de_esquinas(P):
    prop = np.mean([np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[2] - P[3])]) / np.mean([np.linalg.norm(P[3] - P[0]), np.linalg.norm(P[2] - P[1])])
    return homografia([(-prop, -1), (prop, -1), (prop, 1), (-prop, 1)], P)


def rejilla(H, x, y):
    w = H[2, 0] * x + H[2, 1] * y + H[2, 2]
    return (H[0, 0] * x + H[0, 1] * y + H[0, 2]) / w, (H[1, 0] * x + H[1, 1] * y + H[1, 2]) / w


def movimiento(m):
    return np.array([[m[0], -m[1], m[2]], [m[1], m[0], m[3]], [0, 0, 1]])


def busca_aro(z):
    """Corrimiento fino del aro en un cuadro: donde su línea brilla más que lo que tiene a los lados."""
    f, H = z
    im = np.asarray(Image.open(f).convert('RGB'), np.float32)
    l, piel = im.mean(-1), im[..., 0] - im[..., 2] > 26
    t = np.linspace(0, 2 * np.pi, 120, endpoint=False)

    def linea(dx, dy, e):
        x, y = rejilla(H, np.cos(t) * e, np.sin(t) * e)
        xi, yi = np.rint(x + dx).astype(int), np.rint(y + dy).astype(int)
        ok = (xi >= 0) & (yi >= 0) & (xi < l.shape[1]) & (yi < l.shape[0])
        v = np.full(len(t), np.nan)
        v[ok] = np.where(piel[yi[ok], xi[ok]], np.nan, np.minimum(l[yi[ok], xi[ok]], 150))
        return v

    def nota(dx, dy):
        v = linea(dx, dy, 1) - .5 * (linea(dx, dy, .9) + linea(dx, dy, 1.1))
        return np.nanmean(v) if np.isfinite(v).sum() > 40 else -1
    M = max((nota(a, b), a, b) for a in np.arange(-12, 12.1) for b in np.arange(-10, 10.1))
    return max((nota(M[1] + a, M[2] + b), M[1] + a, M[2] + b) for a in np.arange(-1, 1.1, .25) for b in np.arange(-1, 1.1, .25))[1:]


def desenfoca(a, s):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(s)), np.float32) / 255


def escribe(z):
    f, sal, H, texto, o = z
    im = np.asarray(Image.open(f).convert('RGB'), np.float32)
    cx, cy = o['en']
    esq = np.array([rejilla(H, cx + a * 1.15, cy + b * 1.0) for a in (-1, 1) for b in (-1, 1)])
    x0, y0 = np.maximum(np.floor(esq.min(0)).astype(int) - 6, 0)
    x1, y1 = np.minimum(np.ceil(esq.max(0)).astype(int) + 6, im.shape[1::-1])
    if x1 - x0 < 8 or y1 - y0 < 8:
        Image.fromarray(im.astype('uint8')).save(sal)
        return
    c = im[y0:y1, x0:x1].copy()
    W, A, S, K = x1 - x0, y1 - y0, 4, 220
    D = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ H                       # plano → recorte
    Z = np.array([[1 / K, 0, cx - 1.15], [0, 1 / K, cy - 1.0], [0, 0, 1]])           # lienzo → plano
    inv = np.linalg.inv(np.diag([S, S, 1.]) @ D @ Z)

    def pasa(dibuja):
        t = Image.new('L', (int(2.3 * K), int(2.0 * K)))
        dibuja(ImageDraw.Draw(t), 1.15 * K, 1.0 * K)
        return t.transform((W * S, A * S), Image.PERSPECTIVE, (inv / inv[2, 2]).flatten()[:8], Image.BICUBIC).resize((W, A), Image.BOX)
    piel = desenfoca((c[..., 0] - c[..., 2] > 26).astype(np.float32), .6)[..., None]
    bx, by = o['borra']
    if bx:
        m = np.asarray(pasa(lambda d, a, b: d.rectangle((a - bx * K, b - by * K, a + bx * K, b + by * K), fill=255)), np.float32) / 255
        fuera = (m < .02) & (piel[..., 0] < .1)
        med = np.median(c[fuera], 0) if fuera.sum() > 20 else np.median(c.reshape(-1, 3), 0)
        vale = ((np.abs(c - med).max(-1) < 14) & (piel[..., 0] < .1)).astype(np.float32)          # solo el fondo de la pantalla, no los dígitos viejos
        p = np.maximum(desenfoca(vale, 3.5), .004)[..., None]
        fondo = np.stack([desenfoca(c[..., k] / 255 * vale, 3.5) for k in range(3)], -1) / p * 255
        q = desenfoca(m, .8)[..., None] * (1 - piel)
        c = c * (1 - q) + fondo * q
    ruta, _, ind = o['fuente'].partition(':')
    letra = lambda t: ImageFont.truetype(ruta, max(4, int(t * K)), index=int(ind or 0))

    def dibuja(d, a, b):
        d.text((a, b), texto, fill=255, font=letra(o['alto'] * 1.39), anchor='mm')              # 1.39: de alto de cifra a tamaño de letra
        if o['abajo']:
            d.text((a, b + o['alto'] * .82 * K), o['abajo'], fill=150, font=letra(o['alto'] * .35), anchor='mm')
    t = pasa(dibuja)
    nit = np.asarray(t.filter(ImageFilter.GaussianBlur(o['borroso'])), np.float32)[..., None] / 255 * (1 - piel)
    res = np.asarray(t.filter(ImageFilter.GaussianBlur(2.4)), np.float32)[..., None] / 255 * (1 - piel)
    c = c * (1 - nit * .97) + np.array(o['color'], np.float32) * nit * .97 + np.array(o['color'], np.float32) * .64 * res * .10
    im[y0:y1, x0:x1] = c
    Image.fromarray(np.clip(im, 0, 255).astype('uint8')).save(sal, **({'quality': 97} if sal.endswith('.jpg') else {}))


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('carpeta')
    a.add_argument('salida')
    a.add_argument('--base', type=int, required=True)
    for x in ('--elipse', '--horizontal', '--esquinas', '--texto', '--rampa', '--movimiento', '--cuadros'):
        a.add_argument(x)
    a.add_argument('--abajo', default='')
    a.add_argument('--en', default='0,0')
    a.add_argument('--alto', type=float, default=.36)
    a.add_argument('--borra', default='0.55,0.42')
    a.add_argument('--color', default='240,241,244')
    a.add_argument('--borroso', type=float, default=.42)
    a.add_argument('--fuente', default='/System/Library/Fonts/HelveticaNeue.ttc:10')
    a = a.parse_args()
    F = cuadros(a.carpeta)
    n = len(F)
    if a.elipse and a.horizontal:
        H = plano_de_elipse(puntos(a.elipse), puntos(a.horizontal))
    elif a.esquinas:
        H = plano_de_esquinas(puntos(a.esquinas))
    else:
        raise SystemExit('Falta el plano: --elipse con --horizontal, o --esquinas')
    M = json.load(open(a.movimiento))['m'] if a.movimiento else [[1, 0, 0, 0]] * n
    HS = [movimiento(m) @ H for m in M]
    with Pool(6) as p:
        if a.elipse and a.movimiento:                                               # el aparato se mueve casi igual que lo demás: aquí se afina con su propio aro
            d = np.array(p.map(busca_aro, list(zip(F, HS)), chunksize=4))
            d -= d[a.base - 1]
            k = np.exp(-.5 * (np.arange(-6, 7) / 1.4) ** 2)
            d = np.stack([np.convolve(np.pad([np.median(d[max(0, q - 2):q + 3, j]) for q in range(n)], 6, 'edge'), k / k.sum(), 'valid') for j in (0, 1)], 1)
            print(f'ajuste propio del aro: x {d[:, 0].min():.1f}…{d[:, 0].max():.1f}, y {d[:, 1].min():.1f}…{d[:, 1].max():.1f} px')
            HS = [np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]]) @ h for h, (x, y) in zip(HS, d)]
        r0, r1 = map(float, a.rampa.split(':')) if a.rampa else (0, 0)
        o = dict(en=[float(v) for v in a.en.split(',')], alto=a.alto, borra=[float(v) for v in a.borra.split(',')], color=[float(v) for v in a.color.split(',')], borroso=a.borroso, fuente=a.fuente, abajo=a.abajo)
        I = [int(x) - 1 for x in a.cuadros.split(',')] if a.cuadros else range(n)
        os.makedirs(a.salida, exist_ok=True)
        p.map(escribe, [(F[i], os.path.join(a.salida, os.path.basename(F[i])), HS[i], str(round(r0 + (r1 - r0) * i / max(1, n - 1))) if a.rampa else (a.texto or ''), o) for i in I], chunksize=2)
    print(a.salida, len(list(I)), 'cuadros')
