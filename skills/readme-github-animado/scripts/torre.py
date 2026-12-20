"""Edificio isométrico que se construye piso por piso: cada piso es un servicio y se enciende cuando cae en su lugar.

Uso: torre.py datos.json salida.svg
{
  "titulo": "Así construimos en CometaX", "acento": "#8b5cf6",
  "pisos": [["Análisis", "Primero entendemos tu negocio"], ["Sistemas a la medida", "…"]],     (de 4 a 6, de abajo hacia arriba)
  "logo": {"ancho": 282, "alto": 223, "svg": "<path d=…/>"}                                  (opcional, va en la azotea)
}
"""
import json
import sys
from svgkit import ancho, bloque, fuente, guardar, poligono, proyeccion, texto

d = json.load(open(sys.argv[1], encoding='utf-8'))
W, H, U, LADO, ALTO = 1600, 900, 82, 3.1, .86
pisos = d['pisos']
n = len(pisos)
if not 4 <= n <= 6:
    raise SystemExit('Entre 4 y 6 pisos: con más, las letras ya no se leen en el celular.')
AC = d.get('acento', '#8b5cf6')
AV = '/System/Library/Fonts/Avenir Next.ttc'
B, M = fuente(AV, 'Avenir Next Bold'), fuente(AV, 'Avenir Next Medium')
CADA, INI = 1.35, .5
T = INI + n * CADA + 7
FIN = T - .7
iso = proyeccion(395, 690, U)
m = LADO / 2


def P(s):
    return f'{s / T * 100:.2f}%'


css = ['.v{animation:v 3.2s steps(1) infinite}@keyframes v{0%,70%{opacity:1}71%,100%{opacity:.35}}']
piso = ''.join(poligono([iso(i, -4), iso(i + .02, -4), iso(i + .02, 4), iso(i, 4)], '#fff', 'opacity=".06"')
               + poligono([iso(-4, i), iso(4, i), iso(4, i + .02), iso(-4, i + .02)], '#fff', 'opacity=".06"') for i in range(-4, 5))
cx, cy = iso(0, 0)
base = f'<ellipse cx="{cx:.0f}" cy="{cy + 10:.0f}" rx="330" ry="170" fill="{AC}" opacity=".5" filter="url(#bl)"/>' + bloque(iso, 0, 0, LADO + .7, LADO + .7, .14, -.14, '#241d42', '#17122c', '#0f0b1f', AC)


def ventanas(z, encendidas):
    """Ventanas de las dos caras visibles. Apagadas son azul oscuro; encendidas, luz cálida de oficina."""
    s = ''
    for k in range(6):
        a = -m + .2 + k * .47
        for j, cara in enumerate(([iso(a, m, z + .2), iso(a + .33, m, z + .2), iso(a + .33, m, z + .62), iso(a, m, z + .62)],
                                  [iso(m, a, z + .2), iso(m, a + .33, z + .2), iso(m, a + .33, z + .62), iso(m, a, z + .62)])):
            color = (('#ffe2a8', '#ffc65c')[j] if encendidas else ('#1d1838', '#130f26')[j])
            parpadea = encendidas and (k * 5 + j * 3 + int(z * 7)) % 9 == 0
            s += poligono(cara, color, f'class="v" style="animation-delay:-{k * .6:.1f}s"' if parpadea else '')
    return s


torre, lista = '', ''
for i, (t, sub) in enumerate(pisos):
    s, z = INI + i * CADA, i * (ALTO + .05)
    css.append(f'@keyframes c{i}{{0%,{P(s)}{{opacity:0;transform:translateY(-330px)}}{P(s + .12)}{{opacity:1}}{P(s + .62)},{P(FIN)}{{opacity:1;transform:none}}{P(FIN + .5)},100%{{opacity:0;transform:none}}}}.c{i}{{animation:c{i} {T}s cubic-bezier(.4,0,.25,1) infinite}}')
    css.append(f'@keyframes e{i}{{0%,{P(s + .62)}{{opacity:0}}{P(s + .85)},{P(FIN)}{{opacity:1}}{P(FIN + .4)},100%{{opacity:0}}}}.e{i}{{animation:e{i} {T}s linear infinite}}')
    css.append(f'@keyframes t{i}{{0%,{P(s + .55)}{{opacity:0;transform:translateX(-24px)}}{P(s + .95)},{P(FIN)}{{opacity:1;transform:none}}{P(FIN + .4)},100%{{opacity:0;transform:none}}}}.t{i}{{animation:t{i} {T}s cubic-bezier(.2,.9,.2,1) infinite}}')
    torre += f'<g class="c{i}">' + bloque(iso, 0, 0, LADO, LADO, ALTO, z, '#4a3a86', '#2b2253', '#1c1639', '#9b82f0') + ventanas(z, False) + f'<g class="e{i}">{ventanas(z, True)}</g></g>'
    paso = 620 / (n - 1)
    y = 800 - i * paso
    px, py = iso(m, -m, z + ALTO / 2)
    if 860 + ancho(t, B, 44) > W - 50 or 860 + ancho(sub, M, 29) > W - 50:
        raise SystemExit(f'No cabe: «{t}»')
    lista += (f'<g class="t{i}"><path d="M{px:.0f} {py:.0f}L{px + 46:.0f} {py:.0f}L{770} {y - 10:.0f}H832" fill="none" stroke="{AC}" stroke-opacity=".75" stroke-width="2.5"/><circle cx="{px:.0f}" cy="{py:.0f}" r="6" fill="#fff"/>'
              f'<circle cx="832" cy="{y - 10:.0f}" r="7" fill="{AC}"/>' + texto(t, B, 44, 862, y - 6) + texto(sub, M, 29, 862, y + 34, '#c4bae3') + '</g>')

azotea = ''
if d.get('logo'):
    l, z, s = d['logo'], n * (ALTO + .05), INI + n * CADA
    k = 170 / max(l['ancho'], l['alto'])
    x, y = iso(0, 0, z - .05)
    css.append(f'@keyframes lo{{0%,{P(s)}{{opacity:0;transform:translateY(-200px)}}{P(s + .7)},{P(FIN)}{{opacity:1;transform:none}}{P(FIN + .4)},100%{{opacity:0;transform:none}}}}.lo{{animation:lo {T}s cubic-bezier(.3,0,.2,1) infinite}}')
    pieza = f'<g transform="matrix(.866 .5 -.866 .5 {x:.0f} {y:.0f}) scale({k:.3f}) translate({-l["ancho"] / 2} {-l["alto"] / 2})">{l["svg"]}</g>'
    azotea = '<g class="lo">' + ''.join(f'<g transform="translate(0 {-j * 2.2:.1f})" color="{"#fff" if j == 8 else "#6d52cf"}">{pieza}</g>' for j in range(9)) + '</g>'
defs = f'''<defs><filter id="bl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="38"/></filter>
<radialGradient id="fo" cx=".27" cy=".62" r=".8"><stop offset="0" stop-color="#24184f"/><stop offset=".55" stop-color="#0e0a1e"/><stop offset="1" stop-color="#07060e"/></radialGradient></defs>'''
cuerpo = defs + f'<rect width="{W}" height="{H}" fill="url(#fo)"/>' + piso + base + lista + torre + azotea + texto(d['titulo'], B, 46, 62, 92)
guardar(sys.argv[2], W, H, ''.join(css), cuerpo, d['titulo'] + ': ' + '; '.join(f'{a}, {b}' for a, b in pisos))
