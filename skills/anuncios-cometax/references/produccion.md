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

## 4. Anuncio de la marca en el fondo

El método y el script están en la skill `arreglar-tomas-video` («Un anuncio en una pared»). En este proyecto ya está medido para la terraza en
`anuncios/referencias/anuncio-pared/`: para otra toma de ese lugar basta una receta que diga `como` y el video. Va en negro y blanco y animado. Solo con la marca
propia, y sin tapar ni alterar a las personas.

## 5. Tomas con IA

Modelo, costo, pedido y revisión: skill `higgsfield-cometax`. Compara siempre contra hacerlo en código o grabarlo. Si sale una persona real, parte de una toma suya y con
su permiso.

## 6. Render y revisión

1. Revisa tipos y saca cuadros sueltos de cada escena y transición.
2. **Un solo render pesado a la vez,** en una fila. Con dos juntos, uno de 90 segundos tardó más de seis minutos.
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
