# Texturas reales, personajes, ítems y partículas (modo película)

Todo esto vive en `plantilla-pelicula/src/escena/`: `texturas.ts`, `modeloMC.ts`, `entidades.ts`,
`particulas.ts`, `cielo.ts`.

## Texturas del juego: cuándo sí y cómo

- **Solo para sitios de fans de Minecraft** (un servidor, un creador, una comunidad). Para una marca que
  solo quiere "el look de bloques" (una cafetería, una agencia), usa `plantilla-recorrido/` con las
  texturas pintadas en código: las de Mojang no se pueden usar en algo que no es de Minecraft.
- Nunca en git: `public/mc/` y `.cache/` van en `.gitignore`. El pie lleva el aviso "Proyecto de fans.
  No es un producto oficial de Minecraft. No está aprobado ni asociado con Mojang o Microsoft."
- `npm run texturas` (= `python3 scripts/extraer-texturas.py [versión]`) copia del client.jar las que
  lista `QUIERO` a `public/mc/<ruta>.png` y escribe `public/mc/indice.json`. El jar se reutiliza de
  cualquier `~/Documents/GitHub/*/.cache/<versión>/client.jar`; si no hay, lo baja de Mojang (sha1 verificado).
- Sin texturas la página no arranca: la pantalla de carga dice qué comando correr.

Atlas de bloques (`texturas.ts`): 16 columnas de 16 px, armado con las claves de textura que trae
`aldea.json` (`'block/grass_block_side|block/grass_block_side_overlay#pasto'`: capas encimadas y
teñidas). En el juego, pasto, hojas y agua vienen en gris y se tiñen por bioma: planicies = pasto
`#91bd59`, hojas `#77ab2f`, agua `#3f76e4`. Las texturas animadas (agua) vienen en tira vertical:
`animarAgua(tiempo)` repinta su casilla con el cuadro que toca, unas 8 veces por segundo. Las 8 etapas
de cada cultivo van juntas (alineadas a 8) para el shader de crecimiento.

Texturas sueltas: `texturaMC('entity/creeper/creeper')` (NearestFilter, sRGB). Para el aldeano,
`texturaCapas([cuerpo, bioma, oficio])` las encima en un solo lienzo: las capas usan el mismo modelo y
las mismas UV, así que da lo mismo que dibujarlas por separado.

Bloques: no se definen a mano. `generar-aldea.py` hornea el modelo oficial de cada estado que usa la
aldea y copia sus texturas; el atlas se arma con ellas (ver `estructuras.md`). Para poner un bloque
nuevo en el mundo, ponlo desde el generador (`poner(x, y, z, 'nombre', {props})`).

## Modelos con medidas del juego (`modeloMC.ts`)

Convención del juego: 1 unidad = 1 px = 1/16 de bloque, y hacia abajo, la criatura mira a −z.
`aThree` gira 180° sobre x: (x, y, z) → (x, −y, −z). Queda mirando a +z con su izquierda en +x, sin
espejo. Los giros del juego se ponen tal cual con `girar(obj, x, y, z)` (orden ZYX, signos ya ajustados):
x positivo = ver hacia abajo; para la cabeza, usa `mirar()` de `guion.ts`, que ya devuelve el yaw en
esa convención.

`armarModelo(partes, texW, texH, material)` arma grupos con pivote por parte y cajas con la UV del juego
(`cajaGeo`: fila de arriba = cara de arriba y de abajo; fila de abajo = derecha, frente, izquierda,
espalda). Cada caja lleva su sombreado por cara en colores de vértice.

| Parte del código del juego | En `Parte` / `Caja` |
|---|---|
| `texOffs(u, v)` | `uv: [u, v]` de la caja que sigue |
| `addBox(x, y, z, w, h, d)` | `o: [x, y, z]`, `t: [w, h, d]` |
| `new CubeDeformation(f)` | `infla: f` (capas de encima: gorro, chaqueta) |
| `.mirror()` o `addBox(…, true)` | `espejo: true` |
| `PartPose.offset(x, y, z)` | `pos: [x, y, z]` |
| `offsetAndRotation(x, y, z, rx, ry, rz)` / `rotation(rx, ry, rz)` | `pos` y `rot: [rx, ry, rz]` |
| `hijo.addOrReplaceChild(…)` | `hijos: { … }` dentro de la parte padre |
| `LayerDefinition.create(mesh, 64, 32)` | `texW`, `texH` |

**Sacar cualquier modelo** (desde la 26.x el cliente ya no está ofuscado):
```bash
JAR=~/Documents/GitHub/<proyecto>/.cache/26.3/client.jar; mkdir -p /tmp/clases && cd /tmp/clases
unzip -l "$JAR" | grep -i 'client/model/.*Chicken'          # encontrar la clase
unzip -o -q "$JAR" 'net/minecraft/client/model/animal/chicken/AdultChickenModel.class'
~/Library/Java/JavaVirtualMachines/jbr-21.0.10/Contents/Home/bin/javap -c -p -cp . \
  net.minecraft.client.model.animal.chicken.AdultChickenModel | grep -E 'ldc|bipush|iconst|fconst|String |texOffs|addBox|PartPose|mirror|Deformation'
```
Se leen en orden: el `String` es el nombre de la parte y los números que siguen son los argumentos.

Incluidos: jugador ancho (Steve, brazos 4 px) y delgado (Alex, brazos 3 px, hombro en y = 2.5) con
capa de encima inflada; aldeano (VillagerModel 26.3: cabeza de 10 px de alto, nariz, sombrero con ala,
túnica, brazos cruzados); creeper. Jugador y aldeano se escalan a 15/16 como en sus renderers.

## Animaciones (fórmulas del juego, en `entidades.ts`)

| Qué | Cómo |
|---|---|
| Caminar | brazos `cos(paso·0.6662 [+π])·fuerza`, piernas `×1.4·fuerza`; `paso = distancia × 4` |
| Respirar | brazos mecidos con `cos(t·1.8)` y `sin(t·1.34)` (0.05 rad) |
| Golpe con el brazo (azada) | `setupAttackAnimation`: el cuerpo gira `sin(√g·2π)·0.2` y el brazo sube y baja; `golpe` 0..1 |
| Apuntar con arco | los dos brazos al frente (`−π/2 + pitch`), yaw −0.1 / +0.5; el arco cambia de textura: `bow`, `bow_pulling_0/1/2` por tensión |
| Aldeano dice que no | giro z de la cabeza `0.3·sin(6πk)·sin(πk)` |
| Creeper a punto de explotar | se infla de lado (`1 + h⁴·0.4`), tiembla y parpadea en blanco: `floor(h·10)` impar |
| Daño | tinte rojo (`uRojo`) desde el golpe hasta que desaparece |
| Morir | cae de lado sobre su eje z: `min(1, √(t·1.6))·90°` en 1 s; luego humo y deja su ítem |

## Ítems en 3D (`extruir`)

Cada píxel opaco del sprite de 16×16 es un cubito de 1 px de grueso con su color (en colores de
vértice, sin textura). Caras: frente 1, atrás 0.62, arriba 0.9, abajo 0.55, lados 0.74. `ancla` es el
píxel que queda en el origen (el mango de una herramienta, el centro de la flecha). `Item` guarda
varias versiones (el arco tensándose) y muestra una.

En la mano (`enMano` en `guion.ts`): el grupo `manoDer` está al final del brazo. La base
`makeBasis((0, s, s), (0, −s, s), (1, 0, 0))` (s = √½) pone la diagonal del sprite (mango → punta)
hacia el frente del brazo y la cara del sprite de lado. Sirve para azadas, espadas y el arco. `torcer`
gira el ítem sobre el eje del brazo que queda hacia arriba al apuntar: 0.6 rad para el arco, así se ve
desde una cámara de frente (si no, queda de canto, como una raya).

Ítem tirado en el piso: sale con un brinquito, flota `sin(t·2)·0.1 + 0.1` y gira 1 rad/s, escala 0.5.

## Partículas (`particulas.ts`)

`Points` con un atlas de 16 casillas de 8 px: `generic_0..7`, `critical_hit`, `glint`, `damage`. El
shader las recorta (alfa < 0.35) y convierte a sRGB con `linearToOutputTexel`. Tamaño en bloques:
`uEscala = alto en px / (2·tan(fov/2))`.

- Humo de muerte ("poof"): `generic_7` es la nube grande y `generic_0` un punto: van de 7 a 0 con la
  edad. 24 nubes de 0.8–1.3 bloques, grises 0.7–1, vida 0.6–2 s.
- Chispas de crítico detrás de la flecha: una cada 0.035 s de película, vida ~0.7 s, tamaño 0.16.
- Aldeano feliz: `glint` ya viene verde; no le pongas tinte.

## Sombras y luz de los personajes

- Sombra redonda bajo los pies con `misc/shadow.png` (como la del juego), que se desvanece al saltar.
- La luz de un personaje es la luz horneada de la celda donde está (`colorEn`), puesta como `color`
  del material: bajo un techo o en un bosque se oscurecen igual que los bloques.
