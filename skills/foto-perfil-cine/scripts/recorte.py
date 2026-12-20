"""Recorta a la persona para ponerla sobre otra escena. Desvanece los lados para que no se note dónde terminaba la foto.

Uso: recorte.py foto.png mascara.png salida.png [--mascara-original otra.png] [--lados 0.14]
Con fondo negro y ropa negra, Vision pierde las mangas. La máscara de la foto original (fondo claro) las recupera: pásala también.
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter

a = argparse.ArgumentParser()
for x in ('foto', 'mascara', 'salida'):
    a.add_argument(x)
a.add_argument('--mascara-original')
a.add_argument('--lados', type=float, default=.14)
a = a.parse_args()
im = Image.open(a.foto).convert('RGB')
W, H = im.size


def lee(f):
    return np.array(Image.open(f).convert('L').resize((W, H)), dtype='float32') / 255


m = lee(a.mascara)
if a.mascara_original:
    o = lee(a.mascara_original)
    o[:int(H * .58)] = 0                      # solo del pecho para abajo: arriba manda la foto nueva
    m = np.maximum(m, o)
m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5)), dtype='float32') / 255
m = np.clip((m - .45) / .5, 0, 1)
x, y = np.linspace(0, 1, W)[None, :], np.linspace(0, 1, H)[:, None]
b = np.clip(np.minimum(x, 1 - x) / a.lados, 0, 1)
b = b * b * (3 - 2 * b)
t = np.clip((y - .5) / .12, 0, 1)
m = m * (b * t + 1 - t)
Image.fromarray(np.dstack([np.asarray(im), (m * 255).astype('uint8')])).save(a.salida)
print(a.salida)
