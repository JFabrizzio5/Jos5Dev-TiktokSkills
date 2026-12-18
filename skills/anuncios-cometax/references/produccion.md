# Producción

El taller es el proyecto `Jos5dev-Presentacion` (Remotion + Python + ffmpeg). **Lee primero su README**: ahí están los comandos exactos y las
trampas. Esto es el mapa. Si en tu equipo no existe ese proyecto, el orden sirve igual con otras herramientas.

| Paso | Archivo |
|---|---|
| Guion por líneas (`|` separa subtítulos; tuplas = frases reales) | `anuncios/cine/alberto.py` |
| Qué se ve y qué suena | `anuncios/cine/tomas.py` |
| Partir la voz en líneas | `herramientas/partir-voz.py` |
| Medir la entonación | `audio/cine/tono.py` |
| Armar tiempos, mezcla y subtítulos | `herramientas/cine-armar.py` |
| Color de cine / recorte de cámara dual | `herramientas/cine-color.sh`, `herramientas/cine-dual.sh` |
| Cartel en el fondo | `herramientas/cartel-fondo.py` |
| Escenas planas y cierre | `video/src/cine/Plano2D.tsx` |
| Render | `herramientas/cine-render.sh` |

## 1. Voz (ElevenLabs)

1. Pega el guion **completo**, con un párrafo por línea. Escribe «Cometax» para que no lo deletree. Etiquetas como `[susurrando]` solo donde hacen falta.
2. Genera y descarga las dos versiones. Gasta sus créditos: di cuántos quedan y genera solo lo que pidió.
3. `partir-voz.py` transcribe ambas, elige la que dice el texto completo y con mejor entonación, y corta en los silencios.
4. Whisper escribe los números con cifras («80» por «ochenta»): no es error de la voz, pero afecta las anclas.
5. En español, muchas preguntas suben antes del final y bajan en la última palabra. Antes de regenerar, mira la curva, no solo el último tono.

## 2. Frases reales

1. Transcribe con segundos todas las grabaciones y léelas completas.
2. Elige frases serias, en primera persona y con sentido propio; descarta bromas y tercera persona («estos chicos hacen…»).
3. Aísla la voz si hay ruido. Cada voz con su ecualización; **ambas a la misma sonoridad** antes de mezclar. Comprueba midiendo.
4. La toma va a velocidad normal y con su mismo audio. Las tomas de apoyo sin voz sí pueden ir a 0.8.
5. En cámara dual, el recuadro de la frontal está quemado: o se recorta debajo, o se deja completo si la reacción aporta.

## 3. Escenas y anclas

Los tiempos no se escriben a mano: se anclan a la palabra («04:vencer» = cuando dice «vencer»). Si cambia la voz, todo se reacomoda.

- Una escena plana por idea; lo importante arriba del área del subtítulo.
- El evento visual cae **con** la palabra, no antes.
- Sonidos pocos y con motivo: tecla en el clic, golpe en la caída, aviso en el mensaje.
- Interfaces y textos siempre en código, no con IA generativa.

## 4. Cartel de la marca en el fondo

Para cambiar una pared o pantalla del fondo sin que se vea pegado:

1. Mide la pared en un cuadro de referencia (polígonos a cada lado de lo que la tapa).
2. Sigue la cámara con puntos fijos del fondo (SIFT + transformación de similitud), no con la pared, que cambia de color, ni con la persona.
3. Dibuja el cartel en perspectiva y **reemplaza solo los píxeles que son pared**: por brillo y color, para que columnas y hojas queden delante.
4. Iguala desenfoque, grano y variación de luz, y baja el reflejo de color en lo que está cerca.
5. Diseño sobrio: fondo oscuro, logo y nombre blancos, chicos. Pon el logo donde la pared se ve completa.
6. Revisa cuadros de toda la toma, no solo el de referencia; y luego el video en movimiento.

Solo con la marca propia. No se tapa ni se altera a las personas.

## 5. Tomas con IA

Cotiza con el comando de costo del proveedor, por video: segundos que conviene generar × créditos, en borrador y en alta, más ~30 %. Pásalo a
pesos con el precio vigente del plan. Compara contra hacerlo en código o grabarlo. Se genera solo con su sí. Si sale una persona real, parte de
una foto suya y con su permiso.

## 6. Render y revisión

1. Revisa tipos y saca cuadros sueltos de cada escena y transición.
2. Un render a la vez.
3. Mide la sonoridad (alrededor de −14 LUFS) y que los picos no saturen.
4. Transcribe el resultado y compáralo con el guion.
5. Hoja de cuadros cada ~2 s.
6. Entrega con lo que no se comprobó. Publicar va con la skill `publicar-redes`.

## 7. Aparatos reales con interfaz real

1. **Capturas:** levanta el producto sobre una **copia** de su base (nunca la de trabajo), crea el caso con sus propias pantallas y captura cada estado con Chrome sin
   ventana (390×845 @3 celular, 1180×820 @2 tableta, 1440×900 @2 laptop). Si la historia pasa de noche, desplaza el reloj del navegador.
2. **Esquinas:** detecta la zona blanca de la foto, ajusta una recta a cada lado (sin las esquinas redondeadas ni la muesca) y cruza las rectas.
3. **Escenas:** `video/src/cine/Verbos.tsx`; tiempos y guion en `anuncios/cine/verbos.py`; voz, golpes y bajo en `herramientas/verbos-armar.py`.
4. Guarda autor y liga de cada foto en `creditos.json`, y al terminar borra la copia de la base y apaga lo que levantaste.
