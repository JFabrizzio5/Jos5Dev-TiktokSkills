"""
Ensamble de una aldea de planicie como lo hace el juego (JigsawPlacement), con las piezas oficiales
del client.jar: el centro (pozo o punto de reunión) se pone primero; cada bloque de unión ("jigsaw")
de una pieza pide al azar una pieza de su grupo (calles, casas, granjas, decoración) que tenga una
unión compatible y quepa sin chocar con lo ya puesto. Profundidad máxima 6 y a no más de 80 bloques
del centro, como village_plains.json.

Simplificaciones (el terreno de la escena es plano):
  - las piezas "rigid" y "terrain_matching" se ponen con su capa 0 en el piso;
  - la decoración (faroles, árboles, flores, pacas) va sobre las uniones verticales de las calles;
  - las uniones a aldeanos, gatos y gólem no ponen entidades: quedan como marcas.
"""
import json
import random
from collections import deque

from mc_nbt import leer_nbt

HORIZONTALES = ['north', 'east', 'south', 'west']
VEC = {'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0), 'east': (1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
OPUESTO = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}


def sin_ns(s):
    return s.split(':', 1)[1] if ':' in s else s


def estado_str(nombre, props):
    nombre = nombre if ':' in nombre else 'minecraft:' + nombre
    if not props:
        return nombre
    return nombre + '[' + ','.join(f'{k}={props[k]}' for k in sorted(props)) + ']'


def parse_estado(s):
    if '[' not in s:
        return (s if ':' in s else 'minecraft:' + s), {}
    nombre, resto = s.split('[', 1)
    props = dict(p.split('=', 1) for p in resto.rstrip(']').split(',') if p)
    return (nombre if ':' in nombre else 'minecraft:' + nombre), props


# ── Giros (cuartos de vuelta en sentido horario visto desde arriba) ──

def girar_xz(x, z, r):
    r %= 4
    if r == 1:
        return -z, x
    if r == 2:
        return -x, -z
    if r == 3:
        return z, -x
    return x, z


def girar_dir(d, r):
    if d not in HORIZONTALES:
        return d
    return HORIZONTALES[(HORIZONTALES.index(d) + r) % 4]


def girar_estado(nombre, props, r):
    if r % 4 == 0 or not props:
        return props
    p = dict(props)
    if 'facing' in p:
        p['facing'] = girar_dir(p['facing'], r)
    if 'axis' in p and r % 2 == 1 and p['axis'] in ('x', 'z'):
        p['axis'] = 'z' if p['axis'] == 'x' else 'x'
    if 'rotation' in p:
        p['rotation'] = str((int(p['rotation']) + 4 * r) % 16)
    if 'orientation' in p:
        a, b = p['orientation'].split('_')
        p['orientation'] = girar_dir(a, r) + '_' + girar_dir(b, r)
    if all(k in props for k in HORIZONTALES):
        for k in HORIZONTALES:
            p[girar_dir(k, r)] = props[k]
    return p


# ── Plantillas, grupos y procesadores ──

class Datos:
    def __init__(self, z):
        self.z = z
        self.plantillas = {}
        self.grupos = {}
        self.procesadores = {}

    def json(self, ruta):
        return json.loads(self.z.read(ruta))

    def plantilla(self, loc):
        if loc in self.plantillas:
            return self.plantillas[loc]
        e = leer_nbt(self.z.read(f'data/minecraft/structure/{sin_ns(loc)}.nbt'))
        paleta = e['palette'] if 'palette' in e else e['palettes'][0]
        bloques, uniones = [], []
        for b in e['blocks']:
            pe = paleta[b['state']]
            nombre = pe.get('id') or pe.get('Name')
            props = pe.get('properties') or pe.get('Properties') or {}
            if nombre == 'minecraft:jigsaw':
                nb = b['nbt']
                frente, arriba = props['orientation'].split('_')
                uniones.append({'pos': tuple(b['pos']), 'frente': frente, 'arriba': arriba, 'nombre': nb['name'],
                                'meta': nb['target'], 'grupo': nb['pool'], 'final': nb['final_state']})
                fn, fp = parse_estado(nb['final_state'])
                bloques.append((tuple(b['pos']), fn, fp))
                continue
            bloques.append((tuple(b['pos']), nombre, props))
        t = {'tam': tuple(e['size']), 'bloques': bloques, 'uniones': uniones}
        self.plantillas[loc] = t
        return t

    def grupo(self, nombre):
        if nombre in self.grupos:
            return self.grupos[nombre]
        if sin_ns(nombre) == 'empty':
            g = {'elementos': [], 'respaldo': None}
        else:
            try:
                d = self.json(f'data/minecraft/worldgen/template_pool/{sin_ns(nombre)}.json')
                g = {'elementos': [(e['weight'], e['element']) for e in d['elements']], 'respaldo': d.get('fallback')}
            except KeyError:
                g = {'elementos': [], 'respaldo': None}
        self.grupos[nombre] = g
        return g

    def lista_procesadores(self, p):
        if isinstance(p, dict):
            return p.get('processors', [])
        if p in self.procesadores:
            return self.procesadores[p]
        d = self.json(f'data/minecraft/worldgen/processor_list/{sin_ns(p)}.json')
        self.procesadores[p] = d.get('processors', [])
        return self.procesadores[p]


def aplicar_procesadores(lista, nombre, props, rnd):
    """Reglas de tipo 'rule' con block_match, random_block_match y blockstate_match (el terreno es plano: la
    condición del lugar solo puede ser always_true o un bloque que no está, como agua)."""
    for proc in lista:
        if proc.get('processor_type') != 'minecraft:rule':
            continue
        for regla in proc['rules']:
            ent = regla['input_predicate']
            t = ent['predicate_type']
            ok = False
            if t == 'minecraft:block_match':
                ok = ent['block'] == nombre
            elif t == 'minecraft:random_block_match':
                ok = ent['block'] == nombre and rnd.random() < ent['probability']
            elif t == 'minecraft:blockstate_match':
                n, p = parse_estado(ent['block_state']['Name'] if isinstance(ent.get('block_state'), dict) else ent['block_state'])
                ok = n == nombre
            elif t == 'minecraft:always_true':
                ok = True
            lugar = regla.get('location_predicate', {}).get('predicate_type', 'minecraft:always_true')
            if not ok or lugar != 'minecraft:always_true':
                continue
            salida = regla['output_state']
            if isinstance(salida, dict):
                return salida['Name'], salida.get('Properties', {})
            n, p = parse_estado(salida)
            return n, p
    return nombre, props


# ── Ensamble ──

class Pieza:
    def __init__(self, elemento, plantilla, origen, giro, profundidad, ampliar=0):
        self.elemento = elemento
        self.plantilla = plantilla
        self.origen = origen
        self.giro = giro
        self.profundidad = profundidad
        # Lo que se puso dentro de la caja de esta pieza (casas y faroles dentro de una calle).
        self.dentro = []
        sx, sy, sz = plantilla['tam']
        xs, zs = [], []
        for cx in (0, sx - 1):
            for cz in (0, sz - 1):
                rx, rz = girar_xz(cx, cz, giro)
                xs.append(rx)
                zs.append(rz)
        ox, oy, oz = origen
        self.caja = (ox + min(xs), oy, oz + min(zs), ox + max(xs), oy + sy - 1 + ampliar, oz + max(zs))

    @property
    def ubicacion(self):
        return self.elemento.get('location', '')

    def uniones(self):
        ox, oy, oz = self.origen
        for u in self.plantilla['uniones']:
            x, y, z = u['pos']
            rx, rz = girar_xz(x, z, self.giro)
            yield {**u, 'mundo': (ox + rx, oy + y, oz + rz), 'frente': girar_dir(u['frente'], self.giro)}


def choca(a, b):
    return not (a[3] < b[0] or b[3] < a[0] or a[4] < b[1] or b[4] < a[1] or a[5] < b[2] or b[5] < a[2])


def adentro(a, b):
    """La caja a cabe completa en la caja b."""
    return b[0] <= a[0] and a[3] <= b[3] and b[1] <= a[1] and a[4] <= b[4] and b[2] <= a[2] and a[5] <= b[5]


def punto_en(p, c):
    return c[0] <= p[0] <= c[3] and c[1] <= p[1] <= c[4] and c[2] <= p[2] <= c[5]


def elegir(rnd, elementos):
    """Lista de elementos repetidos por su peso y barajada (como StructureTemplatePool.getShuffledTemplates)."""
    lista = [el for peso, el in elementos for _ in range(peso)]
    rnd.shuffle(lista)
    return lista


# "use_expansion_hack" de village_plains: las calles (terrain_matching) se ponen con la caja estirada hacia
# arriba; así caben adentro los faroles y las casas que se cuelgan de ellas.
AMPLIAR_CALLES = 12


def ensamblar(datos, semilla, piso, profundidad_max=6, distancia_max=80):
    """Devuelve (piezas, rasgos, marcas). Reglas de espacio de JigsawPlacement: si el punto de unión cae
    dentro de la caja del padre, el hijo tiene que caber en esa caja (sin chocar con sus hermanos de adentro);
    si cae afuera, tiene que caber en el espacio libre común (sin chocar con ninguna otra pieza de afuera)."""
    rnd = random.Random(semilla)
    inicio = datos.grupo('minecraft:village/plains/town_centers')
    # Sin las aldeas zombi (peso 1 cada una): queremos la aldea viva.
    centros = [(p, e) for p, e in inicio['elementos'] if 'zombie' not in e.get('location', '')]
    el = elegir(rnd, centros)[0]
    giro = rnd.randrange(4)
    t = datos.plantilla(el['location'])
    p0 = Pieza(el, t, (0, piso, 0), giro, 0)
    cx = (p0.caja[0] + p0.caja[3]) // 2
    cz = (p0.caja[2] + p0.caja[5]) // 2
    p0 = Pieza(el, t, (-cx, piso, -cz), giro, 0)
    limite = (-distancia_max, piso - 16, -distancia_max, distancia_max, piso + 64, distancia_max)
    piezas = [p0]
    afuera = [p0.caja]
    rasgos, marcas = [], []
    cola = deque([p0])
    while cola:
        padre = cola.popleft()
        uniones = list(padre.uniones())
        rnd.shuffle(uniones)
        for u in uniones:
            grupo_n = u['grupo']
            destino = tuple(a + b for a, b in zip(u['mundo'], VEC[u['frente']]))
            if u['frente'] in ('up', 'down') and ('villagers' in grupo_n or 'cats' in grupo_n or 'iron_golem' in grupo_n):
                marcas.append({'tipo': sin_ns(grupo_n).split('/')[-1], 'pos': destino})
                continue
            en_padre = punto_en(destino, padre.caja)
            g = datos.grupo(grupo_n)
            candidatos = []
            if padre.profundidad < profundidad_max:
                candidatos += elegir(rnd, g['elementos'])
            if g['respaldo']:
                candidatos += elegir(rnd, datos.grupo(g['respaldo'])['elementos'])
            for e in candidatos:
                tipo = e['element_type']
                if tipo == 'minecraft:empty_pool_element':
                    break
                if tipo == 'minecraft:feature_pool_element':
                    rasgos.append({'rasgo': sin_ns(e['feature']), 'pos': destino})
                    break
                if 'location' not in e or 'zombie' in e['location']:
                    continue
                th = datos.plantilla(e['location'])
                calle = e.get('projection') == 'terrain_matching'
                puesto = False
                for r in rnd.sample(range(4), 4):
                    ks = [k for k in th['uniones'] if girar_dir(k['frente'], r) == OPUESTO[u['frente']] and k['nombre'] == u['meta']]
                    rnd.shuffle(ks)
                    for k in ks:
                        kx, kz = girar_xz(k['pos'][0], k['pos'][2], r)
                        if u['frente'] in ('up', 'down'):
                            o = (destino[0] - kx, destino[1] - k['pos'][1], destino[2] - kz)
                        else:
                            # Terreno plano: toda pieza unida de lado lleva su capa 0 en el piso.
                            o = (destino[0] - kx, piso, destino[2] - kz)
                        hijo = Pieza(e, th, o, r, padre.profundidad + 1, AMPLIAR_CALLES if calle else 0)
                        c = hijo.caja
                        if en_padre:
                            if not adentro(c, padre.caja) or any(choca(c, d) for d in padre.dentro):
                                continue
                        else:
                            if not adentro(c, limite) or any(choca(c, d) for d in afuera):
                                continue
                        (padre.dentro if en_padre else afuera).append(c)
                        piezas.append(hijo)
                        if hijo.profundidad <= profundidad_max:
                            cola.append(hijo)
                        puesto = True
                        break
                    if puesto:
                        break
                if puesto:
                    break
    return piezas, rasgos, marcas


def colocar(datos, piezas, poner, semilla):
    """Pone los bloques de cada pieza con su giro y sus procesadores. `poner(x, y, z, nombre, props)`.
    Como en las piezas "legacy" del juego, el aire y el vacío de estructura no se ponen."""
    for i, p in enumerate(piezas):
        procs = datos.lista_procesadores(p.elemento.get('processors', {'processors': []}))
        ox, oy, oz = p.origen
        for (x, y, z), nombre, props in p.plantilla['bloques']:
            if nombre in ('minecraft:air', 'minecraft:structure_void'):
                continue
            rnd = random.Random(hash((semilla, i, x, y, z)) & 0xffffffff)
            nombre, props = aplicar_procesadores(procs, nombre, props, rnd)
            rx, rz = girar_xz(x, z, p.giro)
            poner(ox + rx, oy + y, oz + rz, nombre, girar_estado(nombre, props, p.giro))
