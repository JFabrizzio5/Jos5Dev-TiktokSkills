---
name: higgsfield-cometax
description: Tomas de video con IA de Higgsfield para los comerciales de CometaX, sin gastar de más - primero la imagen de referencia en ChatGPT y su visto bueno, costo antes de generar, qué modelo usar, qué pedirle, qué suele salir mal y cómo revisarla contra la toma original. Úsala SIEMPRE que pida algo "con Higgsfield" para CometaX, cambiar el carro, el fondo, el estudio o la ropa de una toma suya, "que se vea de lujo", animar una imagen para un comercial, o cuando diga que una toma generada "se ve fake", aunque no diga "skill". Para corregir en código orillas, ventanas, números, logos o poner un anuncio en una pared usa arreglar-tomas-video; para el guion y el armado, anuncios-cometax; para generar cualquier otra cosa en Higgsfield, higgsfield-generate.
---

# Tomas con IA para CometaX

La toma real manda. La IA cambia el lugar, el carro o la ropa; el código corrige lo que la IA deforma. Lo «aprobado» y lo «rechazado» viene de sus
correcciones (22-dic-2026). Si algo choca con lo que pida en la conversación, manda lo más reciente, y después se actualiza esta skill.

| Cuando vayas a… | Lee |
|---|---|
| escoger modelo, cotizar, pedir la referencia o escribir el pedido | [references/generar.md](references/generar.md) |
| mover una imagen de ellos sin gastar | [references/animar-sin-creditos.md](references/animar-sin-creditos.md) |
| arreglar logo, luz, ventanas, orillas, números o una pared, **sin créditos** | la skill `arreglar-tomas-video` |

## 1. Reglas

1. **Primero lo que no cuesta.** Un filo, un logo chueco o un fondo que no convence se arreglan en código. Si pide afinar un detalle, afina solo eso y no
   sigas con lo demás: «si no, te vas a gastar todo».
2. **La imagen de referencia se hace en su ChatGPT**, entrando desde su Chrome y sobre un cuadro real. **Nunca** con un modelo de imagen de Higgsfield. Se la
   enseñas y esperas su sí; solo se anima la que escogió.
3. **Di cuánto cuesta antes de generar** y respeta su tope. Su sí cubre lo que cotizaste, no las repeticiones. **Vigente (22-dic-2026, tarde):** sí a
   Higgsfield en las tomas de acción que lo valen, con un modelo que sirva, y pocos segundos: una o dos por video. Lo demás, en código.
4. **Tomas reutilizables y sin hablar:** en la laptop, bajando del carro, manejando. Una toma hablada a cámara sirve para un solo video: no se manda.
5. **A la persona no se le cambia nada que no pida:** ni cara, ni complexión, ni cadena, ni ropa. «Mejorar su apariencia» es planchar la camisa y peinar, no
   adelgazarlo.
6. **Tiene que parecer foto de celular, no render.** Carro negro, elegante, que exista en la vida real, sin escudos. Nada cyberpunk ni con luces de más.
7. **Con color.** El negro va de fondo; la piel, el cielo, los logos conocidos y los objetos llevan su color. Todo en blanco y negro «se queda sin vida».
8. **Si a una toma se le nota la IA,** no va de fondo: solo en blanco y negro y por menos de 0.4 s, o no va.
9. **Antes de generar, revisa lo que ya tiene** en «Tomas reutilizables» y en su cuenta. No repitas la misma toma entre comerciales si no ilustra la frase.

## 2. ¿Hace falta Higgsfield?

| Quiere | Cómo | Créditos |
|---|---|---|
| El logo encendido en un objeto, como luz en el piso o en un anuncio de la pared | código (`arreglar-tomas-video`) | 0 |
| Quitar un filo, un parpadeo, un número raro, un marco que se come | código (`arreglar-tomas-video`) | 0 |
| Ver un gancho en movimiento antes de pagarlo (se mecen, jalan, cuelgan, caen) | [references/animar-sin-creditos.md](references/animar-sin-creditos.md) | 0 |
| Interfaces, textos, avisos | siempre en código | 0 |
| Otra calle por la ventana | una calle generada y puesta por código | 8.75 |
| Cambiar carro, estudio o ropa sin perder su actuación | `kling_video_edit` pro sobre la toma real | 2 por segundo |
| Una toma que no existe, o que algo truene, caiga o despegue | `kling_4_5_preview` a 1080p desde la referencia aprobada | 2.5 por segundo |

Precios vistos el 22-dic-2026: **cotiza siempre**, cambian.

## 3. Flujo

1. **Busca la toma real** y mírala completa en una tira de cuadros. Escoge un tramo de 3 a 6 s donde la persona ya se vea desde el primer cuadro.
2. **Prepárala:** `preparar-toma.sh` la pasa de HDR a SDR, la recorta y, si toca, la voltea en espejo.
3. **Referencia en ChatGPT**, a partir de un cuadro de esa toma. Enséñasela con el costo de animarla.
4. **Prueba de 3 s** cuando la receta es nueva. Compara contra la original antes de pedir el sí para el clip completo.
5. **Genera** con `SI=1`. Sin eso, los scripts solo cotizan.
6. **Corrige en código** lo que la IA deformó, con `arreglar-tomas-video`.
7. **Revisa** con la lista de abajo y mándasela junto al original. Guarda versión completa y rápida, siempre aparte de las anteriores.

```bash
A=~/.claude/skills/arreglar-tomas-video/scripts
python3 $A/tira.py grabacion.MOV tira.jpg
scripts/preparar-toma.sh grabacion.MOV toma.mp4 1.4 3 espejo
TOPE=60 scripts/editar-toma.sh salida.mp4 toma.mp4 pedido.txt carro.jpg cara.jpg        # solo dice cuánto cuesta
SI=1 TOPE=60 scripts/editar-toma.sh salida.mp4 toma.mp4 pedido.txt carro.jpg cara.jpg   # con su visto bueno
scripts/animar-imagen.sh calle.mp4 inicio.jpg pedido.txt 5 final.jpg
python3 $A/compara.py toma.mp4 salida.mp4 hoja.jpg --zona 300,900,1080,1900 --en 0.5,1.5,2.5
python3 $A/ritmo.py salida.mp4 rapida.mp4 0:1.2,2.3:1.35
```

## 4. Revisión antes de enseñársela

Él ve el video en grande y con zoom, y manda captura de lo que falla. Compara contra la toma **original**, no contra tu memoria:

1. **Acción:** hace lo mismo y en el mismo momento. Si sale del carro, se le ve salir.
2. **Persona:** misma cara, misma complexión (mide hombros contra cabeza en las dos), misma ropa de principio a fin; zapatos y accesorios no cambian de color.
3. **Marcas y textos:** logo idéntico al real, nada al revés por el espejo, ningún dato absurdo en las pantallas.
4. **Orillas, marcos y parpadeos:** la revisión de `arreglar-tomas-video`, con zoom de 3× y 20 cuadros seguidos.
5. **Dile qué no comprobaste:** por ejemplo, que lo revisaste por cuadros y no corrido, o que nadie lo ha oído.

## 5. Límites

- Solo personas adultas que salen en la grabación y están de acuerdo. No se inventa que alguien hizo o dijo algo que no hizo.
- El lugar de fondo es genérico o uno donde sí van, y el comercial no afirma nada falso con él. **Street View es solo guía visual:** Google no permite usar
  sus imágenes en anuncios.
- Fotos de apoyo (interiores, carros) con licencia de uso comercial. Sin escudos ni marcas ajenas.
- Si la toma parece real y es IA, revisa la regla vigente de etiquetado de cada red antes de publicar o pautar.

## 6. Dónde queda todo

- **Clips:** `~/Documents/GitHub/CONTENIDO-VIDEOS/CometaX/Tomas reutilizables/` (completo y rápido; lo que ya no se usa va en una subcarpeta «no usar»).
- **Imágenes aprobadas:** `~/Documents/GitHub/CONTENIDO-VIDEOS/CometaX/Referencias/`.
- **Pedidos y scripts de cada toma:** `~/Documents/GitHub/Jos5dev-Presentacion/anuncios/referencias/` (`luz-en-video/` y `ventana-coche/` con su LEEME).
- **Los comerciales con estas tomas** van en su propia sección de la página de borradores, sin pisar los anteriores.

## Al terminar

Cada corrección nueva va aquí y reemplaza a la regla vieja. Lo técnico de una toma concreta va en el LEEME de su carpeta.
