"""Banner que nace plano y se vuelve 3D sin corte: una cuadrícula de logos gira a isométrico, gana volumen y se levanta por grupos.

Uso: dos_a_tres.py datos.json salida.svg
datos.json:
{
  "inicio": "Con esto construyo, rescato y mantengo sistemas.",
  "acento": "#8b5cf6",
  "logos": ["ruta/python.svg", …],                      (15, en filas de 5)
  "blancos": ["github"],                                (logos negros que se pintan de blanco)
  "grupos": [{"titulo": "Construyo", "lineas": ["…", "…"], "logos": ["python", "fastapi"]}, …]   (3)
}
El volumen son capas del mismo mosaico separadas unos píxeles: con las capas juntas es 2D, al separarse es 3D.
"""
import base64, json, sys
from pathlib import Path
from svgkit import ancho, fuente, guardar, texto

d = json.load(open(sys.argv[1], encoding='utf-8'))
W, H, T, COLS, LADO, PASO, PASO3, CAPAS = 1600, 860, 18, 5, 132, 162, 144, 9
AC = d.get('acento', '#8b5cf6')
AV = '/System/Library/Fonts/Avenir Next.ttc'
B, M = fuente(AV, 'Avenir Next Bold'), fuente(AV, 'Avenir Next Medium')
logos = [Path(p) for p in d['logos']]
filas = -(-len(logos) // COLS)
if len(d['grupos']) != 3:
    raise SystemExit('Van tres grupos: el ritmo está medido para tres.')
P = lambda s: f'{s / T * 100:.2f}%'
A2D, A3D, FIN3D, FIN = 2.6, 4.0, 15.6, 17.0            # segundos: deja de ser plano, ya es 3D, empieza a volver, ya es plano
fases = [(4.2, 7.8), (8.0, 11.6), (11.8, 15.4)]
css = ['.a{animation-duration:%ss;animation-iteration-count:infinite;animation-timing-function:cubic-bezier(.6,0,.2,1)}' % T]
ISO = 'matrix(.866,.5,-.866,.5,0,0)'
css.append(f'@keyframes g{{0%,{P(A2D)},{P(FIN)},100%{{transform:matrix(1,0,0,1,0,0)}}{P(A3D)},{P(FIN3D)}{{transform:{ISO}}}}}.g{{animation-name:g}}')
for i in range(1, CAPAS + 1):
    css.append(f'@keyframes e{i}{{0%,{P(A2D)},{P(FIN)},100%{{transform:translateY(0)}}{P(A3D)},{P(FIN3D)}{{transform:translateY({-i * 4.2:.1f}px)}}}}.e{i}{{animation-name:e{i}}}')
for k, (a, b) in enumerate(fases):
    css.append(f'@keyframes s{k}{{0%,{P(a)},{P(b + .5)},100%{{transform:translateY(0)}}{P(a + .7)},{P(b)}{{transform:translateY(-64px)}}}}.s{k}{{animation-name:s{k}}}')
    css.append(f'@keyframes h{k}{{0%,{P(a)},{P(b + .5)},100%{{opacity:0}}{P(a + .7)},{P(b)}{{opacity:1}}}}.h{k}{{opacity:0;animation-name:h{k}}}')
    css.append(f'@keyframes t{k}{{0%,{P(a)}{{opacity:0;transform:translateY(26px)}}{P(a + .6)},{P(b)}{{opacity:1;transform:none}}{P(b + .25)},100%{{opacity:0;transform:translateY(-14px)}}}}.t{k}{{opacity:0;animation-name:t{k}}}')
css.append(f'@keyframes in{{0%,{P(A2D - .2)}{{opacity:1;transform:none}}{P(A2D + .4)},{P(FIN - .1)}{{opacity:0;transform:translateY(-20px)}}{P(FIN + .5)},100%{{opacity:1;transform:none}}}}.in{{animation-name:in}}')
css.append(f'@keyframes lu{{0%,{P(A2D)},{P(FIN)},100%{{opacity:0}}{P(A3D)},{P(FIN3D)}{{opacity:1}}}}.lu{{opacity:0;animation-name:lu}}')

r, blancos = LADO / 2, set(d.get('blancos', []))
defs = f'''<defs><filter id="bl" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="22"/></filter>
<filter id="i"><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 1 0"/></filter>
<radialGradient id="fo" cx=".35" cy=".55" r=".8"><stop offset="0" stop-color="#20154a"/><stop offset=".55" stop-color="#0d0a1c"/><stop offset="1" stop-color="#07060e"/></radialGradient>
<linearGradient id="ta" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#352a63"/><stop offset="1" stop-color="#1c1638"/></linearGradient>'''
for i, l in enumerate(logos):
    defs += f'<image id="l{i}" x="-40" y="-40" width="80" height="80" href="data:image/svg+xml;base64,{base64.b64encode(l.read_bytes()).decode()}"/>'
defs += f'<rect id="m" x="{-r}" y="{-r}" width="{LADO}" height="{LADO}" rx="24"/></defs>'

piezas = []
for i, l in enumerate(logos):
    c, f = i % COLS - (COLS - 1) / 2, i // COLS - (filas - 1) / 2
    x2, y2 = W / 2 + c * PASO, 500 + f * PASO
    x3, y3 = 492 + (c - f) * .866 * PASO3, 500 + (c + f) * .5 * PASO3
    css.append(f'@keyframes p{i}{{0%,{P(A2D)},{P(FIN)},100%{{transform:translate({x2:.0f}px,{y2:.0f}px)}}{P(A3D)},{P(FIN3D)}{{transform:translate({x3:.0f}px,{y3:.0f}px)}}}}'
               f'.p{i}{{transform:translate({x2:.0f}px,{y2:.0f}px);animation-name:p{i}}}')
    mis = [k for k, g in enumerate(d['grupos']) if l.stem in g['logos']]
    capas = ''.join(f'<g class="a e{j}"><g class="a g"><use href="#m" fill="{"#171130" if j < CAPAS - 1 else "#3b2d74"}"/></g></g>' for j in range(1, CAPAS))
    tapa = f'<use href="#m" fill="url(#ta)" stroke="#8d78dc" stroke-opacity=".55" stroke-width="2"/>'
    tapa += ''.join(f'<use href="#m" class="a h{k}" fill="{AC}" fill-opacity=".38" stroke="#e5dcff" stroke-width="3"/>' for k in mis)
    tapa += f'<use href="#l{i}"{" filter=%surl(#i)%s" % (chr(34), chr(34)) if l.stem in blancos else ""}/>'
    pieza = capas + f'<g class="a e{CAPAS}"><g class="a g">{tapa}</g></g>'
    for k in mis:
        pieza = f'<g class="a s{k}">{pieza}</g>'
    luz = ''.join(f'<ellipse class="a h{k}" rx="104" ry="56" fill="{AC}" fill-opacity=".62" filter="url(#bl)"/>' for k in mis)
    sombra = '<ellipse class="a lu" cy="10" rx="118" ry="66" fill="#000" fill-opacity=".55" filter="url(#bl)"/>'
    piezas.append((c + f, f'<g class="a p{i}">{sombra}{luz}{pieza}</g>'))
cuerpo = defs + f'<rect width="{W}" height="{H}" fill="url(#fo)"/>'
tam = min(50, 1400 / ancho(d['inicio'], B, 1))
cuerpo += '<g class="a in">' + texto(d['inicio'], B, tam, W / 2, 150, '#fff', 'centro') + '</g>'
cuerpo += ''.join(p for _, p in sorted(piezas, key=lambda z: z[0]))      # de atrás hacia adelante
for k, g in enumerate(d['grupos']):
    t = texto(g['titulo'], B, 84, 1046, 400)
    for j, ln in enumerate(g['lineas']):
        if ancho(ln, M, 34) > 500:
            raise SystemExit(f'No cabe: «{ln}». Pártela en dos líneas.')
        t += texto(ln, M, 34, 1048, 468 + j * 48, '#cfc5f5')
    cuerpo += f'<g class="a t{k}"><rect x="1048" y="288" width="92" height="8" rx="4" fill="{AC}"/>{t}</g>'
guardar(sys.argv[2], W, H, ''.join(css), cuerpo, d['inicio'] + ' ' + '. '.join(g['titulo'] + ': ' + ' '.join(g['lineas']) for g in d['grupos']))
