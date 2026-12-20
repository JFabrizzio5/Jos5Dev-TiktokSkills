"""Banda de logos que no termina. Uso: banda.py salida.svg logo1.svg logo2.svg … [--blancos github,rust]

Cada logo se incrusta como imagen aparte: si pegas los SVG sueltos, chocan sus ids de degradados y salen negros.
"""
import base64, sys
from pathlib import Path
from svgkit import guardar

args = sys.argv[1:]
blancos = set()
if '--blancos' in args:
    i = args.index('--blancos')
    blancos, args = set(args[i + 1].split(',')), args[:i] + args[i + 2:]
salida, logos = args[0], [Path(a) for a in args[1:]]
W, H, PASO = 1600, 170, 170
css = f'.m{{animation:m {len(logos) * 2.1:.0f}s linear infinite}}@keyframes m{{to{{transform:translateX(-{PASO * len(logos)}px)}}}}'
c = '''<defs><linearGradient id="f"><stop offset="0" stop-color="#0b0d12"/><stop offset=".1" stop-color="#0b0d12" stop-opacity="0"/><stop offset=".9" stop-color="#0b0d12" stop-opacity="0"/><stop offset="1" stop-color="#0b0d12"/></linearGradient>
<filter id="i"><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 1 0"/></filter>'''
for i, l in enumerate(logos):
    c += f'<image id="l{i}" width="88" height="88" href="data:image/svg+xml;base64,{base64.b64encode(l.read_bytes()).decode()}"/>'
c += f'</defs><rect width="{W}" height="{H}" fill="#0b0d12"/><g class="m">'
for j in range(len(logos) + W // PASO + 2):      # se repiten los primeros para que la vuelta no se note
    k = j % len(logos)
    c += f'<use href="#l{k}" x="{40 + j * PASO}" y="41"{" filter=%surl(#i)%s" % (chr(34), chr(34)) if logos[k].stem in blancos else ""}/>'
c += f'</g><rect width="{W}" height="{H}" fill="url(#f)"/>'
guardar(salida, W, H, css, c, 'Tecnologías: ' + ', '.join(l.stem for l in logos))
