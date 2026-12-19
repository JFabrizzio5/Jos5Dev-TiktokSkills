---
name: motion-2d-3d
description: Videos verticales de CometaX que nacen como motion graphics plano y se vuelven 3D con calidad de estudio sin que se note el cambio, todo en código (three.js + Remotion) - icono plano que gana volumen, mapa que se levanta en ciudad isométrica, despieces, engranes, sucursales, bóveda, cohete, pantallas en abanico, y regreso a 2D para cerrar en el logo. Incluye el motor de luz por acumulación, escenas completas y el flujo de guion, voz, tiempos y render. Úsala SIEMPRE que pida "el formato 2D 3D", "como el del cohete/despegue", "como el reloj/la mesa/la servilleta/la bóveda", "tomas que parezcan 3D", "isométrico", "que se vea 3D pero no típico", "despiece", "transición de 2D a 3D", clips limpios o cuadros de referencia para Higgsfield, o un anuncio de concepto con objetos 3D, aunque no diga "skill". Para piezas solo planas usa motion-2d; para anuncios con tomas reales de él, anuncios-cometax.
---

# Motion graphics que pasa de 2D a 3D

El formato que calificó de «excelente» (18-dic-2026): la pieza empieza como ilustración plana, gana luz, lente y volumen frente a ti, y al
final vuelve a ser plana para cerrar en el logo. **No hay corte entre 2D y 3D: es la misma escena.** Son prototipos; cuando aprueba uno,
los clips limpios se mandan a Higgsfield como referencia para la versión final.

| Cuando vayas a… | Lee |
|---|---|
| escoger la metáfora y escribir el guion | [references/guion-y-metaforas.md](references/guion-y-metaforas.md) |
| construir o corregir una escena 3D | [references/tecnica-3d.md](references/tecnica-3d.md) |
| voz, tiempos, render, revisión y entrega | [references/produccion.md](references/produccion.md) |
| partir de algo que ya funciona | `assets/tresd` (motor y 7 escenas), `assets/remotion`, `assets/herramientas` |

## Reglas

1. **Un objeto, una metáfora.** Cada video vive en un solo mundo que cuenta la idea sin sonido: reloj (nadie ve la maquinaria), mesa de
   sucursales (todas a la vista), servilleta (de la idea al producto), bóveda (quién tiene tus llaves), cohete (rápido porque todo quedó
   en su lugar). Nunca repitas mundo.
2. **Toma continua.** Lo plano es la escena 3D vista con telefoto y sin luz. Solo se cose con uniones 2D si cambian de mundo (`D2Despegue`).
3. **Guion, frases y voz nuevos en cada video.** Se molestó cuando se recicló audio. La voz es Alberto (ElevenLabs); si sale con voz guía, avísale.
4. **Blanco y negro, serio.** Es lo último que decidió (18-dic, noche): negro, blanco y grises, como los primeros conceptos. Nada de dorado ni
   latón, nada de pasteles, nada de ojitos ni tonos de papelería. En el motor: `sobrio: true` y `sat: 0` en `post`; en el título, `bn` en `<Toma3D>`.
   El violeta queda solo en el logo del cierre. La primera tanda (barro lila con violeta) también le gustó: úsala si la pide por nombre.
5. **El contraste hace de color.** Lo importante va blanco sobre negro (o al revés), lo que ya no cuenta baja a gris. Si el objeto y el fondo son
   oscuros, uno de los dos cambia. Nada de título blanco sobre una luna o una hoja clara.
6. **El título manda en el primer quinto.** Ahí no cae ni flota nada; si un objeto cruza, que pase rápido.
7. **Títulos vivos** (`D2Vivo.tsx`). La palabra hace lo que dice, con gestos sobrios: sube, lado, voltea, abre, se teclea, se tacha. Dos tamaños por
   bloque, `*palabra` en blanco y el resto en gris. Sin rebotes ni temblores.
8. **Dinámico.** Cada frase cambia algo: cae, se separa, se enciende, falla o se arma. La cámara nunca está quieta, pero tampoco marea.
9. **Siempre queda claro:** consultora de software, basta con decir qué quieres, y hay mantenimiento cada mes. Cierre con una pregunta o
   invitación corta bajo el logo.
10. **No inventar** cifras reales, clientes ni promesas de plazo. Los nombres y montos en pantalla son de ejemplo; dilo al entregar.
11. **Clip limpio siempre.** El mp4 de la toma va sin texto ni sonido en `cine-public/tresd/`; la tipografía, la voz y el cierre van encima.

## Variante: solo texto

Le gustan igual, de 15 a 17 s y sin voz, con sonido en cada golpe (`D2Letras.tsx`: renglón que sale de una ranura, cifra de rodillos). Una sola
idea visual por pieza: la cuenta que se arma (5 min × 20 × 24 = 40 h), el nombre de archivo que crece hasta tapar la pantalla, «urgente»
repetido que esconde «lo importante». Negro, Inter, blanco y gris. Arranca con la primera frase ya puesta en el cuadro 0.

## Cómo trabajar

1. Metáfora y guion de ocho frases (350–490 caracteres). 2. Voz y `tiempos.py`. 3. Escena en `tresd/<id>.js`, atada a las palabras con
`t.p(frase, 'palabra')`. 4. Tira de 16 fotos (sale en segundos) y corrige **antes** de renderizar. 5. Títulos en `D2<Nombre>.tsx` y golpes
en `d-<id>.py`. 6. `toma3d.sh <id>` en segundo plano mientras escribes la siguiente; la GPU atiende una a la vez. 7. `terminar3d.sh` y entrega de cada
video en cuanto salga. Una sola cola de render; no lances esperas cruzadas.

Regla nueva que dé, va aquí; si contradice algo, se reemplaza.
