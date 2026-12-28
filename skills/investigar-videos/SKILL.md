---
name: investigar-videos
description: Investiga TikTok video por video para saber por qué uno pega y otro no - encuentra creadores nuevos que ya despegaron (pocos videos, muchas vistas), abre cada video, saca números por mil vistas, lo que dice segundo a segundo y cómo se ve el arranque, y lo compara contra los videos propios. Úsala SIEMPRE que pida «revisa estos videos», «qué hacen los que sí pegan», «busca creadores virales con menos de X videos», «analiza a este creador», «por qué a él le va bien y a mí no», «saca ideas de lo que funciona en mi nicho», o mande enlaces de TikTok para analizar, aunque no diga "skill". Para medir los videos propios por dentro (retención, público) usa metricas-tiktok; para escribir el guion que salga de aquí, guion-y-grabacion o ganchos-dolor.
---

# Investigar video por video

La pregunta que se contesta: **¿qué hace el que pegó que el mío no?** Con números y con lo que se ve y se oye, no con «tiene buena edición».

## Cómo se saca (en su Chrome, solo lectura)

Se navega como persona y se pega `scripts/inv.js` completo en la pestaña después de **cada** navegación (se borra al cambiar de página).

| Paso | Dónde | Llamada | Qué da |
|---|---|---|---|
| 1. Buscar | `tiktok.com/search/video?q=<tema>` | `await INV.buscar({desde:'AAAA-MM-DD', likes:900})` | autores recientes con su mejor video |
| 2. Filtrar | `tiktok.com/@usuario` | `INV.perfil()` | cuántos videos tiene, desde cuándo, seguidores, mediana y sus ★ (más de 5 veces su mediana) |
| 3. Abrir | `tiktok.com/@usuario/video/<id>` | `await INV.video()` | duración, tasas por mil y lo que dice con su segundo |
| 4. Mirar | mismo video | `await INV.cuadro(0.1)`, `(1.5)`, `(3)`, `(8)`, `(15)` y captura | arranque, ritmo y formato |

`INV.mas()` da el siguiente pedazo cuando la respuesta viene partida (el navegador corta a mil caracteres).

**Búsquedas que encuentran cuentas nuevas:** «día 1 …», «mi primer video …», «construyendo mi … con ia», «… la verdad», además del tema normal. Unas ocho búsquedas dan suficientes candidatos.

### Límites que se respetan

- **Nada de pedir decenas de perfiles por `fetch`.** TikTok contesta con una página de verificación. Si aparece, se para; no se brinca. Navegar de a 8–10 perfiles por tanda, con 2 s de espera, funciona.
- No seguir, no dar like, no comentar, no guardar. No abrir mensajes privados; si él manda videos por su chat, abrir solo esa conversación.
- No bajar los videos ni repetir sus textos: se copia la **estructura**, nunca las frases.
- Cerrar la pestaña al terminar.

## Qué anotar de cada video

1. **Números:** vistas, y por cada mil: likes, guardados, compartidos, comentarios. Referencia: 20+ guardados por mil es útil; 10+ compartidos por mil es que se reconocen en él.
2. **Contra su propia cuenta:** cuántas veces su mediana. Un ★ en una cuenta de mediana 2 mil dice más que un video normal de una cuenta de un millón.
3. **Primera frase completa** y en qué segundo termina. ¿A quién le habla?
4. **Qué se ve en el cuadro 0:** cara, lugar real, pantalla, texto, objeto. ¿Se entiende sin sonido?
5. **Quién lo cuenta:** el que ya sabe, o el que está en el proceso y se juega algo.
6. **Cuándo llega la respuesta** y qué deja abierto para seguir.
7. **Por qué volver:** serie numerada, capítulo siguiente, promesa.
8. **Qué pide** al final y si es fácil de contestar.
9. Duración, cortes y si es IA o anuncio (`isAd`, «Generado por IA»).

## Cómo comparar

- **La mejor prueba está dentro de una misma cuenta:** qué formato suyo pega y cuál no. Ahí no cambian el autor ni los seguidores. Sacar la mediana por formato (por ejemplo «Día N» contra «N de 30»).
- Tabla con los de fuera y los propios, misma columna para todos. Los números propios salen de `metricas-tiktok`.
- Separar **lo que cumplen todos** de lo que solo hace uno. Lo segundo es estilo, no causa.
- Decir también lo que los propios ya hacen igual o mejor.

## Qué no se puede afirmar

- Que sea orgánico: desde fuera no se ve si pagaron. Preguntarlo o decirlo.
- Que hacer lo mismo dará lo mismo: solo se ven los que pegaron, no los que hicieron igual y no. Son hipótesis para probar.
- Retención: solo la ve el dueño. Aquí se deduce por el guion, y se dice que es deducción.
- Si no se encontró lo que pidió (por ejemplo, menos de 15 videos), decir cuántos perfiles se revisaron y qué fue lo más cercano. No rellenar.

## Entrega

1. Tabla corta: creador, videos, seguidores, su mejor video y tasas por mil.
2. **Lo que cumplen y él no**, de más a menos importante, cada punto con el video que lo demuestra.
3. Lo que él ya hace bien.
4. **Un** experimento para grabar mañana: título, primera frase, formato y qué número lo confirma o lo tumba.
5. Qué no se pudo comprobar.
