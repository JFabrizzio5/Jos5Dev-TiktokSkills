"""Banner de LinkedIn (3168×792) y una simulación con la foto redonda encima, para ver qué tapa.

Uso: banner.py datos.json banner.png [--foto perfil.jpg --simula vista.png]
{"fondo": "ciudad.jpg", "logo": "logo.png", "marca": "MI MARCA", "lineas": ["CONSTRUYO Y RESCATO", "SISTEMAS DE EMPRESA"],
 "cargo": "Líder técnico y cofundador", "web": "mimarca.com", "acento": "#c4b5fd", "fuente": "ArchivoBlack.ttf", "y": 0.8}
La foto tapa abajo a la izquierda, hasta 28 % del ancho: por eso el texto empieza en 30 %.
"""
import argparse
import json
import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

a = argparse.ArgumentParser()
a.add_argument('datos')
a.add_argument('salida')
a.add_argument('--foto')
a.add_argument('--simula')
a = a.parse_args()
d = json.load(open(a.datos, encoding='utf-8'))
W, H, X = 3168, 792, 960
AV = '/System/Library/Fonts/Avenir Next.ttc'
ANCHA = d.get('fuente', '/System/Library/Fonts/Supplemental/Arial Black.ttf')


def pinta(alfa, color):
    o = Image.new('RGBA', alfa.size, ImageColor.getrgb(color) + (0,))
    o.putalpha(alfa)
    return o


def letras(t, s, color, k=.14):
    f = ImageFont.truetype(ANCHA, s)
    m = Image.new('L', (f.getbbox(t)[2] + int(s * k * 2) + 20, int(s * 1.45)))
    ImageDraw.Draw(m).text((6, 0), t, font=f, fill=255)
    m = m.transform(m.size, Image.AFFINE, (1, k, -k * m.height * .8, 0, 1, 0), Image.BICUBIC)
    m = m.crop(m.getbbox())
    if X + m.width > W - 60:
        raise SystemExit(f'No cabe «{t}»: acórtala.')
    return pinta(m, color)


b = ImageOps.fit(Image.open(d['fondo']).convert('RGB'), (W, H), Image.LANCZOS, centering=(.5, d.get('y', .8))).convert('RGBA')
v = np.repeat(np.clip(1 - (np.linspace(0, 1, W)[None, :] - .25) / .5, 0, 1) * .6, H, 0)      # velo: el texto se lee sobre cualquier foto
velo = Image.new('RGBA', (W, H), (5, 4, 9, 255))
velo.putalpha(Image.fromarray((v * 255).astype('uint8')))
b.alpha_composite(velo)
l = Image.open(d['logo']).convert('RGBA').getchannel('A')
l = l.crop(l.getbbox())
l = pinta(l.resize((round(l.width * 92 / l.height), 92), Image.LANCZOS), '#ffffff')
b.alpha_composite(l, (X, 96))
b.alpha_composite(letras(d['marca'], 62, '#ffffff'), (X + l.width + 30, 122))
for i, t in enumerate(d['lineas'][:2]):
    b.alpha_composite(letras(t, 112, ('#ffffff', d.get('acento', '#c4b5fd'))[i]), (X, 268 + i * 128))
g = ImageDraw.Draw(b)
g.text((X, 556), d['cargo'], font=ImageFont.truetype(AV, 54, index=5), fill='#ece8f8')
g.text((X, 628), d['web'], font=ImageFont.truetype(AV, 54, index=2), fill='white')
b = b.convert('RGB')
b.save(a.salida)
print(a.salida)

if a.foto and a.simula:
    s = Image.new('RGB', (1584, 600), '#f4f2ee')
    s.paste(b.resize((1584, 396), Image.LANCZOS))
    m = Image.new('L', (720, 720))
    ImageDraw.Draw(m).ellipse((0, 0, 719, 719), fill=255)
    ImageDraw.Draw(s).ellipse((52, 202, 428, 578), fill='white')
    s.paste(ImageOps.fit(Image.open(a.foto).convert('RGB'), (360, 360), Image.LANCZOS), (60, 210), m.resize((360, 360)))
    s.save(a.simula)
    print(a.simula)
