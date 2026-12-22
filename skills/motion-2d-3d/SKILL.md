---
name: motion-2d-3d
description: Videos verticales de CometaX que nacen como motion graphics plano y se vuelven 3D con calidad de estudio sin que se note el cambio, todo en código (three.js + Remotion) - icono plano que gana volumen, mapa que se levanta en ciudad isométrica, despieces, engranes, sucursales, bóveda, cohete, pantallas en abanico, y regreso a 2D para cerrar en el logo. Incluye el motor de luz por acumulación, escenas completas y el flujo de guion, voz, tiempos y render. Úsala SIEMPRE que pida "el formato 2D 3D", "como el del cohete/despegue", "como el reloj/la mesa/la servilleta/la bóveda", "tomas que parezcan 3D", "isométrico", "que se vea 3D pero no típico", "despiece", "transición de 2D a 3D", clips limpios o cuadros de referencia para Higgsfield, o un anuncio de concepto con objetos 3D, aunque no diga "skill". Para piezas solo planas usa motion-2d; para anuncios con tomas reales de él, anuncios-cometax.
---

# Motion graphics que pasa de 2D a 3D

El formato que calificó de «excelente» (18-dic-2026): la pieza empieza como ilustración plana, gana luz, lente y volumen frente a ti, y al
final vuelve a ser plana para cerrar en el logo. **No hay corte entre 2D y 3D: es la misma escena.** Los que más gustaron: «La hoja», «La atención
que viene» y «Despegue»; míralos antes de hacer otro.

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
2. **Primero 2D y luego 3D, en una toma continua.** Lo plano es la escena 3D vista con telefoto y sin luz. En el cuadro 0 ya están los tres ganchos (lo que se dice, lo
   que se lee completo y algo que ya se mueve), y **se levanta a 3D en el primer o segundo segundo**, no a la mitad. Solo se cose con uniones 2D si cambian de mundo
   (`D2Despegue`).
3. **Guion, frases y voz nuevos en cada video.** Se molestó cuando se recicló audio. La voz es Alberto (ElevenLabs); si sale con voz guía, avísale.
4. **Fondo oscuro y sobrio, objetos con su color** (22-dic-2026: todo en blanco y negro «se queda sin vida»). Cada cosa lleva el color que tiene en la vida real: chat de
   WhatsApp verde, hoja de Excel verde con el #REF! en rojo, mar azul, foco cálido, cartón café, monedas doradas. Lo que duele, en rojo o ámbar; **el violeta es solo lo que
   resuelve CometaX** y el logo. Sigue sin haber pasteles, ojitos, plastilina ni letras de colores: el título va en blanco. En el motor, los colores van en los materiales y en
   el fondo, con `sat` cerca de 1.1 en `post`; `sat: 0` lo regresa a gris. La primera tanda (barro lila con violeta) también le gustó: úsala si la pide por nombre.
5. **El color no sustituye al contraste.** Lo importante es lo más claro o lo más vivo del cuadro; lo que ya no cuenta se apaga. Si el objeto y el fondo son
   oscuros, uno de los dos cambia. Nada de título blanco sobre una luna o una hoja clara.
6. **El título manda en el primer quinto.** Ahí no cae ni flota nada; si un objeto cruza, que pase rápido.
7. **Títulos vivos** (`D2Vivo.tsx`). La palabra hace lo que dice, con gestos sobrios: sube, lado, voltea, abre, se teclea, se tacha. Dos tamaños por
   bloque, `*palabra` en blanco y el resto en gris. Sin rebotes ni temblores.
8. **Dinámico.** Cada frase cambia algo: cae, se separa, se enciende, falla o se arma. La cámara nunca está quieta, pero tampoco marea.
9. **Siempre queda claro:** consultora de software, basta con decir qué quieres, y hay mantenimiento cada mes. **El cierre es el mismo en todos los comerciales**
   (`anuncios-cometax` §2): logo y nombre en blanco parejo, poco violeta atrás, con la pregunta o invitación, y todo entra junto.
10. **No inventar** cifras reales, clientes ni promesas de plazo. Los nombres y montos en pantalla son de ejemplo; dilo al entregar.
11. **Clip limpio siempre.** El mp4 de la toma va sin texto ni sonido en `cine-public/tresd/`; la tipografía, la voz y el cierre van encima.

## Ritmo: un corte cada tres segundos o menos

Le gusta el formato, «pero un poco más de dopamina». Cada cambio de título es un corte de encuadre (lo hace `Toma3D`; si la pieza trae `bn`, revisa
que no le esté quitando el color), y cada 8–10 s entra una **toma real de ~1 s**, a color y un poco oscurecida para que mande el título (`real={({V, p}) => [['firma', entra, sale, segundo]]}`). Que la toma diga lo mismo que la
voz, y que no tape el dato que se está leyendo.

## Variante: texto con tomas reales

De 15 a 17 s. Ya **no va solo texto**: detrás hay gente real (`Real`), cortada cada 0.6–1 s en lo tenso y 1–1.5 s en lo tranquilo, con voz. Una sola idea
por pieza: la cuenta que se arma (5 min × 20 × 24 = 40 h), el nombre de archivo que crece, «urgente» que esconde «lo importante».

## Variante: 2D con un solo momento 3D

Motion graphics plano de principio a fin (`D2Normal.tsx`: `Pieza`, `Caja`, `Marca`, `txt`) y **una** escena 3D de 4 a 6 s en la frase de la solución
(`tresd/momentos.js`). Se renderiza solo esa ventana con `render.mjs --a --b`, en un minuto.

- El último cuadro 2D dibuja la misma forma, en el mismo sitio y con el mismo tono que el primer cuadro 3D. `U` (111 px) es una unidad 3D con la cámara
  plana a 36. Mide el color del clip y copia ese valor en el 2D.
- Al levantarse, nada entra al cuarto de arriba: ahí va el título.

## Variante: manifiesto

Objetos y oficios bien hechos, voz corta («Para el que repite, hasta que sale»), montaje rápido en la palabra clave y cierre en lo que hacemos por ellos.
Nunca famosos ni frases atribuidas a nadie. Guion propio, no el de otra marca.

## Tomas reales: objetos, no gente ajena

Regla suya: **objetos, manos y lugares de México o Estados Unidos**; nada de personas de otros países. Si sale alguien, que sea él o su equipo en sus
propias tomas. No supongas de dónde es una persona por cómo se ve: mejor un objeto.

- **Primero las tomas que ellos grabaron** (manejar, bajarse del coche, azotea, laptop), **a color** y sin audio; que salgan los dos. Las de archivo solo completan.
- Al partir la voz, transcribe cada pedazo: una frase corta al final («Con más vagones») se puede pasar a la siguiente y salir tarde.
- **Coverr** (uso comercial, sin crédito obligatorio): `https://cdn.coverr.co/videos/coverr-<slug>/1080p.mp4`. Tiene Reforma, el Monumento a la Revolución y el Golden Gate.
- **Mixkit**: solo las que dicen «Stock Video Free License» (muchas son «Restricted»). Bájalas despacio: si responde 429, espera; no lo fuerces.
- Guarda la liga en `lic.txt` y revisa segundo a segundo: marcas de reloj y de herramienta, playeras con groserías, letreros.
- Convierte a 1080×1920 de cuatro en cuatro, no todas juntas: ahogan la Mac.

## Voz

- **Nunca lo cambies a una voz de relleno sin decírselo antes**: se molestó tres veces. Si no hay créditos, avisa y busca otra voz buena.
- La que quedó: **Cruz** en Google AI Studio (`aistudio.google.com/generate-speech`, gratis con su cuenta), con este estilo: «Native Mexican Spanish narrator from
  Mexico City, premium commercial voiceover, serious, calm, confident, warm, unhurried, short pause at every period». Un guion completo por generación, se baja el
  WAV y se parte con `partir-voz.py` (v1 y v2 pueden ser el mismo archivo). Si la imagen ya está hecha, `encajar-voz.py`.
- Se dice **«Cométax»**, con acento en la é y sin prisa: escríbelo así en el texto.
- No juntes cuentas gratis de un servicio para sumar créditos.
- Precios: solo los vigentes de la web, con su vigencia en chico.

## Cómo trabajar

1. Metáfora y guion de ocho frases (350–490 caracteres). 2. Voz y `tiempos.py`. 3. Escena en `tresd/<id>.js`, atada a las palabras con
`t.p(frase, 'palabra')`. 4. Tira de 16 fotos (sale en segundos) y corrige **antes** de renderizar. 5. Títulos en `D2<Nombre>.tsx` y golpes
en `d-<id>.py`. 6. `toma3d.sh <id>` en segundo plano mientras escribes la siguiente; la GPU atiende una a la vez. 7. `terminar3d.sh` y entrega de cada
video en cuanto salga. Una sola cola de render; no lances esperas cruzadas.

Regla nueva que dé, va aquí; si contradice algo, se reemplaza.
