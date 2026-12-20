"""Terminal que escribe comandos y, al lado, el proyecto armándose en bloques 3D con su logo en volumen.

Uso: arma_proyecto.py datos.json salida.svg
datos.json:
{
  "titulo": "JFastFramework",  "color": "#e51a26",  "color_oscuro": "#7a0c14",
  "logo": {"ancho": 132, "alto": 96, "trazos": ["M60 6 H126 …Z"]},          (los path del logo, de un solo color)
  "instalar": "pip install …",  "crear": "mi-cli start shop",  "correr": "mi-cli dev",
  "piezas": [{"nombre": "FastAPI", "logo": "fastapi.svg", "linea": "shop/       API y reglas"}, …]   (4)
  "listo": "contenedores arriba · migraciones aplicadas"
}
Los comandos se copian del README del proyecto: nunca de memoria.
"""
import base64, json, sys
from pathlib import Path
from svgkit import ancho, bloque, fuente, guardar, poligono, proyeccion, texto

d = json.load(open(sys.argv[1], encoding='utf-8'))
W, H, T, S, U = 1600, 860, 17, 27, 88
AV = '/System/Library/Fonts/Avenir Next.ttc'
B, M, F = fuente(AV, 'Avenir Next Bold'), fuente(AV, 'Avenir Next Medium'), fuente('/System/Library/Fonts/Menlo.ttc', 'Menlo Regular')
CO, OS = d['color'], d['color_oscuro']
iso = proyeccion(1200, 420, U)
P = lambda s: f'{s / T * 100:.2f}%'
FIN = 16.2
css = []


def aparece(c, s, desde='translateY(10px)', dura=.35, curva='cubic-bezier(.2,.9,.2,1)'):
    """Entra en el segundo `s`, se queda y se va al final. Sin animación queda visible: se entiende aunque no se mueva."""
    css.append(f'@keyframes {c}{{0%,{P(s)}{{opacity:0;transform:{desde}}}{P(s + dura)},{P(FIN)}{{opacity:1;transform:none}}{P(FIN + .4)},100%{{opacity:0;transform:none}}}}.{c}{{animation:{c} {T}s {curva} infinite}}')


# ---- terminal
X0, Y0, TW, TH = 60, 150, 740, 610
t = f'<rect x="{X0}" y="{Y0}" width="{TW}" height="{TH}" rx="22" fill="#0b0912" stroke="#ffffff" stroke-opacity=".12" stroke-width="2"/><path d="M{X0} {Y0 + 56}H{X0 + TW}" stroke="#fff" stroke-opacity=".08" stroke-width="2"/>'
t += ''.join(f'<circle cx="{X0 + 34 + i * 30}" cy="{Y0 + 29}" r="9" fill="{k}"/>' for i, k in enumerate(('#ff5f57', '#febc2e', '#28c840')))
y = Y0 + 112


def teclea(i, cmd, s):
    global t, y
    w, dur = ancho(cmd, F, S) + 6, len(cmd) * .045
    aparece(f'd{i}', max(s - .3, 0), 'none', .1)
    css.append(f'@keyframes w{i}{{0%,{P(s)}{{width:0;animation-timing-function:steps({len(cmd)})}}{P(s + dur)},{P(FIN)}{{width:{w:.0f}px}}{P(FIN + .3)},100%{{width:0}}}}.w{i}{{animation:w{i} {T}s infinite}}')
    t += f'<clipPath id="k{i}"><rect class="w{i}" x="{X0 + 62}" y="{y - 32}" width="{w:.0f}" height="46"/></clipPath>' + f'<g class="d{i}">' + texto('$', F, S, X0 + 34, y, CO) + '</g>' + f'<g clip-path="url(#k{i})">' + texto(cmd, F, S, X0 + 64, y) + '</g>'
    y += 54


teclea(0, d['instalar'], .4)
y += 8
teclea(1, d['crear'], 3.9)
for i, p in enumerate(d['piezas']):
    if ancho(p['linea'], F, 24) > TW - 70:
        raise SystemExit(f'No cabe: «{p["linea"]}»')
    aparece(f'l{i}', 5.1 + i * .65)
    t += f'<g class="l{i}">' + texto(p['linea'], F, 24, X0 + 36, y, '#a9a3bd') + '</g>'
    y += 44
y += 18
teclea(2, d['correr'], 8.5)
aparece('ok', 9.6)
t += '<g class="ok">' + texto(d['listo'], F, 24, X0 + 36, y, '#4ade80') + '</g>'

# ---- maqueta
def halo(x, y, r, color, clase=''):
    a, b = iso(x, y)
    return f'<ellipse class="{clase}" cx="{a:.0f}" cy="{b:.0f}" rx="{r * U:.0f}" ry="{r * U * .58:.0f}" fill="{color}" opacity=".5" filter="url(#bl)"/>'


piso = ''.join(poligono([iso(i, -3.4), iso(i + .02, -3.4), iso(i + .02, 3.4), iso(i, 3.4)], '#fff', 'opacity=".07"') + poligono([iso(-3.4, i), iso(3.4, i), iso(3.4, i + .02), iso(-3.4, i + .02)], '#fff', 'opacity=".07"') for i in range(-3, 4))
lugares = [(-3.1, .3), (.3, -3.1), (-.3, 3.1), (3.1, -.3)]
vias, piezas, defs = '', [], ''
for i, (p, (x, yy)) in enumerate(zip(d['piezas'], lugares)):
    (a, b), (c, e) = iso(0, 0), iso(x, yy)
    vias += f'<g class="ok"><path d="M{a:.0f} {b:.0f}L{c:.0f} {e:.0f}" stroke="{OS}" stroke-width="12" stroke-linecap="round"/><path class="v" d="M{a:.0f} {b:.0f}L{c:.0f} {e:.0f}" stroke="#fff" stroke-opacity=".8" stroke-width="3"/></g>'
    aparece(f'z{i}', 5.1 + i * .65, 'translateY(-260px)', .55, 'cubic-bezier(.3,0,.2,1)')
    defs += f'<image id="i{i}" x="-42" y="-42" width="84" height="84" href="data:image/svg+xml;base64,{base64.b64encode(Path(p["logo"]).read_bytes()).decode()}"/>'
    tx, ty = iso(x, yy, .72)
    lx, ly = iso(x, yy)
    an = ancho(p['nombre'], B, 25) + 30
    led = iso(x - .46, yy + .625, .36)
    piezas.append((x + yy, f'<g class="z{i}">' + bloque(iso, x, yy, 1.25, 1.25, .72, 0, '#2c2838', '#1a1724', '#110f19', '#6d6885')
                  + f'<use href="#i{i}" transform="matrix(.866 .5 -.866 .5 {tx:.0f} {ty:.0f})"/>'
                  + f'<circle class="ok" cx="{led[0]:.0f}" cy="{led[1]:.0f}" r="6" fill="#4ade80"/>'
                  + f'<rect x="{lx - an / 2:.0f}" y="{ly + 66:.0f}" width="{an:.0f}" height="40" rx="12" fill="#0b0912" fill-opacity=".9" stroke="#fff" stroke-opacity=".18"/>' + texto(p['nombre'], B, 25, lx, ly + 95, '#fff', 'centro') + '</g>'))

# logo: muchas capas iguales que se separan hacia arriba; juntas son un logo plano, separadas son volumen
lg = d['logo']
esc = 158 / max(lg['ancho'], lg['alto'])
defs += f'<g id="lo" transform="scale({esc:.3f}) translate({-lg["ancho"] / 2} {-lg["alto"] / 2})">' + ''.join(f'<path d="{q}"/>' for q in lg['trazos']) + '</g>'
CAP = 16
cx, cy = iso(0, 0, .34)
aparece('ba', 1.75, 'translateY(60px)', .5)
logo = '<g class="ba">' + halo(0, 0, 1.5, CO) + bloque(iso, 0, 0, 1.9, 1.9, .34, 0, '#221a26', '#151019', '#0e0a12', CO) + '</g>'
for k in range(CAP + 1):
    alto = -k * 4.4
    css.append(f'@keyframes j{k}{{0%,{P(2.2)}{{opacity:0;transform:translateY(-150px)}}{P(2.6)}{{opacity:1;transform:none}}{P(3.4)},{P(FIN)}{{opacity:1;transform:translateY({alto:.1f}px)}}{P(FIN + .4)},100%{{opacity:0;transform:none}}}}'
               f'.j{k}{{transform:translateY({alto:.1f}px);animation:j{k} {T}s cubic-bezier(.3,.8,.2,1) infinite}}')
    logo += f'<g class="j{k}"><use href="#lo" transform="matrix(.866 .5 -.866 .5 {cx:.0f} {cy:.0f})" fill="{CO if k == CAP else OS}"/></g>'
css.append('.v{stroke-dasharray:4 14;animation:v .9s linear infinite}@keyframes v{to{stroke-dashoffset:-18}}')
orden = [p for _, p in sorted(piezas, key=lambda z: z[0]) if _ < 0] + [logo] + [p for _, p in sorted(piezas, key=lambda z: z[0]) if _ > 0]
defs = f'''<defs>{defs}<filter id="bl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="26"/></filter>
<radialGradient id="fo" cx=".74" cy=".48" r=".7"><stop offset="0" stop-color="{CO}" stop-opacity=".30"/><stop offset=".6" stop-color="{CO}" stop-opacity=".05"/><stop offset="1" stop-color="{CO}" stop-opacity="0"/></radialGradient></defs>'''
cuerpo = defs + f'<rect width="{W}" height="{H}" fill="#08070c"/><rect width="{W}" height="{H}" fill="url(#fo)"/>' + piso + vias + ''.join(orden) + t
cuerpo += f'<g transform="translate({X0 + 34} 92) scale(.52)" fill="{CO}"><g transform="translate({-lg["ancho"] / 2 + 10} {-lg["alto"] / 2})">' + ''.join(f'<path d="{q}"/>' for q in lg['trazos']) + '</g></g>' + texto(d['titulo'], B, 44, X0 + 84, 107)
guardar(sys.argv[2], W, H, ''.join(css), cuerpo, f"{d['titulo']}: {d['instalar']}, {d['crear']}, {d['correr']}")
