"""Pone el logo real en un plano de la foto (tapa de la laptop, pared, pantalla) con su perspectiva y, si se pide, encendido.
La IA siempre lo deforma: se le pide el lugar vacío y el logo se pone aquí.

Uso: logo_en_plano.py foto.png logo.png salida.png "x,y x,y x,y x,y" [--ancho 0.24] [--arriba 0] [--luz 1] [--proporcion 1.41] [--color 255,254,255]
  esquinas     arriba-izquierda, arriba-derecha, abajo-derecha, abajo-izquierda del plano, en pixeles (pueden salirse de la foto)
  --ancho      ancho del logo como fracción del plano          --arriba   lo sube (positivo) o lo baja, en fracción del alto
  --proporcion ancho/alto real del plano (laptop 1.41)         --luz      0 = impreso, 1 = encendido
  logo.png     blanco sobre negro, o con transparencia
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for x in ('foto', 'logo', 'salida', 'esquinas'):
    a.add_argument(x)
a.add_argument('--ancho', type=float, default=.24)
a.add_argument('--arriba', type=float, default=0)
a.add_argument('--luz', type=float, default=1)
a.add_argument('--proporcion', type=float, default=1.41)
a.add_argument('--color', default='255,254,255')


def homografia(src, dst):
    """Matriz que lleva los cuatro puntos src a dst."""
    A, B = [], []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.append(np.linalg.solve(np.array(A, float), np.array(B, float)), 1).reshape(3, 3)


def dibujo(ruta):
    im = Image.open(ruta)
    m = im.getchannel('A') if im.mode in ('RGBA', 'LA') and im.getchannel('A').getextrema()[0] < 250 else im.convert('L')
    return m.crop(m.getbbox())


def pon(foto, logo, esquinas, ancho=.24, arriba=0, luz=1, proporcion=1.41, color=(255, 254, 255)):
    H = 1600
    W = round(H * proporcion)
    lw = round(W * ancho)
    lh = round(lw * logo.height / logo.width)
    plano = Image.new('L', (W, H))
    plano.paste(logo.resize((lw, lh), Image.LANCZOS), ((W - lw) // 2, round((H - lh) / 2 - arriba * H)))
    M = homografia(esquinas, [(0, 0), (W, 0), (W, H), (0, H)])
    m = plano.transform(foto.size, Image.PERSPECTIVE, (M / M[2, 2]).flatten()[:8], Image.BICUBIC)
    lados = [np.hypot(*(np.subtract(esquinas[i], esquinas[(i + 1) % 4]))) for i in (0, 2)]
    r = max(2, float(np.mean(lados)) * ancho * .03)                        # el resplandor crece con el logo
    o = np.asarray(foto.convert('RGB'), float) / 255
    if luz > 0:
        def halo(k, c, f):
            return np.asarray(m.filter(ImageFilter.GaussianBlur(k)), float)[..., None] / 255 * np.array(c) * f
        g = halo(9 * r, (.62, .52, 1), .62) + halo(3.4 * r, (.8, .74, 1), .5) + halo(1.2 * r, (.95, .93, 1), .4)
        o = 1 - (1 - o) * (1 - np.clip(g * luz, 0, 1))
    n = np.asarray(m, float)[..., None] / 255
    o = o * (1 - n) + np.array(color, float) / 255 * n
    return Image.fromarray((np.clip(o, 0, 1) * 255).astype('uint8'))


if __name__ == '__main__':
    a = a.parse_args()
    q = [tuple(map(float, p.split(','))) for p in a.esquinas.split()]
    if len(q) != 4:
        raise SystemExit('Faltan esquinas: van cuatro, como "x,y x,y x,y x,y"')
    pon(Image.open(a.foto), dibujo(a.logo), q, a.ancho, a.arriba, a.luz, a.proporcion, tuple(map(int, a.color.split(',')))).save(a.salida)
    print(a.salida)
