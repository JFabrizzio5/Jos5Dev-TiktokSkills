"""Cambia lo que se ve por un hueco de la toma (la ventana del coche, una pared, una pantalla) sin que se note:
el marco no se transparenta, la persona no trae filo y todo comparte el mismo grano.

Uso: cambiar_fondo.py receta.json [--cuadros 12,30,60]

receta.json (rutas relativas a la receta; los puntos, en pixeles del cuadro base de seguir.py):
{
  "cuadros": "cuadros", "personas": "mascaras", "movimiento": "movimiento.json", "bordes": "bordes.json", "salida": "listo",
  "fondo": "calle",                      carpeta con un cuadro por cada cuadro, o una sola imagen
  "encaje": {"desde": [1000,600], "hacia": [640,735], "zoom": 1.14, "sigue": 0.7},
                                         el punto `desde` del fondo cae en `hacia`; `sigue`: cuánto del movimiento de cámara le toca (1 = pegado, 0.5–0.8 = lejos)
  "hueco": [[{"borde": "marco"}, {"borde": "espejo"}, {"puntos": [[330,796],[-60,760],[-60,250]]}]],
                                         polígonos con orillas medidas por bordes.py y puntos fijos, en orden; {"al_reves": true} voltea una orilla
  "tapa": [[{"borde": "reloj"}, {"puntos": [[1100,830],[1100,900],[1019,900]]}]],      lo que va por delante del hueco
  "barba": [0,470,420,632],              zona con pelos (x0,y0,x1,y1): rescata los que salen y quita lo claro que se cuela entre ellos
  "ropa": [180,650,420,830],             zona donde la orilla es una línea (manga, hombro): se alisa y suelta el color del fondo viejo
  "barrido": 7, "grano": 0.006, "color": [1.1, 0.018, 0.86]        pixeles de barrido, grano, y brillo · piso · saturación del fondo nuevo
}
"""
import argparse, json, os
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from bordes import linea
from seguir import cuadros, lleva

np.seterr(all='ignore')                                                                  # numpy en Mac avisa de divisiones que no existen
LUM = np.array([.299, .587, .114], np.float32)
R = F = P = M = B = FO = None


def borra(a, s):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(s)), np.float32) / 255


def paso(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def crece(a, r):
    """Máximo (r > 0) o mínimo (r < 0) en un cuadro de |r| px, por ejes: igual que los filtros de PIL y mucho más rápido."""
    u, f, r = (a * 255).astype('uint8'), np.maximum if r > 0 else np.minimum, abs(r)
    k = r // 2
    for eje in (0, 1):
        p, w = np.pad(u, [(k, k), (0, 0)] if eje == 0 else [(0, 0), (k, k)], 'edge'), 1
        while w < r:
            e = min(w, r - w)
            p = f(p[:-e], p[e:]) if eje == 0 else f(p[:, :-e], p[:, e:])
            w += e
        u = p
    return u.astype(np.float32) / 255


def media(a, w, s):
    """Promedio de color contando solo los pixeles con peso w: así el color de la persona no se mezcla con el del fondo."""
    d = borra(w, s)
    return np.stack([borra(a[..., k] / 255 * w, s) for k in range(3)], -1) / np.maximum(d, .004)[..., None] * 255, d


def poligono(piezas, i, tam, h=None):
    X = []
    for p in piezas:
        q = linea(B[p['borde']], M, i, p.get('corre', .35) if h is None else h) if 'borde' in p else np.array([lleva(M[i], x, y) for x, y in p['puntos']])
        X += list(q[::-1] if p.get('al_reves') else q)
    t = Image.new('L', (tam[0] * 2, tam[1] * 2))
    ImageDraw.Draw(t).polygon([(float(x) * 2 + .5, float(y) * 2 + .5) for x, y in X], fill=255)
    return np.asarray(t.resize(tam, Image.LANCZOS), np.float32) / 255


def hule(im, per, i, tam):
    """Los 3 px del marco pegados al hueco traían el resplandor del fondo viejo: toman el color de más adentro del marco."""
    for piezas in R['hueco']:
        for p in (x for x in piezas if 'borde' in x and x.get('limpia', True)):
            e = linea(B[p['borde']], M, i, .35)
            x0, y0 = np.maximum(e.min(0).astype(int) - 14, 0)
            x1, y1 = np.minimum(e.max(0).astype(int) + 14, tam)
            if x1 - x0 < 4 or y1 - y0 < 4:
                continue

            def banda(a, b):
                t = Image.new('L', ((x1 - x0) * 4, (y1 - y0) * 4))
                g = [*linea(B[p['borde']], M, i, a), *linea(B[p['borde']], M, i, b)[::-1]]
                ImageDraw.Draw(t).polygon([((float(x) - x0) * 4 + 1.5, (float(y) - y0) * 4 + 1.5) for x, y in g], fill=255)
                return np.asarray(t.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
            z = np.s_[y0:y1, x0:x1]
            sin = 1 - crece((per[z] > .3).astype(np.float32), 5)
            fino = p.get('fino', False)                                    # marco de una rayita (hule de 4 px): se toma el color de pegadito
            col, d = media(im[z], banda(*((-3.6, -1.5) if fino else (-7.5, -3.6))) * sin, 1.6 if fino else 2.6)
            b = banda(-1.4 if fino else -3.4, 3.) * sin * paso(d, .02, .08)
            im[z] = im[z] * (1 - b[..., None]) + col * b[..., None]
    return im


def zona(nombre, i, y0, y1, x0, x1):
    if nombre not in R:
        return None
    a, b, c, d = R[nombre]
    (u0, v0), (u1, v1) = lleva(M[i], a, b), lleva(M[i], c, d)
    y, x = np.arange(y0, y1)[:, None], np.arange(x0, x1)[None]
    return (paso(x, u0 - 8, u0 + 8) if a > 0 else 1) * paso(-x, -u1 - 8, -u1 + 8) * paso(y, v0 - 10, v0 + 10) * paso(-y, -v1 - 10, -v1 + 10)


def conecta(semilla, vale, n):
    for _ in range(n):
        semilla = np.minimum(crece(semilla, 3), vale)
    return semilla


def orilla(im, per, v, i):
    """Recorte de la persona sin restos del fondo viejo. Regresa el cuadro con la orilla corregida y cuánto hueco se ve."""
    H, W = per.shape
    ys, xs = np.where((per > .1) & (per < .95) & (v > .05))
    if len(ys) < 50:
        return im, v * (1 - paso(per, .35, .72))
    y0, y1, x0, x1 = max(0, ys.min() - 40), min(H, ys.max() + 40), max(0, xs.min() - 40), min(W, xs.max() + 40)
    z = np.s_[y0:y1, x0:x1]
    f, p, w = im[z], per[z], v[z]
    q, L = (p > .5).astype(np.float32), f @ LUM
    color, d = media(f, crece(q, -9), 3.2)
    color = np.where(d[..., None] > .02, color, media(f, crece(q, -9), 9.)[0])           # el color de la persona, estirado hacia la orilla
    viejo, dv = media(f, (crece(q, 9) < .5).astype(np.float32) * (w > .5), 7.)            # el fondo viejo, justo al lado
    lv, lp = viejo @ LUM, color @ LUM
    af = paso(borra(crece(q, -3), 1.25), .22, .80)                                        # corte metido 1–2 px y suave
    pelo = np.zeros_like(q)
    b = zona('barba', i, y0, y1, x0, x1)
    if b is not None:
        osc = np.clip((lv - L) / np.maximum(lv - np.minimum(lp, 85), 30), 0, 1) * (lv > 105) * (lp < 118) * (dv > .02)
        ver = lambda c: c[..., 1] - (c[..., 0] + c[..., 2]) / 2
        pelo = borra(paso(osc, .50, .96), .75) * crece(q, 25) * (w > .5) * paso(borra((osc > .5).astype(np.float32), 2.2), .16, .42)
        pelo *= 1 - paso(ver(f) - (1 - osc) * np.maximum(ver(viejo), 0), 2., 7.)          # un pelo es café; lo verde es follaje viejo
        c = conecta(crece(q, 3), np.maximum((pelo > .28).astype(np.float32), q), 9)       # y sale de la barba: lo suelto se va
        pelo = borra(crece(crece(pelo * crece(c, 3), -3), 3), .9) * b
        cla = np.clip((L - lp) / np.maximum(lv - lp, 40), 0, 1) * (lp < 112) * (lv > lp + 45) * (dv > .02)
        c = conecta(crece(1 - q, 3), np.maximum((cla > .36) * crece(1 - q, 29), 1 - q).astype(np.float32), 12)
        af = af * (1 - borra(crece(crece(c * q, -3), 5), 1.1) * b)                        # lo claro que se colaba entre los pelos
    t = zona('ropa', i, y0, y1, x0, x1)
    crom = lambda c: c - c.mean(-1, keepdims=True)
    if t is not None:
        tela = media(f, crece(q, -15), 14.)[0]                                            # color de la tela más adentro: junto a la orilla ya viene teñido
        u = crom(viejo - tela)
        n2 = (u * u).sum(-1)
        r = (crom(f - tela) * u).sum(-1) / np.maximum(n2, 1) * (n2 > 150) * (dv > .02)    # se decide por tono, no por luz: los reflejos de la tela se quedan
        c = conecta(crece(1 - q, 3), np.maximum((r > .15) * crece(1 - q, 29), 1 - q).astype(np.float32), 12)
        af = af * (1 - t) + np.minimum(af, paso(borra(q * (1 - c), 3.6), .50, .72)) * t
    a = np.maximum(af, pelo * .92)
    orl = borra((1 - crece(q, -7)) * crece(q, 15) * (d > 0), 1.2)[..., None]
    f2 = f * (1 - orl) + color * orl
    f2 = np.where((pelo > af)[..., None], np.minimum(f, color), f2)
    g = crom(np.median(viejo[dv > .02], 0)[None, None]) if (dv > .02).sum() > 50 else np.zeros((1, 1, 3), np.float32)
    if np.linalg.norm(g) > 12:                                                            # reflejo de color del fondo viejo sobre la ropa
        g = g / np.linalg.norm(g)
        s = np.maximum((crom(f2) * g).sum(-1) - np.maximum((crom(color) * g).sum(-1), 0) - 1, 0) * borra(1 - crece(q, -33), 4)
        f2 = f2 - s[..., None] * g
    G, V = im.copy(), v * (1 - paso(per, .35, .72))
    G[z] = np.where((w > .02)[..., None], f2, f)
    V[z] = np.where(crece(q, 25) > .5, w * (1 - a), V[z])
    return G, V


def fondo(i, tam):
    e = {**dict(desde=None, hacia=None, zoom=1., sigue=.7), **R.get('encaje', {})}
    im = Image.open(FO[min(i, len(FO) - 1)]).convert('RGB')
    dx, dy = e['desde'] or (im.width / 2, im.height / 2)
    hx, hy = e['hacia'] or (tam[0] / 2, tam[1] / 2)
    mx, my = lleva(M[i], hx, hy)
    cx, cy, k = hx + (mx - hx) * e['sigue'], hy + (my - hy) * e['sigue'], e['zoom']
    b = np.asarray(im.transform(tam, Image.AFFINE, (k, 0, dx - cx * k, 0, k, dy - cy * k), Image.BICUBIC).filter(ImageFilter.GaussianBlur(R.get('desenfoque', 1.25))), np.float32) / 255
    n = int(R.get('barrido', 0))
    if n > 1:
        w = np.convolve(np.ones(n), np.ones(3))
        b = sum(x * np.roll(b, j - len(w) // 2, 1) for j, x in enumerate(w)) / w.sum()
    br, piso, sat = R.get('color', [1, 0, 1])
    l = (b @ LUM)[..., None]
    b = (l + (b - l) * sat) * br + piso
    return np.where(b > .82, .82 + .18 * (1 - np.exp(-(b - .82) / .20)), b)                # los blancos se doblan, no se queman


def uno(i):
    im = np.asarray(Image.open(F[i]).convert('RGB'), np.float32).copy()
    tam = im.shape[1::-1]
    per = np.asarray(Image.open(P[i]).convert('L').resize(tam, Image.BICUBIC), np.float32) / 255 if P else np.zeros(im.shape[:2], np.float32)
    v = np.zeros(im.shape[:2], np.float32)
    for x in R['hueco']:
        v = np.maximum(v, poligono(x, i, tam))
    for x in R.get('tapa', []):
        v = v * (1 - poligono(x, i, tam, .5))
    im, v = orilla(hule(im, per, i, tam), per, v, i)
    b, v = fondo(i, tam), v[..., None]
    halo = np.stack([borra(b[..., k] * v[..., 0], 17) for k in range(3)], -1)
    o = im / 255 * (1 - v) + b * v + halo * (1 - v) * .085                                 # la luz de la calle nueva rebota apenas en lo de adentro
    g = np.random.default_rng(i).normal(0, 1, im.shape[:2]).astype(np.float32)
    g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1)) / 1.73
    o = o + (g * R.get('grano', .006) * (1 - .5 * o.mean(-1)))[..., None]
    Image.fromarray(np.clip(o * 255, 0, 255).astype('uint8')).save(os.path.join(R['salida'], f'{i + 1:04d}.png'))


def carga(ruta):
    global R, F, P, M, B, FO
    raiz = os.path.dirname(os.path.abspath(ruta))
    R = json.load(open(ruta))
    for k in ('cuadros', 'personas', 'movimiento', 'bordes', 'salida', 'fondo'):
        if k in R:
            R[k] = os.path.join(raiz, R[k])
    F, M = cuadros(R['cuadros']), json.load(open(R['movimiento']))['m']
    P = cuadros(R['personas']) if 'personas' in R else None
    B = json.load(open(R['bordes'])) if 'bordes' in R else {}
    FO = cuadros(R['fondo']) if os.path.isdir(R['fondo']) else [R['fondo']]


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('receta')
    a.add_argument('--cuadros')
    a = a.parse_args()
    carga(a.receta)
    os.makedirs(R['salida'], exist_ok=True)
    I = [int(x) - 1 for x in a.cuadros.split(',')] if a.cuadros else range(len(F))
    with Pool(6, carga, (a.receta,)) as p:
        p.map(uno, I, chunksize=2)
    print(R['salida'], len(list(I)), 'cuadros')
