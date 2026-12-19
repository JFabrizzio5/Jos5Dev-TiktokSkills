---
name: motion-2d
description: Motion graphics 2D verticales de CometaX en código (Remotion) con el estilo aprobado - negro, letra tipo Apple, palabras que hacen lo que dicen, objetos reales recortados que giran 360, celular con notificación, caminito de paradas, app de mapas con dudas de negocio, cambio de modo claro a oscuro, transiciones entre textos, intros de logo sin voz, ganchos y call to action. Úsala SIEMPRE que pida una motion graphic, animación de solo texto, animación de 5 o 10 segundos, intro de marca, "algo tipo Apple", "con giros 360", "como la del caminito", "como la de los pasos", "que se vea dinámico", tipografía cinética, anuncio para empresas con una comparación («como construir una casa»), o animar una idea sin grabar, aunque no diga "skill". Si pide 3D, isométrico, despiece o "el formato 2D 3D" usa motion-2d-3d; para anuncios narrados con tomas reales usa anuncios-cometax; para editar videos hablados, edicion-tiktok.
---

# Motion graphics 2D de CometaX

Piezas de 5 a 50 s hechas en código, sin plantillas ni música de terceros. La vara que puso: **«CometaX es el Apple del software»**,
solo en imagen y marketing. Lo aprobado y lo rechazado vienen de sus correcciones; si pide otra cosa, manda lo más reciente.

| Cuando vayas a… | Lee |
|---|---|
| escoger la idea y la coreografía | [references/coreografias.md](references/coreografias.md) |
| conseguir objetos, voz, sonido, armar y revisar | [references/produccion.md](references/produccion.md) |
| armar pantallas, notificaciones o mapas tipo iOS | [references/interfaz-apple.md](references/interfaz-apple.md) |
| partir de algo que ya funciona | `assets/` (base común, `D2Serie`, iconos y ocho piezas completas) |

## Reglas que no se negocian

1. **Que tenga sentido.** Una idea por pieza, y cada cosa en pantalla la cuenta. Prueba: sin sonido, ¿se entiende la historia? Si una
   palabra queda sin sujeto («se atora»… ¿qué?), falta contexto («Tu negocio se atora»).
2. **Cada pieza se mueve distinto.** No recicles la coreografía ni las pantallas de la anterior: lo nota y lo rechaza. Lo compartido es
   la marca (negro, letra, cierre), no la animación. Su favorita para medir calidad: «Así trabaja CometaX» (objetos con calidad de foto).
3. **Nada de manos ni gente de archivo.** Una mano real sobre negro «no parecía humana» y le perturbó. Van **objetos**.
4. **Nada dibujado a lo pobre.** Objetos con calidad de foto, recortados y en plano. Si no hay uno bueno, se genera en ChatGPT **a partir
   de fotos reales de referencia**.
5. **Giros de 360 y cambios de ritmo.** Objetos, números, palabras y logo giran; arrancan rápido y frenan largo. Un movimiento manda por
   golpe, y antes del remate hay un silencio.
6. **Sobrio.** Negro puro, blanco y un solo acento violeta. Sin vidrio, sin cursivas, sin pastel, sin destellos a pantalla completa.
7. **Poco texto y grande.** De una a cuatro palabras, 100–280 px, a más de 90 px de la orilla. No es subtítulo de la voz.
8. **Cero emojis.** «Se siente aún muy Claude». Van iconos estilo iOS (`assets/D2Iconos.tsx`, MIT) dentro de un círculo o mosaico de color.
9. **Interfaz muy Apple.** Notificaciones, buscador, hojas, interruptor, isla, barra de estado: medidas, radios y jerarquía de iOS, sin su logotipo. Ver
   [references/interfaz-apple.md](references/interfaz-apple.md).
10. **Claro y oscuro, y termina en oscuro.** El cambio es parte de la acción (un interruptor, anochece), con barrido, y cambian juntos fondo y objetos.
11. **No inventar.** Ni cifras, ni clientes, ni frases dichas por él. Nada de «diagnóstico gratis» de cierre.

## Cómo trabajar

1. **Primero un ejemplo corto** (5–10 s) para ver si engancha; luego la versión larga o las variantes.
2. Idea en una frase → guion de palabras con segundos → coreografía → código.
3. Saca una hoja de ~24 cuadros y corrige **antes** de renderizar (ver lista en producción).
4. Si son varias, cada una en su archivo: se pueden repartir entre agentes sin que se pisen. Los renders, de uno en uno.
5. Mándale cada pieza en cuanto esté, no todas al final. Di qué no se ha oído o visto en movimiento.
6. Regla nueva que dé, va aquí; si contradice algo, se reemplaza.
