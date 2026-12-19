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
4. **Que no parezca 3D típico.** Barro lila claro, esmalte violeta, metal en detalles, sombras suaves, poca profundidad de campo, desenfoque
   de movimiento. Nada de neón, plástico gris ni fondos negros con rejilla.
5. **Violeta con medida.** Lo apagado va en lila gris; el violeta aparece cuando algo se enciende o se conecta. Rojo solo para la falla, ámbar
   para la luz cálida o el pendiente.
6. **El título manda en el primer quinto.** Ahí no cae ni flota nada; si un objeto cruza, que pase rápido.
7. **Dinámico.** Cada frase cambia algo: cae, se separa, se enciende, falla o se arma. La cámara nunca está quieta, pero tampoco marea.
8. **Siempre queda claro:** consultora de software, basta con decir qué quieres, y hay mantenimiento cada mes. Cierre con una pregunta o
   invitación corta bajo el logo.
9. **No inventar** cifras reales, clientes ni promesas de plazo. Los nombres y montos en pantalla son de ejemplo; dilo al entregar.
10. **Clip limpio siempre.** El mp4 de la toma va sin texto ni sonido en `cine-public/tresd/`; la tipografía, la voz y el cierre van encima.

## Cómo trabajar

1. Metáfora y guion de ocho frases (350–490 caracteres). 2. Voz y `tiempos.py`. 3. Escena en `tresd/<id>.js`, atada a las palabras con
`t.p(frase, 'palabra')`. 4. Tira de 16 fotos (sale en segundos) y corrige **antes** de renderizar. 5. Títulos en `D2<Nombre>.tsx` y golpes
en `d-<id>.py`. 6. `toma3d.sh <id>` en segundo plano mientras escribes la siguiente; la GPU atiende una a la vez. 7. `terminar3d.sh` y entrega de cada
video en cuanto salga. Una sola cola de render; no lances esperas cruzadas.

Regla nueva que dé, va aquí; si contradice algo, se reemplaza.
