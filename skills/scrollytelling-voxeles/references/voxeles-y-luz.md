# Vóxeles, luz y texturas

## La rejilla

`Voxeles(w, h, d)` es un `Uint8Array` con un id de bloque por celda (0 = aire). El índice es
`(y * d + z) * w + x`. El bloque x,y,z ocupa el cubo [x, x+1] × [y, y+1] × [z, z+1].
Fuera de la rejilla todo es aire; por eso conviene que cada zona sea una isla, una cueva cerrada o
algo que la niebla esconda antes de la orilla.

Helpers: `set`, `get`, `poner` (solo si hay aire), `caja` (rellenar, límites incluidos) y `techo`
(el bloque sólido más alto de la columna).

## Definir bloques (`DEFS`)

| Campo | Para qué |
|---|---|
| `arriba`, `lado`, `abajo` | Casilla del atlas de cada cara |
| `tipo: 'cruz'` | Planta: dos planos cruzados, no es opaca y no tapa caras vecinas. Sobre un bloque bajo baja con él |
| `tipo: 'liquido'` | Agua: va a su propia malla semitransparente; no dibuja caras contra su mismo tipo |
| `tipo: 'rejilla'` | Cubo con huecos en la textura (vidrio, jaula, mesa con patas): se dibuja como cubo con `alphaTest`, pero no tapa a sus vecinos ni frena la luz |
| `brilla` | Se ve encendido (sin sombra ni AO) y va en la malla `brillo` |
| `luz: 1..15` | Emite luz de bloque (lava 15, antorcha 14, portal 11, magma 6) |
| `alto` | Bloque bajo (p. ej. 13/16): su cara de arriba se ve aunque tenga algo encima y los lados usan solo la parte baja de la textura. No cuenta como opaco, así que el vecino entero dibuja la cara que da hacia él (sin eso quedaba un hueco arriba del bloque bajo) |

Opaco = cubo entero sin `tipo`. Lo opaco frena la luz y tapa caras. Si un bloque opaco lleva una
textura con huecos, por esos huecos se ve el interior del mundo: dale `tipo: 'rejilla'`.

Límites: los ids caben en un byte (hasta 255 bloques). El atlas trae 64 casillas (8×8); si se
acaban, sube `FILAS` a 16 en `texturas.ts` (128 casillas) y lo demás se ajusta solo.

## Luz (iluminar)

Dos canales de 0 a 15, como en los juegos de bloques:
- **Cielo**: cada columna recibe 15 desde arriba hasta el primer bloque opaco; luego se reparte a
  los lados perdiendo 1 por bloque. Así un alero o una cueva quedan en sombra.
- **Bloque**: desde lava, lámparas y `fuentes` extra (antorchas y portales, que no son bloques).

Los dos se reparten con relleno por anchura (BFS con una cola): cada vecino no opaco recibe `nivel − 1`
si eso es más de lo que ya tenía. Es O(celdas) y corre una sola vez al armar la zona.

Nivel → intensidad: `curva(l) = 0.8^(15 − l)` (cada nivel, 20 % menos). Color final del vértice:
```
f × (ambiente + cielo × curva(luzCielo) + cálido × curva(luzBloque))
```
`Ambiente` define los tres colores por zona. Es el control más fuerte del ambiente:
- superficie de día: ambiente gris azulado bajo, cielo casi blanco, cálido naranja;
- cueva: cielo en 0 (no hay), ambiente casi negro, cálido fuerte (1.15, 0.74, 0.46);
- dimensión rara: un ambiente morado o verde cambia todo sin tocar texturas.

**Un solo color de luz de bloque por zona.** Toda la luz de bloque (lava, fuego, lámparas,
antorchas, portales) se tiñe con el mismo `calido`. Si dos espacios necesitan luz de distinto color
(una tostadora con fuego naranja y una cafetería con lámparas blancas), van en zonas distintas, con
un portal o un corte a pantalla cubierta entre ellas. Si comparten rejilla, comparten también
niebla, fondo y color de luz. Para matizar sin otra zona, el color de la propia textura de la
lámpara y su `halo3D` sí pueden ser distintos.

Los portales también son fuente de luz (nivel 11 por omisión). Para una zona que debe quedar
iluminada solo por otra cosa, pásale `luz = 0` a `marcoPortal` (o `luz` en el `Decor` del portal).

## Luz suave y oclusión ambiental (mallar)

Por cada cara visible (la que da a algo no opaco) se calculan sus 4 esquinas. Para cada esquina se
miran 4 celdas de la capa de enfrente: la de enfrente (c0), los dos lados (c1, c2) y la diagonal (c3).

- **AO**: si c1 y c2 son opacas, nivel 0 (rincón cerrado); si no, `3 − (opacas entre c1, c2, c3)`.
  Factores `[0.5, 0.66, 0.82, 1]`.
- **Luz suave**: la esquina promedia la luz de esas celdas, sin contar las opacas (y sin contar la
  diagonal si los dos lados la tapan). Así no hay escalones de luz bloque por bloque.
- **Sombra por cara** fija: arriba 1.0, lados x 0.8, lados z 0.66, abajo 0.5. Es lo que hace que
  los cubos se lean como cubos aunque toda la escena tenga la misma luz.
- **Giro de la diagonal**: cada cuadro se parte en dos triángulos por la diagonal cuyas esquinas se
  parecen más. Sin eso, la AO deja un triángulo marcado en los rincones.

Resultado: tres geometrías (`normal`, `brillo`, `agua`) por zona. Materiales en `mundo.ts`:
- normal y brillo: `MeshBasicMaterial({ map: atlas, vertexColors: true, alphaTest: 0.5 })`
  (alphaTest recorta los texels transparentes de las plantas);
- agua: `transparent: true, opacity: 0.8, depthWrite: false`.

Rendimiento medido (Mac, 2026-11-15): la isla de la plantilla de recorrido (72×48×72) da ~14 mil cuadros y se arma
en ~76 ms (generar 8 + luz 28 + mallar 40); la cueva (56×34×56), ~19 mil cuadros en ~61 ms. Jos5-SMP
arma 4 zonas así sin problema. Si necesitas mundos mucho más grandes, parte en chunks de 32×32 y
malla cada uno aparte (y sí vale la pena el *greedy meshing*), pero para una landing no hace falta.

## Atlas y pixel art (texturas.ts)

- Atlas de 8×8 casillas de 16×16 px en un canvas; cada casilla la pinta una función
  `(x, y, r) => RGBA | null` con un aleatorio con semilla `r`. Ayudantes: `var3` (color con
  variación), `mineral` (manchas), `empedrado` (Voronoi que se repite en los bordes).
- `CanvasTexture` con `magFilter = minFilter = NearestFilter`, `generateMipmaps = false` y
  `colorSpace = SRGBColorSpace`.
- `uvDe(casilla)` deja un margen de 0.02 de casilla: sin eso, la casilla vecina se cuela en las
  orillas a cierta distancia.
- Para PNG propios: cárgalos antes de armar las zonas y pinta cada uno en su casilla con
  `ctx.imageSmoothingEnabled = false; ctx.drawImage(img, ox, oy, 16, 16)`. Si un PNG trae filas
  transparentes (como los bloques bajos del juego), usa `alto` en el `DEFS`.
- Si se cambian las texturas en vivo (selector de paquetes), repinta el canvas del atlas y pon
  `atlas.needsUpdate = true`; no hace falta volver a mallar.

## Generar mundos

- `rng(semilla)` (mulberry32) para decisiones; `ruido2`/`ruido3` (ruido de valor) y `fbm2` (varias
  octavas) para relieves, contornos y cuevas.
- Patrón isla: distancia al centro + ruido para el contorno, relieve con fbm, aplanar donde va algo
  importante (plaza del portal) y bajar la orilla.
- Patrón cueva: llenar de piedra y vaciar un elipsoide deformado con `ruido3`; luego decorar solo
  la piedra que da al aire (minerales, lámparas en el techo), que es la única que se ve.
- Lo que enfoca cada parada es un punto con nombre exportado desde `zonas.ts` (como `PORTALES`).
  El generador lo usa para dejar libre su alrededor (en la plantilla, `plaza()`: sin árboles a
  menos de 9 bloques del portal) y `mundo.ts` arma las poses relativas a él. Así el generador y la
  cámara no se contradicen.
- Despeja con `caja(..., B.AIRE)` el espacio por donde pasa la cámara: una hoja de árbol frente al
  lente arruina la parada. `window.__revisar()` dice qué parada tiene algo en medio y en qué bloque.

## En la plantilla de película

Ahí el mundo no usa `B`/`DEFS` sino los modelos oficiales horneados por `generar-aldea.py` (ver
`estructuras.md`). Cambia esto:
- Cada celda guarda un estado de bloque; cada estado trae sus cuadros (escaleras, cercas, vidrios…).
- Un cuadro en la orilla del bloque que mira hacia afuera lleva luz suave y AO interpoladas por vértice;
  uno de adentro (cruces, cercas, el escalón), la luz de su propia celda. Sombreado del juego por cara:
  abajo 0.5, arriba 1, norte/sur 0.8, este/oeste 0.6.
- La luz del cielo baja por las columnas y pierde 1 por cada hoja o bloque de agua (`a`).
- `mallar(v, luz, amb, uvs, r)` por trozos de 32×32 (`TROZO` en `motor.ts`).
- `colorEn(v, luz, amb, x, y, z)` da la luz de un punto suelto para personajes y cultivos.
