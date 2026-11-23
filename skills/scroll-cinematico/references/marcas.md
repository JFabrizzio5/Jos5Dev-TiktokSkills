# Tokens de diseño de las dos webs

Para hacer algo "como rankit" o "como cometax", copia sus tokens a `:root` de `plantilla/estilos.css`.
Las dos marcas son del mismo dueño y comparten violeta.

## rankit.pro (`BaseEditorial.vue`)

| Token | Valor |
|---|---|
| Fondo | `#050505`; tarjetas `#0a0a0a` con borde `#262626`; menú `#0b0b0b` |
| Neón | `--neon: #bf00ff`; contraluz del 3D `#d25bff`; brillo radial `rgba(191,0,255,.34)` |
| Gris y líneas | `rgba(255,255,255,.55)`, `rgba(255,255,255,.1)` |
| Títulos | **Chakra Petch** 700 *itálica*, MAYÚSCULAS, `line-height .88`, `letter-spacing -.03em`; tamaños 17vw / 13vw / `min(200px, 19vh)` |
| Cuerpo | **Archivo** |
| UI y kicker | 12 px, 600–700, `letter-spacing .12–.3em`, mayúsculas; kicker en neón |

Componentes: botón inclinado `skewX(-10deg)` con el texto enderezado y brillo que cruza al pasar el mouse (0.7 s);
retícula de 40 px a `rgba(255,255,255,.035)`; enlaces con corchetes «[ ]» al pasar el mouse; tarjetas que suben 4 px
con borde neón; íconos Phosphor cargados al final.

## cometax.click (`index.html`)

| Token | Valor |
|---|---|
| Fondo y hoja | `--bg #060608`, `--sheet #f4f4f6`, `--ink #0b0b0f`, `--ink2 #55545f`, `--mut #9a99a6` |
| Acentos | `--violet #7c3aed`, `--lav #c4b5fd`, `--amber #fbbf24`, `--cyan #22d3ee`; progreso `#7c3aed → #d946ef` |
| Tarjetas y líneas | `--card rgba(18,18,22,.86)`, `--line rgba(255,255,255,.08)`, `--line2 .16` |
| Radios | 36 / 28 / 20 px; `--pad clamp(16px, 3vw, 28px)` |
| Títulos | **Archivo Black** *itálica* MAYÚSCULAS con `scaleX(1.1)` y `letter-spacing -.04em` (en su propio bloque) |
| Cuerpo | **Space Grotesk** 400/500/600 |
| Etiquetas | monoespaciada del sistema, 10–12 px, `letter-spacing .14–.32em` |

Componentes: botones píldora (claro, oscuro, fantasma), nav flotante en píldora con `blur(14px)` (sólida en lite),
grano SVG `feTurbulence` al 7 % y viñeta radial.

**Violeta con medida** (lo pidió el dueño): fondos negros o grafito, violeta solo en acentos (puntos, kicker, plan
recomendado, brillos suaves, degradado del título); ni todo morado ni todo gris. Videos de fondo visibles (~0.8 de
opacidad). La plantilla ya viene con estos colores.
