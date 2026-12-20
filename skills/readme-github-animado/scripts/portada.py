"""Portada: palabras gigantes que suben por detrás de una persona, con un cometa que cruza en cada cambio.

Uso: portada.py datos.json salida.svg
datos.json:
{
  "fondo": "ciudad.jpg",            "persona": "recorte.png (con transparencia)",
  "palabras": ["LÍDER TÉCNICO", "MI MARCA"],
  "nombre": "Nombre Apellido",      "cargo": "Líder técnico",   "frase": "Opcional",
  "fuente": "ArchivoBlack.ttf",     "acento": "#8b5cf6",
  "persona_x": 0.58, "persona_alto": 1.13, "persona_y": -0.07
}
"""
import json, sys
from PIL import Image, ImageOps
from svgkit import ancho, fuente, guardar, incrustar, texto

W, H, POR_PALABRA = 1600, 880, 4
d = json.load(open(sys.argv[1], encoding='utf-8'))
titulo = fuente(d.get('fuente', '/System/Library/Fonts/Supplemental/Arial Black.ttf'))
AV = '/System/Library/Fonts/Avenir Next.ttc'
negrita, media = fuente(AV, 'Avenir Next Bold'), fuente(AV, 'Avenir Next Medium')
acento, palabras = d.get('acento', '#8b5cf6'), d['palabras']
T, n = POR_PALABRA * len(palabras), len(palabras)

fondo = ImageOps.fit(Image.open(d['fondo']).convert('RGB'), (W, H), Image.LANCZOS, centering=(.5, 1))
p = Image.open(d['persona']).convert('RGBA')
alto = round(H * d.get('persona_alto', 1.13))
p = p.resize((round(p.width * alto / p.height), alto), Image.LANCZOS)
capa = Image.new('RGBA', (W, H))
capa.paste(p, (round(W * d.get('persona_x', .58)) - p.width // 2, round(H * d.get('persona_y', -.07))), p)

# La entrada de una palabra se encima con la salida de la anterior: si no, queda un instante sin título.
fin = 100 / n
css = f'''.p{{opacity:0;animation:p {T}s cubic-bezier(.2,.9,.2,1) infinite}}.p0{{opacity:1}}
@keyframes p{{0%{{opacity:0;transform:translateY(260px)}}3.5%,{fin - .5:.2f}%{{opacity:1;transform:none}}{min(fin + 1.5, 99):.2f}%,100%{{opacity:0;transform:translateY(-40px)}}}}
.co{{opacity:0;animation:co {POR_PALABRA}s cubic-bezier(.3,.1,.6,1) infinite}}
@keyframes co{{0%{{opacity:0;transform:translate(-700px,-20px) rotate(14deg)}}4%,26%{{opacity:1}}32%,100%{{opacity:0;transform:translate(1900px,628px) rotate(14deg)}}}}'''
c = f'''<defs><linearGradient id="q" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050409" stop-opacity="0"/><stop offset="1" stop-color="#050409" stop-opacity=".96"/></linearGradient>
<linearGradient id="tl" x1="0" y1="0" x2="0" y2="1"><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="{acento}"/></linearGradient>
<linearGradient id="ck" x1="0" x2="1"><stop offset="0" stop-color="{acento}" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
<radialGradient id="hl"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="{acento}" stop-opacity=".7"/><stop offset="1" stop-color="{acento}" stop-opacity="0"/></radialGradient></defs>'''
c += f'<image width="{W}" height="{H}" href="{incrustar(fondo, "JPEG", 82)}"/>'
c += '<g class="co"><path d="M-520 0L0 -3.5L0 3.5Z" fill="url(#ck)"/><circle r="30" fill="url(#hl)"/></g>'
for i, t in enumerate(palabras):
    s = min(1440 / ancho(t, titulo, 1), 268)
    base = 330 if s > 200 else 290
    capas = ''.join(texto(t, titulo, s, W / 2 + k, base + k, col, 'centro') for k, col in ((9, '#140a2e'), (5, '#2e1065'), (0, 'url(#tl)')))
    # Retraso negativo: en el primer cuadro (y con «menos movimiento») ya se lee la primera palabra.
    c += f'<g class="p p{i}" style="animation-delay:{i * T / n - .9:.2f}s"><g transform="translate({base * .14:.0f} 0) skewX(-8)">{capas}</g></g>'
c += f'<image width="{W}" height="{H}" href="{incrustar(capa)}"/><rect y="{H - 400}" width="{W}" height="400" fill="url(#q)"/>'
c += texto(d['nombre'], negrita, 62, 68, H - 178) + texto(d['cargo'], media, 33, 70, H - 126, '#e7e3f5')
if d.get('frase'):
    c += texto(d['frase'], media, 30, 70, H - 72, acento)
guardar(sys.argv[2], W, H, css, c, f"{d['nombre']}, {d['cargo']}")
