"""Maqueta isométrica animada: entran pedidos, un servidor se cae y la cola le pasa su trabajo a otro. La entiende quien no programa.

Uso: sistema.py salida.svg [--acento "#8b5cf6"] [--idioma en]
"""
import sys
from svgkit import ancho, bloque, fuente, guardar, poligono, proyeccion, texto

ACENTO = sys.argv[sys.argv.index('--acento') + 1] if '--acento' in sys.argv else '#8b5cf6'
W, H, T, U = 1600, 900, 12, 84
EN = {'Cliente': 'Client', 'hace su pedido': 'places an order', 'lo recibe': 'receives it', 'Cola': 'Queue', 'lo forma': 'lines it up', 'Servidor': 'Server', 'lo procesa': 'processes it',
      'se cayó': 'went down', 'Datos': 'Data', 'lo guarda': 'stores it', 'Entran pedidos.': 'Orders come in.', 'Cada parte hace una sola cosa.': 'Each part does one thing.',
      'Un servidor se cae': 'A server goes down', 'a media tarea.': 'halfway through.', 'La cola nota que no contestó': 'The queue gets no answer', 'y le pasa el pedido a otro.': 'and hands it to another.',
      'Vuelve a levantarse.': 'It comes back up.', 'El cliente no se enteró.': 'The client never noticed.', 'pedidos': 'orders', 'perdidos': 'lost',
      'Así se ve un sistema que aguanta fallas': 'What a system that survives failure looks like'} if 'en' in sys.argv[2:] else {}


def tr(t):
    """Traduce una frase completa, o su primera palabra si termina en número («Servidor 2»)."""
    a, _, b = t.rpartition(' ')
    return EN.get(t) or (f'{EN[a]} {b}' if a in EN and b.isdigit() else t)


_texto, _ancho = texto, ancho
texto = lambda t, *a, **k: _texto(tr(t), *a, **k)
ancho = lambda t, *a: _ancho(tr(t), *a)
AV = '/System/Library/Fonts/Avenir Next.ttc'
B, M = fuente(AV, 'Avenir Next Bold'), fuente(AV, 'Avenir Next Medium')
iso = proyeccion(235, 285, U)
poli = poligono


def caja(*medidas, **colores):
    return bloque(iso, *medidas, **colores)


def halo(x, y, r, color, op=.5, extra=''):
    a, b = iso(x, y)
    return f'<ellipse cx="{a:.0f}" cy="{b:.0f}" rx="{r * U:.0f}" ry="{r * U * .58:.0f}" fill="{color}" opacity="{op}" filter="url(#bl)" {extra}/>'


SERV = {'s1': (10.6, -5), 's2': (10, -1.6), 's3': (9.5, 1.7)}
N = {'cliente': (0, 0), 'api': (3, 0), 'cola': (6, 0), 'datos': (14.3, -1.7), **SERV}
css = []

# ---- piso: cuadrícula y caminos
piso = ''.join(f'<path d="M{iso(i, -8)[0]:.0f} {iso(i, -8)[1]:.0f}L{iso(i, 4.5)[0]:.0f} {iso(i, 4.5)[1]:.0f}"/>' for i in range(-3, 20))
piso += ''.join(f'<path d="M{iso(-3, j)[0]:.0f} {iso(-3, j)[1]:.0f}L{iso(17, j)[0]:.0f} {iso(17, j)[1]:.0f}"/>' for j in range(-8, 5))
piso = f'<g stroke="#8b7bd8" stroke-opacity=".10" stroke-width="1.5" mask="url(#mp)">{piso}</g>'
tramos = [('cliente', 'api'), ('api', 'cola')] + [('cola', s) for s in SERV] + [(s, 'datos') for s in SERV]
vias = ''
for a, b in tramos:
    (x0, y0), (x1, y1) = iso(*N[a]), iso(*N[b])
    d = f'M{x0:.0f} {y0:.0f}L{x1:.0f} {y1:.0f}'
    vias += f'<path d="{d}" stroke="#2b2448" stroke-width="12" stroke-linecap="round"/><path class="v" d="{d}" stroke="{ACENTO}" stroke-opacity=".65" stroke-width="3"/>'
css.append('.v{stroke-dasharray:4 16;animation:v 1s linear infinite}@keyframes v{to{stroke-dashoffset:-20}}')

# ---- pedidos
puntos = []


def ruta(nombre, inicio, servidor, falla=False):
    P = lambda s: s / T * 100
    e, t = [(0, 'cliente', 0), (P(inicio), 'cliente', 0), (P(inicio + .1), 'cliente', 1), (P(inicio + .7), 'api', 1), (P(inicio + .8), 'api', 1), (P(inicio + 1.4), 'cola', 1)], inicio + 1.5
    if falla:
        e += [(P(t), 'cola', 1), (P(t + .6), 's2', 1), (P(t + 1.5), 's2', 1), (P(t + 2.2), 'cola', 1)]
        t += 2.9
    e += [(P(t), 'cola', 1), (P(t + .6), servidor, 1), (P(t + 1), servidor, 1), (P(t + 1.6), 'datos', 1), (P(t + 1.7), 'datos', 0), (100, 'datos', 0)]
    css.append(f'@keyframes {nombre}{{' + ''.join(f'{a:.2f}%{{transform:translate({iso(*N[k])[0]:.0f}px,{iso(*N[k])[1]:.0f}px);opacity:{o}}}' for a, k, o in e)
               + f'}}.{nombre}{{opacity:0;animation:{nombre} {T}s linear infinite}}')
    col = '#ffc53d' if falla else '#fff'
    puntos.append(f'<g class="{nombre}"><ellipse rx="30" ry="18" fill="{col if falla else ACENTO}" opacity=".55" filter="url(#b2)"/><path d="M0 -21L17 -11L17 5L0 15L-17 5L-17 -11Z" fill="{col}"/><path d="M0 -3L17 -11L17 5L0 15Z" fill="#000" opacity=".22"/></g>')


for i, (a, b) in enumerate([(.1, 's1'), (.7, 's2'), (1.3, 's3'), (3, 's1'), (3.7, 's3'), (4.5, 's1'), (5.3, 's3'), (6.2, 's1'), (7.6, 's2'), (8.3, 's3')]):
    ruta(f'k{i}', a, b)
ruta('kf', 2.4, 's3', True)


# ---- bloques
def etiqueta(k, t, sub, z, color='#fff', tono='#b9aee6', op=.86):
    x, y = iso(*N[k], z)
    a = max(ancho(t, B, 31), ancho(sub, M, 22)) + 36
    return (f'<rect x="{x - a / 2:.0f}" y="{y - 82:.0f}" width="{a:.0f}" height="78" rx="16" fill="#0b0916" fill-opacity="{op}" stroke="{tono}" stroke-opacity=".35"/>'
            + texto(t, B, 31, x, y - 48, color, 'centro') + texto(sub, M, 22, x, y - 19, tono, 'centro'))


def rack(x, y, mal=False):
    col = dict(tapa='#7a1f2b', izq='#4a1019', der='#2f0a11', orilla='#ff4d5e') if mal else dict(tapa='#54409a', izq='#2d2258', der='#1b1538', orilla='#9b82f0')
    s = caja(x, y, 1.35, 1.35, 1.9, **col)
    for i in range(4):                             # charolas con luz en la cara izquierda
        z = .28 + i * .42
        a, b, e = x - .52, x + .52, y + .675
        s += poli([iso(a, e, z), iso(b, e, z), iso(b, e, z + .24), iso(a, e, z + .24)], '#120d26' if not mal else '#1d060b')
        p, q = iso(x - .38, e, z + .12)
        s += f'<circle class="{"" if mal else "led"}" style="animation-delay:-{i * .37:.2f}s" cx="{p:.0f}" cy="{q:.0f}" r="4.5" fill="{"#ff4d5e" if mal else "#4ade80"}"/>'
        p0, p1 = iso(x - .18, e, z + .12), iso(x + .38, e, z + .12)
        s += f'<path d="M{p0[0]:.0f} {p0[1]:.0f}L{p1[0]:.0f} {p1[1]:.0f}" stroke="{"#ff4d5e" if mal else ACENTO}" stroke-opacity=".55" stroke-width="4" stroke-linecap="round"/>'
    return s


css.append(f'''.led{{animation:led 1.5s steps(1) infinite}}@keyframes led{{0%,60%{{opacity:1}}61%,100%{{opacity:.25}}}}
.mal{{opacity:0;animation:mal {T}s steps(1) infinite}}@keyframes mal{{0%,36%{{opacity:0}}37%,63%{{opacity:1}}64%,100%{{opacity:0}}}}
.tem{{animation:tem {T}s linear infinite}}@keyframes tem{{0%,37%,42%,100%{{transform:none}}38%,40%{{transform:translateX(-8px)}}39%,41%{{transform:translateX(8px)}}}}
.f{{animation:f 2.4s ease-in-out infinite alternate}}@keyframes f{{to{{transform:translateY(-7px)}}}}''')

cli = halo(0, 0, 1.3, ACENTO, .35) + caja(0, 0, 1.1, 1.7, .16, tapa='#e9e4ff', izq='#9d8fd6', der='#6f60ab', orilla='#fff') + poli([iso(-.43, -.7, .17), iso(.43, -.7, .17), iso(.43, .7, .17), iso(-.43, .7, .17)], '#1a1436') + poli([iso(-.25, .18, .18), iso(.25, .18, .18), iso(.25, .5, .18), iso(-.25, .5, .18)], ACENTO)
api = halo(3, 0, 1.4, ACENTO, .35) + caja(3, 0, 1.5, 1.5, .5) + caja(3, 0, .95, .95, .45, .5, tapa='#8b6cf0', izq='#4a3597', der='#2f2168', orilla='#cbbcff')
cola = halo(6, 0, 1.4, ACENTO, .35) + ''.join(f'<g class="f" style="animation-delay:-{i * .35:.2f}s">' + caja(6, 0, 1.5, 1.5, .2, .12 + i * .38, tapa='#6d52cf', orilla='#b9a6ff') + '</g>' for i in range(4))


def cilindro(x, y, r, h, n=3):
    s, (a, b) = '', iso(x, y)
    rx, ry = r * U * 1.22, r * U * .70
    for i in range(n):
        z0, z1 = b - i * h / n * U, b - ((i + 1) * h / n - .07) * U
        s += f'<path d="M{a - rx:.0f} {z0:.0f}V{z1:.0f}H{a + rx:.0f}V{z0:.0f}A{rx:.0f} {ry:.0f} 0 0 1 {a - rx:.0f} {z0:.0f}Z" fill="url(#ci)"/><ellipse cx="{a:.0f}" cy="{z1:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="#5a45a6" stroke="#a892f5" stroke-width="1.6"/>'
    return s


datos = halo(*N['datos'], 1.5, ACENTO, .4) + cilindro(*N['datos'], .78, 1.5)
servidores = []
for i, (k, (x, y)) in enumerate(SERV.items(), 1):
    s = halo(x, y, 1.25, ACENTO, .35) + rack(x, y)
    if k == 's2':
        s = f'<g class="tem">{s}<g class="mal">{halo(x, y, 1.7, "#ff2d3d", .6)}{rack(x, y, True)}</g></g>'
    servidores.append(s)
rot = etiqueta('cliente', 'Cliente', 'hace su pedido', .55) + etiqueta('api', 'API', 'lo recibe', 1.1) + etiqueta('cola', 'Cola', 'lo forma', 1.6)
rot += ''.join(etiqueta(k, f'Servidor {i}', 'lo procesa', 2.1) for i, k in enumerate(SERV, 1))
rot += '<g class="mal">' + etiqueta('s2', 'Servidor 2', 'se cayó', 2.1, tono='#ff7a86', op=1) + '</g>' + etiqueta('datos', 'Datos', 'lo guarda', 1.75)

# ---- historia y remate
frases = [('Entran pedidos.', 'Cada parte hace una sola cosa.', 0, 36), ('Un servidor se cae', 'a media tarea.', 37, 50),
          ('La cola nota que no contestó', 'y le pasa el pedido a otro.', 51, 64), ('Vuelve a levantarse.', 'El cliente no se enteró.', 65, 99)]
pie = ''
for i, (t, u, a, b) in enumerate(frases):
    antes = '0%{opacity:1}' if i == 0 else f'0%,{a - 1}%{{opacity:0}}'
    css.append(f'.t{i}{{opacity:{int(i == 0)};animation:t{i} {T}s linear infinite}}@keyframes t{i}{{{antes}{a + 1}%,{b - 1}%{{opacity:1}}{b}%,100%{{opacity:0}}}}')
    col = '#ff8d96' if i == 1 else '#fff'
    pie += f'<g class="t{i}">' + texto(t, B, 36, 70, 668, col) + texto(u, M, 32, 70, 712, '#c9bff0' if i != 1 else '#ffb3ba') + '</g>'
pie += texto('0', B, 108, 66, 838, '#4ade80') + texto('pedidos', M, 30, 146, 800, '#fff') + texto('perdidos', M, 30, 146, 836, '#fff')

defs = f'''<defs><filter id="bl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="26"/></filter><filter id="b2" x="-90%" y="-90%" width="280%" height="280%"><feGaussianBlur stdDeviation="9"/></filter>
<radialGradient id="fo" cx=".62" cy=".5" r=".75"><stop offset="0" stop-color="#1d1440"/><stop offset=".6" stop-color="#0d0a1c"/><stop offset="1" stop-color="#07060e"/></radialGradient>
<linearGradient id="ci"><stop offset="0" stop-color="#3a2c74"/><stop offset=".35" stop-color="#2a2056"/><stop offset="1" stop-color="#150f2c"/></linearGradient>
<radialGradient id="mg" cx=".55" cy=".5" r=".55"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient><mask id="mp"><rect width="{W}" height="{H}" fill="url(#mg)"/></mask></defs>'''
cuerpo = defs + f'<rect width="{W}" height="{H}" fill="url(#fo)"/>' + piso + vias + ''.join(puntos) + cli + api + servidores[0] + cola + servidores[1] + servidores[2] + datos + rot + texto('Así se ve un sistema que aguanta fallas', B, 44, 70, 92) + pie
guardar(sys.argv[1], W, H, ''.join(css), cuerpo, 'Pedidos que pasan por una API y una cola a tres servidores; uno se cae y la cola le pasa el trabajo a otro. Pedidos perdidos: cero')
