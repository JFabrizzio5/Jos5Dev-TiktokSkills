# Estructuras y bloques del juego (modo película)

Para que una aldea "se vea como la del juego" no basta con texturas reales: hay que usar las **piezas
oficiales** y los **modelos de bloque** oficiales. Las dos cosas vienen en el client.jar y las arma
`scripts/generar-aldea.py` (con `mc_nbt.py`, `mc_aldea.py` y `mc_modelos.py`) en `public/mc/aldea.json`.

```bash
npm run texturas                            # texturas + aldea con la semilla por omisión (10)
python3 scripts/generar-aldea.py 7          # otra aldea
```

## Piezas y ensamble (mc_aldea.py)

- Piezas: `data/minecraft/structure/village/plains/**.nbt` (gzip + NBT). Desde la 26.x la paleta usa
  `id` y `properties` (antes `Name` y `Properties`).
- Reglas: `data/minecraft/worldgen/structure/village_plains.json` (profundidad 6, 80 bloques del centro,
  grupo inicial `town_centers`) y `worldgen/template_pool/village/plains/*.json` (calles, casas,
  decoración, terminadores, con pesos y respaldo).
- Cada pieza trae bloques "jigsaw" con `name`, `target`, `pool` y `final_state`. El ensamble del juego
  (JigsawPlacement): por cada unión de una pieza ya puesta, baraja su grupo por peso, prueba giros y
  uniones compatibles (frente opuesto y `name` = `target`) y pone la primera que quepa.
- **Dónde tiene que caber** (lo que más confunde): si el punto de unión cae *dentro* de la caja del
  padre, el hijo tiene que caber en esa caja sin chocar con sus hermanos de adentro. Las calles miden
  16×16 y las casas van **dentro** de su caja, a los lados del camino. Si cae afuera, tiene que caber
  en el espacio común sin chocar con ninguna pieza de afuera.
- `use_expansion_hack`: las calles (`terrain_matching`) se ponen con la caja estirada hacia arriba; así
  caben adentro los faroles. En el código: `AMPLIAR_CALLES`.
- Las uniones verticales de las calles cuelgan la decoración (faroles = pieza; `oak`, `flower_plain`,
  `pile_hay` = rasgos que pone el generador). Las que apuntan a `villagers`, `cats` e `iron_golem` no
  ponen nada: quedan como marcas (sirven para poner aldeanos).
- Procesadores `rule` (musgo en la piedra, 10 % de camino a pasto, trigo a zanahoria/papa/betabel).
- Como las piezas "legacy" del juego, el aire y el vacío de estructura de la plantilla no se ponen.
- Terreno plano: toda pieza unida de lado lleva su capa 0 en el piso (es la capa que reemplaza al pasto).

Simplificado respecto al juego: sin aldeas zombi, sin ajuste a lomas, sin entidades.

## Modelos de bloque (mc_modelos.py)

`blockstates/<bloque>.json` (variantes o multipart) → `models/block/*.json` (padres, texturas,
elementos) → cuadros con posición (0..1), UV (texeles), textura, cullface, dirección y tinte.

| Pieza | Cómo |
|---|---|
| Variantes | La clave `facing=east,half=bottom` aplica si todas sus propiedades coinciden. Las que faltan en el estado toman el valor por omisión (`DEFECTOS`): un procesador escribe `minecraft:carrots` sin `age` |
| Multipart | Todas las partes cuyo `when` se cumple (`OR`, `AND`, valores `a\|b`). Faltantes: `false`/`none` |
| Texturas | `#var` se resuelve en la cadena de padres. En 26.x una textura puede ser `{ sprite, force_translucent }` |
| UV por omisión | `BlockElement.uvsByFace` (p. ej. norte: `16−to.x, 16−to.y, 16−from.x, 16−from.y`) |
| Giro de cara | `rotation` 90/180/270 recorre las UV de las esquinas |
| Giro de elemento | eje y ángulo alrededor de `origin`; `rescale` estira 1/cos(ángulo) los otros ejes |
| Giro del blockstate | `v' = Ry(−y)·Rx(−x)·v` alrededor del centro (BlockModelRotation). Gira también cullface y dirección |
| uvlock | La UV sale de la posición ya girada (la textura no gira con el modelo): escaleras, cercas |
| Capas en el mismo lugar | El pasto (tierra + capa teñida) se fusiona en una textura de dos capas para que no peleen |
| Opaco | Un elemento 0..16 con 6 caras y texturas sin un solo píxel transparente (se lee el PNG). Hojas y vidrio no |
| Translúcido | `force_translucent` o vidrio de color: malla transparente aparte |
| Sin modelo | Agua y lava (caja con altura por `level`), cofre, cama y campana (cajas sencillas: el juego los dibuja como entidad) |

Tintes de planicie: pasto `#91bd59`, hojas `#77ab2f`, agua `#3f76e4` (se hornean en el atlas).
Luz: antorcha 14, farol 15, horno prendido 13… (`LUZ`); hojas y agua le quitan 1 a la luz que pasa.

## En la página

- `aldea.ts`: lee `aldea.json` (celdas comprimidas por tramos), arma la rejilla y los puntos `P` de la
  escena a partir de las marcas (`granja`, `bosque`, `centro`).
- `voxeles.ts`: mallado por cuadro. Si un cuadro está en la orilla del bloque y mira hacia afuera, lleva
  luz suave y AO interpoladas por vértice (como el juego con caras parciales: losas, escaleras);
  si está adentro (cruces, cercas, el escalón de la escalera), la luz de su propia celda.
- `texturas.ts`: atlas armado con las texturas que usan los modelos (16 columnas); las 8 etapas de cada
  cultivo van juntas para el shader de crecimiento.
- Los cultivos de todas las granjas van en la malla de crecimiento; la fila que siembra Steve sale de
  las celdas con cultivo junto al borde norte de la granja.

## Si cambias de semilla

Cambian la aldea y la posición de la granja. `prepararPuntos` (aldea.ts) supone que el bosque y el
creeper van al **oeste** de la granja (lo que hace `marcas_bosque` en el generador) y que la fila de
Steve corre de este a oeste junto al borde norte. Las posiciones del pueblo (herrero junto al pozo,
calle del bibliotecario, ruta de Alex) están en coordenadas de la semilla 10 (`W(...)` en guion.ts):
revísalas con un mapa (abajo) y con capturas.

Mapa rápido de la aldea generada: lee `aldea.json`, toma el bloque más alto de cada columna y pinta un
PNG con cuadrícula cada 10 bloques (sin PIL: zlib + struct). Sirve para elegir semilla y ubicar puntos.
