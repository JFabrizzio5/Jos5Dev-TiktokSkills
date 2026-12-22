# Imágenes, tomas con Kling y el salto de 3D a real

## 1. Las imágenes, en su ChatGPT

En su Chrome, con su sesión. Nunca con un modelo de imagen de Higgsfield. Cuatro fotos reales de entrada (cara y cuerpo de cada uno) y un pedido por imagen:

```
Create ONE cinematic photograph, vertical 9:16, with the two real men of the reference photos. [Quién es quién y qué ropa lleva cada uno.]
Scene: [lugar, hora y luz]. Action: [qué está pasando, a media acción]. Faces: [emoción de cada uno].
Keep both faces, hair, beards, builds and proportions exactly as in the photos; do not slim, beautify or age them.
Real photo, 35 mm, natural skin texture, film grain. The top fifth of the frame is empty and dark for a title. No text, no letters, no logos.
```

- **A media acción,** no posando: jalando, señalando, volteando. Es lo que después permite animarla.
- **Tres imágenes del mismo mundo por historia:** el gancho, el momento bajo y el alivio. Con eso alcanza; lo demás son acercamientos y código.
- **Dos fotos que coincidan al pixel** (la cortina cerrada y la tienda abierta; el teléfono con mano y sin mano) se piden en el mismo chat: «same camera, same framing». Con dos así sale una
  transición que parece cara: la cortina sube en código y atrás ya está la otra foto.
- **Pantallas en verde puro** (`#00ff00`, «flat solid chroma green, no reflections») para meter la interfaz real después. `prepara.py` la vacía, guarda sus cuatro esquinas y quita el reflejo verde de la mesa.

## 2. Qué se mueve en código y qué se paga

| Pasa esto | Cómo |
|---|---|
| Se mecen, tiemblan, jalan, se acercan; parpadea la luz | código, dos o tres capas |
| Cae, truena, despega, salpica, voltean a verte, se ríen | **Kling 4.5 Preview** |
| Hojas, chats, letras, logos, tableros | siempre código, encima de la toma |

Lo que aprendimos el 22-dic-2026 con ocho generaciones (75 créditos), todas útiles a la primera:

- **Kling 4.5 Preview** (`kling_4_5_preview`): 2.5 créditos por segundo a 1080p; el borrador a 480p, 1 por segundo. Tarda de 2 a 4 minutos. Cotiza siempre: los precios cambian.
- **Borrador solo cuando hay caras** o una acción rara. Con objetos salió bien directo.
- **Quita lo chico y repetido antes de animar.** Cincuenta papeles se volvieron una nube blanca. Se borraron de la imagen, se animó limpio y las hojas se pusieron en 3D, nítidas.
- **Estampa el logo real en la imagen de inicio** (con los pliegues y la luz de la tela) y pide «it is part of the cloth: same shape, thickness, size and position in every frame». Aguantó perfecto.
  Si el objeto se mueve mucho y es rígido, píntalo después siguiéndolo cuadro por cuadro: `scripts/logo-en-objeto.py`.
- **Pide un final que sirva para otra frase.** «En los últimos dos segundos dejan de jalar y voltean a la cámara»: la misma toma da el gancho y el remate, con acercamientos distintos para lo de en medio.
- **Mide los tirones** (dónde está el objeto en cada cuadro) y mueve el mapa de tiempos para que el golpe caiga en la palabra. El sonido se amarra a ese mismo segundo.
- **Tres segundos bastan.** En el video dura uno o dos.

El pedido, en inglés y en este orden: qué tipo de grabación es («real rocket launch footage, long telephoto lens»), «one single continuous shot, continuing from this exact frame», la acción por
partes, cómo se porta la cámara, **qué no cambia** («the rocket is a rigid object… never bends»), y qué no debe salir. Para cámara lenta: «high speed camera at 1000 fps», y nombra el peso: «every shard and
coin is a solid object with weight, never melts, merges or morphs».

```bash
scripts/genera.sh inicio.png pedido.txt 3 salida.mp4                 # solo cotiza
SI=1 TOPE=8 scripts/genera.sh inicio.png pedido.txt 3 salida.mp4     # con su sí
SI=1 TOPE=6 BORRADOR=1 scripts/genera.sh inicio.png pedido.txt 5 borrador.mp4
```

## 3. De 2D a 3D a real

El objeto nace plano, gana volumen y, en **la palabra fuerte**, se vuelve de verdad. Funciona porque el encuadre no cambia:

1. Saca el cuadro exacto del 3D donde va el corte.
2. Pide a ChatGPT la versión real: «turn this 3D render into a real photograph; same composition, same position and size of the object, same colors».
3. Anima esa foto. Corta **en la palabra** («multa», «rápido», «directo hacia allá») con un destello corto, un empujón de cámara y un golpe grave.
4. Puede empezar antes: un dibujo a lápiz que calca la silueta del cuadro plano. Al alinear los trazos, la servilleta se vuelve color sin que se note el corte.
5. Uno a tres segundos y sigue la historia. Una sola vez por video: si se repite, deja de sorprender.

Dónde sí: el golpe del dinero, el despegue, el choque que viene, el alivio. Dónde no: en la explicación.

## 4. Letras y objetos detrás de ellos en una toma en movimiento

1. Saca los cuadros y la máscara de persona (Vision, corre en la Mac).
2. `scripts/capa-video.py cuadros/ mascara.gray capas/` deja un recorte por cuadro, con la orilla limpia de cielo.
3. En la pieza: video, luego letras y hojas, luego el recorte del mismo cuadro. Usa el número de cuadro, no el segundo: medio cuadro de diferencia se nota como tembladera.
4. Si traen algo en las manos, usa el recortador de sujeto (toma persona y objeto) solo en los cuadros donde hace falta. Las piezas delgadas se le escapan: pon la letra un poco más arriba en vez de pelearte con ellas.
5. A quien sale chico al fondo Vision lo recorta a medias. No pongas nada detrás de esa persona.
