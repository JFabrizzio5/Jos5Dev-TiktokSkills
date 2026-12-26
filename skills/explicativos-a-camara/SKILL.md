---
name: explicativos-a-camara
description: Videos verticales donde él explica un concepto técnico a cámara con una comparación de la vida diaria (Kubernetes = taquería, webhook = tortillería), con gancho 3D que pasa enfrente de él, fondos que cambian con la historia y cambios constantes entre su cara y la animación. Úsala SIEMPRE que pida un «¿qué es…?», un video como el de los contenedores, quitar o cambiar el fondo, que «pase algo» al inicio, meter la animación con su cara, grabar con teleprompter o con el micrófono en otra computadora, o cuando diga que el fondo parpadea, aunque no diga «skill».
---

# Explicativos a cámara

Él explica **un** término raro con **una** comparación de todos los días. Dura de 35 a 50 segundos.
La vara es «Kubernetes y la taquería»: caen contenedores enfrente de él y le tapan la boca justo cuando dice «y te quedas callado».

## 1. Guion

- **La primera frase toca una preocupación**, nunca pregunta qué es algo. «¿Y si en tu próxima entrevista te preguntan qué es Kubernetes y te quedas callado?» funciona; «¿Qué es Kubernetes?» no.
- Una sola comparación, y se le saca jugo hasta el final. Incluye **cuándo NO conviene**.
- Que suene a él: se le dan a otro modelo fragmentos transcritos de sus videos y la idea, no las frases dictadas. Delatan a una IA las frases de cinco palabras y el remate chistoso en cada renglón.
- **Cierre con una sola acción**: seguir, comentar, guardar o mandárselo a alguien.
- Cifras solo con fuente. Si al grabar dice otra, se corta o se repite.

## 2. Los tres ganchos, desde el cuadro 0

| Gancho | Qué debe pasar |
|---|---|
| Visual | Algo **físico enfrente de él** que cumple la frase: se apila, lo tapa, se rompe. Con sombra y peso (rebote corto, golpe grave por pieza) |
| Escrito | Una a cuatro palabras; chica en blanco arriba, clave grande de color abajo. Lila `#c3b2ff`; el amarillo ya le cansó |
| Dicho | La frase de la preocupación |

El remate del gancho cae **en la palabra clave**: revienta todo, la cámara se le avienta a la cara (24 % en 0.12 s) y al abrirse **ya cambió el lugar**.
Un filtro sobre la cara se queda corto: tiene que *pasar algo*. **Un truco distinto en cada video**; el montón que lo tapa se usa una vez, no en todos.

| Truco | Cuándo |
|---|---|
| Dentro de un celular con avisos; sale por la pantalla | algo que llegó y nadie vio |
| Una luz lo busca en lo oscuro | buscar, encontrar, estar perdido |
| La pantalla se estrella a cada golpe y se rompe | «en mi máquina sí funciona» |
| Se clona: 1, 4, 9, 16 | hacer lo mismo una y otra vez |
| Se parte en pedazos que flotan | dividir, separar |
| El video se congela con su ruedita (la voz sigue) | algo que parece trabado |
| Túnel de monedas alrededor de su cara | dinero que se va |
| Tarjetas que giran alrededor | listas de tres |
| Cae una lápida y tiembla todo | «está muerto» |
| Curitas, chispazo y apagón | parches |
| Celdas de Excel que se vuelven dinero | trabajo aburrido que paga |
| Él contra él, partido por un rayo | esto o esto |

## 3. Ritmo y fondos

- **Cada 2 a 5 segundos cambia algo**: él solo, él con objetos enfrente, o panel de animación arriba y él abajo. Nunca toda la pieza en pantalla partida.
- **El fondo cuenta la historia**: sala de entrevista → taquería → centro de datos → marca al cierre. Cambia solo en un corte de voz.
- Fondos fotográficos sin gente ni texto, centro despejado, con desenfoque de lente y un acercamiento lento (1 % por segundo).
- Tiñe a la persona con la luz del lugar (cálida en la taquería, azul en los servidores) y déjale una sombra suave detrás.
- Los objetos de enfrente no tapan subtítulos ni cara, salvo en el gancho.
- Lo que sale mal o **no** conviene va en gris; vuelve el color con la solución.

### Tensión: sonido, un solo gráfico y silencio

1. **Tono que sube** en la frase que prepara el remate. Nada de música alegre y pareja de principio a fin: no avisa que viene algo.
2. **Silencio total en el remate.** La música se corta 0.1 s antes de la frase clave («…y te quedas *callado*», «esto *no lo necesites*») y el golpe cae al terminarla o en la palabra. Así su voz se siente más fuerte sin subirla.
3. **Un gráfico a la vez** para dirigir la mirada: palabra grande en lugar del subtítulo, objeto resaltado o flecha. Nunca los tres juntos.

De 3 a 5 remates en 40 s; si todo es remate, nada lo es. La música se compone con `scripts/musica-tension.py`: es original, sigue sus palabras y la tocan cuerdas y contrabajo reales de GarageBand (macOS). Solo con sintetizador le pareció tediosa.
Voz a −12 LUFS en total y unos 13 dB arriba de la música (a 17 la música se perdía), con presencia en 3 kHz.

### Que la animación no se vea pobre sin tardar más

- Detrás del panel 3D, la foto desenfocada del lugar, no un degradado liso.
- Detalles que dicen dónde estás: toldo, trompo, vapor, foquitos y cables con luz que corre.
- Una escena a pantalla completa en el momento más dramático. También sirve para tapar un instante donde el recorte falla.

### El cierre

- Su tarjeta de perfil abajo de la cara, sin cortar a negro: foto, @usuario y botón. Un dedo le da clic y «Seguir» cambia a «Siguiendo». Un botón 3D suelto no le gustó.
- Mientras tanto brincan palabras o cosas de lo que está diciendo, alrededor de la cabeza.
- Si el cierre pide otra cosa (guardar, mandar, comentar), la tarjeta cambia de botón: una sola acción.

## 4. Grabar

- Teleprompter en una computadora y micrófono en otra: `scripts/remoto.py` + `scripts/micro.html`. El audio viaja sin comprimir, numerado y con reintentos, así que un corte de Wi-Fi no pierde nada. Pide HTTPS (certificado propio) y una clave en el enlace.
- `scripts/jornada.py` transcribe cada toma y junta las frases que no se entendieron para repetirlas al final. **Si lo dijo con otras palabras y se entiende, se aprueba**: casi siempre sale mejor que el guion.
- Celular fijo y pegado a la pantalla donde lee. **Manos vacías**: botellas y plumas hacen temblar el recorte.

## 5. Armar

1. `scripts/empata.py`: en qué segundo del video cae cada toma. Los tres puntos deben coincidir.
2. Última versión buena de cada frase; corta siempre en silencio.
3. Fondo: `swiftc -O mascara-persona.swift` una vez (Vision, macOS) y `python fondo-lugares.py toma.mp4 lugares.json salida.mp4 micro.png`.
4. Escenas amarradas a la palabra, no a segundos escritos a mano.

### Que el fondo no parpadee

- **Mediana de cinco cuadros** de la máscara (dos antes, dos después): borra lo que aparece en uno solo.
- Orilla difuminada, 2 a 3 px.
- El micrófono no se mueve: dale una **máscara fija**, porque el recorte lo quita y lo pone.
- Si la mano llega a la orilla, el recorte se jala un pedazo de pared o cortina. No lo quites adivinando por color: también muerde la manga, la mano y lo que traigas en ella. Con la cámara fija, arma una foto del cuarto sin la persona (mediana de los cuadros donde no tapa) y quita solo lo que coincide con esa foto. Prueba la máscara en todos los videos antes de renderizar y revisa que no falten pedazos de la persona, no solo que se haya ido la pared.
- Un recorte a la vez. Vigila memoria y disco: tres procesos con videos largos ya llenaron una Mac de 16 GB.
- No rellenes huecos de forma automática: entre la mano y la cara se asoma el cuarto real.
- Voltea la imagen si el celular grabó en espejo (lee cualquier letrero).

### Que no pierda calidad

- Lee siempre **el original del celular**, no una copia recortada: cada compresión de más borra poros y cabello.
- Intermedios a 60–70 Mbps y final a 45 Mbps, 1080×1920 a 60 cuadros, cuadros en JPEG 100 al renderizar.
- Encuadre base al 100 %. En 1080p, todo acercamiento inventa pixeles: 4 % por corte y los golpes fuertes, breves.
- La vista previa también en 1080p a 60 cuadros (HEVC, etiqueta `hvc1`). Con una copia de 720p a 30, él juzga la copia.
- Compara la misma cara, mismo instante, contra el original antes de mandar.

## 6. Revisar antes de mandar

- Transcribe el video final y compáralo con los letreros. Si falta la **primera palabra de una frase**, oye ese pedazo: casi siempre es un corte mal puesto.
- Desfase labios–voz menor a 40 ms, sin cuadros negros, −14 LUFS.
- Mide el parpadeo: diferencia entre cuadros vecinos en las orillas de abajo; un salto que regresa al cuadro siguiente es un error del recorte.
- Mira cuadros **seguidos** donde mueve las manos, no solo cuadros sueltos.
- Primero **un** video completo para su visto bueno, luego los demás.
