# Efectos y shaders (efectos.ts, motor.ts)

## Portal (materialPortal)

`ShaderMaterial` sobre un plano del tamaño del hueco. El truco para que un shader se vea pixel art:
**cuantizar todo**:
- coordenadas: `q = floor(p * 16) / 16` con `p` en bloques (16 px por bloque, como las texturas);
- tonos: `v = floor(v * 5) / 4` (5 niveles);
- ruido por píxel que cambia 6 veces por segundo (`floor(t * 6)`), no continuo.

Colores: todos en `PALETA_PORTAL` (`efectos.ts`): `oscuro` y `claro` (los extremos del remolino),
`destello` (los brillos), `halo` y `particulas`. Cambiando esa constante cambia el portal completo,
el cruce a pantalla completa incluido. El marco es otra cosa: es un bloque (obsidiana) con su textura.
Para otro tipo de portal (agua, fuego, estrellas) cambia `remolino()` pero conserva la cuantización.
Jos5-SMP tiene también el portal del End: estrellas por capas en espacio de pantalla (`gl_FragCoord`),
que no se deforman con la perspectiva.

Va con `depthWrite: false`, `side: DoubleSide`, un `halo3D` con `alFrente` y partículas. El hueco
también es una fuente de luz de bloque (nivel 11, o el `luz` que le pases; 0 = no alumbra).

## Color en los shaders propios (`crudo`)

Los `ShaderMaterial` de las plantillas no convierten su salida a sRGB (no incluyen
`colorspace_fragment`). `new THREE.Color('#4f8fe6')` guarda el color en espacio lineal, así que en
uno de estos shaders se vería bastante más oscuro que el hex. Usa `crudo(hex)` (en `efectos.ts`),
que guarda el valor tal cual: el hex que escribes es el que se ve. Los materiales normales de three
(`MeshBasicMaterial`, `SpriteMaterial`, la niebla, `scene.background`) sí convierten: ahí usa colores
normales.

## Cruce a pantalla completa (materialCruce)

Plano de 2×2 con `gl_Position = vec4(position.xy, 0, 1)`, sin profundidad. `uFuerza` 0..1:
- la orilla se cubre antes que el centro (`cubre = fuerza × 1.6 − (0.9 − borde) × 0.9 × (1 − fuerza)`),
  así se siente que el portal te envuelve en lugar de un fundido plano;
- el remolino se tuerce más mientras más fuerza (giro que crece hacia el centro).

`mundo.cruce` lo calcula a partir del avance del viaje; la zona cambia en r = 0.5, cuando ya vale 1.

## Cielo (materialCielo)

Esfera de radio 700 con `side: BackSide`, `depthWrite: false`, `fog: false`, `renderOrder = -2` y
`onBeforeRender` que la pega a la cámara (nunca se alcanza la orilla). Degradado de horizonte a
cenit; debajo del horizonte, el color del horizonte un poco más oscuro (para islas flotantes).
La cámara necesita `far` mayor al radio (la plantilla usa 1500).

Jos5-SMP agrega: sol con su textura en mezcla aditiva, nubes como `InstancedMesh` de cajas planas y
cielo del End con aurora de rayas y estrellas.

## Niebla y fondo

Cada zona: `escena.fog = new Fog(color, cerca, lejos)` y `escena.background` del mismo color, así la
niebla se funde con el fondo y esconde la orilla del mundo. Valores de referencia: día 60–190,
cueva 14–70. Para pasar de superficie a cueva dentro de la misma zona, interpola color, cerca y
lejos según la altura de la cámara (Jos5-SMP, `def.cueva` en `mundo.ts`).

## Halos (halo3D)

`Sprite` con un degradado radial y mezcla aditiva. Con `alFrente > 0` el sprite se adelanta hacia la
cámara en cada cuadro (hasta la mitad de la distancia): sin eso el plano del sprite atraviesa los
bloques de alrededor y se ve un corte diagonal. Las antorchas parpadean variando la opacidad con un seno.

## Partículas (particulas)

`Points` con todo el movimiento en el vertex shader: cada partícula tiene una fase, sube (o cae) con
`fract(fase + t × vel / alto)`, oscila un poco en x/z, y su tamaño depende de la distancia. El
fragment las recorta cuadradas (`max(|q.x|, |q.y|) > 0.5 → discard`), que es lo que las hace ver
"de bloques". Mezcla aditiva y `depthWrite: false`.

## Velo y degradados (motor.ts)

Plano de pantalla completa con mezcla premultiplicada (`CustomBlending`, `OneFactor`,
`OneMinusSrcAlphaFactor`):
- `uVelo`: oscuro parejo. 0.55 en el hero (para leer el título), baja a ~0.08 al entrar.
- `uDegr`: degradado abajo (y a la izquierda en escritorio) donde va el texto. Sube de 0 a 1 al entrar.

Es mejor que un degradado en CSS encima del canvas: queda en el mismo cuadro que el mundo, sin capas
extra de composición, y se anima con el mismo estado.

## Entrada del texto

- Títulos del hero y de secciones: `SplitText.create(el, { type: 'words,chars', mask: 'chars' })` y
  `from(chars, { yPercent: 115, stagger: 0.03 })`: las letras suben desde una máscara.
- Texto del recorrido: todas las paradas apiladas en la misma celda de un grid (`.pila > * { grid-area: 1/1 }`)
  y se alterna la clase `.activo` (opacidad + translateY con transición CSS). No hay que medir alturas
  y el contenedor mide lo que el texto más largo.
