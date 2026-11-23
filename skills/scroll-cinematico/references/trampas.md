# Trampas que ya mordieron (rankit.pro y cometax.click)

| Síntoma | Causa | Arreglo |
|---|---|---|
| Los disparadores de abajo se activan donde no van | El pin se creó después que ellos y no cuentan su espacio | `ScrollTrigger.sort()` + `refresh()` después de crear el pin y de armar lo demás |
| Una animación de scroll arranca desde opacidad 0 | Se creó junto con la entrada y tomó su estado inicial | `fromTo` con `immediateRender: false`; los de scroll se arman después de la entrada (`despues(fn)`) |
| Con `invalidateOnRefresh`, un `.to` arranca de un valor raro | Toma como inicio lo que tenga al refrescar | Siempre `fromTo` |
| El logo gigante se queda encima del recorrido tras cambiar el tamaño o cargar fuentes | `refresh()` regresa el timeline a 0 y lo devuelve **sin disparar los `onUpdate`** | Calcula lo crítico de `tl.time()` en el `onUpdate` del timeline, no en el de un tween |
| Se cargan cosas "porque ya avanzó" sin que nadie haya bajado | Durante `refresh()` ScrollTrigger deshace el pin y avisa un avance falso | `const real = scrollY > 0 ? self.progress : 0` |
| La página no responde al scroll al cargar | Entrada de 2 s que bloquea | Entrada ≤ 1 s; lo pesado en `requestIdleCallback` y en pedazos de ~20 ms |
| SplitText parte una palabra ("PREGUNTA / S") | Solo `type: 'chars'` | `type: 'lines,words,chars'` y esperar las fuentes (con tope de 800 ms) |
| La cursiva se corta en la máscara de renglón | La máscara mide el renglón recto | `padding: .04em .14em .06em` con margen negativo igual en `.linea-mask` |
| Medidas mal a media animación | `getBoundingClientRect` cuenta las transformaciones | `offsetLeft/offsetTop` (`cajaRelativa()`) para posiciones de diseño |
| Texto del botón inclinado se pinta cortado a la mitad | Chrome con opacidad sobre un elemento con `skew` y `overflow` | La transición de opacidad va en un envoltorio, no en el botón |
| Todo se alenta al hacer scroll | `blur`, `drop-shadow` o `backdrop-filter` animados o encima de video | Solo `transform` y `opacity`; sombras como degradado; nav sólida en vez de blur |
| Imágenes "lazy" se bajan al cargar | Antes de armarse el pin todo queda a menos de una pantalla | `data-src` + IntersectionObserver con `rootMargin` propio (300–800 px) |
| La imagen pulsa en las transiciones de fotos | Cuadros prerenderizados con compresión distinta | Dibujar el zoom en vivo en canvas (portal) |
| Tirón la primera vez que sale una foto o un modelo | Decodificación o compilación en el momento | `img.decode()` + `drawImage(im, 0, 0, 1, 1)` al llegar; `renderer.compileAsync` en segundo plano |
| "Con inercia se siente lento" | Lenis o suavizado en algo que el usuario maneja | Scroll nativo; suavizado solo en películas (dt·7) |
| El 3D a 30 cps se ve a saltos | Se limitó la frecuencia para ahorrar | Frecuencia de pantalla, pero pausado fuera de vista y con la pestaña oculta |
| Colores del 3D lavados hacia rosa | `ACESFilmicToneMapping` | `NeutralToneMapping` |
| En celular la landing de Laravel tarda | Vite precarga los ~100 archivos de la app | `Vite::usePrefetchStrategy(null)` en esa ruta |
| El botón flotante de WhatsApp tapa los CTA del hero | Aparece desde el inicio | Que aparezca al terminar el recorrido (progreso > 0.985) |
| En lite se baja el doble de cuadros de lo prometido | La pasada gruesa (1 de cada 8) se sumaba a la de lite | En lite solo los múltiplos de `pasoLite` (ya en la plantilla) |
| Con movimiento reducido el hero sigue midiendo 560 vh | Solo se quitó la inercia | `.reducido .escena{height:auto}` y `.fijo{position:relative}` (ya en la plantilla) |
| El rAF sigue escribiendo estilos sin scroll | Bucle siempre vivo mientras la sección se ve | Detenerlo cuando `p` alcanza al objetivo (ya en la plantilla) |
| La clase `.fa` choca con Font Awesome | Nombres genéricos | Prefijo por bloque (`ed-`, `sc-`) |
| Se descarga una imagen que ya no se usa | `<link rel="preload">` de un hero viejo | Al cambiar un hero, borra sus `preload` y su JS muerto |
| Costura entre secciones oscuras | Una sección con fondo propio tapa el resplandor de la anterior | Fondo continuo en `main`; secciones oscuras sin fondo |
| Captura de la web enseña el pie negro | Se desplazó al 100 % | Desplazar solo 80–90 % del rango |
| La página no corre en local | Módulos ES desde `file://`, o el Python de Xcode sin permiso en `Documents` | Servir por HTTP con `/opt/homebrew/bin/python3.12 -m http.server` |
| `demo.sh` tarda minutos | `mandelbrot` con `maxiter` por defecto | Ya va con `maxiter=256` (~40 s todo) |
