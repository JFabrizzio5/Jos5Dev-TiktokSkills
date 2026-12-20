"""Banner con gancho: la persona viendo hacia el texto, una frase grande en dos tiempos y preguntas que cambian. Detrás, un «?» en volumen.

Uso: gancho.py datos.json salida.svg
{
  "persona": "recorte.png (con transparencia, viendo hacia la izquierda)",
  "frase": ["¿Me quieres contratar?", "Primero conóceme."],
  "preguntas": ["¿Qué pasa con mi empresa si te vas?", "…"],      (de 4 a 6)
  "pie": "Nombre · cargo",  "acento": "#8b5cf6",  "fuente": "ArchivoBlack.ttf",
  "persona_x": 0.80, "persona_alto": 1.2, "persona_y": -0.06
}
"""
import json
import sys
from PIL import Image
from svgkit import ancho, fuente, guardar, incrustar, texto

d = json.load(open(sys.argv[1], encoding='utf-8'))
W, H, X, CADA = 1600, 760, 70, 2.6
AC = d.get('acento', '#8b5cf6')
AV = '/System/Library/Fonts/Avenir Next.ttc'
G, B, M = fuente(d.get('fuente', '/System/Library/Fonts/Supplemental/Arial Black.ttf')), fuente(AV, 'Avenir Next Bold'), fuente(AV, 'Avenir Next Medium')
Q = d['preguntas']
n, T = len(Q), CADA * len(Q)
p = Image.open(d['persona']).convert('RGBA')
alto = round(H * d.get('persona_alto', 1.2))
p = p.resize((round(p.width * alto / p.height), alto), Image.LANCZOS)
capa = Image.new('RGBA', (W, H))
capa.paste(p, (round(W * d.get('persona_x', .80)) - p.width // 2, round(H * d.get('persona_y', -.06))), p)

fin = 100 / n
css = f'''.q{{opacity:0;animation:q {T}s cubic-bezier(.2,.9,.2,1) infinite}}.q0{{opacity:1}}
@keyframes q{{0%{{opacity:0;transform:translateY(34px)}}{fin * .16:.2f}%,{fin * .9:.2f}%{{opacity:1;transform:none}}{fin:.2f}%,100%{{opacity:0;transform:translateY(-26px)}}}}
.s{{animation:s 5s ease-in-out infinite alternate}}@keyframes s{{from{{transform:translateY(12px) rotate(-3deg)}}to{{transform:translateY(-14px) rotate(4deg)}}}}
.c{{animation:c 1s steps(1) infinite}}@keyframes c{{50%{{opacity:0}}}}.l{{animation:l 4s ease-in-out infinite}}@keyframes l{{50%{{opacity:.55}}}}'''
c = f'''<defs><filter id="bl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="55"/></filter>
<radialGradient id="fo" cx=".76" cy=".5" r=".7"><stop offset="0" stop-color="#23164f"/><stop offset=".5" stop-color="#0e0a1c"/><stop offset="1" stop-color="#07060d"/></radialGradient>
<linearGradient id="tx" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9dfff"/><stop offset="1" stop-color="{AC}"/></linearGradient>
<linearGradient id="pi" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#07060d" stop-opacity="0"/><stop offset="1" stop-color="#07060d"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#fo)"/><ellipse class="l" cx="{W * .80:.0f}" cy="330" rx="330" ry="260" fill="{AC}" opacity=".30" filter="url(#bl)"/>'''


def signo(x, y, s, grueso, retraso, op=1):
    """Un «?» con grosor: copias oscuras corridas en diagonal y la cara clara al frente."""
    capas = ''.join(texto('?', G, s, i * 1.9, i * 1.25, '#24164f' if i > 2 else '#3c2585', 'centro') for i in range(grueso, 0, -1))
    return f'<g transform="translate({x} {y})" opacity="{op}"><g class="s" style="animation-delay:-{retraso}s">{capas}{texto("?", G, s, 0, 0, "url(#tx)", "centro")}</g></g>'


c += signo(1060, 305, 215, 16, 0) + signo(1510, 250, 190, 14, 2.4) + signo(1400, 110, 90, 8, 3.6, .55) + signo(905, 560, 80, 7, 1.3, .45)
c += f'<image width="{W}" height="{H}" href="{incrustar(capa, "WEBP", 88)}"/><rect width="{W}" height="{H}" fill="url(#pi)"/>'
t = min(92, 810 / max(ancho(f, B, 1) for f in d['frase']))
c += texto(d['frase'][0], B, t, X, 222) + texto(d['frase'][1], B, t, X, 222 + t * 1.14, '#b79bff')
y = 468
for i, f in enumerate(Q):
    s = min(37, 770 / ancho(f, M, 1))
    w = ancho(f, M, s) + 92
    c += (f'<g class="q q{i}" style="animation-delay:{i * CADA - CADA * .2:.2f}s"><rect x="{X}" y="{y - 46}" width="{w:.0f}" height="76" rx="38" fill="#16112b" stroke="{AC}" stroke-opacity=".8" stroke-width="2.5"/>'
          f'<circle cx="{X + 36}" cy="{y - 8}" r="7" fill="{AC}" class="c"/>' + texto(f, M, s, X + 60, y + 5, '#f3effe') + '</g>')
c += texto(d['pie'], M, 29, X, H - 92, '#c5bbe4')
guardar(sys.argv[2], W, H, css, c, ' '.join(d['frase']) + ' ' + ' '.join(Q))
