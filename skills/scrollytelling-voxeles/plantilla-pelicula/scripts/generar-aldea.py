"""
Genera la aldea con las piezas y los modelos oficiales del juego y la deja lista para la página:

    python3 scripts/generar-aldea.py            # semilla por omisión
    python3 scripts/generar-aldea.py 7          # otra semilla (otra aldea)

1. Ensambla una aldea de planicie con las reglas del juego (mc_aldea.py).
2. Arma el mundo: piso de pasto, la aldea encima, la decoración de las calles (faroles, robles, flores,
   pacas), pasto y flores alrededor y un bosque hacia donde sale el creeper.
3. Hornea el modelo de cada estado de bloque usado (mc_modelos.py) y copia sus texturas a public/mc/.
4. Escribe public/mc/aldea.json: paleta, modelos, texturas, celdas (comprimidas por tramos) y marcas
   (centro, granjas, casas, puntos de aldeanos) para el guion.

Necesita el client.jar (lo busca como extraer-texturas.py). Todo lo que sale es de Mojang: no va en git.
"""
import glob
import json
import os
import random
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mc_aldea import Datos, ensamblar, colocar, estado_str, parse_estado, sin_ns  # noqa: E402
from mc_modelos import Modelos, ORDEN, LUZ, LUZ_SI_PRENDIDO, ATENUA, CULTIVOS, sin_choque  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, 'public', 'mc')
VERSION = '26.3'
SEMILLA = 10
MARGEN = 40
G = 10
ALTO = 40


def buscar_jar(version):
    candidatos = [os.path.join(RAIZ, '.cache', version, 'client.jar')]
    candidatos += sorted(glob.glob(os.path.join(os.path.dirname(RAIZ), '*', '.cache', version, 'client.jar')))
    for r in candidatos:
        if os.path.isfile(r):
            return r
    sys.exit(f'No encontré el client.jar {version}: corre antes `npm run texturas`.')


def main():
    semilla = int(sys.argv[1]) if len(sys.argv) > 1 else SEMILLA
    jar = zipfile.ZipFile(buscar_jar(VERSION))
    datos = Datos(jar)
    piezas, rasgos, marcas = ensamblar(datos, semilla, G)

    # Tamaño del mundo: la aldea más un margen; el bosque del creeper va del lado que tenga más campo.
    cajas = [p.caja for p in piezas]
    x0 = min(c[0] for c in cajas) - MARGEN
    z0 = min(c[2] for c in cajas) - MARGEN
    x1 = max(c[3] for c in cajas) + MARGEN
    z1 = max(c[5] for c in cajas) + MARGEN
    W, D = x1 - x0 + 1, z1 - z0 + 1
    H = ALTO

    paleta = ['minecraft:air']
    indice = {'minecraft:air': 0}
    celdas = [0] * (W * H * D)

    def id_de(nombre, props):
        s = estado_str(nombre, props)
        if s not in indice:
            indice[s] = len(paleta)
            paleta.append(s)
        return indice[s]

    def i(x, y, z):
        return (y * D + z) * W + x

    def dentro(x, y, z):
        return 0 <= x < W and 0 <= y < H and 0 <= z < D

    def poner(x, y, z, nombre, props=None):
        x, z = x - x0, z - z0
        if dentro(x, y, z):
            celdas[i(x, y, z)] = id_de(nombre, props or {})

    def leer(x, y, z):
        x, z = x - x0, z - z0
        return paleta[celdas[i(x, y, z)]] if dentro(x, y, z) else 'minecraft:air'

    # ── Terreno plano de planicie ──
    for zz in range(z0, z1 + 1):
        for xx in range(x0, x1 + 1):
            for y in range(0, G - 3):
                poner(xx, y, zz, 'stone')
            for y in range(G - 3, G):
                poner(xx, y, zz, 'dirt')
            poner(xx, G, zz, 'grass_block', {'snowy': 'false'})

    # ── La aldea ──
    colocar(datos, piezas, lambda x, y, z, n, p: poner(x, y, z, n, p), semilla)

    rnd = random.Random(semilla * 31 + 7)
    flores = ['dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower']

    def roble(x, y, z):
        if 'grass_block' not in leer(x, y - 1, z) and 'dirt' not in leer(x, y - 1, z):
            return False
        h = 4 + rnd.randrange(3)
        for k in range(h):
            poner(x, y + k, z, 'oak_log', {'axis': 'y'})
        top = y + h - 1
        for dy in range(-2, 2):
            rad = 2 if dy < 0 else 1
            for dz in range(-rad, rad + 1):
                for dx in range(-rad, rad + 1):
                    if abs(dx) == rad and abs(dz) == rad and (dy == 1 or rnd.random() < 0.5):
                        continue
                    if leer(x + dx, top + dy, z + dz) == 'minecraft:air':
                        poner(x + dx, top + dy, z + dz, 'oak_leaves', {'distance': '1', 'persistent': 'false', 'waterlogged': 'false'})
        return True

    # Decoración de las calles: los "rasgos" del grupo decor del juego.
    for r in rasgos:
        x, y, z = r['pos']
        if r['rasgo'] == 'oak':
            roble(x, y, z)
        elif r['rasgo'] == 'flower_plain':
            for _ in range(10):
                fx, fz = x + rnd.randrange(-3, 4), z + rnd.randrange(-3, 4)
                if leer(fx, G, fz).startswith('minecraft:grass_block') and leer(fx, G + 1, fz) == 'minecraft:air':
                    poner(fx, G + 1, fz, rnd.choice(flores))
        elif r['rasgo'] == 'pile_hay':
            for _ in range(12):
                hx, hz = x + rnd.randrange(-2, 3), z + rnd.randrange(-2, 3)
                hy = G + 1
                while leer(hx, hy, hz) == 'minecraft:hay_block[axis=y]' and hy < G + 3:
                    hy += 1
                if leer(hx, hy, hz) == 'minecraft:air' and leer(hx, hy - 1, hz) != 'minecraft:air':
                    poner(hx, hy, hz, 'hay_block', {'axis': rnd.choice(['x', 'y', 'z'])})

    # ── Lo de afuera: robles sueltos, un bosque y pasto con flores ──
    ocupado = set()
    for p in piezas:
        c = p.caja
        es_calle = p.elemento.get('projection') == 'terrain_matching'
        m = 0 if es_calle else 1
        for zz in range(c[2] - m, c[5] + 1 + m):
            for xx in range(c[0] - m, c[3] + 1 + m):
                if not es_calle or not leer(xx, G, zz).startswith('minecraft:grass_block'):
                    ocupado.add((xx, zz))

    # El bosque: del lado con más campo libre entre la aldea y la orilla (se elige el este si hay empate).
    bosque = marcas_bosque(piezas, x0, z0, x1, z1)
    for _ in range(W * D // 9):
        x, zz = x0 + 3 + rnd.randrange(W - 6), z0 + 3 + rnd.randrange(D - 6)
        if (x, zz) in ocupado or any(abs(x - a) <= 2 and abs(zz - b) <= 2 for a, b in ocupado if abs(x - a) <= 2 and abs(zz - b) <= 2):
            continue
        en_bosque = bosque['x0'] <= x <= bosque['x1'] and bosque['z0'] <= zz <= bosque['z1']
        lejos = min(abs(x - c) for c in (x0, x1)) < 12 or min(abs(zz - c) for c in (z0, z1)) < 12
        prob = 0.22 if en_bosque else 0.012 if lejos else 0.004
        if en_bosque and abs(zz - bosque['zc']) < 3 and x > bosque['x0'] + 4:
            continue  # vereda por donde sale el creeper
        if rnd.random() < prob and leer(x, G + 1, zz) == 'minecraft:air':
            if roble(x, G + 1, zz):
                for a in range(-2, 3):
                    for b in range(-2, 3):
                        ocupado.add((x + a, zz + b))

    # El llano entre el bosque y la granja (donde caminan el creeper y la flecha): pasto bajo y ralo.
    g = granja_principal(piezas).caja
    llano = (bosque['x1'] + 1, g[0] - 1, bosque['zc'] - 10, bosque['zc'] + 10)
    for zz in range(z0 + 1, z1):
        for x in range(x0 + 1, x1):
            if (x, zz) in ocupado or not leer(x, G, zz).startswith('minecraft:grass_block') or leer(x, G + 1, zz) != 'minecraft:air':
                continue
            q = rnd.random()
            if llano[0] <= x <= llano[1] and llano[2] <= zz <= llano[3]:
                if q < 0.03:
                    poner(x, G + 1, zz, rnd.choice(flores))
                elif q < 0.11:
                    poner(x, G + 1, zz, 'short_grass')
                continue
            # Más ralo lejos de la aldea: no se nota con la niebla y pesa menos (cada mata son 4 cuadros).
            lejos = min(x - x0, x1 - x, zz - z0, z1 - zz) < 22
            if q < 0.025:
                poner(x, G + 1, zz, rnd.choice(flores))
            elif q < (0.09 if lejos else 0.2):
                poner(x, G + 1, zz, 'short_grass')
            elif q < (0.095 if lejos else 0.21) and leer(x, G + 2, zz) == 'minecraft:air':
                poner(x, G + 1, zz, 'tall_grass', {'half': 'lower'})
                poner(x, G + 2, zz, 'tall_grass', {'half': 'upper'})

    # ── Modelos de cada estado ──
    mods = Modelos(jar)
    texturas = []
    idx_tex = {}

    def tex_id(clave):
        if clave not in idx_tex:
            idx_tex[clave] = len(texturas)
            texturas.append(clave)
        return idx_tex[clave]

    modelos = []
    sin_cuadros = set()
    for s in paleta:
        nombre, props = parse_estado(s)
        corto = sin_ns(nombre)
        m = {'n': s}
        if corto in ('air', 'cave_air', 'structure_void'):
            modelos.append({**m, 'aire': 1})
            continue
        if corto in ('water', 'lava'):
            nivel = int(props.get('level', '0'))
            m.update({'liquido': corto, 'nivel': nivel, 'l': LUZ.get(corto, 0), 'a': ATENUA.get(corto, 0)})
            m['t'] = tex_id('block/water_still#agua' if corto == 'water' else 'block/lava_still')
            modelos.append(m)
            continue
        cuadros, lleno = mods.hornear(nombre, props)
        cuadros += aproximar_entidad(corto, props)
        if not cuadros:
            sin_cuadros.add(corto)
        q = []
        for c in cuadros:
            q.append([ORDEN.index(c['dir']), ORDEN.index(c['cull']) if c['cull'] else -1,
                      *[round(v, 4) for p in c['p'] for v in p],
                      *[round(v, 3) for uv in c['uv'] for v in uv],
                      tex_id(c['textura']), 1 if c['sombra'] else 0])
        m['q'] = q
        if lleno:
            m['o'] = 1
        luz = LUZ.get(corto, 0) or (LUZ_SI_PRENDIDO.get(corto, 0) if props.get('lit') == 'true' else 0)
        if luz:
            m['l'] = luz
        if 'leaves' in corto or corto in ATENUA:
            m['a'] = 1
        alto = 0 if sin_choque(corto) else max([v for c in cuadros for p in c['p'] for v in [p[1]]] or [0])
        if mods.ultima_translucida:
            m['tr'] = 1
        m['h'] = round(min(1, alto), 4)
        if corto in CULTIVOS:
            m['cultivo'] = corto
            m['edad'] = int(props.get('age', '0'))
        modelos.append(m)

    # Secuencia de 8 texturas por cultivo (etapa por edad, como sus blockstates).
    cultivos = {}
    for nombre, edades in CULTIVOS.items():
        sec = []
        for e in range(8):
            edad = min(e, edades - 1)
            cuadros, _ = mods.hornear('minecraft:' + nombre, {'age': str(edad)})
            sec.append(tex_id(cuadros[0]['textura']) if cuadros else 0)
        cultivos[nombre] = sec

    # ── Marcas para el guion ──
    def caja_rel(c):
        return [c[0] - x0, c[1], c[2] - z0, c[3] - x0, c[4], c[5] - z0]

    salida_marcas = {
        'centro': caja_rel(piezas[0].caja), 'centroTipo': piezas[0].ubicacion.split('/')[-1],
        'piezas': [{'n': p.ubicacion.split('/')[-1], 'caja': caja_rel(p.caja), 'giro': p.giro,
                    'calle': p.elemento.get('projection') == 'terrain_matching'} for p in piezas],
        'aldeanos': [{'tipo': mk['tipo'], 'pos': [mk['pos'][0] - x0, mk['pos'][1], mk['pos'][2] - z0]} for mk in marcas],
        'bosque': {k: (v - x0 if k.startswith('x') else v - z0) for k, v in bosque.items()},
        'granja': {'n': granja_principal(piezas).ubicacion.split('/')[-1], 'caja': caja_rel(granja_principal(piezas).caja), 'giro': granja_principal(piezas).giro},
    }

    # ── Texturas: cada capa se copia de assets/minecraft/textures ──
    capas = sorted({capa.split('#')[0] for t in texturas for capa in t.split('|')})
    copiadas = []
    for nombre in capas:
        ruta = f'assets/minecraft/textures/{nombre}.png'
        if ruta not in mods.nombres:
            continue
        destino = os.path.join(DESTINO, nombre + '.png')
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        with open(destino, 'wb') as f:
            f.write(jar.read(ruta))
        copiadas.append(nombre)
    ruta_indice = os.path.join(DESTINO, 'indice.json')
    indice_json = json.load(open(ruta_indice)) if os.path.isfile(ruta_indice) else {'version': VERSION, 'texturas': []}
    indice_json['texturas'] = sorted(set(indice_json['texturas']) | set(copiadas))
    json.dump(indice_json, open(ruta_indice, 'w'), indent=1)

    # Celdas por tramos: [cuántas, id, cuántas, id, …] en el orden (y·D + z)·W + x.
    tramos = []
    previo, cuenta = celdas[0], 0
    for c in celdas:
        if c == previo:
            cuenta += 1
        else:
            tramos += [cuenta, previo]
            previo, cuenta = c, 1
    tramos += [cuenta, previo]

    salida = {'version': VERSION, 'semilla': semilla, 'mundo': {'W': W, 'H': H, 'D': D, 'G': G},
              'paleta': paleta, 'modelos': modelos, 'texturas': texturas, 'cultivos': cultivos,
              'celdas': tramos, 'marcas': salida_marcas}
    ruta = os.path.join(DESTINO, 'aldea.json')
    with open(ruta, 'w') as f:
        json.dump(salida, f, separators=(',', ':'))
    print(f'Aldea {semilla}: {len(piezas)} piezas, mundo {W}×{H}×{D}, {len(paleta)} estados, {len(texturas)} texturas, '
          f'{os.path.getsize(ruta) // 1024} KB')
    if sin_cuadros:
        print('Sin modelo (no se dibujan):', ', '.join(sorted(sin_cuadros)))


def granja_principal(piezas):
    """La granja de la escena: la grande si hay, si no la primera chica."""
    for nombre in ('plains_large_farm_1', 'plains_small_farm_1'):
        for p in piezas:
            if p.ubicacion.endswith(nombre):
                return p
    return piezas[0]


def marcas_bosque(piezas, x0, z0, x1, z1):
    """Bosque de donde sale el creeper: al oeste de la granja de la escena, dejando un llano de ~23
    bloques entre el bosque y la granja (ahí se para Alex y camina el creeper; sale a 24 bloques de
    Alex, que está a 3.5 de la granja, y se para a 15)."""
    g = granja_principal(piezas).caja
    zc = (g[2] + g[5]) // 2
    return {'x0': x0 + 2, 'x1': g[0] - 24, 'z0': zc - 20, 'z1': zc + 20, 'zc': zc}


def aproximar_entidad(corto, props):
    """Bloques que el juego dibuja con un renderer de entidad (cofres, camas, la campana): una caja
    sencilla con texturas de bloque para que no quede un hueco."""
    def caja(f, t, tex, arriba=None):
        from mc_modelos import esquinas, uv_por_omision
        r = []
        for d in ORDEN:
            pos = [tuple(c / 16 for c in p) for p in esquinas(d, f, t)]
            u0, v0, u1, v1 = uv_por_omision(d, f, t)
            r.append({'dir': d, 'cull': None, 'p': pos, 'uv': [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                      'textura': (arriba if d == 'up' and arriba else tex), 'sombra': True})
        return r
    if corto in ('chest', 'trapped_chest'):
        return caja([1, 0, 1], [15, 14, 15], 'block/oak_planks')
    if corto.endswith('_bed'):
        color = corto[:-4]
        return caja([0, 3, 0], [16, 9, 16], f'block/{color}_wool', 'block/white_wool' if props.get('part') == 'head' else None) + \
            caja([0, 0, 0], [3, 3, 3], 'block/oak_planks') + caja([13, 0, 13], [16, 3, 16], 'block/oak_planks')
    if corto == 'bell':
        return caja([5, 6, 5], [11, 13, 11], 'block/gold_block')
    return []


if __name__ == '__main__':
    main()
