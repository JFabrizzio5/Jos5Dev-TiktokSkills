---
name: metricas-tiktok
description: Cómo medir y juzgar el rendimiento de los videos y carruseles de @jos5dev en TikTok (y de reojo IG, FB y YouTube) - qué métricas importan, cómo separar lo orgánico de lo pagado, cómo sacar los datos de TikTok Studio y qué decidir con ellos. Úsala SIEMPRE que pregunte cómo van sus videos, qué funcionó, por qué no crece, si vale la pena promocionar, o pida un ranking o reporte de lo publicado.
---

# Métricas de @jos5dev

## Qué mirar (y qué no)

Juzga cada pieza por **promedio visto, % que lo terminó y seguidores ganados**. **No por vistas**: las vistas pagadas
inflan el número y no traen a su público.

Referencia real (9-nov-2026):

| Pieza | Vistas | Promedio | Completo | Seguidores |
|---|---|---|---|---|
| Selfie de marzo (juniors, sin editar) | 14K | 39.5 s de 2:21 | 9.5 % | 91 |
| i-camion (con promoción) | 23K | 2.6 s de 1:31 | 0.3 % | 12 |
| Carrusel vibecoding (con promoción) | 15K | 2 s | 0.2 % | 7 |

Casi todos los videos nuevos pierden a casi toda la gente en el **segundo 1**. El problema es el arranque y el tema, no la
edición del resto.

## Separar orgánico de pagado

TikTok Studio **no marca lo pagado**: sale como «Para ti». Se delata en las **vistas por hora**: un pico de miles en una
hora entre horas de 0–13 es una promoción. Pregúntale a él si pagó antes de concluir nada. Con ~55K vistas pagadas
globales llegaron 31 seguidores y ~2 s de promedio, con un público que no era el suyo (41 % mujeres, 12 % de 55+).

## Cómo sacar los datos

En su Chrome, en una pestaña de TikTok Studio con la sesión de @jos5dev:

```js
fetch('/aweme/v2/data/insight/?aid=1988&app_name=tiktok_creator_center&tz_offset=-21600&type_requests=' +
  encodeURIComponent(JSON.stringify([
    {insigh_type: 'video_vv_history_48_hours', aweme_id: ID},
    {insigh_type: 'video_vv_history_7d', aweme_id: ID},
  ])))
```

Devuelve **solo los valores**: si el resultado trae la URL, la herramienta lo bloquea. Las pantallas útiles son
`tiktokstudio/analytics/<id>` y `/viewers` (público: sexo, edad, país, nuevos vs. recurrentes).

- La fecha de un video sale de su ID: `id >> 32` = segundos Unix.
- Search Insights (tiktok.com/csi) da las búsquedas en alza; «búsquedas de seguidores» pide 1,000+ seguidores.
- Del de marzo, solo el 1 % llegó por búsqueda (93.5 % «Para ti»): no digas que «llegó por búsqueda».

### Curva segundo a segundo (TikTok)

En la misma llamada, `insigh_type: 'video_retention_rate_realtime'` devuelve `value.list` con `{timestamp (ms), value (0–1)}`: qué parte del público sigue
en cada segundo. Los ID salen de `POST /tiktok/creator/manage/item_list/v1/?aid=1988`. **Pon el guion con sus segundos junto a la curva**: ahí se ve qué
frase la tira. Compara contra otros videos suyos en el segundo 5, 10 y 20, no contra el 100 %.

Referencia (22-dic-2026), porcentaje que seguía viendo:

| Video | 1 s | 5 s | 10 s | 20 s | 40 s |
|---|---|---|---|---|---|
| Juniors (48 s) | 73 | 32 | 22 | 14 | 7 |
| Rust (60 s) | 61 | 30 | 17 | 9 | 4 |
| Negocio (90 s) | 65 | 24 | 8 | 5 | 3 |
| Secuestro (45 s, con promoción) | 68 | 22 | 11 | 5 | 1 |
| Estudiante (99 s) | 58 | 15 | 8 | 5 | 2 |

### Instagram

`instagram.com/insights/media/<id>/` (con la sesión de jos5dev) da vistas, seguidores contra no seguidores, me gusta, guardados, compartidos, visitas al perfil y
seguidores ganados. El `<id>` es el código del enlace leído en base 64 (alfabeto `A–Z a–z 0–9 - _`). **La web no enseña la retención**: solo sale en la app del
iPhone, así que se le pide una captura. Los que llevaron anuncio dicen «Todo · Anuncio»: no se comparan con los orgánicos.

Compara por cada mil vistas: guardados (¿sirve?), compartidos (¿llega a gente nueva?) y seguidores (¿convence?). Muchos me gusta con cero visitas al perfil
quiere decir que gustó el chiste, no la cuenta.

## Qué decidir con los números

- **Promocionar:** solo si en sus primeras **3 h orgánicas** pasa de ~430 vistas y ~10 s de promedio. Segmentado a su
  nicho, objetivo seguidores o perfil. Ver `publicar-redes`.
- **Si un formato retiene** (promedio alto, comentarios, seguidores), repítelo con otro tema. Si no, cambia el tema o el
  arranque, no la edición.
- **Si TikTok le recomienda contenido al azar** en «Publicaciones similares», todavía no clasifica la cuenta: nicho
  inconsistente o promociones a público general. Más del mismo nicho y nada global.
- **Ranking de lo grabado:** lee el texto completo de cada pieza, no solo el arranque, y califícalo con el filtro de 4
  preguntas de `edicion-tiktok`. Sé crítico: el 11-nov ninguno de 94 pasó de 7/10.

## Aprender con cada post

El análisis hecho después siempre encuentra una explicación. Para aprender de verdad, la apuesta se escribe **antes** de publicar.

1. **Antes de escoger o editar:** lee las tesis vigentes (`plan-local/TESIS.md`). Cada una trae evidencia, evidencia en contra y «se cae si».
2. **Antes de publicar:** guarda en `plan-local/predicciones.json` la apuesta con rangos (vistas, retención a 5 s, guardados por mil), qué tesis prueba y qué la tumba.
   Después de publicar no se edita.
3. **A las 24 h y a las 72 h:** llena resultado, veredicto y aprendizaje. Compara a la misma edad y sin mezclar pagado.
4. **Corrige la tesis:** sube, baja o se tumba. Estados: en prueba (1–2 posts), probable, firme (3 o más y ninguno en contra), caída.
5. **Di qué cambia en el siguiente video.** Si no cambia nada, no se aprendió.

Cambia una sola cosa grande por video: si cambian tema, formato y hora a la vez, no se sabe cuál fue. Si una apuesta falla y no se sabe por qué, se anota
como duda y se prueba; no se inventa la razón.

## Reporte

Tabla por pieza: fecha, vistas (orgánicas estimadas vs. pagadas), promedio, % completo, seguidores, comentarios y guardados.
Luego tres líneas: qué funcionó, qué no y qué grabar o publicar después. Guarda los números en
`Jos5dev-Presentacion/plan-local/subir.json` (`publicados`) para no volver a sacarlos.
