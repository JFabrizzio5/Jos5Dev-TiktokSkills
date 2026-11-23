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

## Qué decidir con los números

- **Promocionar:** solo si en sus primeras **3 h orgánicas** pasa de ~430 vistas y ~10 s de promedio. Segmentado a su
  nicho, objetivo seguidores o perfil. Ver `publicar-redes`.
- **Si un formato retiene** (promedio alto, comentarios, seguidores), repítelo con otro tema. Si no, cambia el tema o el
  arranque, no la edición.
- **Si TikTok le recomienda contenido al azar** en «Publicaciones similares», todavía no clasifica la cuenta: nicho
  inconsistente o promociones a público general. Más del mismo nicho y nada global.
- **Ranking de lo grabado:** lee el texto completo de cada pieza, no solo el arranque, y califícalo con el filtro de 4
  preguntas de `edicion-tiktok`. Sé crítico: el 11-nov ninguno de 94 pasó de 7/10.

## Reporte

Tabla por pieza: fecha, vistas (orgánicas estimadas vs. pagadas), promedio, % completo, seguidores, comentarios y guardados.
Luego tres líneas: qué funcionó, qué no y qué grabar o publicar después. Guarda los números en
`Jos5dev-Presentacion/plan-local/subir.json` (`publicados`) para no volver a sacarlos.
