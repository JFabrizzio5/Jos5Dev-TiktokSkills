---
name: scroll-cinematico
description: Landings que avanzan con el scroll como rankit.pro y cometax.click - escenas fijas (sticky/pin) con un solo número de progreso, película por cuadros en canvas (estilo Apple), viaje entre fotos por un "portal", laptop y celular en CSS 3D con la web desplazándose adentro, SVG que se dibuja, capítulos de texto, contadores, apariciones y modo ligero para equipos modestos. Plantilla sin dependencias y recetas con GSAP. Úsala SIEMPRE que pida una landing o hero "con scroll", "como la de rankit" o "como la de cometax", "que se mueva al bajar", "scrollytelling", "efecto Apple", "sticky", "pin", "parallax", "que la laptop se abra", "que se vea la web en un celular 3D", "animaciones al hacer scroll", o mejorar el rendimiento de una página con animaciones de scroll, aunque no diga "scroll". Para mundos de bloques estilo Minecraft usa scrollytelling-voxeles.
---

# Landings con scroll cinematográfico

Lo que el usuario hizo en **cometax.click** (HTML estático, sin librerías de scroll) y en **rankit.pro**
(Vue + GSAP ScrollTrigger), destilado en recetas que se reusan. La plantilla `plantilla/` trae las de
cometax.click funcionando sin dependencias; las de rankit.pro (con GSAP) están en `references/recetas-gsap.md`.

## La idea que sostiene todo

Una **escena** es una sección que mide varias pantallas (`--alto: 480vh`) con un hijo `position: sticky`
de una pantalla. El scroll se vuelve **un solo número** `p` de 0 a 1, y cada efecto lee su tramo con
`seg(p, a, b)` + una curva (`suave`, `cubica`). Nada guarda estado: todo se recalcula desde `p`, así se puede
regresar, saltar con `__ir('id', p)` y capturar.

```js
escena(sec, { pinta: (p) => { tapa.style.transform = `rotateX(${lerp(-86, 14, cubica(seg(p, 0, 0.14)))}deg)` } })
```

## Elige la receta

| Quiere… | Receta | Peso | Dónde |
|---|---|---|---|
| Un hero tipo comercial que avanza con el dedo | **Película por cuadros** (canvas, 120–190 JPG, fundido entre vecinos, ventana que se abre) | 2.5–4.5 MB | `js/cuadros.js` + hero de `main.js` |
| "Viajar" de una escena a otra con pocas fotos | **Portal**: la cámara se acerca a un punto y por ahí se abre la siguiente foto | 4 fotos | `js/portal.js` |
| Enseñar su producto o sus webs | **Vitrina**: laptop y celular en CSS 3D, la captura larga se desplaza adentro, cambio de producto con giro | capturas ~1 MB | `js/vitrina.js` |
| Marca sin video ni fotos | **Plano**: SVG que se dibuja con `stroke-dashoffset` | casi nada | `#plano` en `main.js` |
| Textos que entran y salen durante una escena | **Capítulos** `data-desde` / `data-hasta` | — | `js/capitulos.js` |
| Cifras, apariciones, video de fondo | **Contador rodante**, `.aparece`, video perezoso | — | `js/aparecer.js` |
| Hero con logo 3D al que "entra" la cámara, letras enmascaradas, efectos por atributo | **GSAP** (pin + scrub, SplitText, `data-anim`) | +150 KB gz con three | `references/recetas-gsap.md` |

Combínalas: cometax.click es película + vitrina + apariciones; rankit.pro es hero 3D + portal + `data-anim`.
Si ya hay GSAP en el proyecto (Vue/Laravel como rankit.pro), usa sus recetas; si es HTML estático, la plantilla.

## Arranque

1. Copia `plantilla/` a la carpeta del proyecto (o pega sus `js/` en el que ya existe).
2. `bash scripts/demo.sh` genera material de relleno con ffmpeg (~40 s) para verla funcionando ya. Lo real:
   - Hero: `bash scripts/armar-cuadros.sh <video> [cuadros=190]` y ajusta `total` en `main.js`. ¿Solo fotos?
     El mismo script trae la receta de ffmpeg para armar el video con zoom lento y fundidos.
   - Viaje: 4 fotos (1920×1086 en escritorio, 720×1280 en `srcMovil`) y el `portal` de cada una en
     fracciones 0..1 **de la foto** (centro x, y y tamaño w, h; `tipo: 'circulo'` opcional).
   - Vitrina: capturas largas de la web (1040 px de ancho en PC, 278 en celular) en `assets/capturas/`.
3. Sírvela por HTTP (los módulos ES no corren desde `file://`). En esta Mac el Python de Xcode no puede leer
   `Documents`: usa `/opt/homebrew/bin/python3.12 -m http.server <puerto> --directory <carpeta>` en el `launch.json`.
4. Quita del HTML y de `main.js` las escenas que no use. Cambia la marca en los tokens de `:root` (`estilos.css`).
5. Corre **Verificar** antes de entregar.

## Reglas (las dos webs las aprendieron a la mala)

- **Solo `transform` y `opacity` en lo que se mueve con el scroll.** Nada de `blur`, `drop-shadow`, `width` o
  `top` animados: se recalculan cada cuadro y alentan todo. Las sombras van como degradado radial.
- **Un rAF solo mientras la escena se ve** (IntersectionObserver) **y solo mientras falta llegar**; la plantilla
  se detiene cuando `p` alcanza al scroll. cometax.click seguía escribiendo estilos en cada cuadro sin scroll.
- **Canvas con densidad máxima 1.5** y repintado solo si cambió una clave redondeada.
- **Carga diferida agresiva:** al cargar, solo lo del primer pantallazo. Lo demás con `data-src` +
  IntersectionObserver con `rootMargin` (300–800 px), al primer toque o scroll, o en `requestIdleCallback`.
  **Con pin, `loading="lazy"` no basta**: antes de armarse el pin todo queda "a menos de una pantalla".
- **Modo ligero decidido en el `<head>`** antes del primer pintado (`html.lite`, `window.LITE`): movimiento
  reducido, ahorro de datos, 2G, `deviceMemory < 4` o `hardwareConcurrency < 4`; `?lite=1/0` lo fuerza. En lite:
  sin `backdrop-filter`, sin videos, menos cuadros, sin 3D.
- **Movimiento reducido = otra página, no la misma más lenta:** sin sticky (la sección mide `auto`), un cuadro
  representativo (`fijo`) y los textos como lista. cometax.click dejó el hero de 560 vh: no lo repitas.
- **Texto legible:** velo o degradado detrás de cada texto que cae sobre imagen.
- **Celular:** `100svh`, layouts que cambian (título partido en vertical, texto arriba y escenario abajo) y
  escenas ~10 % más cortas.

## Verificar

```bash
PLAYWRIGHT=~/Documents/GitHub/OrbitRun/node_modules/playwright \
  node plantilla/scripts/capturar.cjs "http://localhost:<puerto>/?lite=0" <carpeta> 1280x800 hero:0 hero:0.05 hero:0.3 viaje:0.4 vitrina:0.3 vitrina:0.8
```

- Repite en `390x844` y con `?lite=1`. Imprime errores de consola, si quedó en lite y los KB de la carga inicial
  (referencia de la plantilla: 418 KB normal, 116 KB en lite) y sale con 1 si hubo errores.
- Movimiento reducido: Playwright con `reducedMotion: 'reduce'` y una captura de página completa: nada sticky,
  nada cortado.
- **Mira las capturas** (hoja con `ffmpeg … hstack`): texto encima de algo claro, portal que no abre donde está
  la marca, captura que se sale de la pantalla de la laptop, cuadros negros mientras cargan.

## Referencias

- `references/recetas-cometax.md`: película por cuadros (precarga gruesa → fina, `cercano()`, fundido),
  capítulos, vitrina CSS 3D (tabla de tiempos), plano SVG, modo ligero. Con números reales del sitio.
- `references/recetas-gsap.md`: hero con pin y logo 3D "atravesado" (rankit.pro), portal con GSAP, `data-anim`
  (letras, líneas, subir, escalonar, desde-izq/der, crecer, revelar, llenar, paralaje, cinta-velocidad, carril),
  odómetro, encuadre de un objeto Three.js en un hueco del DOM, arranque en pedazos.
- `references/trampas.md`: los bugs que ya mordieron en las dos webs y cómo se resolvieron. **Léelo antes de depurar.**
- `references/marcas.md`: tokens de diseño de rankit.pro y cometax.click (colores, letras, botones).
