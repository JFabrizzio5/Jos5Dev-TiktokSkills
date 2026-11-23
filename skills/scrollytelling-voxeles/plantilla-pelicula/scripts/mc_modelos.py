"""
Hornea el modelo de cada estado de bloque como en el juego: blockstates/<bloque>.json (variantes o
multipart) → models/block/*.json (padres, texturas, elementos con caras, UV y giros) → cuadros en
coordenadas del bloque (0..1) con su UV en texeles (0..16), la textura, la cara contra la que se
descartan (cullface), su dirección para el sombreado y su tinte.

Convenciones del juego: x = este, y = arriba, z = sur (las mismas de three.js). El giro del
blockstate es v' = Ry(−y)·Rx(−x)·v alrededor del centro (BlockModelRotation).
"""
import json
import math
import struct
import zlib

DIRS = {'down': (0, -1, 0), 'up': (0, 1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0), 'east': (1, 0, 0)}
ORDEN = ['down', 'up', 'north', 'south', 'west', 'east']

PASTO, HOJAS, AGUA = 'pasto', 'hojas', 'agua'
TINTES = {
    PASTO: {'grass_block', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'potted_fern', 'sugar_cane', 'bush'},
    HOJAS: {'oak_leaves', 'jungle_leaves', 'acacia_leaves', 'dark_oak_leaves', 'mangrove_leaves', 'vine'},
    AGUA: {'water', 'water_cauldron'},
}
LUZ = {'torch': 14, 'wall_torch': 14, 'lantern': 15, 'soul_lantern': 10, 'glowstone': 15, 'lava': 15, 'fire': 15,
       'campfire': 15, 'jack_o_lantern': 15, 'sea_lantern': 15, 'end_rod': 14, 'brewing_stand': 1}
LUZ_SI_PRENDIDO = {'furnace': 13, 'smoker': 13, 'blast_furnace': 13, 'redstone_lamp': 15}
ATENUA = {'water': 1, 'lava': 1, 'cobweb': 1}
SIN_CHOQUE = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy',
              'cornflower', 'blue_orchid', 'allium', 'lily_of_the_valley', 'torch', 'wall_torch', 'wheat', 'carrots',
              'potatoes', 'beetroots', 'rail', 'vine', 'sugar_cane', 'water', 'lava', 'air', 'cobweb', 'bush'}
SIN_CHOQUE_FIN = ('_pressure_plate', '_sign', '_banner', '_button', '_sapling', '_tulip', '_mushroom')


def sin_choque(corto):
    return corto in SIN_CHOQUE or corto.endswith(SIN_CHOQUE_FIN)


# Valores por omisión de las propiedades (estado por defecto del juego) para cuando un estado viene sin ellas.
DEFECTOS = {'axis': 'y', 'snowy': 'false', 'facing': 'north', 'half': 'bottom', 'age': '0', 'type': 'bottom',
            'shape': 'straight', 'waterlogged': 'false', 'lit': 'false', 'open': 'false', 'powered': 'false',
            'hinge': 'left', 'moisture': '0', 'level': '0', 'part': 'foot', 'occupied': 'false', 'attachment': 'floor',
            'distance': '7', 'persistent': 'false', 'face': 'wall', 'in_wall': 'false', 'hanging': 'false'}
DEFECTOS_MULTIPART = {'north': 'false', 'east': 'false', 'south': 'false', 'west': 'false', 'up': 'false'}
CULTIVOS = {'wheat': 8, 'carrots': 8, 'potatoes': 8, 'beetroots': 4}


def sin_ns(s):
    return s.split(':', 1)[1] if ':' in s else s


# ── Giros ──

def rot_y(v, grados):
    t = math.radians(grados)
    x, y, z = v
    return (x * math.cos(t) + z * math.sin(t), y, -x * math.sin(t) + z * math.cos(t))


def rot_x(v, grados):
    t = math.radians(grados)
    x, y, z = v
    return (x, y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t))


def rot_z(v, grados):
    t = math.radians(grados)
    x, y, z = v
    return (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t), z)


def girar_bloque(p, rx, ry):
    """Giro del blockstate alrededor del centro del bloque (en unidades de 0..1)."""
    v = (p[0] - 0.5, p[1] - 0.5, p[2] - 0.5)
    if rx:
        v = rot_x(v, -rx)
    if ry:
        v = rot_y(v, -ry)
    return (v[0] + 0.5, v[1] + 0.5, v[2] + 0.5)


def dir_cercana(v):
    mejor, d = None, -2
    for n in ORDEN:
        a = DIRS[n]
        prod = a[0] * v[0] + a[1] * v[1] + a[2] * v[2]
        if prod > d:
            mejor, d = n, prod
    return mejor


def girar_dir(nombre, rx, ry):
    if nombre is None:
        return None
    v = DIRS[nombre]
    if rx:
        v = rot_x(v, -rx)
    if ry:
        v = rot_y(v, -ry)
    return dir_cercana(v)


# ── Caras de un elemento ──

def esquinas(d, f, t):
    """Esquinas de la cara `d` de la caja f..t en orden arriba-izq, abajo-izq, abajo-der, arriba-der
    (como se ve la textura desde afuera)."""
    x0, y0, z0 = f
    x1, y1, z1 = t
    return {
        'north': [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)],
        'south': [(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)],
        'west': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
        'east': [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)],
        'up': [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)],
        'down': [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)],
    }[d]


def uv_por_omision(d, f, t):
    """UV de una cara sin "uv" (BlockElement.uvsByFace), en texeles."""
    if d == 'down':
        return [f[0], 16 - t[2], t[0], 16 - f[2]]
    if d == 'up':
        return [f[0], f[2], t[0], t[2]]
    if d == 'north':
        return [16 - t[0], 16 - t[1], 16 - f[0], 16 - f[1]]
    if d == 'south':
        return [f[0], 16 - t[1], t[0], 16 - f[1]]
    if d == 'west':
        return [f[2], 16 - t[1], t[2], 16 - f[1]]
    return [16 - t[2], 16 - t[1], 16 - f[2], 16 - f[1]]


def uv_fijo_al_mundo(d, p):
    """UV según la posición (uvlock): la textura no gira con el modelo."""
    x, y, z = (c * 16 for c in p)
    return {
        'up': (x, z), 'down': (x, 16 - z), 'north': (16 - x, 16 - y),
        'south': (x, 16 - y), 'west': (z, 16 - y), 'east': (16 - z, 16 - y),
    }[d]


# ── Transparencia de texturas (para saber si un cubo tapa a sus vecinos) ──

def png_tiene_huecos(datos):
    """True si algún píxel del PNG tiene alfa < 255."""
    i = 8
    ancho = alto = tipo = prof = 0
    idat = b''
    trns = None
    while i < len(datos):
        n = struct.unpack('>I', datos[i:i + 4])[0]
        t = datos[i + 4:i + 8]
        c = datos[i + 8:i + 8 + n]
        i += 12 + n
        if t == b'IHDR':
            ancho, alto, prof, tipo = struct.unpack('>IIBB', c[:10])
        elif t == b'tRNS':
            trns = c
        elif t == b'IDAT':
            idat += c
    if tipo == 3:
        return bool(trns) and any(a < 255 for a in trns)
    if tipo not in (4, 6):
        return False
    bpp = (2 if tipo == 4 else 4) * (prof // 8)
    crudo = zlib.decompress(idat)
    fila_bytes = ancho * bpp
    prev = bytearray(fila_bytes)
    for y in range(alto):
        f = crudo[y * (fila_bytes + 1)]
        linea = bytearray(crudo[y * (fila_bytes + 1) + 1:(y + 1) * (fila_bytes + 1)])
        for x in range(fila_bytes):
            a = linea[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                linea[x] = (linea[x] + a) & 255
            elif f == 2:
                linea[x] = (linea[x] + b) & 255
            elif f == 3:
                linea[x] = (linea[x] + (a + b) // 2) & 255
            elif f == 4:
                pp = a + b - c
                pa, pb, pc = abs(pp - a), abs(pp - b), abs(pp - c)
                linea[x] = (linea[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        for x in range(ancho):
            if linea[x * bpp + bpp - (prof // 8)] < 255:
                return True
        prev = linea
    return False


class Modelos:
    def __init__(self, z):
        self.z = z
        self.nombres = set(z.namelist())
        self.cache_modelos = {}
        self.cache_huecos = {}

    def json(self, ruta):
        return json.loads(self.z.read(ruta))

    def tiene_huecos(self, tex):
        if tex not in self.cache_huecos:
            ruta = f'assets/minecraft/textures/{tex}.png'
            self.cache_huecos[tex] = png_tiene_huecos(self.z.read(ruta)) if ruta in self.nombres else False
        return self.cache_huecos[tex]

    def modelo(self, ref):
        """Modelo con sus padres resueltos: texturas mezcladas y elementos del más cercano que los defina."""
        ref = sin_ns(ref)
        if ref in self.cache_modelos:
            return self.cache_modelos[ref]
        ruta = f'assets/minecraft/models/{ref}.json'
        if ruta not in self.nombres:
            r = {'texturas': {}, 'elementos': None}
        else:
            d = self.json(ruta)
            padre = self.modelo(d['parent']) if 'parent' in d and not d['parent'].startswith('builtin/') else {'texturas': {}, 'elementos': None}
            r = {'texturas': {**padre['texturas'], **d.get('textures', {})},
                 'elementos': d['elements'] if 'elements' in d else padre['elementos']}
        self.cache_modelos[ref] = r
        return r

    @staticmethod
    def resolver(texturas, valor, vueltas=0):
        """'#side' → 'block/oak_log'. Desde la 26.x una textura puede ser {sprite, force_translucent}."""
        while vueltas < 10:
            if isinstance(valor, dict):
                valor = valor.get('sprite')
            if isinstance(valor, str) and valor.startswith('#'):
                valor = texturas.get(valor[1:])
                vueltas += 1
                continue
            break
        return sin_ns(valor) if isinstance(valor, str) else None

    @staticmethod
    def translucida(texturas, valor, vueltas=0):
        while vueltas < 10:
            if isinstance(valor, dict):
                return bool(valor.get('force_translucent'))
            if isinstance(valor, str) and valor.startswith('#'):
                valor = texturas.get(valor[1:])
                vueltas += 1
                continue
            return False
        return False

    def partes(self, nombre, props):
        """Lista de {model, x, y, uvlock} que aplican a este estado."""
        ruta = f'assets/minecraft/blockstates/{sin_ns(nombre)}.json'
        if ruta not in self.nombres:
            return []
        bs = self.json(ruta)

        def toma(v):
            return v[0] if isinstance(v, list) else v

        if 'variants' in bs:
            # Las propiedades que faltan (estados que salen de un procesador, p. ej. 'minecraft:carrots')
            # toman el valor por omisión del juego.
            completas = {**DEFECTOS, **props}
            for clave, v in bs['variants'].items():
                cond = dict(p.split('=', 1) for p in clave.split(',') if p)
                if all(completas.get(k) == val for k, val in cond.items()):
                    return [toma(v)]
            primera = next(iter(bs['variants'].values()), None)
            return [toma(primera)] if primera else []
        res = []
        for parte in bs.get('multipart', []):
            if 'when' not in parte or self.cumple(parte['when'], props):
                ap = parte['apply']
                res.append(toma(ap))
        return res

    def cumple(self, cond, props):
        if 'OR' in cond:
            return any(self.cumple(c, props) for c in cond['OR'])
        if 'AND' in cond:
            return all(self.cumple(c, props) for c in cond['AND'])
        completas = {**DEFECTOS_MULTIPART, **props}
        return all(completas.get(k) in str(v).split('|') for k, v in cond.items())

    def hornear(self, nombre, props):
        corto = sin_ns(nombre)
        tinte = next((t for t, s in TINTES.items() if corto in s), None)
        cuadros = []
        cubo_lleno = False
        self.ultima_translucida = 'stained_glass' in corto or corto in ('ice', 'slime_block', 'honey_block')
        for parte in self.partes(nombre, props):
            m = self.modelo(parte['model'])
            rx, ry = parte.get('x', 0), parte.get('y', 0)
            uvlock = parte.get('uvlock', False) and (rx or ry)
            for el in m['elementos'] or []:
                f = el['from']
                t = el['to']
                giro = el.get('rotation')
                lleno = f == [0, 0, 0] and t == [16, 16, 16] and not giro and len(el.get('faces', {})) == 6
                texs_el = []
                for d, cara in el.get('faces', {}).items():
                    tex = self.resolver(m['texturas'], cara.get('texture'))
                    if not tex:
                        continue
                    if self.translucida(m['texturas'], cara.get('texture')):
                        self.ultima_translucida = True
                    texs_el.append(tex)
                    pos = [tuple(c / 16 for c in p) for p in esquinas(d, f, t)]
                    u0, v0, u1, v1 = cara.get('uv') or uv_por_omision(d, f, t)
                    uvs = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
                    k = (cara.get('rotation', 0) // 90) % 4
                    uvs = [uvs[(i + k) % 4] for i in range(4)]
                    normal = DIRS[d]
                    if giro:
                        o = [c / 16 for c in giro['origin']]
                        ang = giro['angle']
                        eje = giro['axis']
                        escala = 1 / math.cos(math.radians(ang)) if giro.get('rescale') else 1
                        rot = {'x': rot_x, 'y': rot_y, 'z': rot_z}[eje]
                        nuevas = []
                        for p in pos:
                            v = rot((p[0] - o[0], p[1] - o[1], p[2] - o[2]), ang)
                            v = tuple(c * (escala if ax != eje else 1) for c, ax in zip(v, 'xyz'))
                            nuevas.append((v[0] + o[0], v[1] + o[1], v[2] + o[2]))
                        pos = nuevas
                        normal = rot(normal, ang)
                    pos = [girar_bloque(p, rx, ry) for p in pos]
                    if rx:
                        normal = rot_x(normal, -rx)
                    if ry:
                        normal = rot_y(normal, -ry)
                    dfinal = dir_cercana(normal)
                    if uvlock:
                        uvs = [uv_fijo_al_mundo(dfinal, p) for p in pos]
                    cuadros.append({
                        'dir': dfinal, 'cull': girar_dir(cara.get('cullface'), rx, ry),
                        'p': pos, 'uv': uvs, 'tex': tex,
                        'tinte': tinte if cara.get('tintindex', -1) >= 0 else None,
                        'sombra': el.get('shade', True),
                    })
                if lleno and not any(self.tiene_huecos(x) for x in texs_el):
                    cubo_lleno = True
        cuadros = self.fusionar_capas(cuadros)
        return cuadros, cubo_lleno

    @staticmethod
    def fusionar_capas(cuadros):
        """Dos caras en el mismo lugar (el pasto: tierra + capa verde encima) → una sola con las texturas
        encimadas: así no pelean en profundidad."""
        llave = lambda c: tuple(round(v, 4) for p in c['p'] for v in p)
        vistos = {}
        salida = []
        for c in cuadros:
            k = llave(c)
            capa = c['tex'] + (('#' + c['tinte']) if c['tinte'] else '')
            if k in vistos:
                base = vistos[k]
                base['capas'].append(capa)
                continue
            c = {**c, 'capas': [capa]}
            vistos[k] = c
            salida.append(c)
        for c in salida:
            c['textura'] = '|'.join(c['capas'])
        return salida
