# «El reloj»: calidad, integración y mantenimiento. Toma 3D continua (video/tresd/reloj.js). Voz de Alberto.
from voz_tiempos import Voz
t = Voz('reloj'); V = t.V; j = t.p(5, 'ajustamos') + .1
C = t.C([(.05, 'w'), *[(.5 + i * .5, 't') for i in range(7)], (V[1], 'W'), (t.p(1, 'contesta') + .25, 'n'), (V[2] - .15, 'W'), (V[2] + .3, 'l'), (V[2] + .6, 'l'), (V[2] + .9, 'l'), (V[3] - .4, 'W'), *[(t.p(3, w), 'k') for w in ('ventas', 'inventario', 'compras', 'contabilidad')], (V[4], 'c'), (V[4] + .02, 'K'), (t.p(5, 'armamos'), 'n'), (V[5] + .3, 'W'), (j - .7, 'w'), (j + .1, 'l'), (j + .25, 'l'), (j + .38, 'K'), (V[6] + .2, 'W'), *[(V[6] + 1.5 + i * .5, 't') for i in range(3)]])
