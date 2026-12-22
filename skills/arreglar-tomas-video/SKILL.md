---
name: arreglar-tomas-video
description: Arregla en código lo que delata a una toma de video, sin volver a grabar ni generar - la calle o la imagen que se traspasa por el marco de una ventana, el filo claro alrededor de la persona, un número o texto que se ve pegado en una pantalla, un logo chueco, una pared que debería llevar un anuncio, un fondo que parpadea, o una cara que se grabó chica. Trae scripts probados para seguir la cámara, encontrar bordes, cambiar el fondo por un hueco, escribir en perspectiva y revisar con zoom. Úsala SIEMPRE que diga que en un video "se traspasa la imagen por la ventana", "el cristal desaparece", "se ve un filo", "un halo", "se ve pegado", "parpadea", "se buguea", "el número se ve raro por el ángulo", o que pida "cambia lo que se ve atrás", "pon un anuncio en la pared", "que el letrero se mueva", "ponle el logo a la laptop" o "pásalo a 60 cuadros", aunque no diga "skill". Sirve para tomas reales y para las de IA; para generar tomas nuevas usa higgsfield-cometax.
---

# Arreglar tomas de video en código

Lo que se nota falso casi nunca es la toma completa: es una orilla, un texto de frente o un borde que se come. Se corrige sobre los cuadros, gratis y sin tocar
la actuación. Salió de las correcciones que hizo sobre una toma manejando (22-dic-2026); él mira con zoom.

| Lo que dice | Qué está pasando | Con qué |
|---|---|---|
| «Se traspasa la imagen por la ventana», «el cristal desaparece» | El recorte se hizo por brillo y se comió el marco | `bordes.py` + `cambiar_fondo.py` |
| «Se ve un filo / un halo», «se ve pegado» | La orilla trae color del fondo viejo | `cambiar_fondo.py`, zonas `barba` y `ropa` |
| «Cambia lo que se ve atrás» | Hay que poner otra calle, cielo o cuarto por un hueco | `cambiar_fondo.py` |
| «El número se ve raro por el ángulo» | Está escrito de frente sobre una pantalla inclinada | `texto_en_pantalla.py` |
| «Ponle el logo a la laptop», «que brille» | Va en el plano de la tapa | `logo_en_plano.py` |
| «Pon un anuncio en la pared» | Va detrás de plantas y columnas | `anuncio_en_pared.py` ([cómo](references/pantallas-logo-y-paredes.md#un-anuncio-en-una-pared)) |
| «Que el letrero no sea estático» | Un anuncio fijo se siente pegado | `assets/espectacular.html` + `espectacular_cuadros.mjs` |
| «Que pase algo por detrás de mí» | Falta separar a la persona del fondo | `mascara-persona.swift` |
| «Se ve borroso al ampliarlo» | La persona se grabó chica (cámara doble) | `ampliar-video.swift` |
| «Parpadea», «se buguea» | Un cuadro se midió mal o se perdió un detalle fino | `compara.py --seguidos` para encontrarlo |
| «Más fluido», «más rápido» | Interpolar a 60, velocidad por tramos | `ritmo.py` |

| Cuando vayas a… | Lee |
|---|---|
| cambiar un fondo, corregir marcos u orillas de la persona | [references/ventanas-y-orillas.md](references/ventanas-y-orillas.md) |
| escribir en una pantalla, poner el logo, una luz o un anuncio | [references/pantallas-logo-y-paredes.md](references/pantallas-logo-y-paredes.md) |

## Reglas

1. **Busca primero la causa con zoom de 3×** contra la toma original, en el cuadro que él señaló. Un «filo» puede ser del recorte, del marco o de la compresión:
   cada uno se arregla distinto.
2. **Lo que es del lugar se decide por forma; lo que tapa, por color.** Marcos, columnas y pantallas no cambian de forma: se miden una vez y se siguen. El brillo
   sí cambia, y ahí es donde se come el marco.
3. **Todo lo que se pega respira con la toma:** misma perspectiva, mismo desenfoque, mismo grano, y se mueve con la cámara.
4. **Arregla solo lo que señaló** y lo que tenga la misma causa. Nada de cambiar cara, cuerpo ni acciones.
5. **Nunca pises el archivo anterior.** La versión corregida va aparte.

## Flujo

```bash
S=~/.claude/skills/arreglar-tomas-video/scripts
ffmpeg -i toma.mp4 -q:v 2 cuadros/%04d.jpg
python3 $S/seguir.py cuadros movimiento.json --base 60 --puntos "960,330 560,400 480,470 1030,830 …"      # 8 a 14 puntos fijos
python3 $S/bordes.py cuadros movimiento.json piezas.json bordes.json --persona mascaras --ver 12,30,60 hoja.jpg
python3 $S/cambiar_fondo.py receta.json --cuadros 12,30,60                                                # prueba; sin --cuadros, todo el clip
ffmpeg -framerate 24 -i listo/%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p corregida.mp4
python3 $S/compara.py toma.mp4 corregida.mp4 hoja.jpg --zona 60,540,360,740 --seguidos 1.6:20
```

- **Máscaras de la persona:** `mascara-persona.swift` (Vision de Apple) las saca de corrido y con memoria entre cuadros, así no tiemblan. Luego pégalas a la orilla
  real con un filtro guiado y mete 1 o 2 pixeles hacia adentro si el fondo nuevo es más oscuro que el original.
- **Ampliar una cara chica:** `ampliar-video.swift` usa el escalador que ya trae macOS 26 (x2 o x4, sin bajar nada). Un recuadro de 360×480 quedó bien a 1080.
- Los dos se compilan una vez: `swiftc -O archivo.swift -o archivo`.
- **Cuadros por segundo:** usa los mismos de la toma al desarmar y al armar.
- **Color:** al armar, declara `bt709` si la toma lo trae; si no, se corre el tono.

## Revisión antes de enseñarlo

1. **Mismos momentos, original arriba y resultado abajo** (`compara.py --en …`), en cada zona que tocaste.
2. **20 cuadros seguidos** de esas zonas: ahí salen los parpadeos. Más el primero y el último, que son los que peor se miden.
3. **Todo lo que rodea al hueco:** marco, columna, retrovisor, tablero, reloj, manos y manga. El error casi siempre está en lo que no estabas mirando.
4. **El clip armado,** no solo los cuadros: al interpolar, lo que cruza muy rápido puede salir doble.
5. Dile qué no comprobaste.

## Si va lento

- `cambiar_fondo.py` hace unos 110 cuadros en 15–20 s. Los filtros de máximo y mínimo grandes de PIL son lo que más tarda: por ejes con numpy (`crece`) dan lo
  mismo, pixel por pixel, y un clip bajó de dos minutos y medio a 20 segundos.
- La interpolación a 60 usa un solo núcleo: `ritmo.py` la parte por segundos, con cuadros de colchón para que las uniones no salten.
- Prueba en 8 o 10 cuadros repartidos y corre todo solo cuando ya convence.

## Límites

- No se usa para poner a alguien donde no estuvo ni para que parezca que hizo algo que no hizo. Marcas ajenas, fuera.
- Un número en pantalla que sea parte del mensaje (precio, resultado) tiene que ser verdadero o decir que es ejemplo.

## Al terminar

Si algo nuevo se arregló, el método va aquí y el script, genérico y probado, en `scripts/`. Los datos de una toma concreta se quedan en su proyecto.
