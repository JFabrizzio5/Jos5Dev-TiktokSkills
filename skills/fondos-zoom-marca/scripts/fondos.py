"""Fondos de videollamada con la marca, 1920×1080. El centro queda libre: ahí va la persona.

Uso: fondos.py datos.json carpeta_salida
{
  "marca": "MI MARCA", "web": "mimarca.com", "logo": "logo.png (con transparencia)", "acento": "#8b5cf6",
  "fuente": "ArchivoBlack.ttf",
  "fotos": [{"nombre": "ciudad", "foto": "ciudad.jpg", "zoom": 1.0, "x": 0.5, "y": 0.5, "desenfoque": 0, "luz": 1.0}],
  "muro": true
}
zoom/x/y mueven el encuadre: si lo importante de la foto está al centro, córrelo a un lado o la cabeza lo tapa.
"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1920, 1080
d = json.load(open(sys.argv[1], encoding='utf-8'))
sal = Path(sys.argv[2])
sal.mkdir(parents=True, exist_ok=True)
AC = np.array(ImageColor.getrgb(d.get('acento', '#8b5cf6'))) / 255
ANCHA = d.get('fuente', '/System/Library/Fonts/Supplemental/Arial Black.ttf')


def pinta(alfa, color):
    o = Image.new('RGBA', alfa.size, color + (0,))
    o.putalpha(alfa)
    return o


def logo(alto, color=(255, 255, 255)):
    a = Image.open(d['logo']).convert('RGBA').getchannel('A')
    a = a.crop(a.getbbox())
    return pinta(a.resize((round(a.width * alto / a.height), alto), Image.LANCZOS), color)


def letras(t, s, color=(255, 255, 255), k=.14):
    """Letra ancha inclinada, dibujada al doble y reducida para que no salga dentada."""
    f = ImageFont.truetype(ANCHA, s * 2)
    m = Image.new('L', (f.getbbox(t)[2] + int(s * 3 * k) + 20, int(s * 2.8)))
    ImageDraw.Draw(m).text((6, 0), t, font=f, fill=255)
    m = m.transform(m.size, Image.AFFINE, (1, k, -k * m.height * .8, 0, 1, 0), Image.BICUBIC)
    m = m.resize((m.width // 2, m.height // 2), Image.LANCZOS)
    return pinta(m.crop(m.getbbox()), color)


def firma(im):
    im, l, t = im.convert('RGBA'), logo(64), letras(d['marca'], 44)
    im.alpha_composite(l, (84, 70))
    im.alpha_composite(t, (108 + l.width, 70 + (64 - t.height) // 2 + 6))
    g, f = ImageDraw.Draw(im), ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc', 30, index=5)
    g.text((W - 84 - g.textlength(d['web'], font=f), 92), d['web'], font=f, fill=(222, 220, 234, 255))
    return im.convert('RGB')


def foto(p):
    im = ImageOps.exif_transpose(Image.open(p['foto'])).convert('RGB')
    e = max(W / im.width, H / im.height) * p.get('zoom', 1)
    im = im.resize((round(im.width * e), round(im.height * e)), Image.LANCZOS)
    x, y = int((im.width - W) * p.get('x', .5)), int((im.height - H) * p.get('y', .5))
    im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(p.get('desenfoque', 0)))
    a = np.asarray(im, dtype='float32') / 255
    L = (a * np.array([.299, .587, .114], dtype='float32')).sum(-1, keepdims=True)
    a = (L + (a - L) * .88) * p.get('luz', 1) + L * AC * .12
    a = a * (1 - .35 * np.clip((.22 - np.linspace(0, 1, H)[:, None, None]) / .22, 0, 1))          # arriba más oscuro: ahí va la marca
    a = a + np.random.default_rng(3).normal(0, .006, (H, W, 1))                                  # grano: evita bandas al comprimir
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))


def muro():
    """Pared oscura de recepción con el logo en relieve a la izquierda y una tira de luz en cada costado."""
    X, Y = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
    r = np.random.default_rng(8)

    def ruido(s, b):
        n = Image.fromarray((np.clip(.5 + r.normal(0, s, (H, W)), 0, 1) * 255).astype('uint8'))
        return np.asarray(n.filter(ImageFilter.GaussianBlur(b)), dtype='float32') / 255 - .5

    luz = np.exp(-((X / .85) ** 2 + ((Y + .55) / .75) ** 2))
    a = np.full((H, W, 3), .035) + luz[..., None] * np.array([.125, .118, .15])
    a *= (1 + ruido(.5, 14) * 1.6 + ruido(.35, 1.2) * .25)[..., None]
    for c in (-.5, .5):                                                                          # juntas entre paneles
        a *= (1 - .55 * np.exp(-((X - c) / .0022) ** 2))[..., None]
    for lado in (-.93, .93):
        q = np.abs(X - lado)
        a += (np.exp(-q / .10) * .34)[..., None] * AC + (np.exp(-(q / .0035) ** 2))[..., None] * (AC * .4 + .6)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).convert('RGBA')
    l, t, x = logo(260, (228, 226, 238)), letras(d['marca'], 92, (226, 224, 236)), 240
    for e, ex, ey in ((l, x, 84), (t, x + l.width + 40, 84 + (l.height - t.height) // 2 + 20)):
        for dx, dy, b, op in ((16, 22, 16, .75), (5, 7, 4, .6)):                                 # dos sombras: una lejana y una pegada
            s = Image.new('RGBA', (W, H))
            q = pinta(e.getchannel('A').point(lambda v: int(v * op)), (0, 0, 0))
            s.paste(q, (ex + dx, ey + dy), q)
            im.alpha_composite(s.filter(ImageFilter.GaussianBlur(b)))
        im.alpha_composite(e, (ex, ey))
    return im.convert('RGB')


for p in d.get('fotos', []):
    firma(foto(p)).save(sal / f"{p['nombre']}.jpg", quality=93)
    print(sal / f"{p['nombre']}.jpg")
if d.get('muro'):
    muro().save(sal / 'muro-logo.jpg', quality=93)
    print(sal / 'muro-logo.jpg')
