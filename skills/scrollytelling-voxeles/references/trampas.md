# Trampas ya resueltas

Revisa esta lista antes de depurar: casi todo lo raro de este tipo de página ya pasó una vez.
La primera tabla vale para las dos plantillas; la segunda es del modo película.

| Síntoma | Causa | Arreglo |
|---|---|---|
| El fondo se ve de un solo color plano (gris o azul), sin mundo | El canvas mide 1×1 px: se midió cuando el contenedor medía 0 (pestaña o panel oculto) y el `resize` de la ventana llegó antes de registrar el listener | `ResizeObserver` sobre el contenedor del canvas (ya en la plantilla). Comprueba con `canvas.width` |
| Las capturas del panel del navegador salen atrasadas o con el paso anterior | El panel está oculto: la página corre en segundo plano y rAF y las transiciones van lentas | Usa `scripts/capturar-recorrido.cjs` o `capturar-pelicula.cjs` (Chrome sin ventana con SwiftShader) |
| La página arranca en el final del recorrido | Faltó `immediateRender: false` en los `fromTo` de la línea de tiempo con scrub | Ponlo en todos |
| Al recargar la página aparece a media altura | El navegador restaura el scroll | `history.scrollRestoration = 'manual'` y `scrollTo(0, 0)` al arrancar |
| El scroll se siente "a destiempo" del 3D | ScrollTrigger no se entera del scroll de Lenis | `lenis.on('scroll', ScrollTrigger.update)`, Lenis en el ticker de GSAP y `lagSmoothing(0)` |
| Se ve el corte al cambiar de zona | La zona cambia antes de que el cruce cubra la pantalla | Cambiar en r = 0.5 con ENTRA 0.3 / SALE 0.7; revisa con `__irA` a media travesía |
| Texto ilegible sobre el mundo | Falta velo o degradado | `estado.velo` en el hero y `estado.degradado` en el recorrido; el texto va donde oscurece el degradado |
| Parpadeo (z-fighting) en las aristas de un objeto de losas | Losas coplanares en las aristas del cubo | Recortar cada losa por eje según su cara y solapar 0.006 (`formaCabeza` en Jos5-SMP) |
| El brillo de un portal o antorcha se corta en diagonal | El plano del sprite atraviesa los bloques | `halo3D(..., alFrente)` |
| Un bloque bajo (13/16) se ve con hueco arriba | La textura trae filas transparentes arriba | `alto: 13/16` en `DEFS`: los lados usan solo la parte baja |
| Rayitas de la casilla vecina en las orillas de los bloques | Muestreo justo en el borde de la casilla del atlas | Margen en `uvDe` (0.02 de casilla) |
| Texturas borrosas | Falta NearestFilter, hay mipmaps o la imagen se suaviza al pintarla | `magFilter = minFilter = NearestFilter`, `generateMipmaps = false`, `imageSmoothingEnabled = false` |
| Triángulos marcados en los rincones | La diagonal del cuadro no sigue la AO | Partir el cuadro por la diagonal de esquinas más parecidas (ya en `mallar`) |
| El fondo se ve congelado cuando no hay scroll | Cámara totalmente quieta | Vaivén de 0.12 en y + agua, partículas y antorchas animadas |
| Aviso "Clock: This module has been deprecated" | `THREE.Clock` está obsoleto desde r183 | `THREE.Timer` con `update(timestamp)` en cada cuadro (ya en la plantilla) |
| `console.warn` de PASOS/DURACION/QUIETO | Las listas no tienen el mismo largo | n paradas: `PARADAS`, `QUIETO`, `PASOS`, `DURACION` con n; `TRANSICIONES` con n−1 |
| La cámara cae dentro de un árbol o una pared | El generador puso algo en el camino | Despeja con `caja(..., B.AIRE)` alrededor de las poses, o mueve la pose; el mundo es determinista, así que se arregla una vez |
| Aviso de Vite "chunk mayor a 500 kB" | three.js pesa ~700 kB sin comprimir (~200 kB gzip) | Es normal; no hace falta partir el bundle para una landing |
| Se traba al cargar | Se arman todas las zonas en el mismo tick | Primero la del hero; las demás con `await ceder()` entre una y otra |
| En celular no cabe la escena | La cámara usa el mismo fov en vertical | `if (aspecto < 1) fov *= 1 + (1 − aspecto) × 0.55` (ya en `mundo.ts`) |
| Un color de un shader propio sale más oscuro que el hex (cielo apagado, portal sin brillo) | `new THREE.Color(hex)` pasa a lineal y esos ShaderMaterial no convierten la salida | `crudo(hex)` en los uniforms de color (ya en `efectos.ts`) |
| Cambié los colores del portal y siguen saliendo destellos o halo del color viejo | Colores regados en el shader, el halo y las partículas | Todo vive en `PALETA_PORTAL` (`efectos.ts`) |
| Una zona que debía estar alumbrada solo por un fuego se ve teñida por el portal | El hueco del portal es fuente de luz (11) | `marcoPortal(..., luz = 0)` |
| El fuego y las lámparas salen del mismo color | Una rejilla tiene un solo `ambiente.calido` | Espacios con luz distinta van en zonas distintas (ver `voxeles-y-luz.md`) |
| Hueco arriba de un bloque bajo pegado a un bloque entero | El vecino entero no dibujaba la cara que da al bloque bajo | Los bloques con `alto < 1` no cuentan como opacos (ya en `voxeles.ts`) |
| Por los huecos de una textura (mesa con patas, vidrio) se ve a través del piso | Bloque opaco con texels transparentes: sus vecinos no dibujan las caras tapadas | `tipo: 'rejilla'` |
| Una taza o planta flota sobre una mesa baja | La planta en cruz no sabía del `alto` del bloque de abajo | Ya baja con él (en `mallar`) |
| Se acabaron las casillas del atlas | El atlas es de 8×8 = 64 | `FILAS = 16` en `texturas.ts` (128 casillas). Los ids llegan a 255 |
| Un árbol tapa lo que enfoca una parada | El generador no sabe dónde va la cámara | Los puntos que enfoca cada parada se exportan desde `zonas.ts` y el generador deja libre su alrededor; `__revisar()` lo detecta |
| `__revisar()` marca tapada una parada que se ve bien | El punto de mira está dentro de un bloque (en el suelo) | Sube el punto de mira al aire frente a lo que enfocas |
| Un `href="#"` de relleno manda al inicio pasando por todo el recorrido | El navegador salta a `#` | El manejador de enlaces ya lo ignora (`preventDefault`); mejor, pon ligas reales |
| El menú no se vuelve sólido después del recorrido | El disparador depende de la primera `section.seccion` dentro de `main` | Las secciones de abajo llevan `class="seccion"`; si no hay, sale un `console.warn` |
| Con movimiento reducido el hero sale oscurecido en una esquina o el fondo se sigue moviendo | Se forzaba `u = 1` y el motor seguía animando | `motor.quieto = true` y el hero se queda en `u = 0` (ya en la plantilla) |

## Modo película

| Síntoma | Causa | Arreglo |
|---|---|---|
| "No se parece nada a Minecraft" | Texturas pintadas en código y ningún personaje | Si el sitio es de Minecraft: `plantilla-pelicula` con las texturas reales, Steve/Alex, aldeanos y mobs |
| Un personaje aparece parado encima de un techo o del muro sobre una puerta | La búsqueda del piso empezaba arriba de su cabeza | `pisoEn(v, x, z, PISO)`: buscar desde la altura de los pies |
| En las tomas aéreas se ve dónde se acaba el mundo | La rejilla es finita | Orilla de la rejilla plana + `pisoInfinito()` (plano de pasto con un hueco del tamaño de la rejilla) |
| Un plano de pasto bajo el mundo tapa los caminos y la granja | Camino y tierra de cultivo miden 15/16 y el plano estaba en 0.97 | El plano va a la altura del piso pero solo afuera de la rejilla (hueco) |
| La flecha llena la pantalla al pasar junto a la cámara | Pasaba a medio bloque de la lente | Cámara a ~1.2 bloques de la trayectoria y abrir el `fov` justo al pasar |
| La toma de la flecha mira al cielo | Parábola muy alta (0.9) cerca de la cámara | `arco` 0.45 y la cámara a la altura de la trayectoria en ese punto |
| En la persecución la flecha se ve como una raya o un manchón | Cámara justo detrás: el ítem es plano y se ve de canto | Cámara a un lado y arriba (`lado·0.9`, `arriba·0.4`) y el ítem con su cara hacia ese lado; giro de ±0.35 rad, no vueltas completas |
| De frente, el arco es una raya oscura | Su plano contiene la dirección de tiro: de frente se ve de canto | `torcer` 0.6 rad en `enMano` |
| En celular la flecha sale cortada en la orilla | El encuadre de persecución es ancho | Números aparte si `aspecto < 1` (más atrás y más arriba) |
| El humo de muerte sale como puntitos | `generic_0` es un punto y `generic_7` la nube | Cuadros de 7 a 0 con la edad, y tamaños de 0.8–1.3 bloques |
| Los brillos del aldeano feliz salen verde pálido | `glint.png` ya es verde y se le puso tinte | Color blanco (sin tinte) |
| `renderer.info` marca 1 llamada y 2 triángulos | Se reinicia en cada `render()` y el velo es el último | `info.autoReset = false` y `info.reset()` al empezar el cuadro |
| Un aldeano camina a través de una paca de paja o de la composta | La decoración y su camino se cruzan | Revisa los recorridos contra los bloques que pones cerca (captura aérea de toda la aldea) |
| La flecha clavada brinca al pegar | Su pose clavada se calculó con otro `giro` que el del vuelo | Calcular la pose clavada con el mismo `giro` del instante del impacto |
| Steve tapa a Alex en la toma final | Quedó entre la cámara y ella | Acomodar a los dos perpendiculares a la dirección de la cámara |
| Las casas y el pozo "no se ven como los del juego" | Construcciones hechas a mano con cubos | Piezas oficiales (`data/minecraft/structure/village/…`) con sus modelos de bloque: `generar-aldea.py` |
| El ensamble pone solo calles, ninguna casa | Las casas van dentro de la caja de 16×16 de la calle y se revisaba choque contra todo | Regla del juego: si la unión cae dentro del padre, el hijo cabe en la caja del padre sin chocar con sus hermanos |
| No sale ningún farol en las calles | La caja de la calle mide 2 de alto y el farol 4 | `use_expansion_hack`: estirar hacia arriba la caja de las calles (`AMPLIAR_CALLES`) |
| `KeyError: 'Name'` al leer una pieza | Desde la 26.x la paleta usa `id` y `properties` | Leer las dos formas |
| Vidrios y algunos bloques sin cuadros | En 26.x una textura del modelo puede ser `{ sprite, force_translucent }` | `resolver()` toma `sprite`; `force_translucent` → malla transparente |
| Zanahorias, troncos o pasto sin dibujar | El estado viene sin propiedades (salió de un procesador o de un `final_state`) | Valores por omisión del juego (`DEFECTOS`) al buscar la variante |
| Las escaleras no se pueden pisar | `'air' in 'oak_stairs'` (la lista de bloques sin choque se comparaba por subcadena) | Comparar nombres exactos o por terminación (`sin_choque`) |
| El creeper se para entre los árboles | El bosque llegaba hasta donde se para | Bosque a 24 bloques de la granja; el creeper sale a 24 de Alex y se para a 15 |
| Tras el bosque se ve el piso plano infinito | El bosque estaba en la orilla de la rejilla | Margen de 40 bloques alrededor de la aldea |
| En la toma a ras de pasto la cámara queda enterrada en pasto alto | Pasto denso alrededor de la cámara | El llano entre bosque y granja lleva pasto bajo y ralo (en el generador) |
| Las tomas aéreas salen lavadas por la niebla | Niebla pensada para tomas a ras de piso | Niebla según la altura de la cámara (`motor.ts`) |
| Subí el peso de un tramo y las capturas o el video salen igual | El peso es scroll de la web; `__irT` y el `dur` del plan saltan directo a `T` | Compruébalo con `__tramos()`; para el video, más `dur` en ese tramo del plan |
| En el video vertical los subtítulos quedan chicos, abajo a la izquierda, bajo la descripción de TikTok | El layout de la web | `?video` (lo pone `grabar-video.cjs`): clase `.video`, subtítulos grandes y centrados al 58 % de alto |
| La flecha y las chispas tapan "Un solo disparo" (T 17.6–19.7) en la web | La flecha pasa por la esquina de abajo, donde viven los subtítulos | En video ya no (subtítulos al centro). **En la web sigue pendiente**: subir los subtítulos en ese capítulo o moverlo a T ≥ 19 |
| En vertical, T ≈ 17.3 queda un cuadro casi todo cielo con una astilla de flecha | La toma "pasa junto a la cámara" se encuadró para 16:9 | **Pendiente.** En el video, que ese tramo dure poco (≤ 1.6 s) o recorta desde 17.4 |
| Un video salió borroso o a menos de 1080 de ancho | El motor limita la densidad a 1.5 | La URL lleva `?video` (el script lo agrega); con `--densidad 2` y `--tam 540x960` sale a 1080×1920 |
