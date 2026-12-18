"""Mapa real (OpenStreetMap, ODbL) → geometría ligera para D2Mapa.tsx, con dos rutas calculadas sobre las calles: la congestionada y la despejada.
Unidades: 1 = 0.1 m aprox. recortado a metros; origen en el centro del recorte. Sale video/src/cine/mapa-cdmx.json."""
import json, math, heapq; from pathlib import Path; from collections import defaultdict
R = Path(__file__).resolve().parent.parent; d = json.load(open(R / 'fuente/mapa/osm.json'))['elements']; LA0, LO0 = 19.4250, -99.1700; KX = math.cos(math.radians(LA0)) * 111320; KY = 110574
p = lambda g: (round((g['lon'] - LO0) * KX, 1), round(-(g['lat'] - LA0) * KY, 1))
def simp(l, tol=1.2):
    if len(l) < 3: return l
    (ax, ay), (bx, by) = l[0], l[-1]; n = math.hypot(bx - ax, by - ay) or 1; D = [(abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / n if n > 1 else math.hypot(x - ax, y - ay), i) for i, (x, y) in enumerate(l[1:-1], 1)]; m, i = max(D); return [l[0], l[-1]] if m < tol else simp(l[:i + 1], tol)[:-1] + simp(l[i:], tol)
CL = dict(motorway=4, trunk=4, primary=3, secondary=2, tertiary=1, residential=0, living_street=0, unclassified=0, motorway_link=1, trunk_link=1, primary_link=1, pedestrian=-1)
vias, areas, edif, G = [], [], [], defaultdict(list)
for e in d:
    t = e['tags']; h = t.get('highway')
    if e['type'] == 'relation': [areas.append(dict(k='agua' if t.get('natural') == 'water' else 'verde', p=simp([p(g) for g in m['geometry']], 2))) for m in e['members'] if m.get('role') == 'outer' and m.get('geometry')]; continue
    l = [p(g) for g in e['geometry']]
    if h in CL:
        vias.append(dict(c=CL[h], n=t.get('name', '').replace('Avenida ', 'Av. ') if CL[h] >= 1 else '', p=simp(l))); 
        if CL[h] >= 0:
            for a, b in zip(l, l[1:]):
                w = math.hypot(a[0] - b[0], a[1] - b[1]); G[a].append((b, w, CL[h]));
                if t.get('oneway') != 'yes': G[b].append((a, w, CL[h]))
    elif 'building' in t: edif.append(simp(l, 1))
    elif t.get('natural') == 'water': areas.append(dict(k='agua', p=simp(l, 1.5)))
    else:
        xs, ys = zip(*l); (max(xs) - min(xs)) * (max(ys) - min(ys)) > 1200 and areas.append(dict(k='verde', p=simp(l, 1.5)))
def ruta(A, B, peso, veta=()):
    cerca = lambda q: min(G, key=lambda n: (n[0] - q[0]) ** 2 + (n[1] - q[1]) ** 2); a, b = cerca(A), cerca(B); D = {a: 0}; P = {}; Q = [(0, a)]
    while Q:
        c, n = heapq.heappop(Q)
        if n == b: break
        if c > D[n]: continue
        for m, w, k in G[n]:
            x = c + w * peso[k] * (4 if any(math.hypot(m[0] - v[0], m[1] - v[1]) < v[2] for v in veta) else 1)
            if x < D.get(m, 1e18): D[m] = x; P[m] = n; heapq.heappush(Q, (x, m))
    l = [b]
    while l[-1] != a: l.append(P[l[-1]])
    return l[::-1]
A, B = (1180, 1250), (-110, -960); r2 = ruta(A, B, {0: 2.2, 1: 1.2, 2: 1, 3: 1, 4: 3}); q = lambda f: r2[int(len(r2) * f)]; r1 = ruta(A, B, {0: 1.3, 1: 1.1, 2: 1, 3: 1.1, 4: 3}, [(*q(.3), 420), (*q(.5), 420), (*q(.7), 380), (*q(.85), 200)])   # r2 = despejada (pasa por el Ángel); r1 = la atorada, con rodeos
L = lambda l: sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(l, l[1:]))
o = dict(vias=sorted(vias, key=lambda v: v['c']), areas=areas, edif=edif, tr=simp(r1, .6), azul=simp(r2, .6)); json.dump(o, open(R / 'video/src/cine/mapa-cdmx.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(vias), len(areas), len(edif), 'rutas', round(L(r1)), round(L(r2)), len(o['tr']), len(o['azul']))
