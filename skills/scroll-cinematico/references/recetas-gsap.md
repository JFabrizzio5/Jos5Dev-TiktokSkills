# Recetas con GSAP (rankit.pro, LandingK)

Fuente: `~/Documents/GitHub/RanKitLaravel/resources/js/Pages/Propuestas/LandingK.vue` (la ruta `/` en vivo
desde el 11-nov-2026) y `resources/js/Components/Propuestas/` (`animaciones.ts`, `recorridoEscenas.ts`,
`logo3d.ts`, `objetos3d.ts`, `useCerca.ts`, `ContadorRodante.vue`). Versiones juntas: **gsap 3.15.0** (trae
ScrollTrigger y SplitText), **lenis 1.3.27**, **three 0.186.1**.

## Arranque (`useAnimaciones`, `animaciones.ts`)

1. `gsap.registerPlugin(ScrollTrigger, SplitText)`.
2. Con `prefers-reduced-motion`: quita `.preparando` y no anima nada.
3. `gsap.context(...)` para limpiar al desmontar.
4. Espera las fuentes del hero con tope: `Promise.race([document.fonts.load('700 1em "Chakra Petch"'), …, espera(800)])`.
   Sin eso hay brinco (CLS) y SplitText corta mal los renglones.
5. Arma el hero (el pin) y llama `ScrollTrigger.sort()` + `refresh()`.
6. Los efectos de abajo se arman **en pedazos de ~20 ms** en `requestIdleCallback` (máx. 1.5 s), cediendo el
   hilo con `scheduler.yield` o `setTimeout 0`. Luego otra vez `sort()` + `refresh()`, y otro `refresh()` en
   `document.fonts.ready`.
7. Respaldo en CSS: `.preparando [data-intro]{visibility:hidden; animation: mostrar 0s 3s forwards}`. Si el JS
   falla, todo aparece a los 3 s.

**Lenis:** existe (`lerp .13, wheelMultiplier 1.15, anchors { offset: -84 }`, conectado con
`lenis.on('scroll', ScrollTrigger.update)` + `gsap.ticker` + `lagSmoothing(0)`), pero **la K lo apaga**:
"con inercia se sentía lento". Por defecto, scroll nativo.

## Hero con pin: la cámara entra al logo 3D

"TORNEOS / [logo] / EN VIVO": la pantalla se queda fija, las palabras se van arriba y abajo, el logo crece ×7
como si la cámara lo atravesara y entra el recorrido. Pin de 2.5 pantallas (`0.55 + n · 0.65` con n = 3 escenas),
unos 60 vh por unidad del timeline.

```ts
const tl = gsap.timeline({
  scrollTrigger: { trigger: hero, start: 'top top', end: () => `+=${innerHeight * (0.55 + n * 0.65)}`,
    scrub: 0.25, pin: true, anticipatePin: 1, invalidateOnRefresh: true,
    onUpdate: (self) => { const real = scrollY > 0 ? self.progress : 0; if (real > 0) empezarACargar() } },
  defaults: { ease: 'none' },
  onUpdate: () => {   // la salida del logo se calcula de time(), no con un tween (ver trampas)
    const o = 1 - gsap.utils.clamp(0, 1, (tl.time() - 0.55) / 0.45)
    lienzo3d.style.opacity = o; escena3d.pausar(o < 0.01)
  },
})
  .fromTo(palabra1, { yPercent: 0, opacity: 1 }, { yPercent: -160, opacity: 0, duration: 0.8, immediateRender: false }, 0)
  .fromTo(palabra2, { yPercent: 0, opacity: 1 }, { yPercent: 160, opacity: 0, duration: 0.8, immediateRender: false }, 0)
  .fromTo(enc, { alto: () => base() }, { alto: () => base() * 7, duration: 1, ease: 'power2.in', onUpdate: encuadrar }, 0)
  .to(velo, { opacity: 0.15, duration: 1 }, 0)
  .to(historia, { autoAlpha: 1, duration: 0.4 }, 0.75)
  .fromTo(avance, { t: 0 }, { t: n, duration: n, immediateRender: false, onUpdate: () => portal.pinta(avance.t) }, 1)
  .to({}, { duration: 0.2 })   // pausa final
```

- El hero arranca con el **SVG plano**; Three.js (~150 KB gz) se pide cuando la página cargó y el navegador está
  libre, o al primer toque/scroll. Las fotos del recorrido, con el primer `pointermove/pointerdown/keydown/wheel/
  touchstart` o el primer progreso real, o 3 s después de `load`.
- Con movimiento reducido no se monta el recorrido (va como lista en rejilla) y **ni se baja Three.js**.

## Encuadrar un objeto Three.js en un hueco del DOM

El canvas cubre todo el hero; el 3D no sabe nada del scroll, solo recibe "dónde y de qué tamaño" en píxeles:

```ts
const altoMundo = 2 * distancia * Math.tan(THREE.MathUtils.degToRad(camara.fov / 2))
const px = h / altoMundo                       // px por unidad a la profundidad del objeto
marco.scale.setScalar(enc.alto / (100 * px))   // el modelo mide 100 u
marco.position.set((enc.cx - w / 2) / px, -(enc.cy - h / 2) / px, 0)
```
Densidad `min(dpr, innerWidth < 768 ? 2 : 1.5)`, `NeutralToneMapping` ("ACES lo lava hacia rosa"), pausa con IO
y `document.hidden`. Corre a la frecuencia de la pantalla: "a 30 cuadros el vaivén se veía a saltos".

## Portal entre fotos (recorrido)

Implementado en `plantilla/js/portal.js` (no necesita GSAP: en rankit.pro lo mueve `avance.t` del timeline).
Números del sitio: fotos de 1920×1086 (escritorio) y 720×1280 (celular, `matchMedia('(max-width: 767px)')`),
zoom de la foto actual con tope ×3.2, densidad 1.5, `imageSmoothingQuality 'medium'`. Antes eran 16 cuadros
prerenderizados por transición (2.7 MB) y "la imagen pulsaba": dibujarlo en vivo lo resolvió.

## Objeto 3D por escena (control → balón → trofeo)

Un solo canvas para todos ("nunca hay dos a la vez"). Entra con `e = suave((t − (i−1) − 0.55) / 0.25)` y sale
con `s = suave((t − i − 0.08) / 0.25)`, solo `transform` y `opacity`:
`translateY((1−e)·46px) scale((0.62 + 0.38e)·(1 + 0.75s)) rotate((1−e)·−9 + s·5 deg)`, opacidad `e·(1−s)`.
Modelos importados dinámicamente y shaders compilados en segundo plano con `renderer.compileAsync` (antes había un
tirón de 50–80 ms). Sin WebGL: `<img>` con la foto recortada.

## Efectos por atributo (`data-anim`)

Disparo: `{ trigger: el, start: 'top 85%', once: true }`.

| `data-anim` | Efecto | Parámetros |
|---|---|---|
| `letras` | SplitText por letras con máscara de renglón | `type: 'lines,words,chars'`, `mask: 'lines'`, yPercent 115, 1 s, `expo.out`, stagger .022 |
| `lineas` | Renglones que suben | yPercent 105, 1.1 s, stagger .09 |
| `subir` | Aparece subiendo | y 50, `autoAlpha`, 1.1 s, `power3.out`, `top 90%` |
| `escalonar` | Los hijos entran uno tras otro | y 70, stagger .12, `clearProps` |
| `desde-izq` / `desde-der` | Palabra gigante que llega de un lado | xPercent ±28 → 0, scrub, `top bottom` → `top 35%` |
| `crecer` | Video que crece al entrar | scale .55 → 1, scrub, `top bottom` → `center center` |
| `revelar` | Imagen que se destapa | `clip-path: inset(100% 0 0 0)` → 0, 1.4 s, `expo.inOut` |
| `llenar` | Palabras de gris a blanco con el scroll | opacity .2 → 1, scrub, `top 85%` → `bottom 55%` |
| `paralaje` | Paralaje | yPercent = `data-velocidad` (−15), scrub |
| `cinta-velocidad` | Cinta que se inclina con la velocidad | `quickTo('skewX')`, clamp ±14, `getVelocity() / −220`, vuelve a 0 a los 140 ms |
| `carril` | Pin con movimiento horizontal | x = −(scrollWidth − clientWidth), scrub .8, pin |

```ts
cada('[data-anim="letras"]', (el) => SplitText.create(el, {
  type: 'lines,words,chars', mask: 'lines', autoSplit: true,
  onSplit: (s) => gsap.from(s.chars, { yPercent: 115, duration: 1, ease: 'expo.out', stagger: 0.022, scrollTrigger: alEntrar(el) }),
}))
cada('[data-anim="carril"]', (el) => {
  const c = el.querySelector('[data-carril]'), r = () => Math.max(0, c.scrollWidth - el.clientWidth)
  gsap.to(c, { x: () => -r(), ease: 'none', scrollTrigger: { trigger: el, start: 'top top', end: () => `+=${r()}`, scrub: 0.8, pin: true, anticipatePin: 1, invalidateOnRefresh: true } })
})
```

Entrada del hero (al cargar, no con el scroll): SplitText por letras desde yPercent 115, stagger .03, 0.8 s,
`expo.out`; dura ~1 s (antes 2 s y "el scroll no respondía hasta que terminaba").

## Odómetro y otros baratos (sin GSAP)

- **Contador rodante:** columnas 0–9 con `translateY(-d em)`, 1400 ms `cubic-bezier(.2,.8,.2,1)`, retraso
  `i · 90 ms`, IO `threshold .4` una vez; `aria-label` con el número y columnas `aria-hidden`.
  En `plantilla/js/aparecer.js`.
- **Barra que se llena:** IO `threshold .4`, `width 0 → 100%` en 1800 ms (aquí sí `width`: es una vez, no con scroll).
- **Nav:** sólida con `scrollY > 8`, **sin `backdrop-blur`** (encima de video cuesta). El botón de WhatsApp aparece
  hasta que termina el recorrido (progreso > 0.985): en el hero tapaba los CTA.
- **Inclinación con el mouse:** solo `pointerType === 'mouse'`; variables `--ry = x·10deg`, `--rx = −y·8deg` con
  `perspective(900px)` y transición de 0.6 s.
- **Fuentes sin brinco:** `@font-face` de respaldo con `size-adjust` medido (Arial 98.2 % para Archivo, 95 % para
  Chakra Petch).
- **Vite en Laravel:** `Vite::usePrefetchStrategy(null)` en la ruta de la landing; si no, bajaba ~100 archivos de
  toda la app y en celular le quitaba red.
