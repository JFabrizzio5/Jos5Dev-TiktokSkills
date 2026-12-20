"""Anillo 3D de insignias o tarjetas que gira. Las de enfrente enseñan su cara; las de atrás, su reverso.

Uso: carrusel3d.py salida.svg "Título" "Subtítulo" imagen1.png imagen2.png …   (de 4 a 7 imágenes)

Un SVG no reordena capas al animar, así que cada tarjeta va dos veces: el reverso se dibuja antes y solo se ve en la mitad de
atrás; la cara se dibuja después y solo se ve en la mitad de enfrente.
"""
import math, sys
from PIL import Image
from svgkit import fuente, guardar, incrustar, texto

salida, titulo, sub, *rutas = sys.argv[1:]
W, H, T, RX, RY, CX, CY, ALTO = 1600, 820, 22, 600, 96, 800, 478, 300
AV = '/System/Library/Fonts/Avenir Next.ttc'
B, M = fuente(AV, 'Avenir Next Bold'), fuente(AV, 'Avenir Next Medium')
PASOS, n = 72, len(rutas)
css, atras, frente, defs = [], '', '', ''
for i, r in enumerate(rutas):
    im = Image.open(r).convert('RGBA')
    im = im.crop(im.getbbox())
    k = min(440 / im.width, ALTO / im.height)
    w, h = im.width * k, im.height * k
    im.thumbnail((round(w * 1.7), round(h * 1.7)), Image.LANCZOS)
    redondo = abs(w - h) < 6
    rx = h / 2 if redondo else 18
    defs += f'<clipPath id="c{i}"><rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.0f}"/></clipPath>'
    cara = [(), ()]
    pf, pa = '', ''
    for p in range(PASOS + 1):
        a = 2 * math.pi * (p / PASOS + i / n)
        x, z = CX + RX * math.sin(a), math.cos(a)
        y, e = CY + RY * z - 40, .74 + .26 * z
        tr = f'transform:translate({x:.0f}px,{y:.0f}px) scale({max(abs(z), .012) * e:.3f},{e:.3f})'
        pct = f'{p / PASOS * 100:.2f}%'
        pf += f'{pct}{{{tr};opacity:{int(z > 0)}}}'
        pa += f'{pct}{{{tr};opacity:{int(z <= 0)}}}'
    css.append(f'@keyframes f{i}{{{pf}}}@keyframes b{i}{{{pa}}}.f{i}{{animation:f{i} {T}s linear infinite}}.b{i}{{animation:b{i} {T}s linear infinite}}')
    # sin animación (o en el primer cuadro) cada tarjeta queda en su lugar del anillo
    a = 2 * math.pi * i / n
    z, e = math.cos(a), .74 + .26 * math.cos(a)
    fijo = f'transform:translate({CX + RX * math.sin(a):.0f}px,{CY + RY * z - 40:.0f}px) scale({max(abs(z), .012) * e:.3f},{e:.3f})'
    marco = f'x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.0f}"'
    atras += f'<g class="b{i}" style="{fijo};opacity:{int(z <= 0)}"><rect {marco} fill="#2a2150" stroke="#7c5fd6" stroke-opacity=".7" stroke-width="3"/></g>'
    frente += (f'<g class="f{i}" style="{fijo};opacity:{int(z > 0)}"><rect {marco} fill="#8b5cf6" opacity=".55" filter="url(#bl)"/>'
               f'<image {marco} clip-path="url(#c{i})" href="{incrustar(im, "WEBP", 88)}"/><rect {marco} fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="2"/></g>')
css.append('.an{stroke-dasharray:3 15;animation:an 1.2s linear infinite}@keyframes an{to{stroke-dashoffset:-18}}')
defs = f'''<defs>{defs}<filter id="bl" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="24"/></filter>
<radialGradient id="fo" cx=".5" cy=".62" r=".75"><stop offset="0" stop-color="#2a1b5e"/><stop offset=".5" stop-color="#0f0b20"/><stop offset="1" stop-color="#07060e"/></radialGradient>
<radialGradient id="pi"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".5"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient></defs>'''
piso = f'<ellipse cx="{CX}" cy="{CY + 160}" rx="{RX + 190}" ry="{RY + 72}" fill="url(#pi)"/>'
for extra, op in ((0, .8), (70, .35), (135, .18)):
    piso += f'<ellipse class="{"an" if not extra else ""}" cx="{CX}" cy="{CY + 160}" rx="{RX + extra}" ry="{RY + extra * .3:.0f}" fill="none" stroke="#a78bfa" stroke-opacity="{op}" stroke-width="3"/>'
cuerpo = defs + f'<rect width="{W}" height="{H}" fill="url(#fo)"/>' + piso + atras + frente
cuerpo += texto(titulo, B, 54, W / 2, 96, '#fff', 'centro') + texto(sub, M, 32, W / 2, 146, '#c9bff0', 'centro')
guardar(salida, W, H, ''.join(css), cuerpo, f'{titulo}. {sub}')
