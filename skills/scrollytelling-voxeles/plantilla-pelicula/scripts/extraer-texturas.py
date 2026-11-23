"""
Copia del cliente de Minecraft las texturas que usa la animación:

    python3 scripts/extraer-texturas.py          # versión 26.3 (la que ya está en .cache)
    python3 scripts/extraer-texturas.py 26.4     # otra versión: la baja de Mojang

Queda así:
    public/mc/<nombre>.png   cada textura (bloques, entidades, ítems, partículas, cielo)
    public/mc/indice.json    versión y lista de lo que se copió

El client.jar (unos 30 MB) se guarda en .cache/<versión>/ y se verifica con el sha1 que publica Mojang.
Si otro proyecto hermano (~/Documents/GitHub/*/.cache/<versión>/) ya lo tiene, usa ese y no baja nada.

Para agregar texturas: súmalas a QUIERO con su ruta dentro de assets/minecraft/textures/ (si cambió
de lugar entre versiones, pon las rutas posibles) y vuelve a correr el script.

Las texturas son de Mojang: solo para sitios de fans de Minecraft. No van en git (public/mc/ y .cache/
están en .gitignore) y la página lleva el aviso de proyecto de fans en el pie.
"""
import glob
import hashlib
import json
import os
import shutil
import sys
import urllib.request
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, 'public', 'mc')
CACHE = os.path.join(RAIZ, '.cache')
MANIFIESTO = 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'

# nombre que usa la página -> rutas posibles dentro de assets/minecraft/textures/
QUIERO = {n: [n] for n in [
    # Bloques de la aldea
    'block/grass_block_top', 'block/grass_block_side', 'block/grass_block_side_overlay', 'block/dirt',
    'block/dirt_path_top', 'block/dirt_path_side', 'block/stone', 'block/cobblestone', 'block/mossy_cobblestone',
    'block/oak_log', 'block/oak_log_top', 'block/stripped_oak_log', 'block/oak_leaves', 'block/oak_planks',
    'block/spruce_planks', 'block/glass', 'block/farmland', 'block/farmland_moist', 'block/water_still',
    'block/short_grass', 'block/poppy', 'block/dandelion', 'block/azure_bluet', 'block/oxeye_daisy',
    'block/cornflower', 'block/hay_block_side', 'block/hay_block_top', 'block/composter_side',
    'block/composter_top', 'block/composter_compost', 'block/crafting_table_front', 'block/crafting_table_side',
    'block/crafting_table_top', 'block/barrel_side', 'block/barrel_top', 'block/smooth_stone', 'block/gravel',
    'block/white_terracotta', 'block/oak_door_top', 'block/oak_door_bottom', 'block/torch',
    # Entidades
    'entity/player/wide/steve', 'entity/player/slim/alex', 'entity/villager/villager',
    'entity/villager/type/plains', 'entity/villager/profession/farmer', 'entity/villager/profession/librarian',
    'entity/villager/profession/armorer', 'entity/villager/profession/fletcher', 'entity/creeper/creeper',
    'entity/chicken/chicken_temperate', 'entity/experience/experience_orb',
    # Ítems
    'item/arrow', 'item/bow', 'item/bow_pulling_0', 'item/bow_pulling_1', 'item/bow_pulling_2', 'item/iron_hoe',
    'item/wheat_seeds', 'item/wheat', 'item/gunpowder', 'item/bread',
    # Partículas, sombra y cielo
    'particle/critical_hit', 'particle/glint', 'particle/damage', 'misc/shadow', 'environment/clouds',
]}
QUIERO.update({f'block/wheat_stage{i}': [f'block/wheat_stage{i}'] for i in range(8)})
QUIERO.update({f'particle/generic_{i}': [f'particle/generic_{i}'] for i in range(8)})
QUIERO['environment/sun'] = ['environment/celestial/sun', 'environment/sun']


def leer_json(url):
    with urllib.request.urlopen(url) as r:
        return json.load(r)


def sha1_de(ruta):
    h = hashlib.sha1()
    with open(ruta, 'rb') as f:
        for bloque in iter(lambda: f.read(1 << 20), b''):
            h.update(bloque)
    return h.hexdigest()


def conseguir_jar(version):
    """El client.jar de la versión: de .cache, de la de un proyecto hermano o bajado de Mojang."""
    candidatos = [os.path.join(CACHE, version, 'client.jar')]
    candidatos += sorted(glob.glob(os.path.join(os.path.dirname(RAIZ), '*', '.cache', version, 'client.jar')))
    for ruta in candidatos:
        if os.path.isfile(ruta):
            return ruta
    manifiesto = leer_json(MANIFIESTO)
    entrada = next((v for v in manifiesto['versions'] if v['id'] == version), None)
    if not entrada:
        sys.exit(f'Mojang no tiene la versión {version}')
    cliente = leer_json(entrada['url'])['downloads']['client']
    ruta = os.path.join(CACHE, version, 'client.jar')
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    print(f'Bajando {cliente["url"]}')
    urllib.request.urlretrieve(cliente['url'], ruta + '.parcial')
    if sha1_de(ruta + '.parcial') != cliente['sha1']:
        os.remove(ruta + '.parcial')
        sys.exit('El sha1 del client.jar no coincide con el que publica Mojang')
    os.replace(ruta + '.parcial', ruta)
    return ruta


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else '26.3'
    jar = conseguir_jar(version)
    shutil.rmtree(DESTINO, ignore_errors=True)
    hechos = []
    with zipfile.ZipFile(jar) as z:
        hay = set(z.namelist())
        for nombre, rutas in QUIERO.items():
            ruta = next((f'assets/minecraft/textures/{r}.png' for r in rutas if f'assets/minecraft/textures/{r}.png' in hay), None)
            if not ruta:
                continue
            destino = os.path.join(DESTINO, nombre + '.png')
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            with z.open(ruta) as f, open(destino, 'wb') as out:
                out.write(f.read())
            hechos.append(nombre)
    with open(os.path.join(DESTINO, 'indice.json'), 'w') as f:
        json.dump({'version': version, 'texturas': hechos}, f, indent=1)
    faltan = [n for n in QUIERO if n not in hechos]
    print(f'{version}: {len(hechos)} texturas en public/mc/')
    if faltan:
        print('No vienen en esta versión:', ', '.join(faltan))


if __name__ == '__main__':
    main()
