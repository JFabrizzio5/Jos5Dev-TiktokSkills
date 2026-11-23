# Recetas de cometax.click (HTML estático, sin librerías de scroll)

Fuente: `~/Documents/GitHub/CometaX/index.html` (hero «El edificio», vitrina, apariciones) y
`~/Documents/GitHub/CometaX-Hero-Opciones/` (hero-a = película, hero-b = plano SVG). Todo lo de aquí ya está
en `plantilla/js/`, con los arreglos marcados.

## Escena fija y progreso

- `section{height:560vh}` (520 vh en ≤ 820 px) con `.fijo{position:sticky; top:0; height:100svh}`.
- `p = clamp(-rect.top / (offsetHeight - innerHeight))`.
- Suavizado propio: `p += (objetivo - p) * min(1, dt * 7)`; se iguala cuando la diferencia es < 0.0004.
- La vitrina va **sin** suavizado (`apply()` directo en el evento `scroll`): para objetos que el usuario
  "maneja", la inercia se siente lenta. En la plantilla: `escena(sec, { suavizado: 0 })`.
- Tramos: `seg(p, a, b) = clamp((p - a) / (b - a))` con smoothstep `x²(3 − 2x)` o cúbica in-out.

## Película por cuadros (hero «El edificio»)

| Dato | Valor en el sitio |
|---|---|
| Cuadros | 190 JPG de 1120×630, ~23 KB c/u, **4.4 MB** en total |
| Ventana inicial | escritorio `min(26vw, 420px)`, celular `62vw`; alto `min(w·1.42, 62vh)`; esquinas de 14 px |
| La ventana se abre | primer 10 % del progreso, con `clip-path: inset(iy ix iy ix round r)` |
| Título partido | `e · innerWidth · 0.3` hacia los lados; en celular ±30 vh vertical |
| Capítulos | 0.10–0.155, 0.17–0.24, 0.34–0.58, 0.63–0.70, 0.75–0.81, 0.84–0.90, 0.925–1.2; fundido 0.03 y 18 px |
| Pista "Scroll to continue" | se apaga entre 0.88 y 0.92 |

- **Precarga:** pasada gruesa (1 de cada 8) y luego el resto, **4 descargas en paralelo encadenadas**
  (`onload → siguiente`). Mientras falta un cuadro se dibuja el más cercano ya cargado.
- **Dibujo:** cuadro A y, encima, el siguiente con `globalAlpha = u` (fundido entre vecinos); `cover` con
  sobreescaneo ×1.03; solo repinta si cambia `round(f · 4)`.
- **Producción:** `CometaX-Hero-Opciones/hero-a/armar.sh`: ffmpeg arma un 1280×720 a 24 fps con `zoompan`
  (zoom lento sobre fotos fijas) y `xfade` de 0.5 s, y luego `fps=190/DUR, scale=1120:630, -q:v 7`. En la
  plantilla: `scripts/armar-cuadros.sh`.
- **Arreglos en la plantilla:** en lite el sitio bajaba ~38 imágenes (la pasada gruesa se sumaba) y no 16–19;
  ahora en lite solo baja 1 de cada `pasoLite`. El rAF se detiene al llegar.
- Gancho de prueba del sitio: `window.__faGo(p)`; en la plantilla, `__ir('hero', p)`.

## Capítulos por rango

```js
const k = clamp((p - desde) / 0.03) * (1 - clamp((p - hasta) / 0.03))
el.style.opacity = k; el.style.translate = `0 ${(1 - k) * 18}px`; el.classList.toggle('on', k > 0.5)
```
`.on` activa `pointer-events` (el CTA final solo recibe clics cuando se ve).

## Vitrina: laptop y celular en CSS 3D

- `.showcase{height:480vh}` (420 vh < 900 px). Escena `perspective: 2600px; transform-style: preserve-3d`.
- Laptop de 1184 px: tapa 1084×706 con `transform-origin: 50% 100%` (bisagra), frente y reverso con
  `backface-visibility: hidden`, cantos con `rotateY(90deg)`, base con `rotateX(90deg)`.
- Celular 300×622 con capas `translateZ(-3…-12px)` para que se vea el canto al girar (en lite, una).
- Todo se escala con `scale(min(anchoEscenario / 1720, altoEscenario / 1080))`.
- La captura larga se "desplaza" con `translate3d(0, -rango · k, 0)`, `rango = alto img − alto pantalla`,
  **solo hasta 80–90 %** para no enseñar el pie negro de la web.
- Cambio de producto: `bache = sin(π · sw)` cierra la tapa a medias (−55°), baja el rig y el celular gira
  `sw · 360°`. Texto, URL y pestaña cambian de golpe en el punto más cerrado (0.52–0.53).
- Pestañas: `scrollTo({ top: inicioSección + total · data-ir, behavior: 'smooth' })` (0.1 y 0.66).
- Paralaje del mouse solo con `(hover: hover)` y fuera de lite; un rAF por movimiento, sin bucle fijo.
- Capturas con `data-src` + IO `rootMargin: '300px 0px'`; videos de fondo `preload="none"` y nunca en lite.
- Celular: texto arriba (`top: 90px`, descripción a 3 líneas, sin CTA), escenario abajo (`top: 47%`).

## Plano SVG que se dibuja (hero-b)

- `stroke-dasharray = stroke-dashoffset = getTotalLength()` y `offset = L · (1 − k)`.
- `q = 0.08 + p · 0.92` para que el primer instante ya enseñe algo.
- Piso i: contorno en `a = 0.08 + i · 0.105` (dura 0.07), relleno de `a + 0.05` a `a + 0.105`; techo 0.72–0.80,
  estrella 0.80–0.88. "Solo código, casi no pesa".
- Con movimiento reducido, `p = 1`: todo dibujado.

## Modo ligero (en el `<head>`)

Ver el `<script>` de `plantilla/index.html`. Qué cambia en lite: nav sin `backdrop-filter`, `.aparece` visible
sin transición, sin animaciones continuas, celular con un solo canto, menos cuadros en el hero, sin videos ni
Three.js.

## Fondo continuo en páginas largas

`main` con un degradado y estrellas `radial-gradient` en `::before` + orbes violeta. **Las secciones oscuras
van sin fondo propio**: si una lo tiene, tapa el resplandor de la anterior y se ve la costura.
