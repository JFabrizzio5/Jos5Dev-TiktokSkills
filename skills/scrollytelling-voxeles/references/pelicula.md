# Modo película: el scroll mueve el tiempo

La plantilla `plantilla-pelicula/` es una animación de ~30 s ("Una mañana en la aldea"): Steve siembra,
un creeper sale del bosque, Alex le dispara y la cámara sigue la flecha hasta que el creeper muere.
Se adapta cambiando la historia, no el motor.

## Flujo

```
scroll ─▶ Lenis ─▶ ScrollTrigger (pin + scrub 0.6) ─▶ línea de tiempo GSAP ─▶ pelicula.T (segundos)
requestAnimationFrame ─▶ motor.dibujar() ─▶ Pelicula.actualizar(T, tiempo, cámara)
```

- **Todo sale de `T`.** `guion.ts` calcula desde cero en cada cuadro dónde está cada personaje, su pose,
  la flecha, las partículas y la cámara. No hay estado guardado: al regresar con el scroll el humo se
  "desinfla" y la flecha vuelve al arco. No animes objetos 3D con GSAP ni acumules nada entre cuadros.
- `tiempo` (reloj real) solo para lo que sigue vivo con el scroll quieto: respiración, agua, nubes,
  la cabeza de los aldeanos, el ítem tirado que flota. Nunca para la historia.
- **Cámara lenta = más scroll.** `TRAMOS` reparte el scroll: cada tramo `{ hasta, peso }` lleva `T` del
  tramo anterior hasta `hasta` con `peso` altos de pantalla (× `SCROLL` en `main.ts`). La persecución
  de la flecha pesa 2.8 y por eso se siente lenta: el tiempo de la película no cambia, el dedo recorre más.
  **Cuánto subir:** ×1.5 el peso por cada "más lento" que pida (2.8 → 4.2 → 6.3). Arriba de ~800 px de scroll
  por segundo de película se siente apurado; abajo de ~200, que no avanza. Míralo con `__tramos()` (abajo).
  **El peso solo cambia la web:** las capturas (`__irT`) y el video (`dur` del plan) saltan directo a `T` y no
  lo reflejan. La cámara lenta del video se pide aparte, con más `dur` en ese tramo.
- `CAPITULOS`: subtítulos `{ desde, hasta, titulo, texto }`, se prende el que contiene `T`.

### Qué capítulo es qué tramo (plantilla)

`CAPITULOS` y `TRAMOS` son listas separadas: relaciónalas por `T`. En la plantilla:

| Capítulo (`CAPITULOS`) | T | Tramo(s) de `TRAMOS` | Peso |
|---|---|---|---|
| Amanece en la aldea | 0.35–2.8 | hasta 3.0 | 1.0 |
| Steve siembra | 3.3–7.4 | hasta 7.6 | 1.5 |
| Unos días después | 7.9–10.9 | hasta 11.0 | 1.2 |
| Algo sale del bosque | 11.3–13.8 | hasta 13.9 | 1.2 |
| Alex tensa el arco | 14.0–16.2 | hasta 16.3 | 1.3 |
| Un solo disparo ("el disparo", "la flecha") | 17.6–19.7 | hasta `K.pasa + 0.1` (pasa junto a la cámara) y hasta `K.impacto` (persecución) | 1.4 y 2.8 |
| Ni alcanzó a explotar | 21.3–23.1 | hasta 23.2 | 1.6 |
| Otra mañana tranquila | 24.6–30 | hasta `K.fin` | 1.8 |

Si te piden "el momento de la flecha" en video, este plan da ~8 s verticales:
`[{"desde":15.0,"hasta":16.4,"dur":1.4},{"desde":16.4,"hasta":17.4,"dur":1.6},{"desde":17.4,"hasta":20.0,"dur":4,"curva":"suave"},{"desde":20.0,"hasta":20.8,"dur":1}]`.

## Cómo armar una historia nueva

1. **Beats**: escribe la historia en 6–9 momentos y ponles segundos en `K` (`guion.ts`). Una acción
   legible dura 2–5 s de película; un "momento" (disparo, impacto) se alarga con peso, no con segundos.
2. **`TRAMOS`**: un tramo por toma, con más peso donde quieres que el usuario se detenga.
3. **Marcos de coordenadas** (guion.ts): `M(x, y, z)` = punto del marco de la escena, donde se
   escribieron las tomas (Alex en (49.5, 55.5) mirando a +x); `L(a, b, h)` = relativo a Alex (`a`
   hacia el creeper, `b` a su derecha); `W(x, y, z)` = coordenadas del pueblo (herrero, calles).
   Los ángulos de las órbitas llevan `+ GIRO`. Así la escena sigue a la granja aunque cambie la aldea.
4. **Personajes**: cada uno es una función `ponerX(T, tiempo)` que llama a `poner(x, y, z, rumbo)` y a
   `pose({...})`. Para caminar, `recorrido(puntos, t0, t1, T)` da posición, rumbo y distancia andada a
   velocidad pareja (fase del paso = `andado × 4`). Para voltear a ver algo, `mirar(desde, ojos, rumbo, a)`
   da el giro de cabeza en la convención del juego (con tope). La altura del piso sale de
   `suelo(x, z)` (busca desde los pies, ver trampas).
5. **Tomas**: una rama de `toma(T)` por toma, que devuelve `{ pos, mira, fov }`. Entre tomas hay corte
   seco, salvo los cortes de la lista de mezclas en `camara()` (`[corte, dura]`), que interpolan.
6. **Capturas** de cada beat con `__irT(T)` (abajo), ajustar, repetir.

## Recetas de toma

Todas devuelven `pos`, `mira` y `fov`; `k` es el avance 0..1 dentro de la toma (con `suave` si quieres
que arranque y frene suave).

| Toma | Cómo |
|---|---|
| Aérea (establecer) | `pos` y `mira` con `lerp` entre dos puntos altos; fov 50–55 |
| Grúa que baja a un personaje | `CatmullRomCurve3` centrípeta de alto a cerca; `mira` pasa de un punto fijo a la cabeza del personaje en la primera mitad |
| Órbita (paso del tiempo) | ángulo `lerp(a0, a1, k)`, radio y altura que bajan; `mira` fija en el centro de la acción |
| A ras de pasto | cámara a 0.45 del piso, `mira` en la cabeza del que llega; el pasto en primer plano da escala |
| De frente al que dispara | 4–5 bloques delante, un poco de lado (para que el proyectil no entre a la lente) y con un `fov` que cierra (36 → 31) |
| **Pasa junto a la cámara** | cámara fija a ~1.2 bloques de la trayectoria. `mira` va de la cara del que dispara al proyectil (0.25 s) y, al pasar, a un punto adelante del proyectil: ese es el giro. Abre el `fov` (31 → 46) justo al pasar |
| **Persecución** | `pos = proyectil − dir·1.2 − lado·0.9 + arriba·0.4`; `mira = proyectil + dir·1.6`. Queda el proyectil en el tercio izquierdo y el blanco a la derecha. En las últimas 0.75 s la cámara se queda en su lugar (`frena`) y la mira pasa al blanco: se ve el impacto |
| Órbita de impacto | alrededor del blanco, radio 4.6, ángulo que avanza ~70°; sacudida corta (0.06, 0.45 s) |
| Final | grúa que sube y se aleja hasta ver todo; `mira` pasa de los personajes al centro |

En vertical (`aspecto < 1`) el motor abre el `fov` (× 1 + (1 − aspecto) × 0.6) y la persecución usa
otros números (más atrás y más arriba: el proyectil abajo y el blanco arriba). Revisa siempre en 390×844.

## Proyectiles

`flechaEn(T)`: parábola de la mano al blanco con altura `arco` (0.45 se ve natural a 15 bloques);
`dir` es la derivada. `orientarFlecha(dir, giro)` arma la base para que la punta del sprite (arriba a la
derecha) vea hacia `dir` y la cara del ítem quede de lado (hacia la cámara de persecución). Un vaivén
de `giro` de ±0.35 rad deja ver que es 3D sin que se ponga de canto.

Al pegar, la flecha se vuelve "clavada": su pose relativa al cuerpo del blanco se calcula una vez (en
el constructor, con la pose del blanco en el impacto) y en cada cuadro se multiplica por la matriz del
cuerpo; así sigue el empujón y la caída.

## Cosas que cambian con el tiempo sin rehacer mallas

- **Cultivos** (`mallaCultivos`): malla aparte en forma de # con atributos por planta (`aNace`, `aBase`);
  el shader elige la etapa del trigo sumando `etapa/8` a la u (las 8 etapas ocupan una fila del atlas)
  y descarta las plantas que aún no se siembran. Sirve igual para flores que abren, fuego que crece, etc.
- **Partículas** (`particulas.ts`): cada cuadro se vacían y se recalculan con `azar(i, k)` (aleatorio
  fijo por índice) a partir de la edad `T − nacimiento`. Ver `entidades.md`.

## Costo (medido en la plantilla, 1280×720)

| Toma | Llamadas | Triángulos |
|---|---|---|
| Cercanas (persecución, impacto) | 20–30 | 25k–50k |
| Medias (granja, de frente) | 60–110 | 80k–110k |
| Aéreas (toda la aldea) | 130 | 200k–235k |

JS 206 kB gzip, `aldea.json` 245 kB (sin comprimir), texturas ~860 kB. El mundo va en trozos de 32×32
(`TROZO` en `motor.ts`) para que la
cámara descarte lo que no ve; la niebla se aleja cuando la cámara sube (para ver la aldea desde arriba);
con el scroll quieto dibuja a 30 cps; se pausa fuera de pantalla.
Cada caja de un modelo es una llamada: unos 70 con todos los personajes a cuadro. Si un día hace falta,
se pueden fusionar las cajas que no se mueven entre sí.

## Herramientas de desarrollo

- `__irT(T)` salta al segundo `T` (pone el scroll en su lugar y dibuja ya).
- `__motor.info()` da llamadas, triángulos, texturas y dpr del último cuadro.
- `__K` son los momentos clave.
- `__tramos()` da, por tramo, el peso, los px de scroll y los px por segundo de película: la única forma de
  comprobar un cambio de "cámara lenta" en la web.
- Capturas: `scripts/capturar-pelicula.cjs` de la skill (ver SKILL.md).
