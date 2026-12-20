"""Terminal que se escribe sola. Las líneas que empiezan con «$ » se teclean; las demás aparecen. Con «+ » salen en verde.

Uso: terminal.py lineas.txt salida.svg "Título de la ventana"
Pon solo comandos que existan: cópialos del README del proyecto, no de memoria.
"""
import sys
from svgkit import ancho, fuente, guardar, texto

L = [x.rstrip('\n') for x in open(sys.argv[1], encoding='utf-8') if x.strip()]
titulo = sys.argv[3] if len(sys.argv) > 3 else 'Terminal'
F, M = fuente('/System/Library/Fonts/Menlo.ttc', 'Menlo Regular'), fuente('/System/Library/Fonts/Avenir Next.ttc', 'Avenir Next Medium')
W, S = 1600, 31
H = 126 + 52 * len(L) + 20
if max(ancho(x, F, S) for x in L) > W - 100:
    raise SystemExit('Hay una línea que no cabe: recórtala a unos 80 caracteres.')

t, tiempos = 0., []
for x in L:
    tiempos.append(t)
    t += len(x) * .045 + .9 if x.startswith('$ ') else .42
T = t + 5
P = lambda s: min(s / T * 100, 96)
css, c = '', f'<rect width="{W}" height="{H}" fill="#0b0d12"/><rect width="{W}" height="62" fill="#161a23"/>'
c += ''.join(f'<circle cx="{44 + i * 34}" cy="31" r="10" fill="{k}"/>' for i, k in enumerate(('#ff5f57', '#febc2e', '#28c840'))) + texto(titulo, M, 24, W / 2, 39, '#9aa1b1', 'centro')
for i, (x, s) in enumerate(zip(L, tiempos)):
    y = 126 + i * 52
    if x.startswith('$ '):
        w = ancho(x, F, S) + 6
        css += (f'.r{i}{{animation:r{i} {T:.1f}s infinite}}@keyframes r{i}{{0%,{P(s + .2):.2f}%{{width:0;animation-timing-function:steps({len(x)})}}'
                f'{P(s + .2 + len(x) * .045):.2f}%,97%{{width:{w:.0f}px}}98%,100%{{width:0}}}}')
        c += (f'<clipPath id="k{i}"><rect class="r{i}" x="48" y="{y - 40}" width="{w:.0f}" height="56"/></clipPath><g clip-path="url(#k{i})">'
              + texto('$', F, S, 50, y, '#a78bfa') + texto(x[1:], F, S, 50 + ancho('$', F, S), y) + '</g>')
    else:
        ok = x.startswith('+ ')
        css += (f'.r{i}{{animation:r{i} {T:.1f}s infinite}}@keyframes r{i}{{0%,{P(s):.2f}%{{opacity:0;transform:translateY(8px)}}'
                f'{P(s + .3):.2f}%,97%{{opacity:1;transform:none}}98%,100%{{opacity:0}}}}')
        c += f'<g class="r{i}">' + texto(x[2:] if ok else x, F, S, 50, y, '#34d17c' if ok else '#9aa1b1') + '</g>'
guardar(sys.argv[2], W, H, css, c, f'Terminal de {titulo}: ' + ', '.join(x[2:] for x in L if x.startswith('$ ')))
