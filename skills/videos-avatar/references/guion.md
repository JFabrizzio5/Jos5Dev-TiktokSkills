# Guion

## Estructura

1. **Gancho:** una escena que ya le pasó a cualquiera. «Le picas a Pagar, se va el internet y no sabes si se cobró.»
2. **Promesa:** qué va a entender y por qué importa. Clara y cumplible.
3. **Lo más simple primero.** Un programa y una base de datos.
4. **Pero / por eso.** Cada idea nace de la anterior: «ya son muchas ventas, *pero* se pone lento; *por eso* va un índice». Si entre dos frases solo cabe «y luego», sobra
   una o falta la causa.
5. **Cómo se revisa,** en cada parte.
6. **Regreso al inicio:** el mismo botón de Pagar, ya resuelto.
7. **Cierre:** «Recuerda seguirme y dime qué parte explico a fondo».

## Cómo escribirlo

- Con un brief completo (público, hechos cerrados, qué no decir, tono) y pasado por ChatGPT para que suene hablado. Los hechos se cierran **antes** y se revisan después: la
  IA no agrega cifras.
- Frases cortas. Una idea por frase. Si se necesita releer, está mal.
- No resumir de más: si el tema es grande, el video es largo. Lo que cansa es la repetición, no la duración.
- Opiniones como opinión: «en mi opinión, Python para la inteligencia artificial».
- Decir qué cuesta: tiempo detenido, dinero, a quién afecta.
- Si algo se cachea, se encola o se separa, decir **cuándo no** hace falta.

## Fuentes

| Sirve | No sirve |
|---|---|
| Documento oficial, informe del accidente, página del fabricante | Wikipedia, resúmenes, capturas de redes |
| Prueba propia repetible, con equipo y versión | «Es 10 veces más rápido» sin decir contra qué |
| Precio con región, fecha y qué no incluye | Precio de memoria |

La comparación debe ser del mismo problema. No digas que «todas las naves» usan algo si la fuente habla de un programa. Guarda cada enlace en la descripción.

## Formato en `guiones/<id>.json`

`["renglón|renglón|renglón", "pose", "palabra clave"]`. Renglones de hasta ~23 letras, cortados donde se respira. La palabra clave va en color y tiene que caber completa en
un solo renglón.
