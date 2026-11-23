---
name: scrollytelling-voxeles
description: Webs 3D de bloques estilo Minecraft que avanzan con el scroll (three.js + GSAP ScrollTrigger con pin y scrub + Lenis), ligeras y con pixel art nítido y luz horneada. Dos modos con plantilla probada. Película, con las texturas reales del juego: Steve, Alex, aldeanos y creepers con sus modelos, una historia por tomas (aldea, granja, una flecha que pasa junto a la cámara y la cámara la sigue en cámara lenta hasta el blanco). Recorrido: paradas con texto y portales entre zonas. Úsala SIEMPRE que pida una web o landing "con el efecto de Minecraft", "de bloques", "voxel", "pixel 3D", "como la de Jos5-SMP", "una animación 3D de Minecraft", "que parezca el juego", con Steve, Alex, aldeanos o mobs, "cinemática con scroll", "que la cámara siga la flecha", "un recorrido 3D con scroll", una landing tipo rankit.pro con un mundo 3D, o un VIDEO de animación de Minecraft (vertical para TikTok/Reels/Shorts, b-roll de bloques, "grábame la animación"), aunque no diga "vóxeles". No es para juegos jugables, mods ni plugins de servidor.
---

# Webs 3D de bloques con scroll

El scroll mueve una línea de tiempo y la cámara cuenta algo en un mundo de bloques. Hay dos plantillas
que ya funcionan; elige una antes de escribir nada.

## Elige el modo

| | **Película** (`plantilla-pelicula/`) | **Recorrido** (`plantilla-recorrido/`) |
|---|---|---|
| Para qué | Que **parezca el juego**: personajes, una historia, tomas de cine | Una landing con paradas de texto que avanza por zonas |
| Texturas | Las reales de Minecraft (se extraen del cliente) | Pintadas en código (o reales, como Jos5-SMP) |
| Personajes | Steve, Alex, aldeanos, creeper con sus modelos y animaciones | No trae (Jos5-SMP tiene creeper, jugador y dragón) |
| El scroll mueve | Segundos de película `T` | Paradas `t` (k = parada k) |
| Ejemplo | Aldea: Steve siembra, Alex flecha a un creeper | Isla flotante → portal → caverna |

- Si el sitio es **de Minecraft** (un servidor, un creador, una comunidad de fans) y quiere que se vea
  como el juego, o pide personajes o una animación: **película**.
- Si es una **marca que no es de Minecraft** y solo quiere el look de bloques (cafetería, agencia, app):
  **recorrido** con texturas pintadas. Las texturas y personajes de Mojang no se pueden usar ahí.
- Se pueden mezclar (paradas con texto dentro de una película, personajes en un recorrido): parte de
  la plantilla más parecida y toma la pieza de la otra.

La referencia más completa sigue siendo **Jos5-SMP** (`~/Documents/GitHub/Jos5-SMP`): recorrido de 7
paradas por 4 dimensiones con texturas reales, creeper, dragón y final. Ver `references/extras-jos5smp.md`.

## Arranque

1. Copia la plantilla elegida (junto a este archivo) a `~/Documents/GitHub/<Nombre>`.
2. Cambia el puerto en `vite.config.ts` por uno libre (revisa `~/Documents/GitHub/.claude/launch.json`) y
   el `name` de `package.json`. **La marca** ("Jos5 SMP") vive en: `index.html` (`<title>`, descripción,
   `.marca`, kicker, `h1`, `aria-label` de `#pelicula`, `h2` del cierre) y el último capítulo de `CAPITULOS`
   en `guion.ts`. Encuéntrala toda con `grep -rn "Jos5" index.html src`.
3. `npm install`. En película, también `npm run texturas`: copia del client.jar las texturas a
   `public/mc/` (usa el jar de cualquier `~/Documents/GitHub/*/.cache/<versión>/` o lo baja de Mojang)
   y arma la aldea con las piezas y los modelos oficiales del juego (`public/mc/aldea.json`).
4. Levanta el servidor:
   - **Con `preview_start`** (sesión principal): agrega una entrada al `launch.json`
     (`npm --prefix <carpeta> run dev`, su `port`) y llama `preview_start` con ese nombre.
   - **Sin `preview_start`** (subagente): **no toques `launch.json`**. `npm run dev` en segundo plano y, al
     terminar, `lsof -ti :<puerto> | xargs kill`.

   Corre **Verificar** antes de cambiar nada: lo que se rompa después es tuyo.

Versiones probadas juntas: three 0.186.1, gsap 3.15.0, lenis 1.3.27. SplitText viene en `gsap`.

## Qué decidir con el usuario

Pregunta solo lo que no puedas suponer; lo demás, como en la plantilla.

- **Película**: la historia en 6–9 momentos (quién hace qué y dónde), el lugar (aldea, mina, Nether…),
  qué personajes y mobs, el momento estrella (el que se lleva más scroll) y el texto de cada capítulo.
- **Recorrido**: zonas (2–4), paradas (3–8, cada una con título y una línea), vuelo o portal entre ellas.
- En los dos: el nombre que firma (servidor, marca) y el llamado del final.

## Mapa de la plantilla de película

| Archivo | Qué hace |
|---|---|
| `src/main.ts` | Scroll → `T` con pin + scrub (lee `TRAMOS`), pinta los subtítulos, carga, movimiento reducido, `?video`, `__irT`, `__tramos` |
| `src/escena/guion.ts` | **La historia**: momentos `K`, `TRAMOS` (peso de scroll), `CAPITULOS` (subtítulos), personajes por `T`, flecha, partículas y las tomas de cámara |
| `src/escena/aldea.ts` | Carga la aldea generada, puntos de la escena `P`, marco `M()` de las tomas, cultivos que crecen |
| `src/escena/entidades.ts` | `Humano` (Steve/Alex), `Aldeano`, `Creeper`, `Item` (sprites extruidos), `Sombra` |
| `src/escena/modeloMC.ts` | Arma modelos con las medidas y UV del juego |
| `src/escena/particulas.ts` | Partículas del juego (humo, crítico, brillo) recalculadas desde `T` |
| `src/escena/motor.ts` | Canvas, mundo en trozos de 16×16, piso infinito, velo con viñeta, 30 cps en reposo |
| `src/escena/cielo.ts` | Cielo de mañana con amanecer, sol y nubes del juego |
| `src/escena/texturas.ts` | Atlas armado con las texturas de los modelos (tintes y capas); texturas sueltas |
| `src/escena/voxeles.ts` | Mundo con los modelos de bloque horneados, luz por relleno, mallado con luz suave y AO |
| `scripts/extraer-texturas.py` | Texturas de personajes, ítems, partículas y cielo (lista `QUIERO`) |
| `scripts/generar-aldea.py` | La aldea: piezas oficiales ensambladas como el juego (`mc_aldea.py`) y modelos de bloque horneados (`mc_modelos.py`) |

### Cómo adaptar la película

1. **La historia** (`guion.ts`): reescribe `K` (segundos de cada momento), `TRAMOS` (cuánto scroll se
   lleva cada toma: más peso = cámara lenta) y `CAPITULOS`. Qué capítulo cae en qué tramo y cuánto subir
   el peso: tabla en `references/pelicula.md`. El peso solo se ve en la web: compruébalo con `__tramos()`.
2. **El lugar**: la aldea sale de las piezas oficiales del juego (`generar-aldea.py <semilla>`); no
   dibujes casas a mano, se notan. Los puntos de la escena (`P`, en `aldea.ts`) salen de la granja y el
   bosque que marca el generador. En `guion.ts`: `M()` son puntos del marco de la escena (las tomas),
   `L(a, b, h)` relativos a Alex y `W()` coordenadas del pueblo (cambian con la semilla).
   Ver `references/estructuras.md`.
3. **Los personajes**: un `ponerX(T, tiempo)` por personaje con `recorrido()` para caminar y `mirar()`
   para voltear. Un mob nuevo: saca su modelo del cliente con `javap` (receta en `entidades.md`).
4. **Las tomas**: una rama de `toma(T)` por toma. Las recetas (aérea, grúa, a ras de pasto, de frente,
   "pasa junto a la cámara", persecución, órbita de impacto) están en `references/pelicula.md`.
5. **Texturas nuevas**: a `QUIERO` (script), `T`/`ATLAS` (texturas.ts) y `B`/`DEFS` (voxeles.ts).

## Mapa de la plantilla de recorrido

| Archivo | Qué hace |
|---|---|
| `src/main.ts` | Línea de tiempo (`PASOS`, `DURACION`), Lenis, carga, `__irA`, `__pose`, `__probar`, `__revisar` |
| `src/escena/motor.ts` | Mundo → efecto del portal → velo; lee `motor.estado` |
| `src/escena/mundo.ts` | `PARADAS`, `TRANSICIONES`, `QUIETO`; cámara por curvas; escena de cada zona |
| `src/escena/zonas.ts` | Generadores de cada zona, decoración, `PORTALES` y puntos con nombre |
| `src/escena/voxeles.ts` | Bloques, luz por relleno, mallado con luz suave + AO |
| `src/escena/texturas.ts` | Atlas 8×8 de 16 px pintado en código |
| `src/escena/efectos.ts` | Portal, cruce a pantalla completa, cielo, halos, partículas, `PALETA_PORTAL`, `crudo()` |

### Cómo adaptar el recorrido

1. **El mundo** (`zonas.ts`): un bloque nuevo lleva su casilla en `T` con un pintor, su id en `B` y su
   `DEFS` (`luz`, `tipo: 'cruz' | 'rejilla'`, `alto`). 64 casillas (`FILAS = 16` da 128), hasta 255 ids.
2. **Puntos con nombre** exportados desde `zonas.ts`; las poses son relativas a ellos con `mas()`.
3. **Listas alineadas**: `PARADAS`, `QUIETO`, `PASOS`, `DURACION` con n y `TRANSICIONES` con n−1. El
   punto de mira de cada pose va en el aire, no dentro de un bloque.
4. **Luz**: un solo color cálido por zona; el portal alumbra (11) salvo `marcoPortal(…, luz = 0)`.
5. **Color**: tokens de `:root`; en el 3D, `PALETA_PORTAL`, ambiente, niebla y cielo por zona; en los
   ShaderMaterial, `crudo()`.
6. **Encuadres**: `__irA(k + 0.2)`, `__pose()`, `__probar(pos, mira)`, `__revisar()`.

## Sacarla como video (TikTok, Reels, Shorts, b-roll)

La misma escena se graba como MP4 vertical. El scroll ya no importa: `scripts/grabar-video.cjs` mueve `T`
(película) o `t` (recorrido) cuadro por cuadro con **reloj virtual**, así que no hay cuadros perdidos ni tirones
aunque la máquina sea lenta.

```bash
# plan.json: tramos seguidos; más `dur` para el mismo tramo = cámara lenta; si no empieza donde acabó el anterior, es corte seco
echo '[{"desde":0,"hasta":9.5,"dur":5},{"desde":15.9,"hasta":20.3,"dur":8,"curva":"suave"}]' > plan.json
PLAYWRIGHT=~/Documents/GitHub/OrbitRun/node_modules/playwright \
  node <skill>/scripts/grabar-video.cjs http://localhost:<puerto>/ plan.json salida.mp4 --gpu
```

- **Cámara lenta en video = más `dur`** en ese tramo del plan. El peso de `TRAMOS` no afecta el video (ni el `dur`
  afecta la web): si piden "más lento" en los dos, cambia los dos. Plan listo para "el momento de la flecha" en
  `references/pelicula.md`.
- Sale a **1080×1920, 30 fps, H.264** (`--tam 540x960 --densidad 2`, layout de celular). Para horizontal:
  `--tam 1280x720 --densidad 1.5`. `--ocultar ".nav,.contador"` quita elementos de la interfaz (por omisión el menú;
  los subtítulos se quedan porque cuentan la historia).
- **Zona segura de TikTok/Reels/Shorts:** nada importante en el 20 % de abajo (descripción) ni en la franja derecha
  (botones). Con `?video` la plantilla de película ya pone los subtítulos grandes y centrados al 58 % de alto.
- `--gpu` usa Metal: ~20 cuadros/s en esta Mac. Sin él, SwiftShader (más lento, mismo resultado). Si con `--gpu` sale
  negro, quítalo.
- Necesita `npm run dev` (ahí existen `__irT`/`__irA`). El script agrega `?video` a la URL, y con eso el motor no limita
  la densidad de píxeles (si no, el canvas se queda en 1.5× y el video sale borroso).
- Las transiciones CSS (fundidos de subtítulos y títulos) corren en tiempo real, no en el reloj virtual. En cada corte
  el script espera 1.2 s reales antes de grabar.
- **Revisa el video antes de entregarlo** con hojas de cuadros y míralas con Read:
  ```bash
  ffmpeg -loglevel error -i salida.mp4 -vf "select='not(mod(n,30))',scale=270:-1,tile=8x1" -frames:v 1 hoja.jpg   # 1 por segundo
  ffmpeg -loglevel error -ss 2.5 -t 1.6 -i salida.mp4 -vf "fps=5,scale=270:-1,tile=8x1" -frames:v 1 corte.jpg      # 5 por segundo alrededor de un corte
  ```
  Busca texto tapado, cuadros vacíos (puro cielo) y personajes flotando. Al usuario mándale el MP4 para que lo vea completo.
- Si va a un video de @jos5dev, después sigue la skill `edicion-tiktok` (sin música bajo la voz, HDR al publicar).
  Texturas y modelos de Mojang solo en contenido de fans de Minecraft, igual que en la web.

## Referencias (léelas antes de tocar a fondo)

- `references/pelicula.md`: tiempo de película, cómo armar una historia, recetas de toma, proyectiles,
  cultivos que crecen, costo medido.
- `references/estructuras.md`: la aldea con las piezas oficiales (ensamble por uniones como el juego)
  y los modelos de bloque horneados (escaleras, cercas, vidrios, puertas); cambiar de semilla.
- `references/entidades.md`: texturas reales (cuándo sí y cómo), modelos con UV del juego y cómo sacar
  uno nuevo con `javap`, fórmulas de animación, ítems extruidos y en la mano, partículas, sombras.
- `references/arquitectura.md`: el modo recorrido por dentro (tramos, paradas, zonas, portales).
- `references/voxeles-y-luz.md`: mallado, luz por relleno, luz suave, AO, atlas, trozos.
- `references/efectos.md`: shaders de portal, cruce, cielo, halos, partículas y velo.
- `references/extras-jos5smp.md`: lo que hay en Jos5-SMP y no en las plantillas.
- `references/trampas.md`: los bugs ya resueltos, por modo. **Léelo antes de depurar.**

## Reglas que sostienen el efecto

- **La luz va horneada, sin luces de three.js.** `MeshBasicMaterial` + colores de vértice; los
  personajes toman la luz de la celda donde están. Es el look del juego y corre en celular.
- **Pixel art nítido**: `NearestFilter`, sin mipmaps, texturas de 16 px.
- **El scroll solo mueve números** (`T` o `t`). Todo lo demás se calcula a partir de ellos en cada
  cuadro: así se puede ir hacia atrás, saltar con `__irT`/`__irA` y grabar. Nada de GSAP sobre objetos 3D.
- **Texturas, piezas y modelos de Mojang solo en sitios de fans de Minecraft**, nunca en git (todo
  `public/mc/`), con el aviso en el pie.
- **Construcciones del juego, no hechas a mano**: casas, pozo, granjas y faroles salen de las piezas
  oficiales; a mano siempre se notan distintas.
- **Mundo con semilla**: siempre igual, así un encuadre bueno se queda bueno.
- **Ligera**: tope de densidad de píxeles (1.5), mundo en trozos, 30 cps con el scroll quieto, pausa
  fuera de pantalla. Medir con `__motor.info()` en película.
- **Movimiento reducido**: sin pin; un cuadro quieto y los capítulos o paradas como lista.
- **Recorrido**: la zona cambia solo con la pantalla cubierta por el cruce del portal.

## Verificar

1. `npm run build` (incluye `tsc --noEmit`). El aviso de chunk mayor a 500 kB es three.js; es normal.
2. Capturas con Chrome sin ventana (el panel del navegador suele estar oculto y sus capturas salen
   atrasadas):
   ```bash
   # Película: <url> <carpeta> <ancho>x<alto> y luego los segundos de película T de cada momento
   # (el 1.5 de abajo es T = 1.5 s, no una densidad)
   PLAYWRIGHT=~/Documents/GitHub/OrbitRun/node_modules/playwright node <skill>/scripts/capturar-pelicula.cjs http://localhost:<puerto>/ <carpeta> 1280x720 1.5 5 9.5 12.5 15.9 17 18.6 20.3 21.6 26
   # Recorrido: una t por parada (k + 0.2) y una a media travesía de cada portal (k + 0.62)
   PLAYWRIGHT=~/Documents/GitHub/OrbitRun/node_modules/playwright node <skill>/scripts/capturar-recorrido.cjs http://localhost:<puerto>/ <carpeta> 1280x800 0.2 1.2 1.62 2.3
   ```
   Repite en `390x844`. Los scripts imprimen JSON con errores de consola (y salen con 1 si hay), el
   costo de dibujo (película) o el canvas, vistas tapadas y movimiento reducido (recorrido).
3. Mira las imágenes de verdad: que se lea el texto, que nada tape lo importante, que ningún personaje
   flote, atraviese algo o quede encima de un techo, y en película que la toma estrella se entienda.
4. Si el usuario quiere el video, grábalo con `grabar-video.cjs` (sección de arriba) y revisa la hoja de cuadros.
5. Al terminar, detén el servidor y quita del `launch.json` las entradas de prueba que agregaste.
