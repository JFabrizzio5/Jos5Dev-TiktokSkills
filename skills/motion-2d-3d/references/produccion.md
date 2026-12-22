# Producción

Todo vive en `~/Documents/GitHub/Jos5dev-Presentacion`. Lee su `README.md`; `assets/` es copia de referencia.

```bash
# 1. guion en anuncios/cine/guia.py  →  voz de Alberto en ElevenLabs (una generación con todo el guion; bajar las dos versiones)
audio/cine/.venv/bin/python herramientas/partir-voz.py <id>      # escoge versión y parte por frases
audio/cine/.venv/bin/python herramientas/tiempos.py <id>         # segundo de cada palabra; PAUSA = aire para leer o ver
# 2. escena en video/tresd/<id>.js (desde video/)
node tresd/render.mjs <id> /tmp/x --t 1,4,9,14 --n 28 --k .4     # fotos de prueba
# 3. títulos (D2<Nombre>.tsx) y golpes (anuncios/cine/d2/d-<id>.py)
python3 herramientas/registrar.py Componente:D2Archivo:<id>
herramientas/toma3d.sh <id>                                      # clip limpio con 64 pasadas (~11 min por 40 s)
herramientas/terminar3d.sh <id> <nombre-archivo>                 # monta, transcribe, busca parpadeos y sube a borradores
```

- **ElevenLabs recuerda el texto anterior:** selecciona todo antes de escribir y mira el contador de caracteres antes de generar. Cobra un
  crédito por carácter con sus dos versiones. El plan gratis no tiene licencia comercial: avísalo antes de pautar. No abrir cuentas para
  juntar créditos ni comprar planes.
- **Cambiar la voz de un video ya renderizado:** `encajar-voz.py` mueve cada oración al segundo de la anterior y `cambiar-audio.sh` la pone
  sin volver a renderizar.
- **Imágenes de ChatGPT:** sin límite si hacen falta objetos reales; fondo negro y `objetos-cortar-negro.py`.

## Revisión antes de entregar

1. Tira de 16 fotos: ¿se entiende sin sonido?, ¿algo tapa el título?, ¿algo se corta en la orilla?
2. Transcribe el audio final. Si falta una frase, transcribe ese tramo aparte: casi siempre es del transcriptor (salta cerca del segundo 28).
3. Compara cada cuadro con el siguiente: un pico aislado es un parpadeo.
4. Volumen entre −14 y −16 LUFS.

## Entrega

Copia en `anuncios/vista/cometax-<nombre>.mp4`, página de borradores (`subir-borradores.sh`), respaldo en el VPS y **un mensaje por cada
video terminado**, con el archivo. Di qué no se ha visto en movimiento ni escuchado. No hace falta pasarlo por
Higgsfield: la versión final sale de aquí. Si él lo pide, lleva clip limpio, primer y último cuadro y una línea de qué pasa (`higgsfield-cometax`).

## Voz: nunca separar dentro de una palabra

- La voz va **como salió**, y la imagen se ajusta a ella (`tiempos.py` sobre las partes tal cual). Es el flujo por defecto.
- `encajar-voz.py` (mover oraciones para no volver a hacer la imagen) solo corta en silencios de 0.15 s o más. Un hueco menor es la t, la p o la c de una
  palabra: cortar ahí la parte («da— to»).
- Antes de entregar, compara los silencios de la voz original con los de la mezcla: no debe aparecer ninguno nuevo.
- `t.p(i, 'y')` empata por el **principio** de la palabra: «y» también encuentra «ya», y «un» encuentra «una». Usa una palabra más larga o el número de vez.

