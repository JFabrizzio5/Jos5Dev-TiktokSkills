"""Vuelve más negra la ropa sin tocar piel, cadena ni reloj, y sin perder pliegues ni la luz de la orilla.

Uso: oscurecer_ropa.py foto.png salida.png --ropa "x,y x,y …" [--cuida "x,y x,y …"]… [--nivel 0.62]
--ropa: polígono de la ropa en fracciones (0 a 1); puede invadir la piel, que se excluye sola por su color.
--cuida: zonas que no se tocan (una cadena, un reloj). Se puede repetir.
--nivel: 0.62 es negro profundo; menos de 0.45 borra los pliegues.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

a = argparse.ArgumentParser()
a.add_argument('foto')
a.add_argument('salida')
a.add_argument('--ropa', required=True)
a.add_argument('--cuida', action='append', default=[])
a.add_argument('--nivel', type=float, default=.62)
a = a.parse_args()
im = Image.open(a.foto).convert('RGB')
W, H = im.size
c = np.asarray(im, dtype='float32') / 255


def zona(t, r):
    z = Image.new('L', (W, H))
    ImageDraw.Draw(z).polygon([(float(p.split(',')[0]) * W, float(p.split(',')[1]) * H) for p in t.split()], fill=255)
    return np.asarray(z.filter(ImageFilter.GaussianBlur(r)), dtype='float32') / 255


piel = np.clip((c[..., 0] - c[..., 2] - .10) / .10, 0, 1)
piel = np.asarray(Image.fromarray((piel * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(W / 217)), dtype='float32') / 255
m = zona(a.ropa, W / 217) * (1 - np.clip((piel - .18) / .25, 0, 1))
for z in a.cuida:
    m = m * (1 - zona(z, W / 250))
L = (c * np.array([.299, .587, .114], dtype='float32')).sum(-1, keepdims=True)
negro = .016 + np.clip((L * .75 + c * .25) * np.array([1, .98, 1.05]), 0, 1) ** 1.22 * a.nivel
orilla = np.clip(c[..., 2] - c[..., 1] - .05, 0, 1)[..., None] * np.array([.6, .3, 1]) * .8        # respeta el filo de color
o = c * (1 - m[..., None]) + (negro + orilla) * m[..., None]
Image.fromarray((np.clip(o, 0, 1) * 255).astype('uint8')).save(a.salida)
print(f'{a.salida}: ropa en {m.mean() * 100:.0f} % de la foto')
