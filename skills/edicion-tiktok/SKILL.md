---
name: edicion-tiktok
description: Cómo editar los videos verticales de @jos5dev (TikTok, Reels, Shorts) con su estilo aprobado - qué grabación elegir, gancho triple en el primer segundo, ritmo frase por frase, efectos, audio, cierre, revisión y publicación. Úsala SIEMPRE que pida editar, re-editar, cortar o revisar un video o un short, armar una pieza nueva, "dale más ritmo/dinamismo", "edítalo como p-vender", decidir qué video publicar, o pregunte cómo debería editar sus TikToks, aunque no diga "skill".
---

# Edición de TikToks de @jos5dev

Lo técnico (scripts, llaves de `piezas.json` y efectos) vive en `~/Documents/GitHub/Jos5dev-Presentacion`. **Lee su `README.md` antes de tocar nada**, sobre todo «Efectos disponibles» y «Lo que ya mordió». Esta skill es el **criterio**: qué quiere él y en qué orden. Si algo de aquí choca con algo que pida en la conversación, manda lo más reciente. Después, actualiza esta skill y el README.

## 0. Antes de editar: ¿vale la pena este video?

La edición no salva un mal video. Sus datos (9 de noviembre) muestran que casi todos pierden al público en el segundo 1. El único que retuvo de verdad lo hizo por el tema y la historia, no por la edición.

- **Lee el texto completo**, no solo el arranque: los subtítulos en `video/src/piezas/<id>.json`. Pero cuidado: a los subtítulos viejos les faltan palabras, así que compáralos contra el audio.
- **Orden de retención probable:** historia con algo en juego > polémica que divide > lista útil > motivacional > anuncio.
- **Descarta** lo que tenga errores técnicos, cifras que se contradicen o una historia prometida que nunca se cuenta.
- **Filtro de 4 preguntas (sí/no):**
  1. ¿El gancho funciona sin sonido?
  2. ¿Lo terminas sin adelantar?
  3. ¿Cabe en una frase?
  4. ¿Un dueño de negocio te contrataría más después de verlo? (VETO)

  Si falla la 1 o la 2, se recorta. Si falla solo la 3, va únicamente en TikTok y Shorts. Si falla en 2 o más, se descarta.
- **Con una tanda nueva,** primero edita **un video de prueba**. Con sus correcciones, sigue con los demás.
- **El estilo se elige por video** (tanda i, p-vender u otro). No hay uno fijo.

## 1. El primer segundo: tres ganchos a la vez

Los tres tienen que estar desde el cuadro 0:

1. **Hook dicho:** su frase más fuerte. Normalmente es un *teaser* de 3 a 6 s sacado de la mitad del video (en blanco y negro con grano, o en color), con corte con destello al video.
2. **Gancho visual:** algo que detenga el scroll y que ilustre la historia, hecho en código siempre que se pueda. Ejemplos: ventanas de error, un botón que duplica, un candado, cartas, el producto en 3D o un montaje de tomas.
3. **Gancho escrito** arriba: texto corto en letra blanca **sin recuadro** y con la palabra clave en amarillo. Usa `gancho_dur` para que alcance a leerse.

**El arranque:**

- **Si la grabación empieza con él fuera de cuadro,** deja la toma completa de él entrando y pon `gancho_rojo: true`: frase en itálica blanca y la palabra clave gigante en rojo `#ff2d3d`. **Nunca** tarjeta de papel sobre fondo negro, porque «se siente mal iniciar así».
- **Si hay capa de persona,** pon el título en la pared detrás de él (`portada.detras`), para que pase por enfrente al entrar.
- **La toma de detrás de cámaras** (cómo se graba, con el tripié) va **al inicio**, justo después del gancho.
- **Patrón aprobado** (p-rescate, 9 de noviembre, «está muy chingón»):
  - teaser con su frase fuerte;
  - gancho visual animado que ilustra la historia;
  - gancho escrito arriba;
  - pops amarillos con palabras que él dice;
  - subtítulos palabra por palabra;
  - cierre con «seguir»;
  - cada corte revisado de oído, uno por uno.

## 2. Ritmo: frase por frase, sin mochar contexto

Las dos reglas se cumplen juntas: ritmo alto **y** ninguna frase rota.

**Lo que sí:**

- **Cambio de encuadre cada 1.2 a 2.4 s** (`toma_min`/`toma_max` 1.2/2.4, zooms 1.1/1.3/1.5). Con 5 a 8 s, él dijo «le falta dinamismo». No era su tono de voz.
- **Pausas apretadas:** `apretar-pausas.py --min 0.28 --deja 0.12` quita los silencios reales entre frases.
- **Un cambio de toma solo cae al terminar una frase** (`tomas-en-frase.py`), **nunca a media frase**. Lo mismo vale para las tomas hechas con IA.

- **Poda antes de editar** (22-dic): la frase que sigue al gancho tiene que cumplirlo, y cada idea se dice una sola vez. Tabla con lo que pasó segundo a segundo en `guion-y-grabacion`.

**Lo que no:**

- **No cortes contexto.** Si al quitar un tramo la frase o la historia deja de tener sentido, se queda, aunque el video salga más largo. A s6 se le quitaron 43 s a media frase y su reacción fue «muy cortado y muy mal editado».
- **Antes de renderizar, lee de corrido el texto final.** Cada unión tiene que seguir teniendo sentido. Revisa también qué dice después del último corte (finales mochados).
- **Muletillas:** quita las que estorban (dice «básicamente» muchísimo), pero oye cada unión. Las consonantes se mochan fácil.

## 3. Cómo se ve

**Su imagen:**

- **No sobreedites.** Quita los pops que repiten lo que ya se ve. Si no hay nada que explicar, no va efecto.
- **Sin tarjetas blancas.** Ni en el gancho, ni en los pops, ni en el cierre. Va texto limpio (blanco con sombra y la palabra clave en amarillo) o la palabra gigante detrás de él (`atras`). Ya lo tuvo que repetir.
- **Su cara manda.**
  - No dejes tramos largos sin él: alterna su cara, pantalla dividida y la web.
  - La pantalla dividida (`circulo: "mitad"`) va **antes que el círculo**. El círculo, solo en la tarjeta más larga.
- **La cabeza nunca cortada.** Antes de renderizar cualquier cosa que mueva o recorte su toma (mitad, círculo, recuadro), saca un *still* de prueba con el paquete: la cabeza completa entre el corte (960) y ~1580.
- **Cuida cómo se ve.** Encuadre con la cara en un tercio y zoom de 1.4 a 1.65. Más zoom se ve de baja resolución. Donde mejor se ve: camisa roja abierta sobre algo oscuro.
- **No le cambies el fondo** si no lo pide (`ajustes-neutro.json` o el look `natural`). **Desenfocarlo también es cambiarlo** (22-dic, lo paró). El look `pro` le ponía la piel naranja.

**Fórmula vigente (sus conceptos del 21-dic; pidió llevarla a lo que faltaba por subir y a los comerciales):**

- **Si explica un concepto a cámara, manda `explicativos-a-camara` (26-dic):** ahí sí pidió cambiar el fondo, música, acento lila y objetos que pasan enfrente de su cara en el gancho.
- Los tres ganchos desde el cuadro 0: su frase, un objeto 3D que la actúa y letras arriba (blanco chico, amarillo grande).
- **Alterna:** él a pantalla completa cuando opina; pantalla partida cuando explica, con una escena 3D arriba que hace literalmente lo que dice.
- Subtítulo de 2 a 5 palabras con la palabra actual en amarillo; título amarillo solo con palabras suyas.
- Casi sin pausas (nada de más de 0.2 s) y un swoosh corto por transición, sin música.
- Cierra sobre su cara con la pregunta y un globo de comentario; en comerciales, pregunta + logo plano + sitio.
- Motor y pasos: `video/src/formula` y README, «Fórmula de los conceptos del 21-dic».
- **Nada encima de su cara, tampoco en el gancho:** los objetos van de la barba para abajo o a los lados. El globo de comentario, al hombro; nunca sobre el pelo.
- **En comerciales, «un sistema» es una pantalla con lista y palomitas,** no una torre de servidor: un dueño no la reconoce. Tampoco cajas de envío para decir «proyecto» o «paquete».
- **Emblemas y personajes ajenos, no:** cruz roja sobre blanco (está protegida por ley), estrella con ojos (parece la de Mario). El malo va en rojo, no como la única figura oscura.
- **Revisor aparte antes de renderizar:** el 22-dic encontró la cabeza cortada en 9 paneles que en miniatura parecían bien.

**Pantallas y efectos:**

- **Logos reales siempre que nombre una tecnología o marca**, sueltos en 3D: ni personajes que los imiten (rechazó el pingüino de plastilina) ni tarjeta blanca detrás.

- **Transiciones con su giro real del celular** hacia la pantalla. No las cambies por un zoom digital: el movimiento real es lo que da el «te enseño mi pantalla». Regresa a su cara con el giro de vuelta.
- **Si habla de una web y no hay gráfico, muestra la web exacta,** completa y con scroll, como en PC. No una foto fija con zoom ni una laptop flotando.
- **Primero animaciones 2D hechas en código** (`Animaciones.tsx`, `anim-nuevas/`), antes que b-roll de relleno. Explican lo que dice y no gastan créditos.
- **Nunca** destellos o tintes a pantalla completa (se ven como error) ni logos en el teaser.

**Anuncios pagados de CometaX: estilo «cine», no el de TikTok (17-dic).** Le parecieron saturados y genéricos con los
subtítulos amarillos y las píldoras. Van con subtítulo blanco por frase, 24 cuadros, cámara lenta, color sobrio, cortes limpios
y sus productos reales en 3D (`Jos5dev-Presentacion/video/src/cine/`, sección «Anuncios cine» del README).

## 4. Efectos: que digan lo que él dice

- **Paso fijo antes de renderizar:** `revisar-efectos.py <pieza>`. Luego un agente revisor **distinto** al que propuso los efectos abre la hoja y marca cada efecto como queda, cambia o quita:
  - Lo que se ve corresponde a lo que dice en ese momento.
  - No cae antes ni después de la frase.
  - No hay dos efectos en menos de ~2 s ni la misma idea dos veces.
- **Ningún texto en pantalla que él no diga.** Ni afirmaciones, ni cifras, ni frases de CTA inventadas.
- **Capturas sin Wikipedia.** Usa la fuente primaria u oficial, o una `cita` con autor y año. El `foco` encierra una oración completa.
- **Dramatizar está bien, pero sin pasarse:** se quitó un monitor cardiaco que dramatizaba la muerte de una persona real.
- **Dominios ajenos van como «demo»** (por ejemplo «vanta · demo»).

## 5. Audio

- **Voz:**
  - Si el micrófono grabó, siempre el micrófono.
  - Adobe Podcast Enhance v2 al 50 % y luego `voz-estudio.py --graves 4 --tono -0.8`.
  - Nunca mezcles el iPhone con el micro a media toma.
- **Sin música bajo la voz.** Él pone la canción en tendencia en TikTok. La música solo va en intros o montajes sin voz (llave `musica`). La de piano «cine» le pareció horrible.
- **Efectos de sonido:** solo Mixkit (`audio/sfx-libreria`) o los de myinstants que él aprobó. Nada de «sonidos sin copyright» sacados de YouTube.

## 6. Cierre

- **Siempre «seguir»** (animación con su foto).
- **Una sola acción por cierre.**
- **Placa de CTA solo si en el audio no pide nada.** Revisa los últimos ~13 s: si ya dice «sígueme», «cuéntame» o «mándame mensaje», no va placa.

## 7. Tomas con IA (Higgsfield)

- **Antes de cualquier lote, di cuánto va a costar** y espera su sí. `generate cost` se queda corto, así que cuenta ~30 % de margen. Boceta a 720p.
- **Funciona:**
  - Seedance 2.5 `omni_reference` con su toma, su cara, su voz y la foto del tripié.
  - Por encima del hombro con su celular.
  - Detrás de cámaras (pide explícitamente «BLACK PANTS (no jeans)»).
  - Perfil de cerca.
- **No funciona:**
  - La toma cenital no le gustó.
  - «Ventana completa detrás» falló dos veces.
  - Generar el cuadro inicial con IA le cambia la cara: arranca siempre de una foto real suya.
- **Cómo se usan:** una toma de IA por ángulo, solo sobre frases completas. Si cambian los cortes, quedan desfasadas.

## 8. Checklist antes de enseñárselo

1. `revisar-cortes.py`: ningún corte a media palabra ni arranques en falso.
2. Lee de corrido el texto final: el contexto está completo y el final no queda mochado.
3. Transcribe la mezcla con whisper y compárala palabra por palabra contra los subtítulos.
4. `revisar-efectos.py` más el agente revisor.
5. *Still* de las tomas con mitad, círculo o recuadro: la cabeza completa.
6. Tras el render: `signalstats` (YAVG < 5 = cuadro negro) y una hoja cada 2.5 s.
7. Un render de Remotion a la vez, con el paquete (`paquete.sh`), nunca `remotion still src/index.ts`: llena el disco.

## 9. Entrega y publicación

- **Vista previa en el chat** (SendUserFile), con lo que no está verificado (por ejemplo, si nadie lo ha oído completo).
- **Publicar es otro paso y necesita su sí:** sigue la skill `publicar-redes` (HDR, 1 al día, cuenta correcta, nunca X).

Antes de grabar algo nuevo, la skill `guion-y-grabacion`; para saber si funcionó, `metricas-tiktok`.

## Al terminar

Cada regla nueva que él dé va **aquí** (el criterio) y en el `README.md` de Jos5dev-Presentacion (lo técnico). Si contradice algo de esta skill, reemplázalo; no dejes las dos versiones.
