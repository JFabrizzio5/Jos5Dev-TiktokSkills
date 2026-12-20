"""Producto en 3D: su web real aparece plana, gira hasta ser la pantalla de una laptop, se desplaza adentro y sale el celular.

Uso: producto3d.py datos.json salida.svg
{
  "nombre": "Rankit", "lineas": ["Torneos de esports", "de principio a fin"], "acento": "#c026d3",
  "pc": "captura-pc.jpg",        (captura de la página completa, ancho 1440)
  "movil": "captura-movil.jpg",  (captura de la página completa, ancho 600)
  "tramos": [[0, 1160], [1830, 2560]]   (opcional: qué partes de la captura de pc se ven; útil para saltarse precios)
}
Mide 1000×860 para que quepan dos lado a lado en una tabla del README.
"""
import json
import sys
from PIL import Image
from svgkit import ancho, fuente, guardar, incrustar, texto

d = json.load(open(sys.argv[1], encoding='utf-8'))
W, H, T = 1000, 860, 14
PW, PH, FONDO, MW, MH = 512, 320, 264, 138, 286            # pantalla, base y celular, en píxeles del dibujo plano
AC = d.get('acento', '#8b5cf6')
AV = '/System/Library/Fonts/Avenir Next.ttc'
B, M = fuente(AV, 'Avenir Next Bold'), fuente(AV, 'Avenir Next Medium')


def P(s):
    return f'{s / T * 100:.2f}%'


A, G, V, F = 1.8, 3.2, 12.3, 13.5                           # deja de ser plano, ya es 3D, empieza a volver, ya es plano
PARED, PISO = '.866,-.5,0,1', '.866,-.5,.866,.5'            # ejes de la pantalla de pie y de la base acostada
css = [f'.a{{animation-duration:{T}s;animation-iteration-count:infinite;animation-timing-function:cubic-bezier(.6,0,.2,1)}}']


def vuelta(c, plano, volumen, extra2d='', extra3d=''):
    """Estilo plano ↔ estilo en volumen. Sin animación queda en volumen, que es la foto más bonita."""
    css.append(f'@keyframes {c}{{0%,{P(A)},{P(F)},100%{{transform:{plano};{extra2d}}}{P(G)},{P(V)}{{transform:{volumen};{extra3d}}}}}.{c}{{transform:{volumen};{extra3d};animation-name:{c}}}')


def captura(ruta, w, tramos=None, alto_max=4200, calidad=74, margen=1):
    im = Image.open(ruta).convert('RGB')
    partes = [im.crop((0, a, im.width, min(b, im.height))) for a, b in (tramos or [[0, alto_max]])]
    o = Image.new('RGB', (im.width, sum(p.height for p in partes)))
    y = 0
    for p in partes:
        o.paste(p, (0, y))
        y += p.height
    k = w * 1.9 / o.width                                   # casi al doble: se ve nítida en pantallas retina
    o = o.resize((round(o.width * k), round(o.height * k)), Image.LANCZOS)
    return incrustar(o, 'WEBP', calidad), o.height / 1.9 * margen


pc, pc_alto = captura(d['pc'], PW, d.get('tramos'), 2500, margen=(PW - 20) / PW)
mo, mo_alto = captura(d['movil'], MW, None, 2600, margen=(MW - 14) / MW)
OX, OY, CX, CY = 206, 698, 800, 818                         # esquina de abajo a la izquierda de la pantalla y del celular

vuelta('po', 'translate(180px,700px) scale(1.25)', f'translate({OX}px,{OY}px) scale(1)')
vuelta('pa', 'matrix(1,0,0,1,0,0)', f'matrix({PARED},0,0)')
vuelta('ba', 'matrix(1,0,0,.02,0,0)', f'matrix({PISO},0,0)', 'opacity:0', 'opacity:1')
css.append(f'@keyframes sc{{0%,{P(1)}{{transform:none}}{P(5.2)},{P(6.6)}{{transform:translateY({-(pc_alto - PH + 20) * .5:.0f}px)}}{P(10)},{P(V)}{{transform:translateY({-(pc_alto - PH + 20):.0f}px)}}100%{{transform:none}}}}.sc{{animation-name:sc}}')
css.append(f'@keyframes ce{{0%,{P(4)}{{opacity:0;transform:translate({CX}px,{CY + 130}px)}}{P(4.9)},{P(V - .4)}{{opacity:1;transform:translate({CX}px,{CY}px)}}{P(V + .3)},100%{{opacity:0;transform:translate({CX}px,{CY + 130}px)}}}}.ce{{transform:translate({CX}px,{CY}px);animation-name:ce}}')
css.append(f'@keyframes sm{{0%,{P(5.4)}{{transform:none}}{P(11.6)},100%{{transform:translateY({-(mo_alto - MH + 14):.0f}px)}}}}.sm{{animation-name:sm}}')
css.append('.fl{animation:fl 2.6s ease-in-out infinite alternate}@keyframes fl{to{transform:translateY(-9px)}}')

defs = f'''<defs><filter id="bl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="30"/></filter>
<radialGradient id="fo" cx=".5" cy=".62" r=".75"><stop offset="0" stop-color="{AC}" stop-opacity=".34"/><stop offset=".6" stop-color="{AC}" stop-opacity=".07"/><stop offset="1" stop-color="{AC}" stop-opacity="0"/></radialGradient>
<linearGradient id="br" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".4" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="cp"><rect x="10" y="{-PH + 10}" width="{PW - 20}" height="{PH - 20}" rx="6"/></clipPath><clipPath id="cm"><rect x="7" y="{-MH + 7}" width="{MW - 14}" height="{MH - 14}" rx="17"/></clipPath></defs>'''


def grueso(n, forma, dx, dy):
    """Capas detrás de la cara que le dan grosor; solo se notan cuando el objeto ya está girado."""
    return ''.join(f'<g transform="translate({-i * dx:.1f} {-i * dy:.1f})">{forma}</g>' for i in range(n, 0, -1))


marco = f'<rect y="{-PH}" width="{PW}" height="{PH}" rx="14"'
pantalla = f'<g class="a pa">{marco} fill="#15131d" stroke="#6d6885" stroke-width="2"/><g clip-path="url(#cp)"><image class="a sc" x="10" y="{-PH + 10}" width="{PW - 20}" height="{pc_alto:.0f}" preserveAspectRatio="xMidYMin slice" href="{pc}"/></g>{marco} fill="url(#br)"/></g>'
lomo = f'<g class="a pa">{marco} fill="#0d0b13"/></g>'
teclas = ''.join(f'<rect x="{34 + c * 37.2:.0f}" y="{26 + f * 27}" width="31" height="21" rx="4" fill="#0d0b13" stroke="#4b465e" stroke-width="1"/>' for f in range(4) for c in range(12))
tabla = f'<rect width="{PW}" height="{FONDO}" rx="14"'
base = ''.join(f'<g transform="translate(0 {i * 1.6:.1f})"><g class="a ba">{tabla} fill="#0d0b13"/></g></g>' for i in range(9, 0, -1))
base += f'<g class="a ba">{tabla} fill="#23202d" stroke="#6d6885" stroke-width="2"/>{teclas}<rect x="{PW / 2 - 82}" y="150" width="164" height="92" rx="9" fill="#1a1723" stroke="#4b465e"/></g>'
luz = f'<ellipse cx="540" cy="745" rx="390" ry="120" fill="{AC}" opacity=".42" filter="url(#bl)"/>'
cuerpo_m = f'<g transform="matrix({PARED} 0 0)"><rect y="{-MH}" width="{MW}" height="{MH}" rx="23"'
movil = (f'<g class="a ce"><ellipse cx="60" cy="10" rx="95" ry="32" fill="#000" opacity=".6" filter="url(#bl)"/><g class="fl">' + grueso(7, cuerpo_m + ' fill="#0d0b13"/></g>', 1.5, .87)
         + cuerpo_m + f' fill="#15131d" stroke="#8d87a6" stroke-width="2"/><g clip-path="url(#cm)"><image class="a sm" x="7" y="{-MH + 7}" width="{MW - 14}" height="{mo_alto:.0f}" preserveAspectRatio="xMidYMin slice" href="{mo}"/></g><rect x="{MW / 2 - 20}" y="{-MH + 14}" width="40" height="11" rx="6" fill="#000"/><rect y="{-MH}" width="{MW}" height="{MH}" rx="23" fill="url(#br)"/></g></g></g>')
cuerpo = defs + f'<rect width="{W}" height="{H}" fill="#08070c"/><rect width="{W}" height="{H}" fill="url(#fo)"/>' + luz
cuerpo += '<g class="a po">' + base + grueso(5, lomo, 1.3, .75) + pantalla + '</g>' + movil
cuerpo += f'<rect x="60" y="54" width="64" height="7" rx="3.5" fill="{AC}"/>' + texto(d['nombre'], B, min(76, 400 / ancho(d['nombre'], B, 1)), 58, 138)
for i, t in enumerate(d['lineas'][:2]):
    if ancho(t, M, 31) > (400, 330)[i]:
        raise SystemExit(f'No cabe: «{t}»')
    cuerpo += texto(t, M, 31, 60, 188 + i * 40, '#d5cfe6')
guardar(sys.argv[2], W, H, ''.join(css), cuerpo, f"{d['nombre']}: {' '.join(d['lineas'])}", radio=34)
