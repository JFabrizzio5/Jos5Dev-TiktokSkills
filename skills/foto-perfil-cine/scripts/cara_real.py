"""Regresa el detalle real de la cara a una foto que retocó una IA: conserva la luz nueva y devuelve forma y textura de la original.

Uso: cara_real.py original.jpg retocada.png salida.png --zona "x,y x,y x,y …" [--fuerza 0.55]
La zona es un polígono en fracciones de la imagen (0 a 1) que queda DENTRO de la cara: si toca la orilla, sale un halo.
Las dos fotos deben tener el mismo encuadre; aquí solo se corrigen unos píxeles.
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

a = argparse.ArgumentParser()
for x in ('original', 'retocada', 'salida'):
    a.add_argument(x)
a.add_argument('--zona', required=True)
a.add_argument('--fuerza', type=float, default=.55)
a = a.parse_args()
g = Image.open(a.retocada).convert('RGB')
T = W, H = g.size
o = Image.open(a.original).convert('RGB').resize(T, Image.LANCZOS)
zona = [tuple(map(float, p.split(','))) for p in a.zona.split()]
cx, cy = np.mean([p[0] for p in zona]) * W, np.mean([p[1] for p in zona]) * H
x0, x1 = (int(f(p[0] for p in zona) * W) for f in (min, max))
y0, y1 = (int(f(p[1] for p in zona) * H) for f in (min, max))


def mueve(im, s, dx, dy):
    return im.transform(T, Image.AFFINE, (1 / s, 0, cx - (cx + dx) / s, 0, 1 / s, cy - (cy + dy) / s), Image.BICUBIC)


def bordes(im):
    gy, gx = np.gradient(np.asarray(im.convert('L'), dtype='float32'))
    r = np.hypot(gx, gy)[y0:y1, x0:x1]
    r = np.minimum(r, np.percentile(r, 97))
    return (r - r.mean()) / r.std()


ref, mejor = bordes(g), (-9, 1, 0, 0)
for escalas, pasos in (((-.01, 0, .01), (-8, -4, 0, 4, 8)), ((-.005, 0, .005), (-2, 0, 2)),
                       ((-.002, 0, .002), (-1, 0, 1)), ((-.001, 0, .001), (-.5, 0, .5))):
    _, s0, x, y = mejor
    for ds in escalas:
        for dx in pasos:
            for dy in pasos:
                p = (s0 + ds, x + dx, y + dy)
                c = float((bordes(mueve(o, *p)) * ref).mean())
                if c > mejor[0]:
                    mejor = (c, *p)
print(f'parecido de la cara: {mejor[0]:.2f}  (escala {mejor[1]:.3f}, {mejor[2]:+} px, {mejor[3]:+} px)')
if mejor[0] < .4:
    raise SystemExit('La IA cambió demasiado la cara o la movió. No la uses: vuelve a pedirla con «no muevas ni redibujes nada».')
A, G = (np.asarray(i, dtype='float32') / 255 for i in (mueve(o, *mejor[1:]), g))
r = W / 155


def suave(m):
    return np.dstack([np.asarray(Image.fromarray((m[..., k] * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), dtype='float32') / 255 for k in range(3)])


C = A * np.clip((suave(G) + .012) / (suave(A) + .012), 0, 3)          # detalle original con la luz nueva
z = Image.new('L', T)
ImageDraw.Draw(z).polygon([(x * W, y * H) for x, y in zona], fill=255)
z = np.asarray(z.filter(ImageFilter.GaussianBlur(W / 120)), dtype='float32')[..., None] / 255 * a.fuerza
Image.fromarray((np.clip(G * (1 - z) + C * z, 0, 1) * 255).astype('uint8')).save(a.salida)
