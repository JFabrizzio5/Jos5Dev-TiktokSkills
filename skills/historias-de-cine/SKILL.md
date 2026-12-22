---
name: historias-de-cine
description: Comerciales verticales de 25 a 38 s con las caras reales de los dos socios de CometaX metidos en escenas de película (caen y del paracaídas sale un Excel, se pelean el mismo triciclo, detienen la manecilla de un reloj, interrogan a la bodega). Un dolor real del dueño, un giro, lo que hacemos y algo que se lleva para hoy. Cubre el guion con evidencia, las imágenes en ChatGPT, moverlas en código, las tomas reales con Kling 4.5, el salto de 3D a real, voz, tiempos, sonido y revisión. Úsala SIEMPRE que pida «historias con nuestras caras», «otro como el del paracaídas, la libreta, el triciclo o los cinco empleados», «que les duela», «storytelling», «que pase de 3D a real», «que se vea épico», «usa las imágenes de ChatGPT», o comerciales donde el dueño se lleve algo, aunque no diga "skill". Para gastar créditos o escoger modelo, higgsfield-cometax; para arreglar una toma o poner un letrero en una pared, arreglar-tomas-video; para anuncios narrados con tomas grabadas, anuncios-cometax.
---

# Historias de cine para CometaX

La escena imposible detiene el dedo; el dolor de todos los días lo retiene. Lo que aquí dice «aprobado» o «no» salió de correcciones suyas (22-dic-2026). Si algo
choca con lo que pida en la conversación, manda lo más reciente, y después se actualiza esta skill.

| Cuando vayas a… | Lee |
|---|---|
| escribir la historia o revisar una idea suya | [references/guion-y-evidencia.md](references/guion-y-evidencia.md) |
| pedir imágenes, animarlas con Kling o pasar de 3D a real | [references/imagenes-y-tomas.md](references/imagenes-y-tomas.md) |
| armar, sonar, renderizar y revisar | [references/armado.md](references/armado.md) |

## 1. La receta

| Tiempo | Qué pasa | Ejemplo (el paracaídas) |
|---|---|---|
| Cuadro 0 | Tres ganchos juntos: lo que se oye, lo que **ya se lee completo** y algo que **ya se mueve** | Van cayendo. «Jalas la cuerda…» |
| 1–3 s | La promesa se rompe | «…y sale un Excel.» |
| 3–15 s | El dolor, con objetos y frases de esta semana. Cambia algo cada 1 a 3 s | Llamas al que lo hizo. No contesta. No tienes el código |
| ~60 % | **Giro:** la culpa no era de quien creías, o fuiste tú | «Te lo dejó baratísimo… ¿te acuerdas?» |
| Después | CometaX entra **por lo que hace**, sin pausa de anuncio | «Rescatamos sistemas a medio caer» |
| Penúltimo | Regresa a la primera imagen, ya resuelta | Se abre el paracaídas, con el logo |
| Cierre | Una pregunta dicha y, en pantalla, **algo que hace hoy** | «Pide tu código y una copia de tu base de datos» |

El último renglón es lo que más pidió: que el dueño se lleve algo aunque no contrate. Una prueba de cinco minutos que él mismo puede hacer y que le enseña su propio problema.

## 2. Reglas

1. **Una idea, un objeto, una historia.** El objeto del gancho (libreta, triciclo, reloj) es el que cierra. Si el final no regresa ahí, todavía no hay anuncio.
2. **La IA se nota si la dejas verse.** Toda imagen fija dura poco, lleva cámara, letra y grano. Ojos cerrados, manos de cerca y telarañas: menos de medio segundo. «Durmiendo», un parpadeo.
3. **Acción física = toma real, no foto movida.** Si algo truena, cae, despega o salpica, se anima con Kling. Un choque hecho con recortes le pareció «normal».
4. **Lo que se lee va en código:** hojas, chats, avisos, logos, números. La IA los vuelve manchas.
5. **Con color.** Fondo oscuro y sobrio, objetos con su color. Amarillo marca, rojo duele, verde alivia y violeta es solo para lo que resuelve CometaX.
6. **Caras y cuerpos, los suyos.** Las imágenes salen de sus fotos, en su ChatGPT, con su visto bueno. Nadie adelgaza ni cambia de cara.
7. **Nada de dobles de famosos,** ni «parecidos». Se cuenta el hecho sin su cara (ver la referencia de guion).
8. **Cada número con fuente** y cada hipótesis suya, revisada: si no se sostiene, se adapta y se le dice.
9. **Nada se publica ni se pauta sin su sí,** y nunca se pisa una versión anterior.

## 3. Flujo

1. **Guion** de 7 u 8 líneas cortas, con su evidencia. Léelo en voz alta seguido.
2. **Voz** de corrido, una sola generación por guion. Se parte en líneas y se saca el segundo de cada palabra (`scripts/tiempos-finos.py`).
3. **Imágenes:** la del gancho y dos o tres más del mismo mundo. Se preparan con `scripts/prepara.py`.
4. **Escribe la pieza** con `assets/Kit.tsx` y `assets/Piezas.tsx`: todo anclado a la palabra (`p('sale')`), nunca a segundos sueltos.
5. **Cuadros sueltos primero.** Uno por escena y uno en cada corte. Corrige lo que tape una cara o un título.
6. **Decide qué toma sí merece créditos** (una o dos por video), cotiza y genera con `scripts/genera.sh`.
7. **Mezcla, render, revisión** y al chat. Un render pesado a la vez.

`assets/ejemplo-Caida.tsx` es la historia completa del paracaídas: toma de Kling, recorte cuadro por cuadro, letras detrás de ellos, papeles, altímetro y cierre.

## 4. Revisión antes de enseñarla

1. Leídas de corrido, solo las frases cuentan la historia, y el final regresa al inicio.
2. En el cuadro 0 el título se lee completo y nada lo tapa.
3. Ninguna letra encima de una cara; ningún aviso cortado en la orilla.
4. Las caras, comparadas contra las fotos reales, no contra tu memoria.
5. La mezcla transcrita coincide con el guion, palabra por palabra.
6. Sin cuadros negros, sueltos ni congelados; −14 LUFS.
7. Dile qué **no** se comprobó: por ejemplo, que se revisó por cuadros y transcripción, y nadie lo ha oído completo.

## 5. Límites

- Personas adultas, que salen en las fotos y están de acuerdo. No se les hace decir ni hacer algo que las perjudique.
- Si parece grabación real y es IA, se etiqueta según la regla vigente de cada red antes de publicar.
- **La voz necesita licencia comercial para pautar.** Con plan gratis es borrador, y pagar después no la convierte: hay que generarla otra vez.
- Precios, cobertura y condiciones del servicio se leen del sitio o del contrato el mismo día.

## Al terminar

Cada corrección nueva va aquí y reemplaza a la regla vieja. Agrega la historia a la lista de `references/guion-y-evidencia.md` para no repetir objeto ni giro.
