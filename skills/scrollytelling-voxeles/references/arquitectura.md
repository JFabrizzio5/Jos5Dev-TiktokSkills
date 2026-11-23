# Arquitectura: del scroll al cuadro (modo recorrido)

Esto describe `plantilla-recorrido/`. El modo película mueve un tiempo en segundos en vez de
paradas: ver `pelicula.md`.

## Flujo

```
scroll ─▶ Lenis (suaviza) ─▶ ScrollTrigger (pin + scrub 0.3) ─▶ línea de tiempo GSAP
        ─▶ anima prog.u (0..1) y prog.t (0..FIN) ─▶ aplicar() ─▶ motor.estado + texto del DOM
requestAnimationFrame ─▶ motor.dibujar() ─▶ mundo.actualizar(cámara, t, u) ─▶ render
```

La línea de tiempo no toca nada 3D: solo mueve números. El motor corre su propio
`requestAnimationFrame` y lee `estado` en cada cuadro. Gracias a eso:
- `window.__irA(t)` puede saltar a cualquier punto (solo hay que poner el scroll en su lugar);
- el fondo sigue vivo (agua, portal, partículas, vaivén) aunque el scroll esté quieto;
- se puede grabar cuadro por cuadro con un reloj virtual (ver `extras-jos5smp.md`).

Lenis necesita tres líneas para ir junto con ScrollTrigger:
```ts
lenis.on('scroll', ScrollTrigger.update)
gsap.ticker.add((t) => lenis.raf(t * 1000))
gsap.ticker.lagSmoothing(0)
```

## La línea de tiempo (main.ts)

- Unidad 0..1: entrada desde el hero (`u`). Las palabras del título salen, el velo se aclara y la
  cámara baja de `HERO` a la parada 0. `.historia` aparece en 0.75.
- Desde 1: un tramo por parada. El tramo k dura `DURACION[k]` y empieza en `INICIO[k]`. Durante el
  tramo, `t` va de k a k+1.
- Al final, 0.15 de margen para que la última parada no se suelte de golpe.
- Largo total del pin: `innerHeight * SCROLL * TOTAL` px. Sube `SCROLL` para que todo vaya más lento;
  sube un `DURACION[k]` para darle más scroll solo a ese tramo (por ejemplo, una parada con escena).

Todos los `fromTo` llevan `immediateRender: false`: sin eso GSAP aplica el valor inicial de cada
tramo al crear la línea de tiempo y gana el último, así que la página arrancaría en la última parada.

## Los tramos (mundo.ts)

`tramo(t)` → `{ k, s, q }`: parada k, avance dentro del tramo `s` (0..1) y la parte quieta `q = QUIETO[k]`.

- `s < q`: **quieto**. La cámara se desliza de `desde` a `hasta` (lerp con smoothstep). Es el rato
  para leer el texto.
- `s ≥ q`: **viaje**, con `r = (s − q) / (1 − q)` de 0 a 1.
  - `camino`: curva Catmull-Rom centrípeta por `hasta` de k → puntos intermedios → `desde` de k+1,
    para la posición y para el punto al que mira (dos curvas). El fov sube hasta 10° a medio vuelo
    (se siente velocidad).
  - `portal`: dos curvas. Entrada (r 0..ENTRA): de `hasta` hasta el plano del portal. De ENTRA a SALE
    la pantalla queda cubierta (en r = 0.5 cambia la zona). Salida (SALE..1): desde el portal de la
    zona nueva hasta `desde` de k+1. El fov sube hasta +32° al entrar (efecto de "jalón").
- Última parada: `QUIETO = 1` (no tiene viaje).

`paradaDe(t)` decide el texto: cambia a la mitad del viaje, justo cuando el portal cubre la pantalla.

Las curvas son **centrípetas** (`'centripetal'`): con puntos desiguales no hacen rizos ni se pasan
de largo, como sí pasa con la Catmull-Rom uniforme.

## Agregar cosas

**Una parada en la misma zona**: agrega la pose en `PARADAS`, un `camino` en `TRANSICIONES` (desde la
anterior), una entrada en `QUIETO`, y en `main.ts` un `PASOS` y un `DURACION`. Encuadra con
`__irA(k + 0.2)` y revisa el vuelo con valores entre `k − 0.5` y `k`.

**Una zona nueva**: un generador en `zonas.ts` que regrese una `Zona` (agrega su nombre al tipo), su
fábrica en `Mundo.construir`, y un portal en cada lado (`marcoPortal` en ambas zonas) con su centro
en `PORTALES`. La transición es `{ tipo: 'portal', entrada, salida }`: la entrada termina en el plano
del portal de la zona vieja y la salida empieza en el plano del portal de la nueva.

**Un vuelo sin portal entre zonas** (p. ej. bajar por un pozo a una cueva): mejor que sea la misma
rejilla. Jos5-SMP lo hace así: la mina está debajo de la aldea en la misma zona y la niebla se
mezcla a la de cueva según la altura de la cámara (`cueva.bajoTierra` en su `mundo.ts`). El costo:
una rejilla tiene un solo `Ambiente`, así que los dos espacios comparten el color de la luz de
bloque (ver `voxeles-y-luz.md`). Si necesitan luz distinta, sepáralos en dos zonas.

## Encuadrar

El mundo es determinista, así que una pose bien encuadrada se queda bien. Herramientas de
desarrollo (en la consola o con `page.evaluate` desde Playwright):

| Ayuda | Qué hace |
|---|---|
| `__irA(t)` | Pone el scroll en el punto `t` del recorrido (`k + 0.2` = parada k; `k + 0.62` = media travesía) |
| `__pose()` | `{ zona, pos, mira }` de la cámara ahora mismo, redondeado, para copiarlo a `PARADAS` |
| `__probar(pos, mira, zona?)` | Deja la cámara fija en esa pose (para probar encuadres sin editar código); `__probar()` la suelta |
| `__revisar()` | Paradas con la cámara dentro de un bloque o con algo sólido entre la cámara y su punto de mira |
| `__motor`, `__lenis` | Acceso directo para depurar |

Flujo para encuadrar una parada: `__irA(k + 0.2)`, captura, `__probar([...], [...])` con ajustes,
captura, y cuando quede, copia la pose a `PARADAS` (relativa a un punto con nombre con `mas()`).
El punto de mira va en el aire frente a lo que enfocas: si cae dentro del suelo, `__revisar`
siempre lo marca tapado.

## Capas del motor (motor.ts)

Un solo `WebGLRenderer` con `autoClear = false`:
1. `render(mundo.escena, cámara)`.
2. Si `mundo.cruce > 0`: plano de pantalla completa con `materialCruce` (cámara ortográfica).
3. Velo: plano de pantalla completa con mezcla premultiplicada (`CustomBlending`, `One`,
   `OneMinusSrcAlpha`). `uVelo` oscurece parejo (hero); `uDegr` oscurece abajo y a la izquierda
   (donde va el texto del recorrido).
4. (Opcional) Objeto que flota: `clearDepth()` y luego su propia escena y cámara, para que el mundo
   nunca lo tape. Jos5-SMP lo usa para la cabeza y el ítem (`motor.ts` de ese proyecto).

El tamaño sale de un `ResizeObserver` sobre el contenedor del canvas, no de `window.resize`
(ver `trampas.md`). Con `motor.quieto = true` (movimiento reducido) dibuja un solo cuadro con el
tiempo en 0 y solo vuelve a dibujar al cambiar de tamaño o al regresar a la pantalla.
`VELO_HERO` (en `motor.ts`) es el velo del hero: súbelo si el título no se lee sobre la escena y
bájalo si la escena ya es oscura y se ve apagada.
