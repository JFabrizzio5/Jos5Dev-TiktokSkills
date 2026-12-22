# Armar, sonar y revisar

## Tiempos

- La voz manda. `tiempos-finos.py` saca el segundo de cada palabra, línea por línea y **de una en una**: varias transcripciones a la vez llenan la memoria y traban la máquina.
- Whisper escribe números («8»); el guion los dice con letra. El script ya los traduce. Si falta uno, agrégalo ahí.
- `p('sale')` es el segundo en que dice «sale»; `p('el', 2, 1)`, el segundo «el» de la línea 1. Si la palabra no existe, la pieza truena al empezar: mejor eso que un título fuera de tiempo.
- La escena entra ~0.06 s **antes** de la palabra. El título amarillo o rojo, justo en ella.

## Escena

`Toma` recibe la imagen, de dónde a dónde va la cámara `[x, y, acercamiento]`, cómo entra y qué va detrás de ellos. `Tit` pone los renglones; `Nota`, `Lista`, `Chat`, `Hoja`, `Sello` y `Calendario` son los
objetos en código. `Cierre` lleva la pregunta y la tarea.

- **La cámara nunca se queda quieta** y no pasa de 2.9 de acercamiento: más se ve pixelado.
- **Un hilo que corre todo el video** retiene: los metros que faltan, el reloj, el conteo. Cuando se resuelve la historia, el hilo se resuelve también (de rojo a verde).
- El título vive en el quinto de arriba. Si ahí hay una cara, baja el título o mueve la cámara; no los encimes.
- Lo que pasa al frente (hojas, monedas) va borroso y por las orillas, y no mientras se lee la palabra fuerte.
- En letras grandes, máximo tres renglones y uno solo de color.

## Sonido

Voz limpia, un golpe por corte y sonidos de lo que se ve: papel, teclas, viento, vibración. Baja el sonido cuando la voz dice «respira» y súbelo en el alivio. Máximo tres golpes por segundo, pocos
agudos y sin música bajo la voz, salvo que la pida. Las tomas de Kling van mudas: el rugido, el mar o la cerámica se ponen aparte. Final a −14 LUFS.

## Render

- Primero cuadros sueltos, con el paquete ya armado; después el video. Un render a la vez.
- Una toma a 24 cuadros dentro de un video a 60: congela por número de cuadro (`Freeze`), no por segundo.
- Para acelerar o frenar una toma, mapa de tiempos: revienta rápido y luego se deja ver.
- Copia ligera (menos de 30 MB) para mandarla por el chat.
- Los paquetes de Remotion pesan de 30 a 70 MB y se acumulan: borra los tuyos al terminar, después de ver que no guarden nada que solo exista ahí.
